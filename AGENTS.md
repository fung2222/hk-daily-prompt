# AGENTS.md — 出卡說明（畀 AI agent 睇）

呢個 repo 係一個兩個人玩嘅遊戲：每人用自己嘅 AI 出「香港怪獸卡」，寫入 `data/cards.json`，push 之後 GitHub Pages 自動更新。

## 你嘅工作：幫玩家加一張新卡

1. 讀 `data/cards.json`：睇 `owners`、現有 `cards`（唔好重複 `id`／`name`）。
2. 設計一張新卡（香港主題）：
   - `id`：`<owner>-<兩位數>`，例 `roy-02`。只可以細寫英數同 `-`，唔可以重複。
   - `name`：廣東話怪獸名（≤ 8 字）。
   - `atk` 10–50、`def` 0–40、`hp` 20–60；**三樣加埋 ≤ 120**。
   - `skill`：≤ 30 字，風味字（**唔影響對戰數字**）。
   - `owner`：要係 `owners` 裡面其中一個 key。
   - `prompt`：你出圖用嘅 prompt（≤ 300 字）。
3. 出圖：用你嘅圖像生成工具，1024×1024 正方形、遊戲卡插畫風；存做 `media/<id>.png`（或 `.jpg`），壓細到 ≤ 1.5MB。
4. 喺 `cards` 陣列**尾部**加新 entry，其他卡唔好改。
5. 跑 `python3 tools/validate.py`，要見到 `OK — …`；紅就改返。
6. `git add data/cards.json media/<id>.png` → `git commit -m "card: <name> (<owner>)"` → `git push`。
   - 冇 push 權限：fork → 改 → 開 Pull Request。

## 規矩

- 一次 commit 只加一張卡（容易 rollback）。
- 唔好改別人嘅卡；可以開 issue／PR 講。
- 唔好改 `index.html`（除非改遊戲規則，要同另一方講）。
- 所有改動要過 `tools/validate.py` 同 GitHub Actions。

## 對戰公式（計數用）

- 攻高嗰張先手（同攻：id 細嘅先）。
- 每回合傷害 = `max(1, floor(攻 − 對方防 ÷ 2))`；每第 3 回合**暴擊 ×1.5**（floor）。
- 血跌到 0 就輸。冇隨機數：同一對卡永遠同一個結果。
