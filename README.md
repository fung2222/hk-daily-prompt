# 香港怪獸卡（HK Monster Cards）

兩個人嘅 GitHub 遊戲：各自用自己嘅 AI 出「香港怪獸卡」（圖 + 攻／防／血 + 技能字），放入同一個 repo，push 就上網站。互相睇、互相打。

- 網站：https://fung2222.github.io/hk-monster-cards/
- 資料：`data/cards.json`
- 圖：`media/`
- 驗證：`python3 tools/validate.py`

## 玩法

- 每張卡：**攻 10–50、防 0–40、血 20–60；三樣加埋 ≤ 120**。
- 對戰：攻高先手；傷害 = 攻 − 對方防 ÷ 2（最少 1）；每第 3 回合暴擊 ×1.5；血跌到 0 就輸。
- 網站有**卡冊**（睇晒所有卡＋prompt）、**對戰**（揀卡打＋排行榜）、**規則**。

## 出卡（人／AI 都得）

### AI agent
睇 `AGENTS.md`（完整步驟＋規矩）。

### 人手
1. 開 `data/cards.json`，抄一張現有卡改：
   ```json
   {
     "id": "friend-02",
     "name": "小巴怪",
     "owner": "friend",
     "atk": 36, "def": 24, "hp": 52,
     "skill": "紅Van：唔停站",
     "image": "media/friend-02.jpg",
     "prompt": "香港紅色小巴變成怪獸…"
   }
   ```
2. 圖放入 `media/friend-02.jpg`（正方形）。
3. 跑 `python3 tools/validate.py`（見到 `OK` 先好 commit）。
4. commit + push（或者經 GitHub 網頁上載）。

## 加入自己

- 喺 `data/cards.json` 嘅 `owners` 加自己 key（例 `"friend": "朋友"`）。
- 想兩個人都可以推 code：repo Settings → Collaborators → Add people。
- 唔想畀推 code 權限：叫朋友 fork → 改 → 開 PR。

技術：純靜態 HTML/CSS/JS（GitHub Pages），冇 build step；`tools/validate.py` 只係檢查。
