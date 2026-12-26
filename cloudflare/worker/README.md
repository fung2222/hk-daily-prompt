# MUSEA Gallery API (Cloudflare Worker)

This replaces browser-held GitHub PAT writes. GitHub OAuth identifies users only; the the transient OAuth access token is revoked after identity lookup (the user's app grant remains intact) and is never returned to the browser. D1 stores members and artwork metadata. Image bytes are stored in a private Workers KV namespace (binding name `ARTWORKS`) — R2 requires a payment card to activate, so the storage layer uses KV instead (free tier: 1 GB / 100k reads / 1k writes per day; same API shape). Existing repository images remain served from GitHub Pages.

## One-time Cloudflare setup

Run these commands from this folder after installing Node.js/npm:

\`\`\`sh
npx wrangler login
npx wrangler d1 create musea-gallery
npx wrangler kv namespace create musea-gallery-artworks
npx wrangler kv namespace create musea-gallery-oauth
\`\`\`

Copy the returned D1 database ID and both KV namespace IDs into \`wrangler.toml\`. Worker name is \`musea-gallery-api\`.

## GitHub OAuth App

Create an OAuth App under the repository owner's GitHub account:
- Homepage URL: \`https://musea-gallery.musea-gallery.workers.dev/\`
- Authorization callback URL: \`https://musea-gallery-api.<ACCOUNT-SUBDOMAIN>.workers.dev/auth/callback\`
- Scope requested: \`read:user\` only
- Device flow: OFF

Set the returned Client ID in \`wrangler.toml\` as \`GITHUB_CLIENT_ID\`.

## Secrets (never commit, paste into chat, or place in frontend)

\`\`\`sh
npx wrangler secret put GITHUB_CLIENT_SECRET
npx wrangler secret put SESSION_SECRET
\`\`\`

Generate SESSION_SECRET locally with a cryptographically secure random value of at least 32 bytes. The OAuth Client Secret and SESSION_SECRET must only exist as Worker secrets.

## Deploy and seed

\`\`\`sh
npx wrangler d1 migrations apply musea-gallery --remote
npx wrangler deploy
\`\`\`

Migration 0001 creates the D1 schema. Migration 0002 imports the existing 2 members and 17 works from the current gallery JSON, preserving legacy image URLs and Roy's existing avatar. Migrations are tracked by Wrangler; do not manually execute the seed a second time.

After deployment:
1. Open \`https://musea-gallery-api.<ACCOUNT-SUBDOMAIN>.workers.dev/health\`; expect JSON with \`ok: true\`.
2. Open \`/auth/start\` in a popup from the MUSEA site; confirm GitHub login returns to the opener.
3. Test the API with a private test member: gallery read, JPEG upload, prompt edit, delete, reorder, avatar upload.
4. Confirm another account cannot edit/delete/reorder the test member's works.
5. Confirm the 2 MB limit, 9:16 check, prompt limit and daily 20-upload cap.
6. Only after all tests pass, replace the placeholder in \`data/backend.json\` with the final Worker URL and deploy the Pages PR.

## Security properties

- Browser receives only a signed 12-hour token in sessionStorage. GitHub OAuth access token stays server-side and the transient token is revoked after identity lookup (the user's app grant remains intact).
- OAuth state is single-use, browser-bound by an HttpOnly/Secure/SameSite=Lax cookie, and expires after 10 minutes in KV.
- Identity is bound to the immutable GitHub numeric user ID and a server-side member row; client-supplied owner IDs are ignored.
- Each member can only edit, delete, reorder or replace their own avatar.
- The host's existing AI agent may still commit new work records and images to main; the Worker imports only new valid items for known members. Ordinary members use the secure website upload API.
- Uploads accept JPEG only, <=2 MB, minimum dimensions, near-9:16 ratio, prompt <=2,000 characters, and at most 20 new works per member per rolling 24 hours.
- Image bytes stay in private KV; Worker streams only registered, non-deleted artwork and avatars.
- Members need no repository write permission, PAT, or collaborator role.
- Existing members are seeded with their immutable numeric GitHub IDs; mutable usernames are never used to claim an existing owner. The STATIC_GALLERY_URL variable points to the raw main-branch gallery JSON; only new items with an already-registered owner are imported.

## Important deployment boundary

GitHub Pages and the Cloudflare Worker are separate deployments. This repository now contains the Worker code, D1 schema/seed and frontend integration, but no Cloudflare account access or secrets are available from GitHub. The owner must create the Cloudflare resources and OAuth App, set the secrets, deploy, and provide the final Worker URL for \`data/backend.json\`. Do not invite members until the Worker and Pages frontend are both deployed and the full integration checks pass.


## Deployed instance (2026-12-26, before PR merge)

- Account: `Fung22222@gmail.com's Account` (`0af2f3f75f4b47f9a9370996ff0caa90`), workers.dev subdomain `musea-gallery`.
- Worker URL: `https://musea-gallery-api.musea-gallery.workers.dev` (also written to `data/backend.json` on this branch).
- D1 `musea-gallery` id `10a161f6-a1f6-40c3-b2bb-0f0e42d32353` — migrations `0001_init` + `0002_seed_gallery` applied; 2 members (roy 228278311, nyck 352342935), 17 items.
- KV `musea-gallery-oauth` id `a5ec2801282248edad937fe688329aae` (OAuth state), KV `musea-gallery-artworks` id `a74874dabe994480a3cf6ca105c0a1b5` (image bytes; binding `ARTWORKS`).
- Worker secrets set: `GITHUB_CLIENT_SECRET`, `SESSION_SECRET` (values never committed; kept in `/opt/data/.secrets/` on the NAS with mode 600).
- GitHub OAuth App: `MUSEA Gallery` (owned by fung2222), Client ID `Ov23livu2nRr0ePBcQ8G`, callback `https://musea-gallery-api.musea-gallery.workers.dev/auth/callback`, scope `read:user`, device flow off.
- Login: `identifyMember()` now only refreshes `github_login` on existing members; `display_name` is no longer overwritten on every login (fixed after first live capture turned Roy into `fung2222`; row restored to `Roy`).
- Rollback: disable Worker (`wrangler delete` or keep) and revert `data/backend.json` on main to the placeholder; the old GitHub-Pages data and legacy images are untouched. D1/KV can be dropped from the dashboard; no data in them is unique (seed came from `data/gallery.json`).
