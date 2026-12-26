# MUSEA Gallery

**MUSEA Gallery — 共享 AI 畫廊。** 每位成員用自己喜歡的 AI 創作 9:16 手機桌布，把圖片與提示詞放上同一面牆，互相欣賞、互相參考提示詞。人數沒有限制：一個人、兩個人、十個人都可以，任何想加入的人都可以加入。

MUSEA is a shared AI art gallery with no fixed number of members — one person, two, or ten; anyone who wants to join can join. Each member creates vertical 9:16 phone wallpapers with their preferred AI, shares the image and prompt, and lets others explore or reuse the prompt as inspiration.

- Website: https://musea-gallery.musea-gallery.workers.dev/ （舊網址 https://fung2222.github.io/musea-gallery/ 自動轉址）
- API: https://musea-gallery-api.musea-gallery.workers.dev
- Repository: https://github.com/fung2222/musea-gallery
- Product direction: shared AI artwork gallery (any number of members). No daily challenges, points, leaderboard or game mechanics.
- Visual identity: a quiet, editorial digital art gallery — charcoal-black canvas, warm champagne/brass accents, geometric diamond mark, close-set 9:16 artwork wall, restrained motion and clear prompt-first viewing.
- Artwork data: `data/gallery.json`
- Images: `media/`
- Implementation plan: `docs/MUSEA-2.0-UX-ARCHITECTURE-REVIEW.md`
- Design system: `docs/MUSEA-DESIGN-SYSTEM.md`
- Latest AI handover: `docs/MUSEA-GALLERY-HANDOVER-2026-12-25.md`
- Technical history: `HANDOVER.md`

## Main areas

1. **All works** — browse the shared gallery, open an image, inspect its author and prompt, and copy the prompt.
2. **My gallery** — manage your own submitted work, upload new artwork, and reorder your own images.
3. **Rules** — onboarding, user guide, prompt guide and AI guide.
4. **Upload** — choose AI-assisted upload, phone image upload, or prompt builder.

## Product principles

- The artwork is the hero. UI should frame the work, not compete with it.
- Prompt sharing is the key social loop: view → understand → copy → create → share.
- Mobile-first, 9:16 portrait artwork, fast loading and simple controls.
- Keep Chinese and English pages feature- and style-parity.
- No games, challenges, scoring, leaderboards, forced daily prompts or social feed mechanics.
- Do not add trackers, ads, third-party scripts or external CDNs.

## Technical notes

- Front end: static HTML/CSS/vanilla JS served from Cloudflare Workers Static Assets (`cloudflare/site/`, assets = repo root, `.assetsignore` excludes `.git`, `cloudflare/`, `docs/`, `tools/`, `*.md`). Old GitHub Pages URL redirects to the new domain.
- Back end: Cloudflare Worker `musea-gallery-api` (`cloudflare/worker/`) + D1 (members, items, oauth_states) + Workers KV for image bytes (`ARTWORKS`). Members sign in with GitHub OAuth (`read:user`) and upload from the site — no GitHub token needed. `cloudflare/` and `data/backend.json` are protected by `tools/guard.py`.
- `index.html` is Chinese; `en.html` is English.
- `data/gallery.json` is the gallery source of truth; image files live under `media/`.
- `sw.js` provides install/offline support. Bump its cache key when shipping front-end changes.
- GitHub Actions validates gallery data and protects the architecture.
- Read the latest handover and `AGENTS.md` before changing code.
