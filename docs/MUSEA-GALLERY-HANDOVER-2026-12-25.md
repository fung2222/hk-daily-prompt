# MUSEA Gallery — Latest AI Handover

> **Updated:** 2026-12-25  
> **Purpose:** This is the current source of truth for the AI project manager or any future maintainer. Read this document and `AGENTS.md` before making changes. If the older root `HANDOVER.md` conflicts with this document, this document wins.

## Latest UI audit update — 2026-12-25

The getting-started dialog's Skip/略過 control overlapped the heading because it was absolutely positioned without a stable reserved header area, and multiple duplicated #wlDlg CSS rules overrode one another. The four-step onboarding layout has now been consolidated and made responsive in both languages; Skip is in a separate normal-flow top bar outside the scrolling content; the malformed selector and dead step-number cleanup code were removed. Design-system rules and CHANGELOG were updated; the current Service Worker cache is `musea-v31` (verified in `sw.js`). Full details and manual Android QA steps: [MUSEA UI Audit Handover](MUSEA-UI-AUDIT-HANDOVER-2026-12-25.md). CI and real-device verification must be checked against the new commit; do not treat static review as Android visual QA.

## 0. 本次完整交接摘要（2026-12-25，下一位 AI 必讀）

### 專案目前狀態
- **正式網站**：https://fung2222.github.io/musea-gallery/
- **Repo / branch**：`fung2222/musea-gallery` / `main`
- **目前已核實 HEAD**：`c87635f384419b7fc7f19181965fb109272765fe`
- **最新驗證 CI**：[validate run 51804803166](https://github.com/fung2222/musea-gallery/actions/runs/51804803166) — completed / success（對應 HEAD `c87635f`）。
- **最新 GitHub Pages 部署**：[Pages deployment run 51804801356](https://github.com/fung2222/musea-gallery/actions/runs/51804801356) — completed / success（對應 HEAD `c87635f`）。這只代表部署流程成功，不等於已完成真手機視覺及互動驗收。
- **Service Worker cache**：`musea-v31`（已核對 `sw.js`；每次改前端後按需要遞增）。
- **產品方向**：朋友共用的 AI 直幅手機桌布／作品與提示詞畫廊。保留現有三分頁和手機版佈局，不要自行改造成每日挑戰、遊戲或社交排行榜。

### 本輪已完成工作
1. 修正「我的畫廊」新 AI 作品排序：未有手動 `ord` 的作品先按 `at` 新至舊；AI 新上載仍必須按 owner 最小 `ord - 1` 設定排序，舊手動排序保留。
2. 統一中英文 AI 指示：9:16 JPG、≤2MB、完整 prompt、實際 model、ISO +08:00 時間、`ord`、validate、commit/push 或 PR，以及無權限時的 fallback。
3. 修正複製出去的指示換行，避免顯示字面 `\\n`。
4. 刪除中英文頁面未使用及過時的 JSON 範例函數。
5. 修正「每日自動」狀態誤導：`data/auto.json.enabled` 只表示使用者偏好，並不能證明外部 AI 排程已建立或正在執行；只有 AI 真正建立持續排程才可回報已啟用。
6. 精簡 `AGENTS.md` 開工閱讀流程，避免每次要求 AI 閱讀所有手冊及整份歷史紀錄。
7. 更新本交接文件及 CHANGELOG，修正舊 CI 數字及歷史 cache 版本描述。
8. 靜態核對中英文頁面 ID：兩頁各 152 個 ID，沒有重複，ID 序列一致。
9. 最新 HEAD 的驗證 CI 和 Pages 部署均已成功。

### 尚未完成／不可假裝已完成
- 尚未用真實 Android 手機及 PWA 完成全流程 QA。
- 尚未完成 390×844 實際瀏覽器互動、console error、破圖及橫向溢位檢查。
- 尚未實際完成一次手機圖片上載／GitHub token 寫入測試。
- **GitHub token 安全流程仍待專項審核**：目前文件記錄 token 放在瀏覽器 `localStorage`，中英文頁均有清除入口；但本輪未逐行審核 token 儲存、讀取、API header、錯誤訊息、權限 scope、清除後狀態及任何意外輸出。不可聲稱 token 安全審核已通過。
- 未驗證外部 AI 是否真的有持續排程能力；網站本身不執行每日生成。

### 下一位 AI 的工作順序（請依次執行，不要跳步）
**第一階段 — 先做 GitHub token／手機上載安全審核**
1. 先讀 `AGENTS.md`、本文件、`docs/MUSEA-DESIGN-SYSTEM.md`，再讀中英文上載／token 相關程式。
2. 逐項追查 token 的輸入、保存、讀取、清除、API request、錯誤處理及畫面提示；確認 token 不會寫入 repo、URL、console、toast、錯誤回報或 gallery JSON。
3. 核對 fine-grained token 最小權限、repo 限定、Contents read/write 的實際需要；確認一般訪客沒有 collaborator 權限時，畫面及指示不會承諾可直接推送 main。
4. 審核圖片選取、預覽、9:16 crop、壓縮、≤2MB、檔案命名、JSON 新增、commit、失敗回復，以及重複點擊／網絡中斷情況。
5. 中英文必須逐項一致。先列出發現及風險等級，再作最小修正；不得為方便而放寬 Guard 或 repository 權限。
6. 若發現任何高風險 token 暴露，先修復並加測試，再進行其他 UX 工作。

**第二階段 — 手機真實操作驗收**
1. 在 Android Chrome 及已安裝 PWA 測試；如可行，再用 iPhone Safari。
2. 至少測試：三個分頁、作品 viewer、提示詞展開／複製、上一張／下一張、縮放／拖拉、三條上載路徑、身份選擇、token 輸入／清除、英文切換、Rules 手冊、底部導覽。
3. 使用測試圖片驗證預覽與錯誤提示；未經主持同意，不要上載測試作品到正式 gallery。
4. 記錄裝置、瀏覽器、視窗尺寸、步驟、預期結果、實際結果及截圖；不要把 CI 當作真機 QA。

**第三階段 — 修正、驗證及發佈**
1. 只修復已確認問題，避免大改版；保留三分頁、現有手機佈局及作品優先原則。
2. 修改 `index.html` 必須同步 `en.html`；更新 CHANGELOG 最頂；更新本 handover 的已完成／未完成狀態。
3. 前端改動按需要更新 `sw.js` cache。
4. 執行 `python3 tools/check_inline_js.py`、`python3 -m unittest discover -s tools -p 'test_guard.py'`、`python3 tools/validate.py` 及 `GUARD_ALLOW_LOCAL=1 python3 tools/guard.py`。
5. push 後核對**同一個最新 main HEAD** 的 validate 及 Pages deployment 均成功；再測正式網站。
6. 最後交付：修正清單、風險清單、CI/部署連結、真機測試矩陣、未完成事項及下一步。每一項標示「已驗證／未驗證」，不可誇大。

### 給下一位 AI 的執行提示
你是 MUSEA Gallery 的維護 AI。請接手本 handover，不要重新設計整個網站，也不要只給抽象建議。先核對 GitHub main 最新 HEAD 和 Actions，再按上面的第一階段開始，直接檢查 token／手機上載程式。先提交一份有證據的審核結果；若有明確問題，提出最小修正並實作、測試、同步中英文、更新文件及 push。沒有真手機測試環境時，清楚標示待使用者實測。永遠不要要求使用者把 GitHub token 貼到聊天或交接文件。

---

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

- Website: https://fung2222.github.io/musea-gallery/
- Repository: https://github.com/fung2222/musea-gallery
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


## 14b. 每日自動狀態行（2026-12-25）

`paintAutoRow()` 唔再用 `auto.json.last`：改為 `todayCount(me)` 掃 `gallery.json` 當日該使用者作品 → 「每日自動 已啟用 · 今日 N 張 · 最後 HH:MM」（最新 `at`）。多個 AI 共用同一指示，各自上載都計到；`renderMine()` 每次重算。設計方向經 Roy 2026-12-25 確認（唔追蹤 agent 數目，只要張數＋最後時間）。

## 15. Token 安全及手機上載審核（2026-12-25，apps 接手）

已修（有程式碼證據、headless 390×844 測過）：
- 金鑰對話框唔再 prefill token 入 input value（避免 DOM／肩窺洩漏）；placeholder 顯示「已儲存（留空＝不變）」。
- 儲存金鑰時清走空白＋格式檢查（需 `github_pat_`/`ghp_`/`gho_`/`ghu_`/`ghs_`/`ghr_` 前綴、最少 20 字）。
- `gh()` 錯誤訊息：401 金鑰無效／403 權限或限額／404 未授權 repo／409・422 衝突。
- `compressImage`：若 2MB 仍超標會縮至 810×1440，再超就拒絕並提示（唔會上載完先被 CI 打回）。
- 成員顯示名 HTML escape（`escHtml`）＋ `tools/join.py` 清走 `< > & " ' \`` ＋ `tools/validate.py` 擋含 `< > & 引號` 嘅名，防 stored XSS 偷 localStorage token。
- sw cache `musea-v26`。

未驗證（唔可以當通過）：
- ~~真 Android／iPhone 手機上載、HEIC 相片、真 token 實測~~ → **Roy 2026-12-25 用真手機試曬，回報 OK（冇問題）**。
- 真機 PWA 安裝後金鑰保存、分享到 AI app 流程。

## 14. Instruction to the next AI maintainer

Treat MUSEA as an artwork-sharing gallery. First inspect, then make the smallest useful change. Preserve the current architecture and user-approved layout. Keep both languages in sync, update docs and changelog, run validation, confirm deployment, and report clearly what was and was not tested. Never claim real-device QA unless it was actually performed.


---

## Viewer swipe optimization — 2026-12-25

### Scope and evidence-based root cause

The Android report maps to the implementation path in both Chinese and English pages (same viewer logic):

- vSlideTo(idx, animate) previously assigned the adjacent image src and immediately started a fixed 420 ms CSS transform transition. It did not wait for image load or HTMLImageElement.decode(). A slow decode could expose an empty/late preview during the slide.
- Completion was driven by setTimeout(..., 420) rather than the actual transitionend; a delayed frame or interrupted transition could leave the visual and viewIdx out of sync.
- Pointer movement assigned transforms, but the adjacent image was loaded only after the gesture crossed a small threshold and was not decoded before release. The first drag could move the current image before its neighbour was ready.
- The gesture did not capture the pointer. Pinch pan used movementX/movementY, which are not reliable as a stable accumulated delta across all Pointer Event implementations.
- The original implementation had no velocity-based completion; it used a fixed 22% distance check. The edge path cancelled the preview instead of applying continuous resistance.

These are code-path findings, not measured Android frame timings. No physical Android device or browser performance trace was available during this change.

### Changes made

Files changed:
- index.html
- en.html
- sw.js
- CHANGELOG.md
- this handover

Viewer behavior now:
- Uses Pointer Events with pointer capture and touch-action:none on the stage.
- Horizontal drag directly applies translate3d(dx, 0, 0) to the current image; the adjacent image follows at width + dx. The drag itself has no CSS transition, so it is not eased behind the finger.
- At the first/last image, the current image follows a resistance factor of 0.28 rather than stopping abruptly.
- On release, commits at 23% of stage width, or with horizontal velocity of at least 0.48 px/ms and at least 36 px travel. Otherwise it springs back over 220 ms.
- Adjacent images are preloaded and awaited through decode() (where supported) before a slide starts.
- Slide duration is now 280 ms. Completion listens for the current image's transitionend, with a guarded 400 ms fallback (280 + 120 ms) for interrupted/missing events.
- Zoom pan uses accumulated pointer deltas from a stable starting point; two-pointer pinch remains separate from one-pointer swipe.
- Added desktop ArrowLeft / ArrowRight viewer navigation in both languages.

### Baseline feature inventory caveat

At the time of inspection, the checked-in main versions of both pages contained no 10-second autoplay countdown/progress bar, autoplay timer, or keydown/arrow-key handler. Keyboard navigation has now been added. The requested 10-second autoplay countdown was not invented as part of this gesture repair because it was not present in the checked-in baseline; confirm the intended autoplay design before adding it as a separate feature. Existing bottom viewer controls and clean/immersive class behavior were left in place.

### Verification status

**Verified by source inspection / repository changes**
- Chinese and English pages use the same gesture and slide logic.
- data/gallery.json, media/, members, tools/validate.py, and tools/guard.py were not modified.
- No external library or CDN was added.
- Service worker cache was advanced to musea-v28.

**Not yet verified**
- 390×844 browser viewport drag simulation and frame-by-frame transform measurements.
- Real Android Chrome / installed PWA touch feel, frame pacing, and pinch/swipe interaction.
- python3 tools/check_inline_js.py / node --check, python3 tools/validate.py, and GUARD_ALLOW_LOCAL=1 python3 tools/guard.py on a local checkout after these changes.
- GitHub Actions validation and Pages deployment for the final documentation/cache commit.
- No before/after frame trace or screenshots are available; do not describe these as measured results.

### Before / after behavior

| Item | Before | After |
|---|---|---|
| Finger tracking | JS transform on move, but preview could still be undecoded | Current image transform follows pointer delta 1:1; preview tracks beside it after decode |
| Release decision | Distance only, 22% | 23% distance, or velocity ≥0.48 px/ms with ≥36 px travel |
| Edge | Preview path cancelled / no continuous resistance | 0.28 rubber-band resistance |
| Slide duration | 420 ms | 280 ms |
| Completion | Fixed 420 ms timeout | transitionend + guarded 400 ms fallback |
| Decode safety | No decode wait | Adjacent image preloaded and decoded before slide |
| Zoom pan | movementX/movementY increments | Stable pointer-start delta with clamp |
| Runtime measurements | Not recorded | Not recorded; 390×844 / Android QA remains outstanding |

### Alternative controls (not applied)

1. Current design — follow-finger carousel: best match for native photo-gallery behavior; requires careful decode and gesture arbitration.
2. Tap-only previous/next controls: most deterministic and accessible, but loses the requested natural swipe interaction.
3. Hybrid swipe + edge tap zones: keeps gestures while allowing quick one-handed navigation; adds invisible hit regions and can conflict with clean-mode tapping.

The current implementation keeps option 1. No other layout or visual redesign was made.


### Follow-up hardening
- If adjacent-image decoding fails, the current image now returns to the origin instead of remaining displaced; if the user reverses swipe direction mid-drag, the adjacent preview is switched to the newly selected direction.
- This follow-up is included in the same bilingual viewer implementation. Automated checks for the latest final commit are still to be polled; physical-device and 390×844 performance QA remain outstanding.


## 16. Repo rename / PWA migration follow-up — 2026-12-25

### Current verified repository state
- Repository: `fung2222/musea-gallery`
- Live URL: https://fung2222.github.io/musea-gallery/
- Verified HEAD at this handover update: `c87635f384419b7fc7f19181965fb109272765fe`
- Validate workflow: [run 51804803166](https://github.com/fung2222/musea-gallery/actions/runs/51804803166) — completed / success.
- Pages deployment: [run 51804801356](https://github.com/fung2222/musea-gallery/actions/runs/51804801356) — completed / success.
- Service Worker cache: `musea-v31` in `sw.js`.
- Manifest uses `id: "/musea-gallery/"`, `start_url: "./"`, and `scope: "./"`.

### PWA identity migration — required user-side verification
The new manifest ID `/musea-gallery/` is different from the old app identity `/hk-daily-prompt/`. Treat the renamed project as a new PWA installation rather than assuming the old installed app automatically updates.

Recommended order:
1. Open https://fung2222.github.io/musea-gallery/ in Android Chrome and verify the new site first.
2. Use Chrome's install flow to install the new MUSEA Gallery PWA.
3. Open the newly installed app and verify navigation, artwork viewer, prompt copy, upload dialog and Rules.
4. Only after the new app works, remove the old home-screen PWA shortcut/app.
5. Do not clear all site data as a routine migration step: same-origin storage may contain the user's preferences or GitHub token. Do not ask the user to paste any token into chat or handover documents.

The old service-worker registration was scoped to the old path and is not automatically the same registration as the new `/musea-gallery/` scope. Verify old/new behavior on-device; do not claim the old registration was removed without checking browser site settings/runtime state.

### Remaining work outside repository access
- NAS script `/opt/data/scripts/musea_daily.py` has **not yet been inspected**. It is outside this GitHub repository and was not available in the audit environment.
- Before declaring the rename fully complete, inspect the uploaded script for old repository/path/API/Pages references:
  - `hk-daily-prompt`
  - `/hk-daily-prompt/`
  - `fung2222/hk-daily-prompt`
  - `api.github.com/repos/fung2222/hk-daily-prompt`
  - old Git remote / clone / raw-content / Pages URLs
- Check any scheduled NAS task or wrapper that invokes the script for hard-coded old paths.
- The user must provide the script file (or its relevant contents) before this check can be completed. Never infer its contents.

### Verification boundary
The successful GitHub Actions runs above confirm CI and Pages deployment for the recorded commit only. They do **not** establish successful 390×844 browser interaction, Android PWA installation, console cleanliness, Service Worker activation/cache contents, or NAS scheduled-task behavior. Those remain explicitly unverified until tested.

## 16. NAS 腳本檢查及修正（2026-12-25，apps）

檢查範圍：`/opt/data/scripts/musea_daily.py`、`musea_daily.sh`、`/opt/data/profiles/apps/scripts/`、skills、Hermes cron `jobs.json`、`HANDOFF.md`、`SOUL.md`、repo remote、`data/` 路徑。

結果：
- `musea_daily.py`／`musea_daily.sh`：**無殘留舊名**（`REPO = /opt/data/repos/musea-gallery`、`cd` 同路徑已更新）；腳本只用 GitHub git push（remote 已是 `https://github.com/fung2222/musea-gallery.git`），無 hard-code GitHub API／Pages／raw URL；**無 token** 寫死在內。
- 發現並修正 3 個營運檔殘留舊 repo 名：
  - `/opt/data/profiles/apps/cron/jobs.json` — 每日任務 job prompt 由 `fung2222/hk-daily-prompt` → `fung2222/musea-gallery`（JSON 重新 parse OK）。
  - `/opt/data/profiles/apps/HANDOFF.md`、`/opt/data/profiles/apps/SOUL.md` — repo／live 路徑改新名。
- 備份：`/opt/data/backups/musea-rename-20261225/`（HANDOFF_md、SOUL_md、jobs_json、musea_daily_py、musea_daily_sh）。
- 測試：`python3 -m py_compile musea_daily.py` OK；`bash -n musea_daily.sh` OK；`jobs.json` JSON 有效；`validate.py` OK（成員 1／作品 14）；`guard.py` OK；`data/gallery.json`、`media/` 存在。
- 未做（要留意）：未真正跑一次每日任務（會真出圖＋真 push，留給下一個 09:00 cron）；Hermes gateway 要唔要重讀 `jobs.json` 未驗（cron 下次 run 若仍見舊 prompt 就 restart gateway）；skill `musea-gallery-design` 內文保留舊名只作歷史記錄；舊 PWA 安裝（manifest id 由 `/hk-daily-prompt/` 改 `/musea-gallery/`）需重新加入主畫面。


## 17. Repo rename 後續審核及 PWA 安全修正（2026-12-25）

### 已完成的靜態修正
- 基礎狀態：NAS 搬遷紀錄 commit `92d43959507c275fba3b7421715c4768be771d66`；其 Validate run `51805723292` 已 completed / success。
- `en.html`：GitHub API 的 401／403／404／409／422 錯誤提示已與中文版對齊；保留 HTTP status 及 raw message 給程式處理。
- `sw.js`：activate 不再刪除同一個 `fung2222.github.io` origin 下所有其他專案的 Cache Storage；只清理名稱以 `musea-` 開頭、而且不是目前 `musea-v31` 的舊 MUSEA cache。
- `CHANGELOG.md` 已記錄以上兩項修正。相關 code/doc commits：`1270eba228ba2c03739a967d3a44093fbd9d0ab5`（英文錯誤提示）、`9c49572e3eab29a056b3548f736aaed39d7e6d22`（SW cache 範圍）、`f9d06a7c5f77cc9d364ca7348fb99d72da5f2d4c`（CHANGELOG）。
- Service Worker cache key 暫時仍為 `musea-v31`；本次只修正 activate 清理範圍，沒有改離線資產內容。SW script 更新後需在瀏覽器實際驗證新 worker 已啟用。

### Token 安全審核：只完成初步靜態檢視，未通過完整審核
- 已核對中英文 token 欄位使用 password input；token 以 `musea.token` 存於瀏覽器 `localStorage`，API request 使用 `Authorization: Bearer` header。
- 沒有在本次變更中改動 token 儲存架構，也沒有把 token 放入 URL 或提交到 repo。
- **風險仍然存在**：`localStorage` 可被同 origin JavaScript 讀取；若未來引入 XSS，token 可能被竊取。必須使用限定 `fung2222/musea-gallery` 的 fine-grained token，僅授予實際需要的 Contents 權限，並建議設定有效期。
- 尚未逐行完成 token 的所有讀取／寫入／清除路徑、所有 GitHub API response／錯誤輸出、儲存失敗情況、權限不足者的 main／PR fallback、stored XSS 回歸測試及瀏覽器 console 檢查。不可聲稱 token 安全審核已通過。

### 真機及 PWA 遷移：仍待使用者／下一位 AI 驗收
1. 用 Android Chrome 開啟正式網址：`https://fung2222.github.io/musea-gallery/`。
2. 確認三個分頁、viewer、提示詞展開／複製、前後作品、縮放／拖拉、Rules、身份選擇、上載對話框及英文版。
3. 在 Chrome 的網站設定／開發者工具確認新 Service Worker scope 為 `/musea-gallery/`、新 worker 已 activated，並確認 Cache Storage 中其他 GitHub Pages 專案的 cache 沒有被刪除。
4. 從新網址重新「加到主畫面」，開啟新 MUSEA PWA，確認 standalone 顯示、icon、start URL 和三個分頁正常。
5. 確認新 PWA 正常後，才移除舊的 `/hk-daily-prompt/` 主畫面捷徑／舊 PWA。
6. **不要清除整個 `fung2222.github.io` 網域的所有網站資料**：同 origin 的 localStorage 可能包含作者選擇及使用者自己的 token。若要清理，只可針對已確認屬於舊 app 的項目操作，且不要刪除新 app 共用的 origin storage。

### 未完成的營運驗證
- NAS 每日任務尚未真正執行；留待下一次預定 cron，確認有生成、validate、git push，並檢查沒有重複作品。
- Hermes gateway 是否已載入更新後的 `jobs.json` prompt 未驗；下次 cron 若仍使用舊 prompt，才按 NAS 維運程序重載 gateway。
- 本次工具環境無法載入正式 Pages 網站作互動瀏覽器測試，亦無 Android 真機控制能力；因此 390×844 互動、console、破圖、PWA 安裝及 SW cache 實際狀態均標記為**未驗證**。
- 最新程式碼 commit 的 Validate／Pages deployment 必須以該 commit SHA 的 Actions 結果為準；不得沿用 commit `92d4395` 的 CI 成功結果當作後續 commits 的驗證。

### 下一位 AI 必須完成
先核對最新 `main` HEAD、Validate 及 Pages deployment；再完成 token 安全審核及 Android 真機測試矩陣；按上面步驟完成 PWA 新版安裝／舊版移除；最後測試下一次 NAS cron。只修復有證據的問題，保留三分頁及現有版面，不要清除整個 origin storage，不要索取或輸出使用者 token。

## 18. 最終驗收：Android 真機（模擬器）、PWA 遷移、Token 審核、NAS cron（2026-12-25，apps）

### 18.1 測試環境（已驗證）
- 裝置：NAS Android 模擬器 `android-roy`（sdk_gphone64_x86_64，Android 13，1080×1920，CSS viewport 360×536，DPR 3）
- 瀏覽器：Chrome 109.0.5414.123（Chrome DevTools 經 `adb forward 132… → localabstract:chrome_devtools_remote` 連 CDP）
- 站點：https://fung2222.github.io/musea-gallery/

### 18.2 已通過（實測）
- 首頁（中／英）：標題 `MUSEA · 畫廊` / `MUSEA · Gallery`，三分頁名稱正確；`scrollWidth == clientWidth`（360）無橫向溢出。
- 畫廊：14 件全部載入（`img.complete && naturalWidth>0` = 14）；5 個 `naturalWidth=0` 係 `rect 0×0` 隱藏佔位圖（作者頭像／dialog 預載），唔係用戶見到破圖。
- GitHub API 未登入 403（rate limit）→ `fromApi().catch(fromPages)` fallback 正常，畫廊照載入。
- Viewer：開／關 ✅；下一張（#vnext）✅；上一張（#vprev）✅；底部 5 個自有按鈕 44×44（非持有人／未設 token 時隱藏 3 個按鈕如設計）。
- 手指滑動：`adb shell input swipe 980 1000 120 1000 260` → 圖片由 `roy-20261225-14` 轉去 `roy-20261225-13` ✅。
- 提示詞：複製 → toast「已複製提示詞」✅（clipboard 寫入成功）。
- 身份：未選身份時開上載／檔案會先開 `whoDlg`（選 Roy 後 owner=roy）；之後 `upDlg` / `profDlg` 正常。
- 上載對話框：3 個 `.upload-choice`（01 推薦方式 / 02 已有圖片 / 03 先寫提示詞），無溢出；提示詞建構器 `#cpDlg` 7 組，預設全部收合。
- 規則頁：3 本手冊按鈕（使用者／提示詞／AI）；`#hbAI` 打開後 1 個 section、預設收合。
- Token：彈窗打開時 `#tokIn` value 空白、placeholder「github_pat_...」；輸入 `bad123` → toast「金鑰格式不正確」被擋、彈窗保持開；輸入 `github_pat_AAAA…` → localStorage 長度 35；按「清除」→ `localStorage['musea.token'] === null`；URL 無 token 字串。
- Console：無 `pageerror`；只有一條 api.github.com 403（預期，未登入 GitHub API 限額）。
- 我的畫廊狀態行：「每日自動 已啟用 · 今日 14 張 · 最後 22:34」。

### 18.3 PWA 遷移狀態
- Manifest：`https://fung2222.github.io/musea-gallery/manifest.json`，`id` = `/musea-gallery/`，`start_url` = `./`，`scope` = `./`（已核對源碼）。
- Service Worker（Android Chrome 實測）：兩個 scope 並存 — `…/hk-daily-prompt/`（舊，activated，404 路徑）＋ `…/musea-gallery/`（新，activated）；Cache Storage 只有 `musea-v31`（當時）。
- 新 SW（`musea-v32`，已改 activate 只清 `musea-` 前綴舊 cache）會在下次開啟時更新；**未在裝置確認 v32 activated**（要重新載入多一次）。
- 「加到主畫面 → 由新圖示 standalone 開啟 → 移除舊捷徑」：**未自動化、未驗證**（Chrome 手機 UI 需要人手操作，或主持自己做）。舊 SW 註冊仍在（同 origin），可之後在 Chrome 網站設定 clear data? **唔好清成個 origin**；只需刪舊主畫面圖示。

### 18.4 Token 安全審核（靜態 + 模擬器實測）
- 中英一致：兩邊都有 `cleanToken`／`tokenLooksOk`、401/403/404/409/422 可讀錯誤（`en.html` 由另一 AI 對齊，已核對）。
- 儲存：只 `localStorage['musea.token']`；兩處寫入（金鑰彈窗／上載表單）皆經 `tokenLooksOk` 前綴＋≥20 字檢查；輸入欄唔再 prefill。
- 讀取（7 處）只用於 `Authorization: Bearer` header（`gh()`）；無放入 URL、`console.*` 0 次、無寫入 commit／PR 內容。
- 清除：`#tokClear` → `removeItem`（模擬器實測 null）。
- XSS：成員顯示名等動態字串用 `escHtml()`（7 處）；`join.py` 清走 `< > & " ' \``；`validate.py` 擋含 `< > & 引號` 嘅名。
- 權限邊界：非 collaborator 直接 PUT main 會 403 → `saveGalleryEdit` 轉去開 branch + PR（ruleset 亦要求 PR）；guard.py 檢查改動者。
- 仍存在風險（設計使然、需文件提示）：`localStorage` 同 origin JS 可讀 → token 一定要 fine-grained、只授 `fung2222/musea-gallery`、只需 Contents Read/write、設到期日。

### 18.5 NAS 每日任務
- Hermes cron job `730bc80fccdc`（script `musea_daily.sh`，每日 09:00）prompt preview 已見 `fung2222/musea-gallery`；gateway `gateway_running: true`，ticker 在 jobs.json 修改（23:16）之後有跳動 → 已載入新設定。
- 安全 dry-run（未觸發 CDP／未出圖／未 push）：import `musea_daily.py` → `REPO=/opt/data/repos/musea-gallery` ✅、`git remote` = `https://github.com/fung2222/musea-gallery.git` ✅、`next_ids("roy")` → 今日 `20261225` 下一個 n=15（14 件，無重複）✅、合成圖 resize 1080 寬路徑 OK ≤2MB ✅、repo `git status` 保持乾淨 ✅。
- **未做**：真正 09:00 cron run（會真出圖＋push）留待下一次自動執行後再睇。

### 18.6 本次 UI 修正
- 標頭 EN 語言框同「我的檔案」按鈕同高 44px（`f6230e1`，`sw musea-v32`）。

### 18.7 未完成／需主持手動
- Chrome Android「加到主畫面」+ 從新圖示 standalone 開啟 + 移除舊 PWA 捷徑（需人手按，我冇代按）。
- 雙指縮放（pinch）同長按拖拉排序未在模擬器測（模擬器多點觸控未能可靠自動化）。
- 真 iPhone Safari 未測。

### 18.8 引導頁「略過」位置（2026-12-25，Roy 要求）
- `#wlSkip` 由 `.wlTopbar`（小標題上方）移去 `.dscroll` 最底、`#wlBtns` 之後；移走 `.wlTopbar` CSS。
- 樣式改純文字：`border:0;background:transparent;color:var(--mut);text-align:center;min-height:44px`。中英同步；`sw musea-v33`。
- 驗證（390×844）：skipTop 554 > 按鈕底 550（喺最底）、border 0px、透明底、高 44px；vision 睇過無重疊、三層級清楚。

### 18.9 加入申請可留空 GitHub 登入名（2026-12-26）
- 原因：申請人唔記得自己 GitHub username。
- 改動：`tools/join.py` `login = pick(...) or ISSUE_AUTHOR`；`.github/ISSUE_TEMPLATE/join.yml` 該欄 `required: false`；`index.html`／`en.html` 引導頁同規則頁 label 加「唔記得可留空」＋驗證改 `if (g && ...)`；`apCopy` 只需 owner key；使用者手冊文字更新；`sw musea-v34`。
- 測試：temp 複本 `ISSUE_AUTHOR=abcuser`、`GitHub 登入名` 空白 → `JOINED newbie ↔ abcuser（阿明）`。

### 18.10 join 顯示名 bug（2026-12-26）
- 現象：Roy 用自己 GitHub 帳號申請（owner key roypig），因登入名留空＋顯示名留空，`join.py` 視為舊成員 `roy` 改名 → `Roy` 被改成 `fung2222`（gallery.json commit 7c34351、PR #14）。
- 修正：`join.py` 分開 `raw_name`；舊成員只會在有填顯示名才改名；新成員留空才 fallback GitHub login。已還原 `roy.name = "Roy"`。
- 申請提示加「手機彈去 GitHub app → 完成後按返回瀏覽器」。
- 未解：`roypig` 未建立（同一 GitHub 帳號只能對應一個 key；要試新 key 要用另一個 GitHub 帳號）。

### 18.11 頭像裁切（2026-12-26）
- 新 dialog `#avaDlg`：`#avaCv` 256×256 圓形預覽 canvas（顯示 220px）、`#avaZoom` 滑桿 1–3×、pointer 拖動移位、`#avaSave`／`#avaCancel`。
- `#profAvaFile.onchange` → `avaOpen(file)`；儲存時 canvas → JPEG → 舊 `saveAvatar()` 流程（256×256、GitHub 上載不變）。
- 測試（390×844 headless）：DataTransfer 選檔 → 彈窗開、canvas 220px、拖動＋縮放 value 2 運作、取消關閉、無 JS error。
- 未驗：真手機上載一次（需 token）。

### 18.12 手機 app 開申請 issue 冇 label（2026-12-26）
- 個案：#15（Nyckccs／nyck／Nyck）由手機 GitHub app 開，無 `join` label → workflow 未觸發；朋友自己關咗 issue。
- 修正：`.github/workflows/join.yml` 加 `autolabel` job（action=opened、標題以「申請加入」開頭、無 join label → `gh issue edit --add-label join` ＋留言）。
- 未解：#15 已 closed，要主持重新開返＋加 `join`＋`approved` 才會加入。

### 18.13 GitHub 自助加入流程重構（2026-12-26）

**目標：** 朋友只需 GitHub 帳號即可加入；不要求安裝 GitHub 手機 App、不要求手動填 GitHub login／owner key、不再由主持逐個批准；會員資格與 Repository 寫入權限分開。

- 網站中英文加入彈窗及新手指引改為開啟 GitHub Issue Form：`issues/new?template=join.yml`。朋友在瀏覽器登入 GitHub 後提交；只需一個可選顯示名稱欄位。
- Issue Form title 固定為「加入 MUSEA Gallery」；不再依賴 `join` label 或 `approved` label。
- `.github/workflows/join.yml` 只處理指定標題、一般 GitHub 使用者開啟／重新開啟的 Issue；使用 Issue 作者 login 作唯一身份來源。
- `tools/join.py` 自動產生 2–20 字 owner key；長 GitHub login 使用短前綴＋雜湊，並檢查現有 key；同一 login 重複申請回覆 already，不會改名或覆蓋資料；顯示名會清理控制字元及 HTML 特殊字元。
- 加入流程先跑 `test_join.py`、`test_guard.py`、`check_inline_js.py` 及 `validate.py)，再建立 PR／合併；失敗時保留 Issue 供主持檢查。
- `tools/guard.py` 移除 `github-actions[bot]` 全域信任：Bot 只可修改 `data/gallery.json)，只新增一個新會員，不能修改舊會員、作品或其他欄位。
- 移除加入後使用 `JOIN_ADMIN_TOKEN` 自動邀請 `push` collaborator 的步驟。會員加入不會取得 Repository 寫入權限。此段為舊方案紀錄；截至第 19 節，普通會員尚無已部署手機上載代理或 fork → PR 自助流程，只有主持具 main bypass 權限的帳號可直接上載。
- `validate.yml` 加入 join regression tests；中英文網站、`AGENTS.md`、`CHANGELOG.md` 同步更新；Service Worker cache 更新至 `musea-v37`。
- **GitHub 手機 App 非必要**：瀏覽器登入 GitHub 已可建立 Issue；如果手機自動跳轉 App，使用者亦可改用瀏覽器開啟 GitHub 網站。
- **驗收狀態：** 此節記錄為本次分支實作內容。合併前必須查看 PR 的 Validate 結果；合併後再確認 Pages deployment。GitHub Actions 自動測試不等於 Android 真手機實際操作驗收。
- **PR：** #18（`https://github.com/fung2222/musea-gallery/pull/18`），分支 `improve/self-service-join`。
- **CI：** PR head `2de770514914b5048c66baa8d61997b0b5dcca06` 的 Validate workflow success；合併後 main commit `aaaab864f8e386c69b18c235229ade848ce42612` 的 Validate workflow 亦 success。join／guard tests、Inline JS、validate.py 及 guard.py 全部通過。
- **GitHub Pages：** deployment run `51895004756` 已 success（2026-12-26）；網站已部署合併版本。
- **仍待驗收：** Android 真手機完整加入流程未實測；GitHub Issue Form 瀏覽器登入不需要安裝 GitHub 手機 App。



## 19. 安全審核修正及目前交接狀態（2026-12-26）

### 19.1 本輪核對基線
- 本輪重新讀取 GitHub main：36f8d01428265cfc0e6f420cc2b00d79568b7a2b（與交接要求提供的 SHA 相同）。
- Service Worker：musea-v37（本修正分支更新至 musea-v38）。
- Repository ruleset ID：30440220，目標 refs/heads/main，仍要求 PR，禁止刪除及 force push。
- 現行 Ruleset 仍未要求任何 approving review（count=0），亦未啟用 CODEOWNERS review；沒有 required status checks。CODEOWNERS 雖已有重要路徑規則，但未啟用 code owner review 前並非有效審批閘門。
- 本輪發現舊開啟 PR #12（Roy 排序修改）；新安全修正另開獨立 PR，不覆蓋或擅自關閉 #12。

### 19.2 本修正分支已實作
分支：security/trusted-pr-validation-media-ownership

- tools/guard.py：新增 item_media_errors()；新增／修改作品 ID 必須符合 owner key＋日期＋流水號，media 必須精確等於 media/<item-id>.jpg；修改 media 路徑時必須有自己名下作品引用，禁止引用其他會員圖片。支援 MUSEA_WORKTREE、GUARD_BASE、GUARD_HEAD。
- tools/validate.py：驗證 owner key 格式、作品 ID owner 前綴、media 路徑與 item ID 一致；拒絕非預期路徑及 .. 路徑穿越；支援 MUSEA_WORKTREE。
- tools/test_guard.py：新增跨 owner 圖片引用、media 與 item ID 不一致、正確自有 media 三項回歸測試。
- tools/check_inline_js.py：支援指定 PR worktree。
- .github/workflows/validate.yml：PR 驗證改用 pull_request_target；checkout base SHA；PR head 只 fetch 成獨立 worktree，不執行 PR 提交的 Python、workflow 或測試程式。可信任 base 版本執行回歸測試、JS parser、gallery validator 及 Guard。驗證工作只有 contents/read 及 pull-requests/read 權限。
- .github/workflows/join.yml：加入工作改為全域 concurrency queue，只接受精確 Issue Form 標題「加入 MUSEA Gallery」，減少多人同時更新 members JSON 的衝突。
- index.html、en.html：只接受 github_pat_ Fine-grained PAT；明確提示 Token 不會提升帳號 Repository 權限，以及 localStorage 非加密儲存、XSS／瀏覽器擴充功能風險。
- sw.js：cache 更新至 musea-v38。
- CHANGELOG.md：記錄本輪修改及未完成事項。

### 19.3 手機上載：目前不能聲稱已修好
現有前端 doUpload() 仍然嘗試直接把圖片及 data/gallery.json 寫入上游 main，沒有完整 fork／PR 上載流程。普通會員加入畫廊只會登記 owner key，不會取得 Repository push 權限；Fine-grained PAT 亦不能把沒有寫入角色的 GitHub 帳號提升成 collaborator。Main ruleset 又要求 PR，因此目前不能把「輸入自己的 token」當作普通會員可用的上載方案。

建議正式方案：GitHub App + Cloudflare Worker（或同等可信任 serverless API）。
1. 主持建立 GitHub App，只安裝於 fung2222/musea-gallery，授權 Contents: Read and write、Pull requests: Read and write、Metadata: Read；App private key 只存 Worker Secret。
2. Worker 使用 GitHub OAuth App 完成登入，從 GitHub /user 取得真實 login；讀取 gallery members，確認 members[owner].github 與登入帳號完全對應。
3. 上載端只接受 session 綁定會員身份，不接受前端自行指定 owner；限制 JPEG、9:16、≤2MB、prompt 長度及 rate limit。
4. 每次上載以 UUID 建立獨立 branch；從最新 main 讀取 gallery.json，計算不重複 ID；用 Git Data API 將圖片及 JSON 一次建立成同一個 commit，避免先上圖後寫 JSON 留下無主圖片。
5. Worker 建立 PR；不自動寫 main、不自動繞過 ruleset。回傳 PR number、commit SHA、圖片路徑；再 GET 驗證 PR／commit／檔案存在後才向手機回報成功。
6. 以 KV／Durable Object 做 idempotency、每會員節流及 gallery JSON 更新鎖；失敗時刪除未合併 branch，或留下可追蹤狀態供重試。
7. AI 上載使用已登入網站 session 或一次性短效上載流程；不得要求使用者把 GitHub PAT／App private key 貼入 AI 對話或文件。

方案比較：
- Fork + PR（未實作）：技術上不需要 upstream collaborator，但每位朋友要建立／維護自己的 fork、建立 Fine-grained token、同步 upstream；手機操作及 JSON 衝突管理較繁瑣。現時網站沒有自助 fork → PR 實作，不可向朋友聲稱已可使用。
- 伺服器端代理：最符合目前靜態 Pages 架構及手機流程，但必須有可信任登入、會員身份核對、伺服器端 Secret、節流及 PR；不可把 App private key 或主持 PAT 放入前端。
- 只改前端：無法安全取得上游寫入權限，不能解決。

部署限制：本輪 GitHub repository 工具沒有 Cloudflare 帳戶／Worker Secret／GitHub App 建立權限；因此只完成設計，尚未部署代理。未完成前，普通會員手機上載仍屬未解決。

### 19.4 Ruleset 必須由主持完成的設定
目前 ruleset：required_approving_review_count=0、require_code_owner_review=false、無 required status checks。主持須到 Repository → Settings → Rules → main 保護規則：
1. 設定至少 1 個 approving review；啟用 Require review from Code Owners。
2. 本 PR 成功跑出 Validate check 後，核對實際 check name，再設為 required status check。
3. 確認自助加入 PR 仍可由 join workflow 執行可信任測試後合併；不可取消 PR 保護作 workaround。
4. 確認只有主持／指定自動化角色有必要 bypass 權限；一般會員不得 bypass。
5. 不可單憑 CODEOWNERS 檔案存在就宣稱審批保護已生效。

### 19.5 必須留待 PR／部署驗證
- [ ] 本安全 PR 的 Validate workflow 成功；確認 pull_request_target base workflow、PR worktree、trusted base Guard、trusted validator 全部正確。
- [ ] 測試 PR 修改 Guard／測試程式不能令 PR 自我放行。
- [ ] 測試 PR 引用其他 owner 的 media 必須失敗。
- [ ] 現有 gallery 全部圖片通過新 validator。
- [ ] Join 的 durable queue 尚未完成。GitHub concurrency 不等於 FIFO queue；需建立 scheduled batch processor 或外部 queue，並測試多個 Issue 同時提交、pending 不遺失、重試及重複申請。
- [ ] 自助加入 PR 由 GITHUB_TOKEN 建立時，不能假設會觸發 pull_request / pull_request_target workflow；需以 GitHub App installation token 或可信任的 workflow_run 驗證橋接處理，並實際測試後才可設 required status checks。
- [ ] Ruleset 的 approving review、CODEOWNERS review、required status checks 尚未由工具設定。
- [ ] 手機上載代理未部署；Android Chrome／PWA／iPhone Safari 真機上載未驗證。
- [ ] musea-v38 尚未在真機確認 activated。

交接原則：以上分支改動未合併前，不可當成 main／live 已修復。不可聲稱手機上載已解決；不可索取、輸出或將主持 Token 放入程式碼。保留原有三分頁、深色畫廊、9:16 作品及會員自助加入體驗。


### 19.6 Join durable recovery queue + bot PR validation dispatch（本輪追加）
- PR #19： https://github.com/fung2222/musea-gallery/pull/19
- 最新 PR head：341e9e43e17fa7e4e5fa28a284aface362361d70（未合併）。
- 不能把 GitHub Actions concurrency 當作 FIFO queue：GitHub 只保留一個 pending run，新 pending run 可能取代較早 pending run。
- join.yml 因此加入每 5 分鐘 scheduled sweep；每次執行會由 GitHub API 找出最舊、標題完全等於「加入 MUSEA Gallery」的開啟申請，一次只處理一宗。Issue opened/reopened 仍作即時喚醒；如果大量事件令 pending run 被取代，下一次 schedule 會重新掃描未處理申請。全域 concurrency 只負責避免同時寫入，scheduled sweep 才負責補回遺漏。
- 非法申請會留言並關閉，修正後可重新開啟；技術失敗會保留 Issue，schedule 會重試。已是會員的重複申請會回覆並關閉。
- validate.yml 加入 workflow_dispatch(pr_number)：join workflow 建立 PR 後，使用 GITHUB_TOKEN 主動 dispatch main 上的 trusted workflow；該 workflow 從 main 讀取 PR metadata、fetch PR head 到 worktree、執行 trusted base scripts，並在 PR head SHA 寫入 commit status context：musea/trusted-validate。只有該 trusted validation 成功後 join workflow 才會 merge。
- 這個 workflow_dispatch 路徑是為解決 GITHUB_TOKEN 建立 PR 不一定觸發 pull_request_target 的限制；不是依賴假設 PR event 一定會觸發。
- Ruleset 日後可將 musea/trusted-validate 設為 required status check；但現行 main ruleset 尚未設定，須等可信任 run 真正產生後由主持手動選取。
- **驗證界線：** 以上追加 workflow 尚未在 main 啟用；PR #19 未合併前，無法用 main 上的 pull_request_target／workflow_dispatch 定義驗證自己。此前 run 51897112362 是舊 pull_request workflow 的成功結果，不是 trusted-base 驗收。PR #19 的 bootstrap 變更須主持人工檢查；合併後要用測試 PR 或手動 dispatch 驗證 trusted workflow 及 join bot 路徑。


### 19.7 本輪 CI 實際結果（2026-12-26）
- PR #19：https://github.com/fung2222/musea-gallery/pull/19（以 GitHub PR 頁面顯示的最新 head 為準）。
- PR smoke Validate runs 51897555306、51897625592、51897654929：completed / success。
- 成功步驟包括 Join + Guard 單元測試、雙語 inline JavaScript syntax、gallery validation（成員 2、作品 17、prompt 齊全）及 Guard。
- 這些 runs 係 PR 分支的 unprivileged pull_request smoke workflow；由於 main 尚未包含本輪 pull_request_target／workflow_dispatch 版本，**不可以當作 trusted-base 最終驗收**。
- 較早 run 51897032637 失敗原因是 Guard 在定義 head 前使用 head（NameError）；已修正並由後續 smoke runs 通過。
- 本輪最新增加的 workflow_dispatch base SHA 對齊檢查，仍須在 workflow 合併至 main 後，透過手動 dispatch／自助加入測試驗證。
- main Validate 與 Pages deployment 尚未因本 PR 更新；live 網站仍然是 main 舊版，不可聲稱新 Guard／新 CI／musea-v38 已上線。



### 19.8 最後安全修正：不要在 untrusted pull_request job 暴露 status-write token
- Validate workflow 不再有 pull_request trigger；只保留 push(main)、pull_request_target 及 workflow_dispatch。
- 原因：本 workflow 需要 statuses:write 發佈 musea/trusted-validate；若同一個 workflow 同時在 pull_request merge-ref 執行，PR 可修改 workflow／步驟，增加暴露 write-capable GITHUB_TOKEN 的風險。
- pull_request_target 由 base/main 載入可信任 workflow；只 checkout base SHA，PR head 只 fetch 到 worktree 作資料檢查，絕不執行 PR 提交的 Python／workflow／測試程式。
- workflow_dispatch 同樣由 main 載入可信任 workflow，專門讓 join workflow 在 GITHUB_TOKEN 建立 PR 後主動觸發驗證。
- 因此 PR #19 自身未能用尚未合併的 pull_request_target 定義驗證自己；本 PR 的 smoke tests 是較早版本的 unprivileged PR smoke runs，並非 trusted-base 驗收。最新 head 以 PR #19 頁面為準；目前仍未合併。


### 19.9 本輪再修正：Join queue 完整分頁及精確 trusted status 配對（2026-12-26）
- `.github/workflows/join.yml` 不再用 `gh issue list --limit 1000`，因為結果上限可能令較舊申請被遺漏；改用 GitHub Issues REST API `--paginate` 完整掃描所有開啟 issue，再排最舊申請處理。
- Join workflow 不再以「最新 workflow_dispatch run ID」判斷驗證結果，避免主持同時手動 dispatch 另一個 PR 時，錯誤監察另一個 run。
- 改為等待該次新建 PR 的唯一 head SHA 上，出現由 `github-actions[bot]` 建立、context 精確等於 `musea/trusted-validate` 的成功 commit status；同時每次輪詢確認 PR 仍然 open、base 仍是 main、head SHA 未變。Failure/error 即停止，不會合併。
- 此修正已推到 PR #19 分支，commit `ef329876ed8454f5775ff66bbf7b8face6beeddb`。尚未有 main 上的 trusted workflow 實際運行，因此仍未完成驗收；不可以合併／開放朋友使用作為已驗證結論。


### 19.10 最新狀態更正（2026-12-26）
- PR #19 最新 head：`55e79550ae5cbacf61687c835710ed8ac20136ac`；PR 仍 open，未 merge；main／live 未改。
- Join workflow 已修正為完整分頁掃描及按精確 PR head SHA 等待 trusted status；曾經的中途編輯版本有 workflow parse failure，已重寫並修正 GitHub Actions expression syntax。臨時 branch-only push trigger 已移除。
- 分支 smoke run `51899377702` completed success：join + guard tests、inline JS syntax、gallery validation、Guard 全部通過。這是 branch push smoke test，**不是 main trusted-base 驗收**。
- PR body 已同步目前限制及狀態。下一個真正閘口仍然係：人工檢視並合併 bootstrap PR #19，之後由 main 版 workflow 做獨立 test PR／workflow_dispatch 驗收。
- Ruleset 不可盲目加全域 1 個 approval：目前 join bot 需要自動合併會員資料 PR，若要求所有 PR 一個 approval，會令新朋友加入卡住。先保留 PR 必須制；trusted status 在 main 驗收後再設 required。CODEOWNERS review 需另行考慮，因目前只有 repo owner 可審批自己以外的 PR。
- 普通會員手機上載仍未完成；GitHub App／Cloudflare Worker、OAuth、secrets、部署及真機驗收都未做。未完成前不可以開放正式使用。


### 19.11 Secure Cloudflare backend and OAuth integration (2026-12-26)
- Added Worker backend at cloudflare/worker/: GitHub OAuth sign-in, one-time browser-bound OAuth state, signed 12-hour session, D1 member/work database, private R2 media/avatar storage.
- D1 migrations create schema and seed the current 2 members and 17 existing works. Existing Pages media URLs and legacy avatar are retained; seeded records already contain immutable GitHub numeric IDs (Roy 228278311; Nyck 352342935); mutable usernames are never used to claim a legacy owner.
- Both index.html and en.html now call the backend for new member sign-in, image upload, avatar upload, prompt editing, deletion and ordering. Browser PAT storage and direct GitHub Contents API mutation paths have been removed.
- Server checks identity and ownership; upload restrictions: JPEG only, <=2 MB, minimum dimensions, near-9:16, prompt <=2,000 chars, <=20 works/member/rolling 24h. New works sort to top.
- Added Worker JavaScript syntax, bilingual inline JS, join/guard tests, gallery validation, architecture Guard and D1 seed tests in worker-validate.yml.
- This is code and branch-level test work only. No Cloudflare account resources or secrets have been provisioned; data/backend.json deliberately has a placeholder URL. Owner setup instructions are in cloudflare/worker/README.md.
- LAUNCH BLOCKER REMAINS: deploy Worker, update backend URL, test OAuth popup and all write paths, verify cross-account denial, then test Android Chrome/PWA and iPhone Safari. Main and live Pages remain unchanged.


### 19.12 Preserve host AI uploads without weakening member isolation
- Worker fetches protected main data/gallery.json (60-second cache, 2 MB maximum) and imports only new safe items whose owner already exists in D1. It validates owner-prefixed item IDs, media paths, timestamps and prompt length; D1 insert batches are capped at 50.
- Existing D1 rows are never overwritten by static sync, so web edits and deletions remain authoritative. This keeps host Roy's existing AI/GitHub upload workflow compatible while ordinary members use the authenticated Worker API.
- AI prompts and manuals are now owner-aware: host Roy may use the repo workflow only with actual write access; ordinary members never modify the repo or supply a token and upload via the site.
- Existing Roy and Nyck accounts are seeded with immutable GitHub numeric IDs (228278311 and 352342935). No username-based legacy account claiming is allowed.


### 19.13 Final branch verification snapshot (2026-12-26)
- Latest full Worker validation run checked: 51902675973. Worker JS syntax, join tests, Guard tests, bilingual inline JS, gallery validation, architecture Guard and D1 schema/security tests all passed; only runner cleanup remained at the time checked.
- The site and Worker code are still on the PR branch only. No main merge, Pages deployment, Cloudflare deployment, OAuth live test or mobile device test has occurred.
- Cloudflare resource creation, GitHub OAuth App, Worker secrets and final API URL remain mandatory before public rollout.

### 19.14 Cloudflare 部署完成（Worker deployed，等主持批准合併 PR #19）— 2026-12-26
- 帳戶：Cloudflare `Fung22222@gmail.com's Account`（workers.dev subdomain `musea-gallery`；Roy 自己喺 NAS Chrome 登入並授權 wrangler OAuth）。
- Worker：`https://musea-gallery-api.musea-gallery.workers.dev`（`/health` 200）。`data/backend.json` 已由 placeholder 改為此 URL（只喺 PR 分支）。
- 資源：D1 `musea-gallery`（id `10a161f6-a1f6-40c3-b2bb-0f0e42d32353`）；KV `musea-gallery-oauth`（`a5ec2801282248edad937fe688329aae`）；KV `musea-gallery-artworks`（`a74874dabe994480a3cf6ca105c0a1b5`，binding `ARTWORKS`）。
- R2：Cloudflare 要綁信用卡先啟動 → Roy 唔想綁卡 → 儲存層改用 KV（`artworks(env)` adapter，put/delete/get 同 R2 用法一致；免費 1 GB）。`wrangler.toml` 由 `[[r2_buckets]]` 改為 `[[kv_namespaces]] ARTWORKS`。
- Migrations：`0001_init.sql`、`0002_seed_gallery.sql` 已 apply（D1：members 2、items 17，seed 順序同 `data/gallery.json` ord 一致）。
- Secrets（只知名字，值存放在 NAS `/opt/data/.secrets/`，600）：`GITHUB_CLIENT_SECRET`、`SESSION_SECRET`。
- GitHub OAuth App：`MUSEA Gallery`（fung2222），Client ID `Ov23livu2nRr0ePBcQ8G`（公開，已寫入 `wrangler.toml`），callback `https://musea-gallery-api.musea-gallery.workers.dev/auth/callback`，scope `read:user`，device flow 關。第一個 secret 曾短暫出現喺工具輸出 → 已即時 generate 新 secret 並 delete 舊嗰條。
- 修正（部署時發現）：`identifyMember()` 舊碼每次登入都 `display_name = GitHub name`，令 Roy 變 `fung2222` → 已改為只更新 `github_login`，並將 D1 `roy.display_name` 還原 `Roy`。
- 測試（Worker 直測，2026-12-26）：`/health` 200；`/api/gallery` 17 件、2 成員（ord 還原後同 main gallery 順序一樣）；OAuth 完整登入（Chrome 登入 fung2222 → Authorize → callback → session token payload `owner:roy`）；上載測試 JPEG（刪除後還原 17 件）；改 prompt 200；排序 200；頭像 200（之後還原 legacy avatar 並刪 KV key）；另一成員（nyck 簽發 session）改／刪／排 roy 作品全部 403；PNG 415；正方形 400；>2MB 413；空 prompt 400；每日 20 張上限 429（插 20 行測試後已清）；`/auth/callback` 壞 state → 400。
- 前端（本地 preview 指向 Worker API）：畫廊由 API 載入 17 件、顯示名 Roy／Nyck、無 JS error；登入 popup／sessionStorage 只做過 API 層測試。
- 未驗／待做：真手機（Android）登入＋上載；GitHub Pages（main）仍然係舊版（PR #19 未合併）；合併後要喺 live site 再驗一次 OAuth 彈窗流程。
- 回滾：`data/backend.json` 喺 main 仍係 placeholder → 合併前主站不受影響；要撤回 Worker 就 `wrangler delete` 或留空；D1／KV 資料可由 `data/gallery.json` 重建。

### 19.15 GPT 獨立審核後安全修正（2026-12-26）
- P1 Guard 缺口：`tools/guard.py` `PROTECTED` 加入 `cloudflare/`、`data/backend.json`，新增 `is_protected()`；`test_guard.py` 加 `ProtectedBackendPathsTests`（先見紅再修好，20 tests OK）。
- P1 OAuth state：由 KV 改 D1 `oauth_states(state, expires_at)`；`authStart` INSERT、`authCallback` 用 `DELETE … WHERE state=? AND expires_at>=?` 嘅 `meta.changes===1` 原子消耗（migration `0003_oauth_states.sql`）。
- P1 快取：頭像 `cache-control: public, max-age=60, must-revalidate`；作品 `max-age=3600, must-revalidate`（唔再用一年 immutable）；刪除後最多 1 小時內瀏覽器仍可能見舊圖（新請求即 404）。
- P2：每日 20 張改 `INSERT … SELECT … WHERE (COUNT<20)` 原子判斷（超額刪 KV 並回 429）；作品 ID 尾碼 `randomHex(4)` → `randomHex(16)`；`jpegDimensions()` 加檢查結尾 `FF D9`；OAuth token revoke 改為必定執行＋檢查 HTTP status（失敗只 log）。
- 前端（中英）：`data/backend.json` 只接受 `https://musea-gallery-api.musea-gallery.workers.dev`（其他一律當未部署）；`startOAuth()` 記住 popup、`message` 事件檢查 `event.source`；`paintMembers()` 用 `escHtml(nameOf(k))`。
- CI：`worker-validate.yml` 加 `push: main`（Worker 改動都會跑 worker tests）。
- 未修／待決定：同源（`fung2222.github.io` 其他路徑共用 origin）→ 最徹底係搬獨立網域（要買 domain／配置）；session 12 小時無伺服器撤銷；`OAUTH_KV` binding 已冇用（可日後刪）；sort_order 併發。`pull_request_target` 仍被 GitHub public-repo 預設政策擋（未開 policy）。
- 部署：Worker 需再 `wrangler deploy`＋`d1 migrations apply --remote`（0003）；sw musea-v39。

### 19.16 搬去獨立 Cloudflare 網域（2026-12-26）
- 新網站：`https://musea-gallery.musea-gallery.workers.dev/`（Worker `musea-gallery`，`cloudflare/site/wrangler.toml`＋`[assets] directory="../.."`，`.assetsignore` 排除 .git/.github/cloudflare/docs/tools/*.md）。
- 舊 GitHub Pages URL 由 `index.html`／`en.html` 頭部 script 自動 `location.replace` 去新網域（並嘗試 unregister 舊 SW）。
- API Worker：`ALLOWED_ORIGINS` 加新 site origin（保留舊 github.io 過渡）；`htmlCallback` 改為向所有 allowed origins postMessage。
- `manifest.json` `id` 改 `./`；`sw.js` `musea-v40`。**舊已安裝 PWA 要重新「加到主畫面」**（新 origin＝新 app）。
- 目的：解決 GPT 審核指出「fung2222.github.io 同源可讀 session token」風險。

### 19.17 最終狀態快照（2026-12-26，交 GPT 最後審核用）
**Live**
- 網站：`https://musea-gallery.musea-gallery.workers.dev/`（Cloudflare Workers Static Assets；`cloudflare/site/wrangler.toml`＋repo 根目錄 `.assetsignore`）
- 舊網址 `https://fung2222.github.io/musea-gallery/`：`index.html`／`en.html` 開頭 script 偵測 `fung2222.github.io` → 清舊 SW → `location.replace` 去新網域（已實測）。
- API：`https://musea-gallery-api.musea-gallery.workers.dev`（`/health` 200）；`data/backend.json` 指向它；前端只接受此 host。
- `sw.js`：`musea-v40`；`manifest.json` `id: "./"`。

**Cloudflare 資源（帳戶 `Fung22222@gmail.com's Account`／`0af2f3f75f4b47f9a9370996ff0caa90`）**
- Worker 1：`musea-gallery`（靜態網站，workers.dev）。
- Worker 2：`musea-gallery-api`（API：`ALLOWED_ORIGINS="https://musea-gallery.musea-gallery.workers.dev,https://fung2222.github.io"`；`GITHUB_CLIENT_ID=Ov23livu2nRr0ePBcQ8G`；secrets `GITHUB_CLIENT_SECRET`、`SESSION_SECRET` 只存 Cloudflare／NAS `/opt/data/.secrets/` 600）。
- D1 `musea-gallery`（id `10a161f6-a1f6-40c3-b2bb-0f0e42d32353`）：migrations 0001／0002／0003 已 apply；members 2（roy 228278311、nyck 352342935）；items 17。
- KV `musea-gallery-oauth`（`OAUTH_KV`，OAuth state 已改 D1，呢個 binding 而家冇用）、KV `musea-gallery-artworks`（`ARTWORKS` 存圖片 bytes，免費 1GB）。
- R2：未啟用（要信用卡）；存圖用 KV adapter `artworks(env)`。
- GitHub OAuth App：`MUSEA Gallery`（fung2222）／callback `https://musea-gallery-api.musea-gallery.workers.dev/auth/callback`／scope `read:user`／device flow off。

**已驗證（2026-12-26 實測）**
- 新網域：畫廊由 API 載入 17 件、成員 Roy／Nyck；`/en.html`、`manifest.json`、`/data/backend.json`、`/media/...jpg` 全部 200。
- 新網域 GitHub 登入：popup → Authorize → session token（`owner:roy`）→「GitHub 登入成功，歡迎 Roy」（D1 `oauth_states` 原子消耗版）。
- 舊網址轉址：實測由 `fung2222.github.io/musea-gallery` 轉去新網域。
- 手機選相上載（live、Chrome）：9:16 JPEG →「上載成功」→ 畫廊 18 → 刪除 → 17。
- API 直測：改 prompt／排序／頭像 200；nyck 改、刪、排 roy 作品 403；PNG 415；非 9:16 400；>2MB 413；空 prompt 400；每日上限 429；壞 state 400。
- `validate` ✅、`worker-validate`（已加 main push）✅、Pages ✅（最新 main `90b9565` 之後嘅 commit 見 git log）。
- GPT 審核 P1/P2 修正已合併（PR #21）：guard 保護 `cloudflare/`＋`data/backend.json`（`ProtectedBackendPathsTests`）；D1 oauth state；原子每日上限；128-bit ID；JPEG EOI；頭像 60s／作品 3600s 快取；revoke 一定執行＋檢查；前端 Worker host allowlist＋`event.source`；會員名 escHtml。

**未做／已知限制（要誠實交底）**
- 真 Android／iPhone 裝置未做最終驗收（用 headless Chrome＋NAS Chrome 模擬）。
- Nyck 本人未試過新網域登入／上載。
- 「AI 經 repo 加新作品 → `/api/gallery` static sync 自動匯入」未用新作品實測（邏輯已存在；下次每日任務會自然驗證）。
- 已加到手機主畫面的舊 PWA（舊 host）要重新加；session 要重新登入。
- `pull_request_target` 仍被 GitHub public-repo 預設政策擋 → PR 自動 trusted 驗證唔會自動跑（`workflow_dispatch` 手動跑已證 success）。
- Session 12 小時無伺服器撤銷；`sort_order` 同時排序有 race；KV 免費 1GB（約 3,000 張）滿要再諗；`OAUTH_KV` unused；JPEG 未真正 decode 只驗結構／尺寸。
- 舊 `HANDOVER.md` 舊段落保留歷史，最新以 docs 第 19 節為準。

**回滾**
- 前端：`git revert` 相應 merge commit；或 `wrangler delete --name musea-gallery`（舊 GitHub Pages 仍可轉址／直接用返 Pages 版本）。
- API：`wrangler delete --name musea-gallery-api`；D1／KV 可用 migrations＋`data/gallery.json` 重建（未有任何只有雲端先有嘅作品）。
- 網域：`data/backend.json` 改返 placeholder 即前端變「未部署」狀態。

**重新部署指令（NAS，wrangler 喺 /tmp/musea-cf/cloudflare/worker/node_modules/.bin/wrangler）**
- API：`cd cloudflare/worker && wrangler deploy`；migration：`wrangler d1 migrations apply musea-gallery --remote`。
- 網站：`cd cloudflare/site && wrangler deploy`（assets 由 repo 根目錄 upload）。

### 19.18 GPT 第二次審核 P1 修正（2026-12-26）
- **舊 Origin 由 OAuth Token 接收清單移除**：`wrangler.toml` `ALLOWED_ORIGINS` 只剩 `https://musea-gallery.musea-gallery.workers.dev`；`SITE_ORIGIN` 預設改新網域；`htmlCallback()` 只向 `SITE_ORIGIN` 一個 origin postMessage（唔再廣播所有 allowed origins）；前端 `message` handler 改為 **必須** `event.source === window.__museaAuthPopup`（冇 popup 參照即拒收）。
- **`.assetsignore` 受保護**：加入 `tools/guard.py` `PROTECTED`；`ProtectedBackendPathsTests.test_assetsignore_is_protected`（先見紅後綠；21 tests OK）；`.github/CODEOWNERS` 加 `/cloudflare/`、`/data/backend.json`、`/.assetsignore`。
- **P2 快修**：`authStart()` 每次先 `DELETE FROM oauth_states WHERE expires_at < now-3600`；OAuth token revoke 改為就算 GitHub `/user` 解析失敗都會執行（`let user/userOk` + try）；Worker 檔頭註解 R2→KV（D1 members/items/oauth_states + KV ARTWORKS）。
- **文件**：README 修正舊網址（`https://fung2222.github.io/musea-gallery/`）＋技術說明改新架構；AGENTS 更新加入流程（網站 OAuth 自動建立 D1 會員為主；Issue Form＋join.yml 保留作 repo 層備用）＋D1/KV 描述；HANDOVER.md 加歷史章節警告；`data/auto.json` 係 repo 公開檔（已公開，非外洩），日後如要私密需改前端讀 API。
- **live 驗證（NAS 對外實測，2026-12-26）**：見 19.18 測試紀錄（/health、/api/gallery、無 token 401、壞 token 401、壞 state 400、靜態敏感路徑 404、/data/auto.json 200、新網域登入一次）。
- 已知未修：JPEG 未完整 decode；KV 刪除失敗孤兒物；Session 無撤銷（12h）；排序 race；`pull_request_target` 政策未開。

**19.18 live HTTP 測試紀錄（NAS，2026-12-26）**
- `https://musea-gallery.musea-gallery.workers.dev/` 200；`/en.html` 307（→ clean URL）；`/manifest.json` 200；`/sw.js` `musea-v41`；`/data/auto.json` 200（刻意公開）；`/data/backend.json` 200；`/.git/config`、`/cloudflare/worker/src/index.js`、`/.assetsignore`、`/docs/...md`、`/tools/guard.py` 全部 **404**。
- API：`/health` 200；`/api/gallery` 200；`/api/me` 無 token 401；`/api/me` 壞 token 401；`POST /api/upload` 無 token 401；`/auth/callback?state=bad&code=bad` 400。
- CORS：`Origin: https://fung2222.github.io` → **冇** ACAO header；`Origin: https://musea-gallery.musea-gallery.workers.dev` → ACAO 正確。
- 新網域 GitHub 登入（Chrome）：popup→Authorize→session `owner:roy`→「GitHub 登入成功，歡迎 Roy」（嚴查 `event.source` 版）。

### 19.19 新手指引改用 OAuth 登入（2026-12-26）
- 之前 `#wlDlg` Step 2 仍然開 GitHub Issue Form（`joinIssueUrl()`），新會員要經 join.yml 先加入 repo；同新流程唔一致。
- 改動（中英）：Step 2 按鈕「使用 GitHub 帳號登入」→ `startOAuth()`（popup → GitHub 授權 → 自動建立 D1 會員）；Step 2／3 文案更新（唔使填表／Token；AI 幫手創作，之後用網站手機上載；普通會員唔改 repo）。
- 實測（新 context，390×844）：指引 Step 1→2 文案正確、按鈕開 GitHub authorize popup（client_id Ov23livu2nRr0ePBcQ8G）。
- sw musea-v42；`joinIssueUrl()` 只保留作 `apiReady()===false` 時 fallback。

### 19.20 修正：登入後 refresh 變「未登入」（2026-12-26）
- 重現：登入成功（session token 203 字）→ reload → 300ms 後 `sessionStorage['musea.session']` 被清 → 顯示未登入。
- 根因：startup `try { apiRequest('/api/me'); setMe(who.owner); } catch { removeItem(SESSION_KEY) }`；reload 時 `G`（gallery）未載入，`setMe()`→`renderAll()` throw → 被 catch 當成認證失敗而刪 token（但 `/api/me` 其實 200）。
- 修正（中英）：`setMe()` 加 `if (!G) return;`（只記 me，等 loadGallery 後 render）；startup 將 `apiRequest` 同 `setMe` 分開 catch（只認 API 失敗才清 token）。
- 實測：登入 → reload → token 仍在（203）；profile 顯示「已登入」。sw musea-v43。
- 備註：token 仍只存 sessionStorage（分頁層級）→ 重新開新分頁／重開 PWA 要再登入一次（12 小時內有效）。

### 19.21 規則頁加「常見問題 Q&A」（2026-12-26）
- 新增第四本手冊：`#hbBtnFaq` 按鈕 → `#hbFaq` dialog（15 條 `<details>`）；規則頁簡介「以下四本手冊」；中英同步。
- 內容涵蓋：要唔要登入／睇到咩、點登入（唔使 Token）、12 小時有效期、新朋友加入、上載步驟、規格、改刪排序、刪除快取、頭像、加到主畫面、舊網址舊 icon、冒充／越權、換機同登出、每日自動、收費。
- 實測（390×844 headless）：規則頁見第四個掣；按鈕開 dialog；15 條問題；截圖 vision 檢查排版同其他手冊一致。sw musea-v44。

### 19.22 登入改「記住 30 日」（2026-12-26）
- Worker：`SESSION_SECONDS = 30 * 24 * 60 * 60`（原 12 小時）。
- 前端（中英）：session token 改存 `localStorage`（helper `tokGet()/tokSet()/tokDel()`），所有原本 `sessionStorage.getItem/setItem/removeItem(SESSION_KEY)` 已替換；其他 `musea.view` 等仍用 sessionStorage。
- FAQ「登入幾久」改為「有效 30 日；同一個瀏覽器開新分頁／重開保持登入（app 同瀏覽器各自登入一次）；登出即清」。
- 實測：登入後 localStorage token 203 字、payload exp＝30.0 日；reload 後仍在；同一 Chrome context 開新 tab 已顯示「已登入」。
- 風險取捨：localStorage 比 sessionStorage 長壽，但網站已搬獨立 Cloudflare 網域（冇第三方 script、冇同源其他專案）；如要收緊可改回短有效期或加撤銷。

### 19.23 修正：AI 新作品於新網域破圖（2026-12-26）
- 現象：Muse 經 repo 上載 `roy-20261226-03` 成功（D1/API 有第 18 件），但新網域 `/media/roy-20261226-03.jpg` 404（Cloudflare static assets 係 deploy 時嘅快照，未包含新 commit 嘅圖）→ 畫廊／viewer 顯示破圖。
- 修正：Worker `apiGallery` 將 `legacy_media` 轉絕對 URL：`STATIC_MEDIA_BASE`（預設 `https://raw.githubusercontent.com/fung2222/musea-gallery/main/`）＋原本相對 media 路徑；已 deploy。實測 `roy-20261226-03` media URL 200（476934 bytes），headless 畫廊所有作品圖 loaded（bad img 只剩空 src placeholder）。
- 之後 AI 新圖即時顯示，唔使重新 deploy 網站 assets。舊有 static `data/gallery.json` 仍作 fallback（會滯後，API 正常時不用）。

### 19.24 兩個獨立顧問評分（2026-12-26，Grok + Gemini，經 NAS Chrome）
**Grok（grok.com）**：UX 8/10、安全 9/10、可維護性 8/10、整體 8/10。
- 風險：GitHub raw URL 與 commit 同步失敗會影響圖片可用性；免費層配額可能觸頂；30 日 session 與單一主持 AI 權限集中。
- 改進建議：上傳/同步失敗重試與監控告警；上傳進度/錯誤提示/篩選；可配置上限與審計日誌。
**Gemini（gemini.google.com）**：UX 7.5/10、安全 7.8/10、可維護性 7.2/10、整體 7.5/10。
- 風險：KV 存圖與 raw URL 雙軌快取不一致；免費層超額無降級；缺細粒度 rate limit。
- 改進建議：統一圖片儲存與快取策略；API 層加每 IP/帳號 rate limit；CI 加越權 403／OAuth 重放／每日上限回歸測試。

**處理**：以上屬日後優先次序參考（未影響今次完工）：兩邊都指「免費層配額／raw 同步」係主要長期風險，同 19.17 已記錄嘅 KV 1GB（≈3,000 張）上限一致；如日後人數／上載量大，先做 rate limit、同步監控、再考慮搬 R2（要綁卡）或加 domain。
**最終狀態**：核心功能、權限、安全修正、文件、FAQ、CI 全綠，已可正式開始使用。

### 19.25 真機 App 測試完成（2026-12-26，Roy 回報）
- Roy 真手機／加到主畫面 app 流程測試完成：登入、App 內操作正常；新作品（`roy-20261226-03`，Muse 經 repo 上載）修正 raw image URL 後正常顯示。
- 結論：項目正式完工，可以開始邀請朋友使用。

### 19.26 修：手冊彈窗排版變返「有層次」（2026-12-26，Roy 回報）
- 現象：打開手冊彈窗全部字白色、同大細、冇色分（對比以前有淡金小標題＋圓圈＋／－＋菱形點）。
- 原因：`.rules details.sec` 相關 CSS（f1e22d8／3aa7ac7／bd06c5a 加嘅 accordion 樣式）、`.rules ul/li`、`.gloss` 喺現時 main 唔見咗（被後續 commit 流失）。
- 修正：喺 index.html／en.html 補回：金色 12px letter-spacing 標題、右邊圓圈 ＋／－、展開金色、list 菱形點、名詞 gloss 底框（`.rules .gloss` 提權覆蓋 `.rules p` 字級，12px）。sw musea-v47。
- 守門：`tools/validate.py` 加檢查 index.html／en.html 必須含 `.rules details.sec`（少咗即 FAIL）。
- 實測（390×844）：computed summary color rgb(242,216,155)（展開）／12px、li 16px、gloss 12px；截圖 vision 睇過層次正常；FAQ 彈窗用同一套樣式。

### 19.27 開 GitHub Actions Policy（2026-12-27）
- 問題：public repo 預設封鎖 `pull_request_target`，每次開 PR 嘅 validate 都 startup_failure（每次寄失敗 email）。
- 做法：用 GitHub REST API（X-GitHub-Api-Version: 2026-03-10）POST `/repos/fung2222/musea-gallery/actions/policies` 建 policy id 41630：「Allow pull_request_target for validate workflow」；`workflow_path.include = [".github/workflows/validate.yml"]`；`restrict_action_events` allowed = push / pull_request_target / workflow_dispatch；enforcement active。
- 注意：push 同 workflow_dispatch 一定要留喺 allow-list，否則 main 自動 validate／手動 dispatch 會被擋。
- 驗收：本 PR 開出後 pull_request_target validate 應該 success（唔再 startup_failure）。

