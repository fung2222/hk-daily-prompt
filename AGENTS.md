# AGENTS.md — MUSEA 畫廊（畀 AI agent 睇）


## 開工前必讀（AI）

1. 網站「規則」頁的**AI 手冊**；只有處理使用者操作／畫廊規則時才讀使用者手冊，只有修改提示詞生成規則時才讀提示詞手冊。
2. 本檔 `AGENTS.md`：你可以做什麼、不可以做什麼。
3. `CHANGELOG.md`：**近期改動**（只需先讀最頂 20–30 行；需要追溯才向下讀）。
4. `git log --oneline -20`（或 GitHub commits 頁：https://github.com/fung2222/hk-daily-prompt/commits/main ）。
5. 改完之後：**在同一個 commit 更新 `CHANGELOG.md` 最頂一行**，並講清楚改了什麼。
6. **中英同步**：改 `index.html` 必須同時改 `en.html`（功能、文案、規則、按鈕一致）。
7. 玩家只可改自己 `members[<me>].avatar`（必須係 `media/avatar-<me>.jpg`）；其他 members 欄位只有主持可改。

呢個 repo 係一個**共用畫廊**：每個人用自己嘅 AI 出 **9:16 手機桌布**放上去；網站有三頁 —— **我的畫廊 / 全部 / 規則**。撳開張相可以睇**提示詞**，朋友就係靠你條提示詞出同一個風格。**冇分數、冇挑戰或闖關；「每日自動」是選用的 AI 排程功能，不是網站任務。**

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

## 幫自己上載作品（標準流程）

1. 讀取 `data/gallery.json`：確認自己的 `owner` key 已存在於 `members`，並讀取該 owner 現有作品及最小 `ord`。
2. 未加入 `members` 或身份不確定：停止上載，先按加入流程申請並等待主持批准；不可冒認或自行修改 `members`。
3. AI 新作品統一輸出 **9:16 JPG**（建議 1080×1920、≤2MB），檔名 `media/<owner>-<YYYYMMDD>-<NN>.jpg`；同一日多張使用 `-01`、`-02`、`-03`。
4. 每件作品寫完整 `prompt`（題材、光線、鏡頭、色調、構圖、畫風、比例），並填寫實際使用的 `model`（≤40 字，不可猜測）。
5. 在 `data/gallery.json` 的 `items` 陣列尾部新增一件，欄位格式如下（每件作品一個物件）：
   ```json
   {
     "id": "roy-20261225-01",
     "owner": "roy",
     "media": "media/roy-20261225-01.jpg",
     "prompt": "完整提示詞",
     "model": "實際使用的模型名稱",
     "at": "2026-12-25T09:30:00+08:00",
     "ord": 1
   }
   ```
   `at` 必須是 ISO 時間並帶 `+08:00`。AI 每次新增作品必須設定 `ord` 為該 owner 現有最小值減 1；如沒有任何 `ord`，首件用 `1`；同批多張逐張遞減，令新作品排在「我的畫廊」最前。不要改動其他人的 item。
6. 執行 `python3 tools/validate.py`，必須見到 `OK`。有 `FAIL` 不可提交。
7. 有 repo 寫入權限才可 commit + push；沒有權限就 fork → 開 PR，並等主持批准。只可回報實際完成的步驟，不可虛報。
8. 一般一個 commit 一件作品；如使用者明確要求批量上載，可一個 commit 包含多件，但 commit message 必須清楚列出數量。**不可 force push 或 rebase 別人的 commit。**

## 每日自動（選用，使用 AI 自己的排程）

每日自動不是 MUSEA 伺服器功能，而是 AI 自己的持續排程功能。使用者分享「每日自動」指示後：

1. 先確認你是否真的支援可持續執行的每日排程，以及能否讀取 repo、生成圖片和完成 GitHub 上載。**不支援就要明確告知，不可聲稱已開啟或承諾日後會執行。**
2. 只有成功建立每日排程後，才可回報已開啟。時間及每日張數依使用者指示；未指定數量時預設 1 張。
3. 每次執行按標準上載流程建立 JPG 作品，必須填寫 `prompt`、實際 `model`、ISO `at` 及符合排序規則的 `ord`。
4. `data/auto.json` 只可修改自己的 owner key，保留其他使用者設定。格式例子：
   ```json
   {
     "roy": {
       "enabled": true,
       "prompt": "題材／創作方向",
       "at": "2026-12-25T09:00:00+08:00",
       "last": "2026-12-25T09:30:00+08:00"
     }
   }
   ```
   `at` 是設定更新時間；`last` 只在成功上載後更新，失敗不得更新。
5. 使用者要求停止時，停止自己的排程並將自己的 `enabled` 設為 `false`，驗證後提交。不得更改其他 owner 的設定。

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
