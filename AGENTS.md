# AGENTS.md — MUSEA 畫廊（畀 AI agent 睇）


## 開工前必讀（AI）

1. 網站「規則」頁的**AI 手冊**；只有處理使用者操作／畫廊規則時才讀使用者手冊，只有修改提示詞生成規則時才讀提示詞手冊。
2. 本檔 `AGENTS.md`：你可以做什麼、不可以做什麼。
3. `CHANGELOG.md`：**近期改動**（只需先讀最頂 20–30 行；需要追溯才向下讀）。
4. `git log --oneline -20`（或 GitHub commits 頁：https://github.com/fung2222/musea-gallery/commits/main ）。
5. 改完之後：**在同一個 commit 更新 `CHANGELOG.md` 最頂一行**，並講清楚改了什麼。
6. **中英同步**：改 `index.html` 必須同時改 `en.html`（功能、文案、規則、按鈕一致）。
7. 玩家只可改自己 `members[<me>].avatar`（必須係 `media/avatar-<me>.jpg`）；新增會員只可由主持或受限 join workflow 處理，玩家不可自行修改會員資料。

呢個 repo 係一個**共用畫廊**：每個人用自己嘅 AI 出 **9:16 手機桌布**放上去；網站有三頁 —— **我的畫廊 / 全部 / 規則**。撳開張相可以睇**提示詞**，朋友就係靠你條提示詞出同一個風格。**冇分數、冇挑戰或闖關；「每日自動」是選用的 AI 排程功能，不是網站任務。**

## 新朋友點加入

**主要流程（2026-12-26 起）：** 新朋友喺網站撳「新使用者？申請加入」→ GitHub OAuth 登入（scope `read:user`，唔使 Token）→ Worker 用 GitHub numeric ID 自動喺 D1 建立會員（owner_key 由 GitHub login slug 產生）→ 即刻可以上載。只需要 GitHub 帳號，唔使等主持批准。

以下係 **repo 層面嘅加入途徑**（`join.yml`＋Issue Form，保留作備用／主持維護；同 D1 自動會員係兩條並存流程）：

1. 網站「規則」頁撳「新使用者？申請加入」，會開啟 GitHub Issue Form。
2. 朋友只需要用自己的 GitHub 帳號登入並提交；**不需要安裝 GitHub 手機 App**，瀏覽器登入已經可以。表格只提供一個可選的顯示名稱。
3. 系統直接使用 Issue 作者的 GitHub login 作身份，不接受申請人自行填寫的 login；owner key 由 `tools/join.py` 自動產生，並處理長帳號及重複 key。
4. `.github/workflows/join.yml` 在符合標題的 Issue 開啟／重新開啟時自動執行：檢查作者、重複會員、顯示名稱及資料格式；執行 join／guard 回歸測試、Inline JS 檢查及 `tools/validate.py`；只新增一筆 `members` 記錄，建立 PR 並合併。
5. **不再需要 `join`／`approved` label，也不需要主持逐個批准。** 同一 GitHub 帳號重複申請只會收到「已經是會員」通知，不會改名或覆蓋原有資料。
6. 加入會員不等於取得 Repository 寫入權限。**不會自動邀請任何人做 collaborator，也不會自動授予 `push`。** 普通會員的上載通道已經上線：喺網站用 GitHub 登入（OAuth，scope 只 read:user），經 Cloudflare Worker API 上載／改／刪自己作品；**任何人（包括 AI）都不得要求會員提供 GitHub Token 或 PAT**。
7. 非法申請會留言並關閉，修正後可重新開啟；技術失敗會保留 Issue，由每 5 分鐘 scheduled sweep 重試。不要叫朋友反覆建立大量 Issue。主持應先查看對應 GitHub Actions run。

## 加入程序安全界線

- `ISSUE_AUTHOR` 是唯一身份來源；不使用 Issue body 自行填寫的 GitHub login。
- Join workflow 只可新增一個新會員記錄；不可修改既有會員、作品、其他 gallery 欄位或任何其他檔案。
- `github-actions[bot]` 在 `tools/guard.py` 不再享有全域信任；只可通過「單一新會員加入」專用檢查。
- 加入任務完成本地 join tests、guard tests、Inline JS check 及全畫廊 validate 後才建立 PR。
- `JOIN_ADMIN_TOKEN` 不再由加入程序使用；不要重新加入自動 collaborator 邀請功能。

## 先搞清楚：邊個可以改咩

| 嘢 | 邊個可以改 |
|---|---|
| `index.html`、CSS／版面、`tools/`、`.github/`、`AGENTS.md`、`README.md` | **只有主持 Roy（fung2222）** |
| **網站設計／版面／UX 決定** | **項目經理（Roy 嘅 Apps 專員）— 2026-12-25 起由佢負責**，經主持個 GitHub 執行 |
| `data/gallery.json` 嘅 `members`（加人） | **主持或受限 join workflow**；玩家不可自行修改會員資料 |
| `data/gallery.json` 內**自己 owner** 嘅 item | 每個人自己 |
| `media/<自己名字>-*` 嘅檔 | 每個人自己 |

**你要當自己係客人**：唔准改架構、版面、logo、配色、`members`、別人嘅作品。
想加功能／改設計 → **開 issue 講**，唔好自己動手。

**設計唔再係主持自己一個決定**：2026-12-25 起 MUSEA Gallery 嘅網站設計／版面／UX 交咗畀**項目經理**（Roy 嘅 Apps 專員）。你有設計意見 → 開 issue 講，等項目經理決定。實作仍然由項目經理經主持個 GitHub（`fung2222`）做，所以 `tools/guard.py` 嘅信任名單唔變。

## 網站架構（2026-12-26 起）

- 網站：`https://musea-gallery.musea-gallery.workers.dev/`（Cloudflare Workers Static Assets，由 repo 根目錄提供 `index.html`／`en.html`／`media/`／`data/`）。舊 `https://fung2222.github.io/musea-gallery/` 會自動轉址。
- 後台 API：`https://musea-gallery-api.musea-gallery.workers.dev`（同一個 Cloudflare 帳戶）。D1 存 members／items／oauth_states；KV 存圖片 bytes（`ARTWORKS` binding；`OAUTH_KV` 係已停用嘅舊 binding；唔用 R2，因為要綁信用卡）。migrations 喺 `cloudflare/worker/migrations/`。
- 會員登入：GitHub OAuth（`read:user`）→ 12 小時 HMAC session token（存 sessionStorage）；API 用 D1 `github_id` 核對身份；改／刪／排序別人的作品 → 403。
- 上載限制：JPEG ≤2MB、長寬比接近 9:16（±0.06）、最少 300×500、prompt ≤2000 字、每會員每日最多 20 件、頭像 256×256 JPEG ≤512KB。
- 主持／AI 經 repo 加 `data/gallery.json` item＋`media/` 圖 → API 每次讀 `/api/gallery` 會 `syncStaticGallery()` 自動匯入（只新增、唔覆蓋 D1 已有修改）。
- `cloudflare/`、`data/backend.json` 已受 `tools/guard.py` 保護（只有主持可以改）。

## 幫自己上載作品（主持／授權 AI agent 經 repo；普通會員用網站登入上載）

1. 讀取 `data/gallery.json`：確認自己的 `owner` key 已存在於 `members`，並讀取該 owner 現有作品及最小 `ord`。
2. 未加入 `members` 或身份不確定：停止上載，先按自助加入流程申請，並等系統確認會員資料已合併；不可冒認或自行修改 `members`。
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
7. 呢個 repo 直接 commit 流程只適用於主持（或主持授權、具寫入權嘅 AI agent）。普通會員唔需要 Token：佢哋喺網站用 GitHub 登入後經 Cloudflare Worker API 上載。不得要求使用者提供 Token；只可回報實際完成嘅步驟，不可虛報。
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
