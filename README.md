# MUSEA 畫廊

一個共用畫廊：每個人用自己嘅 AI 出 **9:16 手機桌布**放上嚟。撳開張相會見到**提示詞**，可以複製，然後照個風格再創作。
每張相都有作者；撳作者名可以去佢嘅個人畫廊。

- 網站：https://fung2222.github.io/hk-daily-prompt/
- 作品資料：`data/gallery.json`
- 圖：`media/`
- 檢查：`python3 tools/validate.py` ＋ `python3 tools/guard.py`

## 三頁

1. **我的畫廊** — 自己嘅作品（置頂先、再按 `ord`／新至舊）＋「上載作品」
2. **全部** — 所有人嘅作品（按 `at` 新至舊），三欄、向下無限滾
3. **規則** — 三個手冊按鈕（作者／提示詞／AI），按一下開彈窗

## 次數

**冇上限**：每日想上載幾多張都得，可以一次過大量上載（每張一個 item、`<owner>-<YYYYMMDD>-NN`）。

## 上載

- **主路徑：請 AI 為我上載**：「上載作品」→ 複製指示 → 貼去你嘅 AI（免金鑰）
- **進階：手機選相上載**（需 GitHub 金鑰，只限呢個 repo、Contents 讀寫）
- **AI 直接寫 repo**：`media/<owner>-<YYYYMMDD>-<NN>.ext` ＋ `data/gallery.json`

## 頭像

`members[<owner>].avatar` ＝ `media/avatar-<owner>.jpg`（正方形，約 256px）；作者喺「我的檔案」按頭像右下角「+」更換。

## 語言

`index.html`（中文）／ `en.html`（英文），頁首 EN／中文 切換。**改一邊要同步改另一邊。**

技術細節畀 AI：`AGENTS.md`。

**接手改呢個 project：睇 [`HANDOVER.md`](HANDOVER.md)**（檔案地圖、資料格式、JS 函數、保護設定、測試 checklist、踩過嘅坑）。

## 架構由主持（Roy / fung2222）主持

`index.html`、CSS、`tools/`、`.github/`、`members` 只有主持可以改。
其他人只可以改：自己嘅 item、`media/<自己名字>-*`。

- 加人／改名：主持改 `data/gallery.json` 嘅 `members`
- 一齊改：repo → Settings → Collaborators → Add people（**Write** 權限），或者 fork → PR
- 保護：`tools/guard.py` ＋ `.github/CODEOWNERS`（非主持改到架構檔會自動 FAIL）
