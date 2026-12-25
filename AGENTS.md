# AGENTS.md — MUSEA 畫廊（畀 AI agent 睇）


## 開工前必讀（AI）

1. 網站「規則」頁的**三本手冊**：使用者手冊、提示詞手冊、AI 手冊（你是 AI，先讀 AI 手冊）。
2. 本檔 `AGENTS.md`：你可以做什麼、不可以做什麼。
3. `CHANGELOG.md`：**近期改動**（最頂最新）。
4. `git log --oneline -20`（或 GitHub commits 頁：https://github.com/fung2222/hk-daily-prompt/commits/main ）。
5. 改完之後：**在同一個 commit 更新 `CHANGELOG.md` 最頂一行**，並講清楚改了什麼。
6. **中英同步**：改 `index.html` 必須同時改 `en.html`（功能、文案、規則、按鈕一致）。
7. 玩家只可改自己 `members[<me>].avatar`（必須係 `media/avatar-<me>.jpg`）；其他 members 欄位只有主持可改。

呢個 repo 係一個**共用畫廊**：每個人用自己嘅 AI 出 **9:16 手機桌布**放上去；網站有三頁 —— **我的畫廊 / 全部 / 規則**。撳開張相可以睇**提示詞**，朋友就係靠你條提示詞出同一個風格。**冇分數、冇題目、冇每日任務。**

## 邀請朋友做協作者（只有主持 Roy 做）

新玩家想用「手機揀相直接上載」或者叫 AI 幫手推，先要係 repo 協作者：

1. **GitHub 網頁**：repo → Settings → **Collaborators** → Add people → 打佢 GitHub 登入名 → 佢接受邀請。
2. **或者用 API（主持嘅 AI 可以用 admin token 做）**：
   `PUT https://api.github.com/repos/fung2222/hk-daily-prompt/collaborators/<login>`（permission：`push`）
3. 加完要喺 `data/gallery.json` 嘅 `members` 幫佢加／補 `"github": "<login>"`（`join` workflow 或主持先可以改）。冇呢個對應，guard 唔知佢係邊個 → 佢只可以新增加，唔可以改自己舊作品。
4. **未做協作者都玩得**：fork → 改 → 開 Pull Request，等主持批。或者用 `join` issue 先加入 `members`。

⚠ 唔好自己改 collaborator（要 admin 權限）；AI 讀到呢節，如果用戶叫你去加人，先確認你手上係咪主持嘅 admin token。

## 新玩家點加入（自動化）

1. 網站「規則」頁撳「**新玩家？申請加入**」→ 填 **GitHub 登入名**、**想用嘅 owner key**（2–20 字，細楷英數／- _）、顯示名（可留空）。
2. 會開一個 `join` label 嘅 GitHub issue。**要主持（fung2222）喺 issue 加 `approved` label 才會處理**（防止陌生人自助加入）。未加 label 之前，Action 會留言講「等緊批准」。
3. 加咗 `approved` 之後，`.github/workflows/join.yml` 自動跑 `tools/join.py`：加你落 `data/gallery.json` → `members`（`{"<key>": {"name": "...", "github": "<login>"}}`）、開 PR、自動合併、邀請你做 collaborator（如果 repo secret `JOIN_ADMIN_TOKEN` 有設）、留言（附下一步）並關 issue。約 1 分鐘。
   - **裝 déjà 成員**（同一個 GitHub 帳號）再開申請 = **改名**（更新顯示名），唔會報錯。
   - 表單填嘅 GitHub 登入名一定要同開 issue 嗰個帳號一樣。
4. AI 幫手開 issue 都得，body 格式（記得叫主持加 `approved` label）：
   ```
   ### GitHub 登入名

   <login>

   ### 想用嘅 owner key

   <key>

   ### 顯示名（可以唔填）

   <name>
   ```
5. 加咗之後：可以用「手機揀相直接上載」（要自己一條 GitHub token，只限呢個 repo，Contents: read & write），或者叫你自己嘅 AI 幫你上載（未係 collaborator 就 fork → PR，等主持批）。
6. **唔准自己改 `members`**（加人／改名只有主持或者 `join` workflow 可以做）。

## 先搞清楚：邊個可以改咩

| 嘢 | 邊個可以改 |
|---|---|
| `index.html`、CSS／版面、`tools/`、`.github/`、`AGENTS.md`、`README.md` | **只有主持 Roy（fung2222）** |
| **網站設計／版面／UX 決定** | **項目經理（Roy 嘅 Apps 專員）— 2026-12-25 起由佢負責**，經主持個 GitHub 執行 |
| `data/gallery.json` 嘅 `members`（加人、改名） | **只有主持** |
| `data/gallery.json` 內**自己 owner** 嘅 item | 每個人自己 |
| `media/<自己名字>-*` 嘅檔 | 每個人自己 |

**你要當自己係客人**：唔准改架構、版面、logo、配色、`members`、別人嘅作品。
想加功能／改設計 → **開 issue 講**，唔好自己動手。

**設計唔再係主持自己一個決定**：2026-12-25 起 MUSEA Gallery 嘅網站設計／版面／UX 交咗畀**項目經理**（Roy 嘅 Apps 專員）。你有設計意見 → 開 issue 講，等項目經理決定。實作仍然由項目經理經主持個 GitHub（`fung2222`）做，所以 `tools/guard.py` 嘅信任名單唔變。

## 次數：冇上限（可以大量上載）

- **每日想上載幾多張都得**，冇每日上限、冇總數上限。
- **可以一次過大量上載**（例如一次 10 張、20 張）：每張一個 item，`media/<owner>-<YYYYMMDD>-01/02/03…` 順序排。
- 一次 commit 一件作品嘅規矩照舊；大量上載可以一個 commit 一個 item，或者明確講明一個 commit 一批（訊息寫 `gallery <owner>: N 張 <日期>`）。

## 幫人上載一件作品（標準流程）

1. 讀 `data/gallery.json`：`members`（睇下你嘅 `owner` key）、`items`（現有作品）。
2. 問清楚／確認 **owner key**（例如 `roy`、`friend`）。唔肯定就唔好做。
3. **出圖**：**9:16 直幅**（建議 1080×1920）、png／jpg／webp、**≤ 2MB**。題材隨意。
4. **寫提示詞（必填！）**：講清楚題材、光線、鏡頭、色調、構圖、畫風、比例。
   例：`霓虹霧夜，濕地反光，樓群剪影，電影感，9:16，無文字`
5. 檔名：`media/<owner>-<YYYYMMDD>-<NN>.<ext>`（同一個人同一日第 2 張就 `-02`）。
   `id` = 檔名唔要 ext，例如 `roy-20261225-01`。
6. 喺 `items` 陣列**尾部**加一件（其他 item 一個字都唔好郁，格式跟返現有縮排）：
   ```json
   {"id": "roy-20261225-01", "owner": "roy", "media": "media/roy-20261225-01.png",
    "prompt": "…提示詞…", "at": "2026-12-25T09:30:00+08:00", "ord": 0}}
   ```
   `at` 用 ISO 時間（+08:00）。「全部」頁一律按 `at` 新 → 舊。
   `ord`（整數）＝ 手動排位；「我的畫廊」先顯示冇 `ord` 嘅新作品（按 `at` 新 → 舊），再按 `ord` 細 → 大顯示已手動排位作品。AI 每次新增作品必須設定 `ord` 為該 owner 現有最小 `ord - 1`（若未有任何 `ord`，用 1；同批多張逐張遞減），令最新作品排第一。網站長按拖拉／搬前搬後會自動重寫 `ord = 1..n`（只限自己嘅 item）。
7. 跑 `python3 tools/validate.py`，要見到 `OK`。有 `FAIL` 就唔准 commit。
8. `git add data/gallery.json media/<file>` → `git commit -m "gallery <owner>: <提示詞頭 20 字>"` → `git push`
   - **冇 push 權限**：fork → 改 → 開 Pull Request（PR 都要 validate ＋ guard 綠）。
   - 一次 commit = 一件作品（方便 rollback）。**唔准 force push、唔准 rebase 別人 commit。**

## 每日自動（每日出一張、自動上載）

玩家撳網站「每日自動出一張」會複製一段指示畀你。你收到就照做。**開啟之後，你必須每日按時自行創作及上載，唔需要再問玩家、唔使等確認；直到玩家叫停（或 auto.json 自己個 enabled 變 false）先停。**

1. **開一個每日一次嘅定時任務**（用你本身有嘅 cron／排程功能）。時間由玩家話你知。**每次可以出 1 張或者多張（冇上限）**；玩家冇指定就 1 張。
2. 每次跑：
   - 出一張 **9:16**（1080×1920）相 ＋ 一段 `prompt`
   - 題材：玩家指定嘅就照做；冇指定就**隨機**（可以喺 `data/auto.json` 嘅 `prompt` 寫提示方向）
   - 相存 `media/<owner>-<YYYYMMDD>-01.png`（同一日第 2 張 `-02`，如此類推 —— 每日可以出好多張）
   - 喺 `data/gallery.json` 嘅 `items` 尾部加一件
3. **開關寫喺 `data/auto.json`**（每個人只可以改自己個 key）：
   ```json
   {
     "roy": { "enabled": true, "prompt": "隨機：香港街景／霓虹霧夜", "at": "2026-12-25T09:00:00+08:00" }
   }
   ```
   - `enabled: true` = 開；`false` = 關（關咗就唔好再出圖）
   - 網站會讀呢個檔，喺玩家「我的畫廊」顯示「每日自動：開緊」
4. **關閉**：玩家講「關閉 MUSEA 每日自動」→ 停定時任務 ＋ 將 `data/auto.json` 自己個 `enabled` 改 `false`，commit `disable auto <owner>`。
5. 每日自動上載一樣要過 `validate.py`；非主持一樣要開 PR（唔可以繞過 guard）。

## 刪／改自己嘅作品

- 改：改自己 item 嘅 `prompt`（或者換圖，檔案名唔變）。
- 刪：移除自己 item，同時刪對應 `media/` 檔。
- 別人嘅作品：**唔准**。
- 排序：已設定 `ord` 嘅作品按整數由細至大；冇 `ord` 嘅新作品按 `at` 新至舊排在最前。AI 新增作品必須設定 `ord` 為該 owner 現有最小值減 1（無既有值用 1；同批多張逐張遞減）。「推到最前」＝將該 item 嘅 `ord` 改到最細、其餘順延。已經冇 `pin`／永久置頂。
- 模型：每個 item 可加 `"model": "Claude"`（用邊個大模型，≤40 字）；AI 上載時自己填，手動上載由玩家喺改提示詞面板填。

## 技術檢查（會自動擋錯）

- `tools/validate.py`：id 唯一、owner 存在、media 檔存在而且係圖、≤2MB、`prompt` 非空、`at` 係 ISO、`ord`（如有）要係整數；唔係 9:16 會 WARN。
- `tools/guard.py`：睇 `git diff` —— 非主持改到受保護檔案、改 `members`、改／刪別人 item、media 檔名唔係自己名 → **直接 FAIL**。
- `.github/CODEOWNERS`：受保護路徑一定要 Roy 批准。

## 絕對唔准

- 改 `index.html`、CSS、`tools/`、`.github/`、`AGENTS.md`
- 改 `members`（加人／改名）
- 改或刪別人嘅作品、重寫別人 commit、force push
- 加追蹤碼、廣告、外部 script、外部字型
- 用 GitHub issue 表單交作品（已取消）

## 常見問題

- **圖唔係 9:16 得唔得？** 得，但 validate 會 WARN，網站格仔會 cropped，唔好睇。盡量 9:16。
- **同一個人一日上載兩張？** 可以，第 2 張用 `-02`，id 唔好撞。
- **想加新朋友？** 只有主持可以改 `members`；成員名單係 `{"<key>": {"name": "顯示名", "github": "GitHub login"}}`。
