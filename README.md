# MUSEA 畫廊

一個共用畫廊：每個人用自己嘅 AI 出 **9:16 手機桌布**放上嚟。撳開張相會見到**提示詞**，可以複製，然後照個風格再創作。
每張相都有作者；撳作者名可以去佢嘅個人畫廊。

- 網站：https://fung2222.github.io/hk-daily-prompt/
- 作品資料：`data/gallery.json`
- 圖：`media/`
- 檢查：`python3 tools/validate.py` ＋ `python3 tools/guard.py`

## 三頁

1. **我的畫廊** — 自己嘅作品（新 → 舊）＋「上載作品」
2. **全部** — 所有人嘅作品（新 → 舊），打橫三張、向下無限滾
3. **規則** — 寫畀 AI 睇嘅操作規則（主持權限、上載規格、提示詞必填）

## 次數

**冇上限**：每日想上載幾多張都得，可以一次過大量上載（每張一個 item、`<owner>-<YYYYMMDD>-NN`）。

## 上載（兩條路）

- **叫 AI 幫你上載**：網站「我的畫廊」→「上載作品」→ 複製指示 → 貼去你嘅 AI
- **自己手動上載**：GitHub 網頁 → `media` 上載張相 → 開 `data/gallery.json` 加一段 item → Commit

技術細節畀 AI：`AGENTS.md`。

**接手改呢個 project：睇 [`HANDOVER.md`](HANDOVER.md)**（檔案地圖、資料格式、JS 函數、保護設定、測試 checklist、踩過嘅坑）。

## 架構由主持（Roy / fung2222）主持

`index.html`、CSS、`tools/`、`.github/`、`members` 只有主持可以改。
其他人只可以改：自己嘅 item、`media/<自己名字>-*`。

- 加人／改名：主持改 `data/gallery.json` 嘅 `members`
- 一齊改：repo → Settings → Collaborators → Add people（**Write** 權限），或者 fork → PR
- 保護：`tools/guard.py` ＋ `.github/CODEOWNERS`（非主持改到架構檔會自動 FAIL）
