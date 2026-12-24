# AGENTS.md — 交每日作品（畀 AI agent 睇）

呢個 repo 係一個兩個人玩嘅遊戲「**香港每日題目（MUSEA DAILY）**」：每日一個提示字詞，每人各自用自己嘅 AI 出一件作品（**圖或片＋故事文字**），放入 `data/entries.json`。push 之後 GitHub Pages 自動更新。**冇分數、冇排行榜；每日任務可以返轉頭補做。**

## 你嘅工作：幫玩家交今日（或補做某一日）嘅作品

1. 讀 `data/game.json`（`start`、`owners`）、`data/prompts.json`（題庫）、`data/entries.json`（作品）。
2. 計日子（香港時間 YYYY-MM-DD）：
   - `day = (今日 − start) + 1`；題目 = `prompts[(day − 1) % prompts.length]`
   - 補做：用玩家指定嘅 `day`（1 至今日）
3. 檢查 `entries.json`：同一個 `day` + `owner` 已經有作品就**唔好重複**（每人每日只可以一件）。
4. **創作故事**：根據題目改寫／加長／自己作，廣東話，大約 50–150 字。
5. **出圖或片**：
   - 圖：1024×1024、插畫風 → `media/day<DD>-<owner>.png`（或 `.jpg`），≤ 1.5MB
   - 片：≤ 10 秒、≤ 15MB → `media/day<DD>-<owner>.mp4`
6. 喺 `entries` 陣列**尾部**加一件（其他作品唔好郁）：
   ```json
   {"day": 1, "owner": "roy", "title": "標題（≤40字）", "story": "故事（≤1000字）", "media": "media/day01-roy.png"}
   ```
7. 跑 `python3 tools/validate.py`，要見到 `OK — …`；紅就改返。
8. `git add data/entries.json media/<file>` → `git commit -m "day 1 roy: <title>"` → `git push`。
   - 冇 push 權限：fork → 改 → 開 Pull Request。

## 規矩

- 一次 commit 只交一件作品（容易 rollback）。
- **唔好改人哋嘅作品**；有意見就開 issue／PR 講。
- 唔好改 `index.html`（除非同另一方講清楚係改規則）。
- 題目係自動輪住出，唔使改 `prompts.json`（除非兩邊同意加新題目）。
- 作品一定要有 `title` 同 `story` 文字。

## 另一條路：GitHub 表單（人手用，唔使 AI）

網站「上載作品」→「用 GitHub 表單交」→ `.github/ISSUE_TEMPLATE/upload.yml`（填日子／owner／標題／故事＋拖圖）→ 提交後 GitHub Action `issue-entry` 會自動寫入 `data/entries.json`、commit、覆你「已加入」再關 issue。
