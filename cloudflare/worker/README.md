# MUSEA Gallery API (Cloudflare Worker)

This replaces browser-held GitHub PAT writes. GitHub OAuth identifies users only; OAuth access tokens remain server-side. D1 stores member and artwork metadata. A private R2 bucket stores newly uploaded JPEGs.

## Resources
- Worker: musea-gallery-api
- D1: musea-gallery
- Private R2 bucket: musea-gallery-artworks
- KV namespace: musea-gallery-oauth

## GitHub OAuth App
Homepage URL: https://fung2222.github.io/musea-gallery/
Authorization callback URL: https://<WORKER-NAME>.<ACCOUNT-SUBDOMAIN>.workers.dev/auth/callback
Scope requested: read:user only. Do not enable device flow.

## Secrets (never commit or paste into chat)
npx wrangler secret put GITHUB_CLIENT_SECRET
npx wrangler secret put SESSION_SECRET
SESSION_SECRET must be a cryptographically random value of at least 32 bytes.

## Setup
1. Create the D1 database, private R2 bucket and KV namespace in Cloudflare.
2. Put their IDs into wrangler.toml.
3. Create the GitHub OAuth App with the exact callback URL; set its Client ID in wrangler.toml.
4. Set both Worker secrets with Wrangler.
5. Run: npx wrangler d1 migrations apply musea-gallery --remote
6. Run the seed migration once: npx wrangler d1 execute musea-gallery --remote --file=migrations/0002_seed_gallery.sql
7. Deploy: npx wrangler deploy
8. Verify /health and OAuth before enabling the website frontend.

## Security
- Browser receives a signed 12-hour token in sessionStorage; GitHub OAuth access token never leaves Worker.
- OAuth state is single-use and expires after 10 minutes in KV.
- Identity is bound to GitHub numeric user ID and a server-side member row; client-supplied owner is ignored.
- Every edit/delete/reorder verifies ownership on the server.
- Uploads accept JPEG only, <=2 MB, minimum dimensions, near-9:16 ratio, prompt <=2,000 chars.
- R2 stays private; Worker streams only registered, non-deleted artwork.
- Gallery members need no GitHub repository access, PAT, or collaborator role.

## Deployment gate
GitHub Pages and Cloudflare Worker are separate deployments. Account resource IDs, OAuth Client ID/Secret and SESSION_SECRET must be configured by the owner. Do not invite users until the Worker is deployed, seeded, smoke-tested and the frontend points to its final workers.dev URL.
