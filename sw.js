// MUSEA 畫廊 service worker：淨係為咗「加到主畫面」可以安裝，同離線時有返回。
// 網絡優先（network-first）：有網永遠攞最新；斷網先用快取。
const CACHE = "musea-v41";

self.addEventListener("install", function () {
  self.skipWaiting();
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys().then(function (ks) {
      // This origin may host other GitHub Pages apps. Only retire MUSEA-owned caches.
      return Promise.all(ks.filter(function (k) {
        return k.indexOf("musea-") === 0 && k !== CACHE;
      }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  if (e.request.method !== "GET") return;
  var u;
  try { u = new URL(e.request.url); } catch (err) { return; }
  if (u.origin !== self.location.origin) return;   // 唔快取外部（例如 GitHub API）
  if (u.search) return;                            // 有 ?t= 嘅唔快取（避免 cache 無限增長）
  e.respondWith(
    fetch(e.request).then(function (r) {
      var copy = r.clone();
      caches.open(CACHE).then(function (c) { c.put(e.request, copy); }).catch(function () {});
      return r;
    }).catch(function () {
      return caches.match(e.request);
    })
  );
});
