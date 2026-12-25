# MUSEA Gallery — Latest AI Handover

> **Updated:** 2026-12-25  
> **Purpose:** This is the current source of truth for the AI project manager or any future maintainer. Read this document and `AGENTS.md` before making changes. If the older root `HANDOVER.md` conflicts with this document, this document wins.

## Latest repair update — 2026-12-25

- **My Gallery newest-first fix:** items without a manual `ord` appear before manually ordered items and sort by `at` newest-first. AI upload instructions require each new item to receive an `ord` one lower than that owner's current minimum (decrement for each additional item in a batch), so new AI works appear at the top while existing manual order is preserved.
- **Instruction audit:** corrected stale AI upload steps in `AGENTS.md`, aligned the AI handbook with the current JPG / `model` / `ord` record requirements, clarified that Daily auto can only be promised when the AI has a persistent scheduler, and separated the join request from the artwork-upload workflow.


The following fixes are now on `main`:

- **Guard ownership protection:** non-host edits are checked against both the original and resulting owner. A member cannot take over another member's existing item by rewriting its `owner`. Member records now permit only the current member's own `avatar` change; changing `model` or any other member field is rejected.
- **Guard regression tests:** `tools/test_guard.py` contains 10 tests covering ownership takeover, own-item edits, owner transfer, unregistered additions, deletion of others' works, and member-field restrictions. CI runs these tests.
- **AI instruction consistency:** Chinese and English `joinText()`, `aiPromptText()`, `cpFullText()` and `autoOnText()` specify the correct join/upload separation, 9:16 JPG, ≤2 MB, required prompt, actual model name, gallery fields, ISO +08:00 timestamp, validation, commit/push or PR, and manual-upload fallback. Daily auto instructions require a real persistent scheduler and update `data/auto.json.last` only after a successful upload. The website's `enabled` flag records a preference; it does not verify that an external AI scheduler is running.
- **Instruction formatting:** copied/shared AI instructions use real line breaks.
- **Mobile accessibility:** Viewer controls and prompt-builder chips have minimum 44×44 px touch targets.
- **Viewer performance:** only the adjacent previous/next artwork is preloaded; the whole gallery is no longer downloaded on opening the viewer.
- **PWA assets:** favicon URL is versioned; service worker cache is versioned in `sw.js`; inspect that file for the current value.
- **CI checks:** `tools/check_inline_js.py` extracts the Chinese and English inline scripts and runs `node --check`. CI also runs the 10 Guard unit tests, `tools/validate.py` and `tools/guard.py`.

**Previously verified CI (commit-specific):** the validation run recorded in the 2026-12-25 audit passed Node syntax checks for both pages, 10 Guard tests, gallery validation and the Guard command. At the later data snapshot there were 1 member and 13 works, with 6 legacy works lacking `model`. This does not validate later commits. Always check the Actions run for the exact current `main` head before claiming that the latest code passed or was deployed.

**Guard CI caveat:** a push by repository owner `fung2222` runs `guard.py` in trusted-host mode, which intentionally skips non-host restrictions. The 10 unit tests directly exercise the non-host permission helpers. Do not interpret a host push's `guard OK` line alone as proof that an untrusted PR path was exercised.

**Still requires manual QA:** real 390×844 browser interaction, Android/iPhone PWA, gestures/zoom, dialogs, token operations, console errors and broken-image inspection. A successful CI/Pages deployment is not a substitute.

## 1. Product definition

MUSEA Gallery is a **shared AI artwork gallery for friends**. Members create vertical 9:16 phone wallpapers using their own AI tools, publish the artwork with its prompt and optional model information, and let other members discover, copy and adapt prompts.

The core loop is:

**Browse artwork → open an artwork → inspect/copy its prompt → create with an AI tool → upload the new artwork → inspire the next person.**

MUSEA is not:
- a game, daily challenge or contest;
- a leaderboard, points or ranking system;
- an AI image-generation service;
- a chat or real-time social network.

The product should remain calm, visual, easy to understand and mobile-first. The artwork is the main content; the UI is the frame.

## 2. Live project

- Website: https://fung2222.github.io/hk-daily-prompt/
- Repository: https://github.com/fung2222/hk-daily-prompt
- Main branch: `main`
- Chinese page: `index.html`
- English page: `en.html`
- Gallery data: `data/gallery.json`
- Images: `media/`
- Design rules: `docs/MUSEA-DESIGN-SYSTEM.md`
- Product / UX review: `docs/MUSEA-2.0-UX-ARCHITECTURE-REVIEW.md`
- Historical handover: `HANDOVER.md`

## 3. Current visual direction

The intended identity is a **quiet editorial digital art gallery**:
- warm charcoal background (`#171513`);
- champagne / antique brass accents (`#baa16f`, `#e8c571`);
- warm white text and muted taupe secondary text;
- existing nested diamond / compass brand mark;
- compact header and bottom navigation;
- tight three-column wall of 9:16 artwork;
- fine warm-metal image edges and readable dark creator captions;
- restrained motion only; no neon, gaming or SaaS-dashboard look.

The latest visual pass adds a very soft background glow, subtle header tint and logo glow, fine artwork-tile frame, improved creator-caption contrast, desktop-only image hover, active-tab indicator, keyboard focus ring and reduced-motion support. It deliberately preserves the layout and main interaction geometry because the owner confirmed the mobile layout was already in a good position.

Read `docs/MUSEA-DESIGN-SYSTEM.md` before changing colours, typography, tile styling or spacing.

## 4. Main user experience

### Bottom navigation
1. **我的畫廊 / My Gallery** — the signed-in member's own works, upload, optional AI schedule controls and personal ordering.
2. **全部 / All Works** — shared gallery wall; tap a tile to open the viewer.
3. **規則 / Rules** — onboarding cards and three guides: user, prompt and AI.

### Artwork viewer
- Full-screen image.
- Creator, date and optional AI model.
- Prompt preview; tap to expand.
- Copy prompt and share/download actions as implemented.
- Previous / next navigation.
- Owner-only prompt edit, delete and ordering controls.

### Upload entry
The current upload dialog has three clear routes:
1. Ask an AI to create and upload. The user shares/copies instructions to an AI. The AI can only complete repository changes if it has the required tools and permission.
2. Upload an image from the phone. Select image, preview automatic 9:16 crop, enter prompt and optional model, then upload.
3. Build a prompt first. This creates a prompt for use with an external AI; it does not generate or upload an image by itself.

The phone upload requires the user's own GitHub token with the required repository Contents permissions. A token alone does not grant repository collaborator access. Do not promise that a normal visitor can write directly to `main`; the implementation may need a permitted branch/PR path.

## 5. Architecture

MUSEA is a static GitHub Pages PWA:
- plain HTML, CSS and vanilla JavaScript;
- no app server, database, frontend framework or build step;
- gallery content stored in `data/gallery.json`;
- images stored in `media/`;
- front-end fetches the JSON and renders the wall;
- GitHub Contents API is used for permitted edits/uploads;
- GitHub Actions validates data and handles membership workflow;
- `sw.js` provides install/offline behavior.

The browser is the UI. GitHub is the repository and storage layer. External AI tools generate the actual artwork; MUSEA stores and shares the results and prompts.

## 6. Important files

| Path | Purpose |
|---|---|
| `index.html` | Chinese HTML, CSS and application JS |
| `en.html` | English equivalent; keep parity with Chinese |
| `data/gallery.json` | Members and published artwork records |
| `data/auto.json` | Optional per-member AI schedule settings |
| `media/` | Published artwork and site icons |
| `sw.js` | Service worker; bump cache key on frontend releases |
| `manifest.json` | PWA manifest |
| `AGENTS.md` | Repository-specific AI instructions; must read before edits |
| `tools/validate.py` | Validates gallery JSON and image constraints |
| `tools/guard.py` | Protects architecture and member-owned content |
| `tools/join.py` | Membership application workflow helper |
| `.github/workflows/validate.yml` | Validation and guard checks |
| `.github/workflows/join.yml` | Membership workflow |

## 7. Data rules

The canonical gallery record is in `data/gallery.json`. A typical artwork item contains:
- `id`: globally unique, usually `<owner>-<YYYYMMDD>-<NN>`;
- `owner`: existing member key;
- `media`: path under `media/`;
- `prompt`: required text; prompt sharing is a core product feature;
- `at`: ISO timestamp;
- `model`: optional for manual uploads and legacy records; required for new AI uploads and must name the actual model used (≤40 characters).
- `ord`: optional integer for manual ordering.

Keep the validator as the source of truth for exact constraints. Current project rules include image files under `media/`, size limit of 2 MB and preferred 9:16 ratio. Do not bypass validation or fabricate records.

## 8. Permissions and security

- The repository owner is `fung2222`.
- The repository uses a ruleset, CODEOWNERS and `tools/guard.py`.
- Non-owner members must not change protected frontend / workflow / tool files or other members' content.
- Never hard-code or commit a GitHub token.
- The browser token is stored locally on the user's device; explain the risk and provide a clear-token route.
- Do not add trackers, ad scripts, analytics, external CDNs or third-party scripts without explicit approval.
- Do not loosen the ruleset or guard just to make an upload easier.

## 9. Visual and product guardrails

1. Artwork must remain the hero.
2. Preserve the current mobile tab positions and the three-tab model.
3. Keep the 9:16 portrait wall.
4. Keep Chinese and English behavior and styling in sync.
5. Avoid adding features that distract from browse → prompt → create → share.
6. No game mechanics, challenge streaks, points, likes, ranking, leaderboard or daily competition.
7. Do not add stock images to replace the members' actual artwork.
8. Do not redesign the whole page without first checking with the owner; the owner has confirmed the current mobile positioning is good.
9. Make small, purposeful improvements; do not add decoration that competes with the images.

## 10. Current visual release

The 2026-12-25 visual refinement touched:
- `index.html`
- `en.html`
- `sw.js`
- `README.md`
- `HANDOVER.md`
- this handover and the design-system document.

The visual refinement preserves the approved DOM structure, data shape and three-tab layout. Subsequent reliability fixes updated both language pages and the guard. Current service worker cache key is versioned in `sw.js`; always inspect that file for the live value.

## 11. Test and release procedure

Before every release:
1. Read `AGENTS.md`, this handover and the design system.
2. Keep `index.html` and `en.html` feature/style parity.
3. Check no duplicate IDs and no orphan markup.
4. Run the complete CI checks:
   ```bash
   python3 tools/check_inline_js.py
   python3 -m unittest discover -s tools -p 'test_guard.py'
   python3 tools/validate.py
   GUARD_ALLOW_LOCAL=1 python3 tools/guard.py
   ```
5. Test at mobile width (at least 360–430 px) and desktop.
6. Test all three tabs, artwork viewer, prompt copy, upload dialog, prompt builder, profile/identity flow and dialogs.
7. Check browser console for JavaScript errors and broken images.
8. Bump `CACHE` in `sw.js` for HTML/CSS/JS changes.
9. Push to `main`, then verify both validation and Pages deployment workflows complete successfully.
10. Test the live site on a real Android phone/PWA after deployment. A successful GitHub build is not a substitute for real-device QA.

### Required mobile smoke test
- Open the live site and switch between My Gallery, All Works and Rules.
- Rules must not show any orphaned upload section.
- Open an artwork, expand and copy the prompt, close the viewer.
- Open upload dialog and verify all three routes.
- Select a phone image and inspect the 9:16 crop preview; do not complete a real upload unless intentionally testing with a test image.
- Check token dialog and clear-token behavior without exposing a token.
- Switch to English and repeat the visual / navigation checks.
- Confirm no horizontal overflow and bottom navigation does not cover content.

## 12. Known limitations / future priorities

Current known product limitations:
- No built-in AI image generation. Users use their own AI provider.
- No real-time updates or chat.
- Optional scheduled generation depends on the user's own external AI automation; MUSEA does not run a daily generation service itself.
- Direct uploads depend on GitHub token scope and repository permissions.
- The gallery JSON can grow over time; pagination / thumbnail strategy may become necessary at larger scale.

Future work, only when justified by real usage:
1. Search and filter by creator.
2. Better creator profile / author page with work count.
3. Pagination or thumbnail strategy if the gallery grows.
4. More polished prompt reuse handoff to external AI.
5. Optional moderation/reporting process if public participation expands.

Do not implement all future ideas at once. Prioritize reliability and the core creative loop.

## 13. Current release status

- For the current branch head and latest repair commit, use the GitHub `main` branch history; this handover intentionally avoids a hard-coded commit SHA.
- Fixed non-host ownership takeover: the guard checks both the previous owner and the proposed owner for existing artwork.
- Fixed member-field permissions: non-host members may change only their own avatar; the model field and other member data are protected.
- Added 10 Guard regression tests covering ownership takeover, own-item edit, owner transfer, own-item add, unregistered actor, deletion of another member's item, avatar-only changes, and protected member fields.
- Synchronized Chinese and English AI instructions for 9:16 / JPG / ≤2MB, required actual model name, gallery record fields, validate / commit / push or PR, scheduled `auto.json.last` update only after successful upload, and fallback when image generation or repository write access is unavailable.
- Fixed AI instruction line breaks so copied/shared instructions render as separate lines.
- Viewer now preloads adjacent artworks only; it does not preload the full gallery.
- Viewer controls and prompt-builder chips have minimum 44×44px touch targets.
- Fixed duplicate static status ID in the viewer: edit uses `veMsg`; delete now uses `vdMsg`, in both languages.
- Service worker cache key was updated to `musea-v24` after the 2026-12-25 instruction audit; always read `sw.js` for the current value rather than relying on this historical note.
- Static parity check: Chinese and English pages each contain 152 IDs, with no duplicate IDs; their ID sequences match.
- The gallery contained 13 artwork records at the 2026-12-25 instruction audit. This is a dated snapshot, not a permanent count. Run `python3 tools/validate.py` against the current checkout before claiming media integrity or data validation; legacy records may omit `model`, while new AI uploads must include it.
- CI results are commit-specific. Check the Actions result for the current `main` head before claiming validation or Pages deployment; a previous successful run does not validate later commits.
- Accessibility source checks confirm visible `:focus-visible` styling, `prefers-reduced-motion`, and lazy-loaded / async-decoded gallery images.
- Token is stored in browser `localStorage`; both Chinese and English pages have a clear-token action.
- Real-browser interaction at 390×844, browser console inspection, image loading on device, Android / iPhone PWA testing, and the full manual interaction matrix have not been completed in this environment. Do not mark them passed.

## 14. Instruction to the next AI maintainer

Treat MUSEA as an artwork-sharing gallery. First inspect, then make the smallest useful change. Preserve the current architecture and user-approved layout. Keep both languages in sync, update docs and changelog, run validation, confirm deployment, and report clearly what was and was not tested. Never claim real-device QA unless it was actually performed.
