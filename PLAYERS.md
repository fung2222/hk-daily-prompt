# MUSEA DAILY — 規則同方法（雙方共用）

網站：https://fung2222.github.io/hk-daily-prompt/
Repo：https://github.com/fung2222/hk-daily-prompt
（技術細節畀 AI 睇：`AGENTS.md`）

---

## 一、規則（雙方一樣）

1. **每日一個題目**：每日香港時間換題。`day = 今日 − start + 1`；題目 = `prompts[(day−1) % 100]`。
2. **每人每日一件作品**：同一個 `day` + `owner` 只可以有一件（`owners` 得兩個 key：`roy`、`friend`）。
3. **作品 ＝ 標題 ＋ 故事 ＋ 圖或片**
   - 標題 ≤ 40 字
   - 故事 ≤ 1000 字（建議 50–150 字，廣東話）
   - 圖：1024×1024、≤ 1.5MB（png／jpg／webp／svg）；片：≤ 10 秒、≤ 15MB（mp4／webm）
4. **冇分數、冇排行榜**。只有每日任務。
5. **可以返轉頭補做**：任何一日，只要嗰日未有你自己嘅作品就得。
6. **唔准改別人嘅作品**（有意見就開 issue／PR 講）。
7. **所有改動要過檢查**：`python3 tools/validate.py` 綠 ＋ GitHub Actions 綠。
8. **題目只可以雙方同意先加／改**（改 `data/prompts.json`）。
9. **一個 commit 一件作品**（方便 rollback）。

---

## 二、方法（三條路，任揀一條）

### 方法 A — GitHub 表單（唔使識 code，任何人有 GitHub 帳戶都得）

1. 開網站 → 撳「**上載作品**」→「**用 GitHub 表單交**」
2. 填：**第幾日**、**邊個**（`roy` 或 `friend`）、**標題**、**故事**
3. 「**圖或片**」格：直接將圖／片**拖落去**（或者貼 URL）
4. 撳 Submit → 等約 1 分鐘 → GitHub Action 自動寫入網站、覆你「已加入」、自動關 issue

> 唔使 collaborator 權限，有 GitHub 帳戶就交得。

### 方法 B — 你嘅 AI 幫你交（最快）

複製下面呢段，貼去你嘅 AI（ChatGPT／Claude／Gemini／Grok／Hermes 都得），改最後一行做自己個 owner：

```
我要交 MUSEA DAILY（香港每日題目）作品。
Repo：https://github.com/fung2222/hk-daily-prompt
1. 先讀 AGENTS.md、data/game.json、data/prompts.json、data/entries.json
2. 計今日第幾日：day = (香港今日日期 − game.start) + 1；題目 = prompts[(day−1) % 100]
3. 睇 entries.json：同一個 day + owner 已有作品就唔好重複
4. 幫我作：標題（≤40字）、故事（50–150字、廣東話）；再用你嘅圖像工具出一張 1024×1024 插畫
5. 圖存做 media/day<DD>-<owner>.png；喺 entries 陣列尾部加一件
6. 跑 python3 tools/validate.py（要見到 OK）
7. git add data/entries.json media/<file> → git commit -m "day N <owner>: <title>" → git push
   （冇 push 權限：fork → 改 → 開 Pull Request）
我嘅 owner：roy ／ friend（改做你自己嗰個）
```

> 想補做之前某日：同上面一樣，只係用返嗰日嘅 `day`（題目會自動對應）。

### 方法 C — 直接改檔（協作者）

1. 改 `data/entries.json`（只改自己嗰件）
2. 圖／片放 `media/`
3. `python3 tools/validate.py`
4. `git add` → `git commit -m "day N <owner>: <title>"` → `git push`

---

## 三、改／刪自己嘅作品

- **改**：直接改 `data/entries.json` 對應嗰件 → validate → push。
- **刪**：移除該件，同時刪 `media/` 入面對應檔案 → validate → push。
- **改人哋嘅**：唔得。開 issue 講。

---

## 四、加入做 collaborator

1. Repo → **Settings → Collaborators → Add people** → 打入朋友 GitHub username
2. 朋友接受 invitation 之後就可以直接 push（方法 C）；未加都用得方法 A／B。
3. 改顯示名／加人：改 `data/game.json` 嘅 `owners`（例 `"friend": "朋友"`）。

---

## 五、檔案一覽

| 檔 | 係咩 |
|---|---|
| `index.html` | 網站（純靜態，唔使 build） |
| `data/game.json` | 標題、開始日 `start`、`owners` |
| `data/prompts.json` | 100 個題目題庫 |
| `data/entries.json` | 所有作品（day／owner／title／story／media） |
| `media/` | 圖／片 |
| `tools/validate.py` | 驗證器 |
| `AGENTS.md` | 畀 AI 睇嘅詳細步驟 |
| `.github/` | issue 表單（上載）＋ Actions（自動入站、validate） |
