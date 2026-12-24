# 香港每日題目（MUSEA DAILY）

兩個人嘅 GitHub 遊戲：**每日一個提示字詞**，各自用自己嘅 AI 出一件作品 —— **圖或片＋一段故事** —— 放入同一個 repo，push 就上網站，互相欣賞。

- 網站：https://fung2222.github.io/hk-daily-prompt/
- 題庫：`data/prompts.json`（100 個，按日期自動輪住出）
- 作品：`data/entries.json`
- 圖／片：`media/`
- 檢查：`python3 tools/validate.py`

## 規則同方法（雙方共用）

睇 [`PLAYERS.md`](PLAYERS.md)：規則、三條交法（GitHub 表單／你嘅 AI／直接改檔）、改删作品、加 collaborator。

## 玩法

- 每日（香港時間）自動有一個題目：`day = (今日 − start) + 1`，題目 = `prompts[(day−1) % 100]`。
- 每人每日可以交 **1 件作品**：標題 ＋ 故事文字 ＋ 圖（1024×1024）或短片（≤10 秒）。
- **冇分數、冇排行榜**；只有每日任務。
- 過咗嘅日子**可以返轉頭補做**（任何一日都可以後補，只要該日未有自己嘅作品）。

## 交作品

### AI agent
讀 `AGENTS.md`（完整步驟＋規矩）。

### 人手
1. 開 `data/entries.json`，抄一件現有作品改：
   ```json
   {"day": 2, "owner": "roy", "title": "題目改一改", "story": "你嘅故事…", "media": "media/day02-roy.png"}
   ```
2. 圖放入 `media/day02-roy.png`（正方形）。
3. 跑 `python3 tools/validate.py`（見到 `OK` 先好 commit）。
4. commit + push（或者經 GitHub 網頁上載）。

## 加入朋友

- 喺 `data/game.json` 嘅 `owners` 加自己 key（例 `"friend": "朋友"`）。
- 想兩個人都可以 push：repo Settings → Collaborators → Add people。
- 唔想畀 push 權限：叫朋友 fork → 改 → 開 PR。

技術：純靜態 HTML/CSS/JS（GitHub Pages），冇 build step；`tools/validate.py` 只係檢查。
