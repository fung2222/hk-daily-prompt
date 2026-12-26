/**
 * MUSEA Gallery API — Cloudflare Worker.
 * GitHub OAuth identifies users only. D1 stores members, items and OAuth states; private Workers KV (binding ARTWORKS) stores uploads.
 */
const SITE_ORIGIN = "https://musea-gallery.musea-gallery.workers.dev";
const MAX_IMAGE_BYTES = 2 * 1024 * 1024;
const MAX_PROMPT = 2000;
const SESSION_SECONDS = 30 * 24 * 60 * 60;

function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });
}
function allowedOrigins(env) {
  return (env.ALLOWED_ORIGINS || SITE_ORIGIN).split(",").map(x => x.trim()).filter(Boolean);
}
function cors(request, env) {
  const origin = request.headers.get("Origin") || "";
  const allowed = allowedOrigins(env);
  if (!allowed.includes(origin)) return {};
  return { "access-control-allow-origin": origin, "access-control-allow-methods": "GET,POST,PATCH,DELETE,OPTIONS", "access-control-allow-headers": "Authorization,Content-Type", "access-control-max-age": "86400", "vary": "Origin" };
}
function response(request, env, data, status = 200, headers = {}) { return json(data, status, { ...cors(request, env), ...headers }); }
function withCors(res, request, env) {
  const h = new Headers(res.headers);
  for (const [k, v] of Object.entries(cors(request, env))) h.set(k, v);
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers: h });
}
function randomHex(bytes = 24) {
  const b = crypto.getRandomValues(new Uint8Array(bytes));
  return [...b].map(x => x.toString(16).padStart(2, "0")).join("");
}
function b64url(bytes) {
  let s = "";
  for (const b of new Uint8Array(bytes)) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}
function fromB64url(s) {
  const normalized = s.replace(/-/g, "+").replace(/_/g, "/");
  const padded = normalized + "=".repeat((4 - normalized.length % 4) % 4);
  return Uint8Array.from(atob(padded), c => c.charCodeAt(0));
}
async function hmacKey(env) {
  if (!env.SESSION_SECRET || env.SESSION_SECRET.length < 32) throw new Error("SESSION_SECRET is not configured");
  return crypto.subtle.importKey("raw", new TextEncoder().encode(env.SESSION_SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]);
}
async function signSession(payload, env) {
  const head = b64url(new TextEncoder().encode(JSON.stringify({ alg: "HS256", typ: "JWT" })));
  const body = b64url(new TextEncoder().encode(JSON.stringify(payload)));
  const input = head + "." + body;
  const sig = await crypto.subtle.sign("HMAC", await hmacKey(env), new TextEncoder().encode(input));
  return input + "." + b64url(sig);
}
async function readSession(request, env) {
  const auth = request.headers.get("Authorization") || "";
  const parts = (auth.startsWith("Bearer ") ? auth.slice(7) : "").split(".");
  if (parts.length !== 3) return null;
  try {
    const input = parts[0] + "." + parts[1];
    if (!(await crypto.subtle.verify("HMAC", await hmacKey(env), fromB64url(parts[2]), new TextEncoder().encode(input)))) return null;
    const p = JSON.parse(new TextDecoder().decode(fromB64url(parts[1])));
    return p.exp > Math.floor(Date.now() / 1000) && p.githubId && p.owner ? p : null;
  } catch { return null; }
}
function htmlCallback(token) {
  const safeToken = JSON.stringify(token), safeOrigin = JSON.stringify(SITE_ORIGIN);
  const html = '<!doctype html><meta charset="utf-8"><title>MUSEA 登入完成</title><body style="font:16px system-ui;background:#101014;color:#fff;display:grid;place-items:center;min-height:90vh"><p>登入完成，可以返回 MUSEA Gallery。</p><script>if(window.opener){window.opener.postMessage({type:"MUSEA_AUTH",token:' + safeToken + '},' + safeOrigin + ');window.close()}else{document.body.insertAdjacentHTML("beforeend","<p>請返回原本的 MUSEA 分頁。</p>")}</script></body>';
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", "content-security-policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'", "referrer-policy": "no-referrer" } });
}
function ownerSlug(login) {
  let s = String(login || "").toLowerCase().replace(/[^a-z0-9_-]/g, "-").replace(/^[-_]+|[-_]+$/g, "");
  if (s.length < 2) s = "u-" + s;
  return s.slice(0, 20).replace(/[-_]+$/g, "") || "user";
}
async function identifyMember(db, user) {
  const numericId = String(user.id);
  const display = String(user.name || user.login || "MUSEA member").replace(/[<>]/g, "").trim().slice(0, 40) || user.login;
  const found = await db.prepare("SELECT owner_key,display_name,github_login FROM members WHERE github_id=?").bind(numericId).first();
  if (found) {
    // 登入只更新 GitHub 帳號名；顯示名由會員自己控制（唔好每次登入蓋走）
    await db.prepare("UPDATE members SET github_login=? WHERE owner_key=?").bind(user.login, found.owner_key).run();
    return { owner_key: found.owner_key, display_name: found.display_name, github_login: user.login };
  }
  // Never claim a legacy owner by mutable username; seeded members already have numeric IDs.\n  const base = ownerSlug(user.login);
  for (let suffix = 1; suffix < 1000; suffix++) {
    const tail = suffix === 1 ? "" : "-" + suffix;
    const owner = base.slice(0, 20 - tail.length).replace(/[-_]+$/g, "") + tail;
    await db.prepare("INSERT OR IGNORE INTO members(owner_key,github_id,github_login,display_name,created_at) VALUES(?,?,?,?,?)")
      .bind(owner, numericId, user.login, display, new Date().toISOString()).run();
    const inserted = await db.prepare("SELECT owner_key,display_name,github_login FROM members WHERE github_id=?").bind(numericId).first();
    if (inserted) return inserted;
  }
  throw new Error("Unable to allocate a unique gallery owner key");
}
async function requireMember(request, env) {
  const s = await readSession(request, env);
  if (!s) return null;
  return env.DB.prepare("SELECT owner_key,github_id,github_login,display_name FROM members WHERE owner_key=? AND github_id=?")
    .bind(s.owner, String(s.githubId)).first();
}
function jpegDimensions(a) {
  if (a.length < 6 || a[0] !== 255 || a[1] !== 216) return null;
  if (!(a[a.length - 2] === 255 && a[a.length - 1] === 217)) return null;
  let i = 2;
  while (i + 9 < a.length) {
    if (a[i] !== 255) { i++; continue; }
    const marker = a[i + 1]; i += 2;
    if (marker === 216 || marker === 217 || (marker >= 208 && marker <= 215)) continue;
    const len = (a[i] << 8) | a[i + 1];
    if (len < 2 || i + len > a.length) return null;
    if ([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker)) return { h: (a[i + 3] << 8) | a[i + 4], w: (a[i + 5] << 8) | a[i + 6] };
    i += len;
  }
  return null;
}
async function syncStaticGallery(env) {
  // Preserve the existing owner-controlled AI/GitHub upload workflow: import only
  // new, well-formed static items belonging to members already known in D1.
  if (!env.STATIC_GALLERY_URL) return;
  try {
    const res = await fetch(env.STATIC_GALLERY_URL, { cf: { cacheTtl: 60, cacheEverything: true } });
    if (!res.ok) return;
    const raw = await res.text();
    if (raw.length > 2 * 1024 * 1024) return;
    const source = JSON.parse(raw);
    if (!source || !Array.isArray(source.items)) return;
    const known = await env.DB.prepare("SELECT owner_key FROM members").all();
    const owners = new Set(known.results.map(x => x.owner_key));
    const inserts = [];
    for (const it of source.items.slice(0, 1000)) {
      if (!it || typeof it.id !== "string" || typeof it.owner !== "string" || !owners.has(it.owner)) continue;
      if (!/^[A-Za-z0-9._-]{1,100}$/.test(it.id) || !it.id.startsWith(it.owner + "-")) continue;
      if (typeof it.media !== "string" || !/^media\/[A-Za-z0-9._-]+\.(?:jpg|jpeg|png|webp)$/i.test(it.media) || it.media.includes("..")) continue;
      if (typeof it.prompt !== "string" || !it.prompt.trim() || it.prompt.length > MAX_PROMPT) continue;
      const at = typeof it.at === "string" && Number.isFinite(Date.parse(it.at)) ? it.at : "";
      if (!at) continue;
      const model = typeof it.model === "string" ? it.model.slice(0, 40) : null;
      const ord = Number.isInteger(it.ord) ? it.ord : 0;
      inserts.push(env.DB.prepare("INSERT OR IGNORE INTO items(id,owner_key,prompt,model,created_at,sort_order,legacy_media) VALUES(?,?,?,?,?,?,?)")
        .bind(it.id, it.owner, it.prompt.trim(), model, at, ord, it.media));
    }
    for (let i = 0; i < inserts.length; i += 50) await env.DB.batch(inserts.slice(i, i + 50));
  } catch (e) {
    console.warn("Static gallery sync skipped", e?.message || e);
  }
}
async function apiGallery(request, env) {
  await syncStaticGallery(env);
  const [ms, its] = await Promise.all([
    env.DB.prepare("SELECT owner_key,display_name,github_login,avatar_key,legacy_avatar FROM members ORDER BY created_at").all(),
    env.DB.prepare("SELECT id,owner_key,prompt,model,created_at,sort_order,legacy_media,object_key FROM items WHERE deleted_at IS NULL ORDER BY sort_order ASC,created_at DESC").all()
  ]);
  const members = {};
  for (const m of ms.results) members[m.owner_key] = { name: m.display_name, github: m.github_login, ...(m.avatar_key ? { avatar: new URL("/media/avatar/" + encodeURIComponent(m.owner_key), request.url).toString() } : m.legacy_avatar ? { avatar: m.legacy_avatar } : {}) };
  const origin = new URL(request.url).origin;
  const legacyBase = (env.STATIC_MEDIA_BASE || "https://raw.githubusercontent.com/fung2222/musea-gallery/main/").replace(/\/$/, "") + "/";
  const items = its.results.map(it => ({
    id: it.id, owner: it.owner_key,
    media: it.object_key ? origin + "/media/" + encodeURIComponent(it.id) : legacyBase + it.legacy_media,
    prompt: it.prompt, ...(it.model ? { model: it.model } : {}), at: it.created_at, ord: it.sort_order
  }));
  return response(request, env, { title: "MUSEA", members, items });
}
async function authStart(request, env) {
  const state = randomHex(24);
  // D1 原子消耗，取代 KV（KV 係 eventually consistent，唔保證一次性）
  const nowSec = Math.floor(Date.now() / 1000);
  await env.DB.prepare("DELETE FROM oauth_states WHERE expires_at < ?").bind(nowSec - 3600).run();
  await env.DB.prepare("INSERT INTO oauth_states(state,expires_at) VALUES(?,?)").bind(state, nowSec + 600).run();
  const callback = new URL("/auth/callback", request.url).toString();
  const u = new URL("https://github.com/login/oauth/authorize");
  u.searchParams.set("client_id", env.GITHUB_CLIENT_ID);
  u.searchParams.set("redirect_uri", callback);
  u.searchParams.set("scope", "read:user");
  u.searchParams.set("state", state);
  const headers = new Headers({ location: u.toString() });
  headers.append("set-cookie", "musea_oauth_state=" + state + "; HttpOnly; Secure; SameSite=Lax; Path=/auth/callback; Max-Age=600");
  return new Response(null, { status: 302, headers });
}
async function authCallback(request, env) {
  const u = new URL(request.url), state = u.searchParams.get("state"), code = u.searchParams.get("code");
  const cookie = request.headers.get("Cookie") || "";
  const cookieState = (cookie.match(/(?:^|;\s*)musea_oauth_state=([a-f0-9]+)/) || [])[1] || "";
  const consumed = state && cookieState && state === cookieState
    ? await env.DB.prepare("DELETE FROM oauth_states WHERE state=? AND expires_at>=?").bind(state, Math.floor(Date.now() / 1000)).run()
    : null;
  const stateValid = !!(consumed && consumed.meta && consumed.meta.changes === 1);
  const clearState = "musea_oauth_state=; HttpOnly; Secure; SameSite=Lax; Path=/auth/callback; Max-Age=0";
  if (!stateValid || !code) return new Response("登入驗證失敗，請返回網站重試。", { status: 400, headers: { "set-cookie": clearState } });
  const callback = new URL("/auth/callback", request.url).toString();
  const tr = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST", headers: { accept: "application/json", "content-type": "application/json" },
    body: JSON.stringify({ client_id: env.GITHUB_CLIENT_ID, client_secret: env.GITHUB_CLIENT_SECRET, code, redirect_uri: callback })
  });
  const td = await tr.json();
  if (!tr.ok || !td.access_token) return new Response("GitHub 登入失敗，請返回網站重試。", { status: 401 });
  let user = null, userOk = false;
  try {
    const ur = await fetch("https://api.github.com/user", { headers: { authorization: "Bearer " + td.access_token, accept: "application/vnd.github+json", "user-agent": "MUSEA-Gallery" } });
    userOk = ur.ok; user = await ur.json();
  } catch (e) { console.warn("GitHub user lookup failed", e); }
  // Revoke the short-lived OAuth access token immediately after identity lookup (always attempted, even if lookup failed).
  try {
    const basic = btoa(env.GITHUB_CLIENT_ID + ":" + env.GITHUB_CLIENT_SECRET);
    const rv = await fetch("https://api.github.com/applications/" + env.GITHUB_CLIENT_ID + "/token", {
      method: "DELETE", headers: { authorization: "Basic " + basic, accept: "application/vnd.github+json", "content-type": "application/json", "user-agent": "MUSEA-Gallery" },
      body: JSON.stringify({ access_token: td.access_token })
    });
    if (!rv.ok) console.warn("OAuth token revocation failed", rv.status);
  } catch (e) { console.warn("OAuth token revocation failed", e); }
  if (!userOk || !user || !user.id || !user.login) return new Response("無法確認 GitHub 身份。", { status: 401, headers: { "set-cookie": clearState } });
  const member = await identifyMember(env.DB, user), now = Math.floor(Date.now() / 1000);
  const token = await signSession({ githubId: String(user.id), owner: member.owner_key, login: user.login, iat: now, exp: now + SESSION_SECONDS }, env);
  const page = htmlCallback(token);
  const headers = new Headers(page.headers);
  headers.append("set-cookie", clearState);
  return new Response(page.body, { status: page.status, headers });
}
async function uploadAvatar(request, env, member) {
  const form = await request.formData(), file = form.get("image");
  if (!(file instanceof File) || file.size < 100 || file.size > 512 * 1024 || file.type !== "image/jpeg") return json({ error: "頭像必須為 JPEG，大小不可超過 512KB。" }, 413);
  const bytes = new Uint8Array(await file.arrayBuffer()), dim = jpegDimensions(bytes);
  if (!dim || dim.w !== 256 || dim.h !== 256) return json({ error: "頭像必須為 256×256 JPEG。" }, 400);
  const key = "avatars/" + member.owner_key + ".jpg";
  await artworks(env).put(key, bytes, { httpMetadata: { contentType: "image/jpeg", cacheControl: "public, max-age=3600" }, customMetadata: { owner: member.owner_key, kind: "avatar" } });
  await env.DB.prepare("UPDATE members SET avatar_key=?,legacy_avatar=NULL WHERE owner_key=?").bind(key, member.owner_key).run();
  return json({ ok: true, avatar: new URL("/media/avatar/" + encodeURIComponent(member.owner_key), request.url).toString() });
}
async function upload(request, env, member) {
  const form = await request.formData(), file = form.get("image");
  const prompt = String(form.get("prompt") || "").trim(), model = String(form.get("model") || "").trim().slice(0, 40);
  if (!(file instanceof File) || file.size < 100 || file.size > MAX_IMAGE_BYTES) return json({ error: "圖片必須為 JPEG，壓縮後不可超過 2MB。" }, 413);
  if (file.type !== "image/jpeg") return json({ error: "只接受 JPEG 圖片。" }, 415);
  if (!prompt || prompt.length > MAX_PROMPT) return json({ error: "提示詞不可空白或超過 2,000 字。" }, 400);
  const since = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString();
  const bytes = new Uint8Array(await file.arrayBuffer()), dim = jpegDimensions(bytes);
  if (!dim || dim.w < 300 || dim.h < 500) return json({ error: "圖片格式無效或尺寸太小。" }, 400);
  if (Math.abs(dim.w / dim.h - 9 / 16) > 0.06) return json({ error: "請使用 9:16 直幅圖片。" }, 400);
  const now = new Date(), date = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Hong_Kong", year: "numeric", month: "2-digit", day: "2-digit" }).format(now).replace(/-/g, "");
  const id = member.owner_key + "-" + date + "-" + randomHex(16), key = "artworks/" + id + ".jpg";
  await artworks(env).put(key, bytes, { httpMetadata: { contentType: "image/jpeg", cacheControl: "public, max-age=31536000, immutable" }, customMetadata: { owner: member.owner_key } });
  const max = await env.DB.prepare("SELECT COALESCE(MIN(sort_order),0) AS n FROM items WHERE owner_key=? AND deleted_at IS NULL").bind(member.owner_key).first();
  const ord = Number(max?.n || 0) - 1, at = now.toISOString();
  try {
    const ins = await env.DB.prepare("INSERT INTO items(id,owner_key,prompt,model,created_at,sort_order,object_key) SELECT ?,?,?,?,?,?,? WHERE (SELECT COUNT(*) FROM items WHERE owner_key=? AND created_at>=?) < 20")
      .bind(id, member.owner_key, prompt, model || null, at, ord, key, member.owner_key, since).run();
    if (!ins.meta || ins.meta.changes !== 1) {
      await artworks(env).delete(key);
      return json({ error: "每個會員每日最多上載 20 件作品，請明天再試。" }, 429);
    }
  } catch (e) { await artworks(env).delete(key); throw e; }
  return json({ ok: true, item: { id, owner: member.owner_key, media: new URL("/media/" + id, request.url).toString(), prompt, ...(model ? { model } : {}), at, ord } });
}
async function itemAction(request, env, member, id) {
  const row = await env.DB.prepare("SELECT * FROM items WHERE id=? AND deleted_at IS NULL").bind(id).first();
  if (!row) return json({ error: "找不到作品。" }, 404);
  if (row.owner_key !== member.owner_key) return json({ error: "只可以管理自己的作品。" }, 403);
  if (request.method === "PATCH") {
    const body = await request.json(), prompt = String(body.prompt || "").trim(), model = String(body.model || "").trim().slice(0, 40);
    if (!prompt || prompt.length > MAX_PROMPT) return json({ error: "提示詞不可空白或超過 2,000 字。" }, 400);
    await env.DB.prepare("UPDATE items SET prompt=?,model=? WHERE id=? AND owner_key=?").bind(prompt, model || null, id, member.owner_key).run();
    return json({ ok: true });
  }
  if (request.method === "DELETE") {
    await env.DB.prepare("UPDATE items SET deleted_at=? WHERE id=? AND owner_key=?").bind(new Date().toISOString(), id, member.owner_key).run();
    if (row.object_key) await artworks(env).delete(row.object_key);
    return json({ ok: true });
  }
  return json({ error: "不支援的操作。" }, 405);
}
async function orderItems(request, env, member) {
  const body = await request.json(), ids = body.ids;
  if (!Array.isArray(ids) || ids.length > 500 || ids.some(x => typeof x !== "string")) return json({ error: "排序資料格式錯誤。" }, 400);
  const owned = await env.DB.prepare("SELECT id FROM items WHERE owner_key=? AND deleted_at IS NULL").bind(member.owner_key).all();
  const set = new Set(owned.results.map(x => x.id));
  if (ids.length !== set.size || ids.some(id => !set.has(id)) || new Set(ids).size !== ids.length) return json({ error: "排序只可包含自己的全部作品。" }, 403);
  if (ids.length) await env.DB.batch(ids.map((id, i) => env.DB.prepare("UPDATE items SET sort_order=? WHERE id=? AND owner_key=?").bind(i + 1, id, member.owner_key)));
  return json({ ok: true });
}
async function media(request, env, id, kind = "artwork") {
  let key = null;
  if (kind === "avatar") {
    const row = await env.DB.prepare("SELECT avatar_key FROM members WHERE owner_key=?").bind(id).first();
    key = row?.avatar_key || null;
  } else {
    const row = await env.DB.prepare("SELECT object_key FROM items WHERE id=? AND deleted_at IS NULL").bind(id).first();
    key = row?.object_key || null;
  }
  if (!key) return new Response("Not found", { status: 404 });
  const obj = await artworks(env).get(key);
  if (!obj) return new Response("Not found", { status: 404 });
  const h = new Headers(cors(request, env));
  obj.writeHttpMetadata(h); h.set("etag", obj.httpEtag);
  h.set("cache-control", kind === "avatar" ? "public, max-age=60, must-revalidate" : "public, max-age=3600, must-revalidate");
  return new Response(request.method === "HEAD" ? null : obj.body, { headers: h });
}
function artworks(env) {
  const kv = env.ARTWORKS;
  return {
    async put(key, value, opts) {
      const o = opts || {};
      const md = Object.assign({}, o.httpMetadata || {}, o.customMetadata || {});
      await kv.put(key, value, { metadata: md });
    },
    async delete(key) { await kv.delete(key); },
    async get(key) {
      const r = await kv.getWithMetadata(key, { type: "arrayBuffer" });
      if (r.value === null) return null;
      const md = r.metadata || {};
      return {
        httpEtag: '"' + key + '"',
        writeHttpMetadata(h) {
          h.set("content-type", md.contentType || "image/jpeg");
          if (md.cacheControl) h.set("cache-control", md.cacheControl);
        },
        body: r.value,
      };
    },
  };
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(request, env) });
    const url = new URL(request.url), path = url.pathname;
    try {
      if (path === "/health" && request.method === "GET") return response(request, env, { ok: true, service: "musea-gallery-api", version: 1 });
      if (path === "/auth/start" && request.method === "GET") return authStart(request, env);
      if (path === "/auth/callback" && request.method === "GET") return authCallback(request, env);
      if (path === "/api/gallery" && request.method === "GET") return apiGallery(request, env);
      const av = path.match(/^\/media\/avatar\/([A-Za-z0-9_-]+)$/);
      if (av && (request.method === "GET" || request.method === "HEAD")) return media(request, env, av[1], "avatar");
      const mm = path.match(/^\/media\/([A-Za-z0-9_-]+)$/);
      if (mm && (request.method === "GET" || request.method === "HEAD")) return media(request, env, mm[1]);
      const member = await requireMember(request, env);
      if (!member) return response(request, env, { error: "請先使用 GitHub 登入。" }, 401);
      if (path === "/api/me" && request.method === "GET") return response(request, env, { owner: member.owner_key, github: member.github_login, name: member.display_name });
      if (path === "/api/upload" && request.method === "POST") return withCors(await upload(request, env, member), request, env);
      if (path === "/api/avatar" && request.method === "POST") return withCors(await uploadAvatar(request, env, member), request, env);
      if (path === "/api/order" && request.method === "POST") return withCors(await orderItems(request, env, member), request, env);
      const im = path.match(/^\/api\/items\/([A-Za-z0-9_-]+)$/);
      if (im && (request.method === "PATCH" || request.method === "DELETE")) return withCors(await itemAction(request, env, member, im[1]), request, env);
      return response(request, env, { error: "找不到 API 路徑。" }, 404);
    } catch (e) {
      console.error("MUSEA API error", e?.stack || e);
      return response(request, env, { error: "伺服器暫時未能處理要求，請稍後再試。" }, 500);
    }
  }
};
