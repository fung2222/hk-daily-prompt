# MUSEA Gallery — UI Audit Handover (2026-12-25)

> Repo: fung2222/hk-daily-prompt · branch: main · Live: https://fung2222.github.io/hk-daily-prompt/
> Read AGENTS.md and the latest MUSEA gallery handover before further work.

## 1. Issue reported

On Android/mobile, the getting-started dialog's 「略過 / Skip」 control appeared at the upper-right and overlapped the heading. The problem affected the four-step onboarding dialog in both Chinese and English pages.

## 2. Confirmed root cause

- #wlSkip was absolutely positioned at top:34px; right:22px, while the first content block also began near the top of the dialog.
- The wizard had several repeated #wlDlg declarations spread through the stylesheet. Later declarations overrode earlier padding and layout choices, making the reserved header space inconsistent.
- There was a malformed, ineffective selector: #wlDlg #wlDlg.
- Step-number spans were inserted and then immediately removed by a dead _fixNum() routine; the progress indicator already communicates the current step.

## 3. Implemented changes

### Chinese and English pages

- Rebuilt the wizard CSS as one consolidated responsive section; removed scattered duplicate wizard selectors and the malformed selector. Skip now lives in a separate normal-flow top bar above the scrollable step content.
- Moved Skip into a dedicated, normal-flow top bar outside the scroll area; it no longer uses absolute positioning. Increased its touch area and added visible keyboard focus styling.
- Standardized all four steps: eyebrow/progress label, four-part progress track, title, body/form, and vertically stacked primary/secondary actions.
- Added responsive behavior for 320–360 px widths, short-height viewports, long English labels, safe-area insets and independently scrolling dialog content.
- Added aria-live="polite" to the dynamic step content and an explicit accessible label to Skip.
- Removed the unused step-number spans and their no-op cleanup function. The visible 01/04 progress remains.
- Kept the four-step flow, application validation, GitHub issue flow, AI sharing/copy actions, profile re-entry path, and existing visual identity.

### Design and PWA

- Updated docs/MUSEA-DESIGN-SYSTEM.md with onboarding layout rules and a responsive review checklist.
- Added this handover and prepended the change to CHANGELOG.md.
- Bumped Service Worker cache from musea-v28 to musea-v29.
- No external libraries, fonts, trackers or assets added. No changes to data/gallery.json, media/, members, upload permissions, tools/validate.py or tools/guard.py.

## 4. Interface audit scope

Static review covered:
- Four onboarding steps and their dynamic content/actions.
- Dialog sizing, scroll container, close/skip control placement and viewport constraints.
- Shared button/input styles used by the onboarding form.
- Chinese/English structure and matching wizard behavior.
- Duplicate wizard CSS declarations and the malformed selector.
- PWA cache versioning and preservation of the existing three-tab/gallery/viewer layout.

This was a targeted full-page source/CSS audit of the onboarding-related interface and shared dialog primitives, not a claim that every page has been visually tested on every device.

## 5. Verification status

### Static/source checks performed
- Confirmed both language pages contain the same wizard structure and four-step state flow before editing.
- Confirmed the old absolute-positioned Skip rule and duplicate wizard overrides were present.
- Confirmed the repaired pages use one consolidated wizard style block and matching responsive breakpoints.
- Confirmed the existing four-step JavaScript actions and form validation were retained.

### Must still be verified after push
- GitHub Actions for the exact new commit: inline JavaScript syntax, Guard regression tests, validate.py, and Guard workflow.
- GitHub Pages deployment for the exact new commit.
- Android Chrome at 320/360/390 px widths, including reopening the guide from My Profile.
- Short viewport / landscape and keyboard-open behavior on step 2.
- Visual confirmation that Skip, progress number, title and action buttons never overlap; no horizontal overflow or clipped controls.
- English page check for longer text wrapping.

CI success and Pages deployment do not equal real-device visual QA. No Android device or browser screenshot test was run during this change.

## 6. Manual QA sequence

1. Open the live site in Android Chrome; clear/reload the PWA cache if the old layout remains.
2. First-run guide: verify Skip is separated above the eyebrow/title.
3. Tap Next through steps 1–4; verify progress, title, content and actions keep consistent alignment.
4. Step 2: focus each input with the keyboard open, scroll to Submit, and confirm no content is hidden behind the keyboard.
5. Step 3: verify the prompt preview scrolls internally and both actions remain reachable.
6. Step 4: verify Done and Open Rules are full-width, aligned and tappable.
7. Close and reopen via My Profile → Show the guide again; confirm the same layout.
8. Repeat on the English page and at 320 px / 360 px / 390 px widths.

## 7. Files changed

- index.html
- en.html
- docs/MUSEA-DESIGN-SYSTEM.md
- docs/MUSEA-GALLERY-HANDOVER-2026-12-25.md
- docs/MUSEA-UI-AUDIT-HANDOVER-2026-12-25.md (this file)
- CHANGELOG.md
- sw.js

## 8. Next AI instruction

Check the latest main HEAD and Actions first. If CI and Pages deployment pass, perform the Android Chrome manual QA above. If any overlap remains, capture the viewport size and screenshot before changing offsets. Do not modify gallery data, member records, artwork, upload rights, Guard or validation rules for a visual-only issue. Keep Chinese and English synchronized and update this handover and CHANGELOG in the same change.

## 6. 全面介面驗收（2026-12-25，apps）

方法：live 站 390×844、320×640 兩個寬度，量 `documentElement.scrollWidth`、逐個 element bounding box、tap target 高度；看過截圖（vision）。

已通過（390）：
- 三個分頁（我的畫廊／全部／規則）無橫向溢出、無破圖；規則頁手冊開啟正常；上載視窗三條路徑、自訂提示詞 7 組全部預設收合；viewer 7 個按鈕全部 44px；引導 4 步（跳過、表單、分享、完成）無溢出；英文版結構一致。
- Skip 已唔同標題重疊（390 截圖 confirmed）。

發現並已修（2 項）：
1. `#btnProfile`（我的檔案／My profile）高度只有 36px（英文 33px）→ 改 `min-height:44px; display:inline-flex; align-items:center`，實測 44px。
2. 320px 窄屏 viewer 底部工具列 7 個 44px 按鈕右邊超出 7px（maxR 327 vs 320）→ 加 `@media(max-width:340px){#vbar{padding:0 2px} .vgrp,#vown{gap:0}}`，實測 maxR 315 ≤ 320、按鈕仍 44px。

未驗證：真 iPhone Safari、真 Android 觸控手感（左右撥過場流暢度另計）、320px 以下（例如 280px 摺機內屏）。
