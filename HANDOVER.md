# HANDOVER.md — MUSEA Gallery 交接報告（畀接手嘅 AI 睇）


> **接手 AI 必讀（2026-12-26）：** 本文件保留歷史技術紀錄。最新安全審核、可信任 CI、作品媒體所有權、手機上載限制、未完成設定及驗收清單，一律以 [權威交接文件第 19 節](docs/MUSEA-GALLERY-HANDOVER-2026-12-25.md#19-安全審核修正及目前交接狀態2026-12-26) 為準；視覺規範見 [MUSEA Design System](docs/MUSEA-DESIGN-SYSTEM.md)。如舊段落與第 19 節有衝突，以第 19 節為準。

> 最後更新：2026-12-26（Cloudflare 後台上線、網站搬獨立網域、GPT 審核修正已合併）
> 目標：任何人（同佢嘅 AI）接手改呢個 project，讀完呢份就知成個系統點運作、邊度唔可以掂、點樣測試。


> ⚠️ **歷史章節警告（2026-12-26）**：以下第 1–18 節保留舊版設計紀錄。任何提到「GitHub Token／PAT 存 localStorage」、「GitHub Contents API 直接寫 repo」、「`approved` label 流程」、「GitHub Pages 上載」、「Static GitHub Pages 冇後台」、「每日上載無限制」嘅內容**全部已過時，不可照做**。現行架構（Cloudflare Worker API＋D1＋KV、GitHub OAuth 登入、獨立 Cloudflare 網域）一律睇 `docs/MUSEA-GALLERY-HANDOVER-2026-12-25.md` 第 19 節（19.1–19.18）。
---

## 1. 一句講清

**MUSEA Gallery** is a shared AI artwork gallery for friends. Members create **9:16 phone wallpapers**, share the image and prompt, and let others explore or reuse the prompt as inspiration. 前端係靜態網頁（Cloudflare Workers Static Assets，repo 根目錄）；會員登入同上載經 Cloudflare Worker API（D1 + KV），**普通會員唔使 GitHub Token**。舊 GitHub Pages URL 自動轉址。

- 網站：https://musea-gallery.musea-gallery.workers.dev/ （舊 GitHub Pages 網址自動轉址）
- Repo：https://github.com/fung2222/musea-gallery
- 主持：**Roy（GitHub @fung2222）** — 唯一可以 push／改架構嘅身分
- **項目經理（2026-12-25 起）：Roy 嘅「Apps 專員」（Hermes profile `apps`）** — 網站設計／版面／UX 由佢決定同實作（用主持個 GitHub push，所以 `guard.py` 信任名單唔變）

---

## 2. 技術棧

| 項目 | 內容 |
|---|---|
| 前端 | 單一 `index.html`（HTML＋CSS＋原生 JS，無框架、無 build、無外部 CDN） |
| 部署 | 前端：Cloudflare Workers Static Assets（`cloudflare/site/`，`wrangler deploy`）；API：Worker `musea-gallery-api`（`cloudflare/worker/`）。GitHub Pages 只剩轉址 |
| 後台 | Cloudflare D1（members／items／oauth_states）＋ KV（`ARTWORKS` 圖片、`OAUTH_KV` 舊 state 未用）；GitHub OAuth 登入；secrets 只在 Worker |
| 資料 | `data/gallery.json`（作品＋成員）、`data/auto.json`（每日自動開關） |
| 相片 | `media/`（jpg／png／webp／svg，≤ 2MB） |
| 自動化 | GitHub Actions：`validate.yml`（驗證＋架構保護）、`join.yml`（申請加入） |
| 保護 | 規則集（ruleset）＋ `tools/guard.py` ＋ `.github/CODEOWNERS` ＋ repo secret |

---

## 3. 檔案地圖

```
index.html                     Chinese site (HTML/CSS/vanilla JS)
en.html                         English site (keep feature parity)
data/gallery.json              成員名單 + 全部作品（唯一資料來源）
data/auto.json                 每日自動開關（每人自己一個 key）
media/                         相片（檔名 <owner>-<YYYYMMDD>-<NN>.jpg）
media/favicon.svg, placeholder.svg   保留，唔好玩
AGENTS.md                      規則（畀 AI 睇嘅操作指示）
README.md                      簡介
HANDOVER.md                    呢份
tools/validate.py              資料驗證（ids、owner、檔案、大小、9:16、prompt 必填）
tools/guard.py                 架構保護（非主持改到受保護檔案 / 別人作品 → FAIL）
tools/join.py                  處理「申請加入」issue（解析 -> 改 members）
.github/workflows/validate.yml push/PR：跑 validate.py + guard.py
.github/workflows/join.yml     issues 事件：waiting（等批准留言）＋ join（真正加入）
.github/ISSUE_TEMPLATE/join.yml 申請加入表單
.github/CODEOWNERS             受保護路徑要 @fung2222 批
```

---

## 4. 資料格式

### `data/gallery.json`

```json
{
  "title": "MUSEA",
  "members": {
    "roy":    { "name": "Roy",  "github": "fung2222" },
    "friend": { "name": "朋友" }
  },
  "items": [
    {
      "id": "roy-20261225-01",
      "owner": "roy",
      "media": "media/roy-20261225-01.jpg",
      "prompt": "題材、光線、鏡頭、色調、畫風、9:16",
      "at": "2026-12-25T09:30:00+08:00"
    }
  ]
}
```

規則：
- `id`：`<owner>-<YYYYMMDD>-<NN>`，全球唯一，只可以用英數 `- _ .`
- `owner`：一定要喺 `members`
- `media`：一定要 `media/` 之下、檔案存在、係圖、**≤ 2MB**；建議 **9:16**（唔係 9:16 只會 WARN）
- `prompt`：**必填**（朋友係靠佢抄風格）
- `at`：ISO 時間（`+08:00`）。「全部」頁一律按 `at` 新 → 舊
- `ord`（可選，整數）：**手動排位**，「我的畫廊」優先跟 `ord` 細 → 大，冇 `ord` 就 fallback `at` 新 → 舊；網站長按拖拉／搬前搬後會將自己全部 item 重寫 `ord = 1..n`
- 同一個人一日可以上載好多張（`-01`、`-02`、`-03`…），**冇次數上限**

### `data/auto.json`

```json
{ "roy": { "enabled": true, "prompt": "隨機：香港街景／霓虹霧夜", "at": "2026-12-25T09:00:00+08:00" } }
```

`enabled: true/false` = 每日自動開關；網站會喺「我的畫廊」顯示「每日自動：開緊」。

---

## 5. 前端 `index.html` 結構

### HTML 段落
- `header`：logo ＋「我的檔案」掣（`#btnProfile`）
- `main` 入面四個 section：
  - `#v-mine` 我的畫廊（上載作品 / 每日自動出圖 / 關閉每日自動 / 自己嘅 3 欄格）
  - `#v-all` 全部（成員名單 `#membersLine` ＋全部作品 3 欄格）
  - `#v-rules` 規則（頂：兩張大卡「一鍵加入」「申請加入」＋規則文字）
  - （冇另一頁：作者畫廊係**彈窗**）
- `nav` 底部三個掣：`我的畫廊 / 全部 / 規則`
- 彈窗（`<dialog>`）：
  - `#viewer` 放大睇（大圖、作者、日期、提示詞、複製、上一張／下一張）
  - `#upDlg` upload dialog (AI-assisted upload / phone image upload / prompt builder)
  - `#authorDlg` 作者畫廊（3 欄、向下無限、撳相放大）
  - `#profDlg` 我的檔案、`#whoDlg` 揀你係邊個、`#joinDlg` 一鍵加入、`#applyDlg` 申請加入、`#copyDlg` 複製唔到時嘅文字窗
- `#toast` 提示條

### CSS 重點
- 深色金調：`--bg:#171513 --fg:#f4f3f1 --mut:#9a9079 --line:#3a352c --card:#211e1a --acc:#baa16f --acc2:#e8c571`
- **`dialog:not([open]){display:none}` 一定要有**（因為 `dialog[open]` 用 `display:flex`；冇呢句三個舊式彈窗會永遠顯示）— 呢個係踩過嘅大坑
- `body.modal-open / modal-fallback`：舊 iOS 冇 `showModal` 時嘅備用彈窗
- 畫廊格：`.grid{grid-template-columns:repeat(3,1fr);gap:2px}`、`.cell{aspect-ratio:9/16}`、`.au{pointer-events:none}`（作者名唔可撳，撳相任何位置都係開相）

### JS 主要函數（全部喺一個 IIFE 入面）
| 函數 | 做咩 |
|---|---|
| `loadGallery()` | `fetch("data/gallery.json?t="+Date.now())`（加 timestamp 破 CDN 快取）→ `G` → `renderAll()` |
| `paintMembers()` | 全部頁頂顯示「而家玩緊：A、B」 |
| `sortedItems()` | 按 `at` 新 → 舊（「全部」頁、viewer 上一張／下一張） |
| `mineItems()` | 自己嘅相：`ord` 細 → 大，冇 `ord` fallback `at` |
| `saveGalleryEdit(mutate,msg,extra)` | 改 `gallery.json` 嘅通用入口：直接 commit main；403/409/422 → `edit/<owner>-<ts>` branch ＋ PR |
| `saveOrder(ids)` / `savePrompt(it,txt)` / `delOwn(it)` | 排位／改提示詞／刪除（刪除會順手刪 `media` 檔） |
| `bindMineDrag()` / `startDrag()` / `endDrag()` | 長按 380ms 起 drag；`body.dnd` 期間 cell 唔收 pointer 事件；放手比對 `data-id` 次序有變才 commit |
| `needToken()` | 冇 `musea.token` 就 toast 提醒（改／刪／排位都要 token） |
| `cellEl(item, list)` | 產生一張格（相掣＋作者標籤） |
| `fill(gridId, emptyId, items, emptyHtml)` | 填 3 欄格 or 顯示空狀態 |
| `renderAll()` / `renderMine()` | 重畫全部／自己 |
| `openViewer(item, list)` / `paintViewer()` | 放大睇（**`dlgOpen`，唔會閂下面嘅窗**） |
| `goAuthor(owner)` | 自己 → 轉去我的畫廊；其他人 → `#authorDlg` 彈窗 |
| `renderAuthor(owner)` / `authorAppend()` | 作者畫廊，每次 30 張，捲到底再加 |
| `openDlg(sel)` / `dlgClose(el)` / `closeOtherDialogs(keep)` | 彈窗開關（保證同一時間一個；`#copyDlg` 例外可以疊） |
| `askWho()` / `setMe(owner)` | 揀身份（`localStorage: musea.owner`） |
| `paintProfile()` | 我的檔案彈窗內容 |
| `shareOrCopy(txt,msg)` | `navigator.share` → 失敗／冇 → `copyText` |
| `copyText(txt,msg)` / `fallbackCopy()` / `showCopyFallback()` | 複製；失敗就開 `#copyDlg` 顯示文字畀你自己揀 |
| `aiPromptText()` / `joinText()` / `autoOnText()` / `autoOffText()` | 四段可以複製畀 AI 嘅指示 |
| `showPick()` / `showForm()` / `compressImage()` / `doUpload()` | 手機揀相上載：裁 9:16 → 1080×1920 JPEG →≤2MB → GitHub Contents API 寫入 |
| `applyBody()/applyUrl()` | 申請加入：砌 GitHub issue URL（label=join） |
| `gh()/ghFile()/ghPut()` | GitHub REST 呼叫（用 `localStorage: musea.token`） |

### localStorage
- `musea.owner`：你係邊個（owner key）
- `musea.token`：你嘅 GitHub 鑰匙（手機直接上載用）

---

## 6. 三條主要流程

### A. 手機揀相直接上載（要用戶自己一條 GitHub token）
1. 「我的畫廊」→「上載作品」→「手機揀相直接上載」
2. 揀相 → `compressImage()` 自動裁 9:16、1080×1920、JPEG、≤2MB
3. 填提示詞（必填）＋（第一次）填 token（classic `repo` scope，或 fine-grained：呢個 repo、Contents R/W）
4. `doUpload()`：讀 `gallery.json` → 計新 `id` → `PUT media/<id>.jpg` → `PUT data/gallery.json`
   - 如果推唔到 main（例如未係協作者）→ 自動改為開 branch + PR
5. 成功即刻 push 入本地 `G.items` 並重畫（唔使等 Pages 更新）

### B. 叫 AI 上載（唔使 token）
上載窗「叫 AI 幫我上載」→ 複製 `aiPromptText()` → 貼去任何 AI → 佢跟 `AGENTS.md` 做（寫 item → validate → commit → push／PR）

### C. 申請加入（自動化）
1. 規則頁「新玩家？申請加入」→ 填 GitHub 登入名 / owner key / 顯示名 → 開 GitHub issue（`labels=join`，body 用 `### <標題>` 分段）
2. issue 開咗但未有 `approved` label → workflow `waiting` job 留言「等主持批准」
3. 主持喺 issue 加 **`approved`** label → `join` job：
   - `tools/join.py` 解析 body → 檢查登入名 == issue 作者 → 加 `members`（或改名）
   - `validate.py` → 開 branch → commit → PR → `gh pr merge --auto` → 自動合併
   - `JOIN_ADMIN_TOKEN` secret → 自動 invite 做 collaborator（只限新成員）
   - 留言「✅ 已加入 + owner key + 下一步」→ 關 issue
4. 新成員之後就可以用 A 或者 B

---

## 7. 保護（架構唔會亂）

1. **ruleset（id 30440220）**：main 要經 PR（0 個批准亦可合併）、禁 force push、禁刪 branch。`RepositoryRole 5（admin）` 可以繞過 → Roy 照舊直推；bot（Actions）都要開 PR。
   - ⚠ 冇咗「必須通過 status check」：因為 Actions 用 `GITHUB_TOKEN` 開嘅 PR 唔會自動跑 workflow（會變成要人手批准）。所以檢查照跑、紅就係紅，但唔阻止合併。
2. **`tools/guard.py`**（validate.yml 入面跑）：非主持（`fung2222` 或 `github-actions[bot]`）改到 `index.html`／`tools/`／`.github/`／`AGENTS.md`／`README.md`、改 `members`、改／刪別人 item、`media` 檔名唔係自己名、改別人 `data/auto.json` → **FAIL**
3. **`.github/CODEOWNERS`**：受保護路徑自動要求 Roy review
4. **repo secret `JOIN_ADMIN_TOKEN`**：join workflow 邀請 collaborator 用（Roy 嘅 classic token）。唔想用可以刪，join 就會跳過邀請
5. **workflow 權限設定**：`Settings → Actions → General` 已開「Allow GitHub Actions to create and approve pull requests」＆ `allow_auto_merge`

---

## 8. 常見改動指引

| 想做 | 改邊 |
|---|---|
| 加成員（唔經 issue） | 主持改 `data/gallery.json` → `members`（要帶 `github`） |
| 改規則文案 | `index.html` 的 `#v-rules` ＋ `AGENTS.md` |
| 改版面色／字 | `index.html` 開頭 `:root` 變數 |
| 加新欄位（例如 title） | `tools/validate.py` 加檢查 ＋ `index.html` 顯示 ＋ `AGENTS.md` 講明 |
| 改比例（例如 4:5） | `index.html`：CSS `aspect-ratio`、`compressImage()` 入面 `T`、canvas 尺寸；`tools/validate.py` 的 `TARGET` |
| 加「今日推薦」之類 | 只能改 `index.html` JS（主持先可以）＋ 記得 `AGENTS.md` 更新 |
| 支援其他 host（唔止 Roy） | 要改 `REPO` 常數、`--url`、ruleset 設定；建議唔好，除非開 fork |

改完一定要：
```bash
python3 tools/validate.py     # 要見到 OK
python3 tools/guard.py        # 要見到 guard OK
python3 -m http.server 8000   # 手機尺寸睇一次（Chrome DevTools 390×844）
```
測試完 push；Pages 1 分鐘後更新（前端 fetch 已加 `?t=` 破快取，但 HTML 本身有 10 分鐘 CDN 快取 → 睇新版要加 `?v=xxx`）。

---

## 9. 測試 checklist（改完行一次）

- [ ] 三個 tab 撳得、內容正確
- [ ] 「我的檔案」彈窗、揀人、換人
- [ ] 全部 → 撳相開 viewer（提示詞有、複製有 toast／fallback 窗、上／下一張、關窗）
- [ ] 撳作者名 → 別人的畫廊彈窗（3 欄、無限滾）；自己 → 轉我的畫廊
- [ ] 上載窗三條路（叫 AI／手機揀相／分享）
- [ ] 每日自動出圖／關閉（會開 copy fallback 窗，因為 headless 冇 clipboard）
- [ ] 規則頁兩張卡（一鍵加入／申請加入）
- [ ] 冇 JS error（headless 檢查 `window.__errs`）；可見圖 0 張爛圖；`scrollHeight == innerHeight`
- [ ] iOS 模擬（UA 改 iPhone）：`navigator.share` 路徑、dialog fallback（`delete HTMLDialogElement.prototype.showModal`）
- [ ] `validate.py` / `guard.py` OK

---

## 10. 已知限制同踩過嘅坑

1. **`dialog{display:flex}` 會令關閉咗嘅 dialog 顯示出嚟** → 一定要寫 `dialog:not([open]){display:none}`（踩過，成個版面爛）
2. **GitHub Pages CDN 10 分鐘快取** → 前端 fetch 一定加 `?t=Date.now()`；睇新 HTML 用 `?v=xxx`
3. **Actions 用 GITHUB_TOKEN 開嘅 PR 唔會跑 workflow**（等於要人手批准） → 所以冇 required status check
4. **`gh` 命令唔喺 git repo 入面會報 `not a git repository`** → 要加 `-R "${GITHUB_REPOSITORY}"`
5. **workflow `permissions`**：`contents: write`、`issues: write`、`pull-requests: write` 都要齊，否則開 PR 被拒
6. **ruleset 唔支持 GitHub Actions app 做 bypass**（個人 repo）→ 唯有用 admin role bypass；bot 要開 PR
7. **iPhone**：無痕模式 `localStorage.setItem` 會 throw（已 try/catch 並提示）；舊 iOS 冇 `showModal`（已 fallback）；HEIC 相可能讀唔到（已提示）；輸入框 <16px 會自動放大（已用 16px）
8. **複製**：headless／部分環境 copy 失敗 → 已 fallback 開文字窗顯示文字
9. **作者名唔可以喺格仔撳**（會誤觸）→ 只可以放大之後撳
10. **token 存 localStorage**：朋友自己手機、只限呢個 repo 嘅 fine-grained token 最安全
11. **每人每日無限張**，但 `gallery.json` 會一路變大（1000 張左右要考慮分頁）
12. **media 檔名一定要 `<owner>-…`**，否則 guard FAIL

---

## 11. 唔准／要問主持

- 唔准改 `index.html`、CSS、`tools/`、`.github/`、`AGENTS.md`、`members`（除非你係 Roy，或者 Roy 批准咗嘅 PR）
- 唔准改／刪別人作品
- 唔准加追蹤碼、廣告、外部 script／CDN
- 要加功能：開 issue 講，唔好自己落手

---

## 12. 重要歷史（commit 主題）

| Commit | 內容 |
|---|---|
| 900c9a1 | 由「怪獸卡」改成「香港每日題目」 |
| d4f9d16 | 改版：共用畫廊（我的畫廊／全部／規則）、9:16 三欄、viewer、作者畫廊、guard＋CODEOWNERS |
| 4194e41 | 手機揀相直接上載（GitHub Contents API）＋清走測試上載 |
| 84e5955 | 修彈窗重疊（同一時間一個 dialog）＋規則：不限次數 |
| 87fb513 | 上載表單 UI（預覽細、16px 輸入、成功面板、即刻顯示） |
| 3f2f1dc | 修 4 個掣冇綁定 ＋ iPhone 相容 |
| 7ad9f25 | 取消「換人」→「我的檔案」；作者畫廊改彈窗 |
| de762c0 | 格仔作者名唔可撳 |
| eb85698 | 規則頁「一鍵加入」大卡片 |
| 1824cce | 申請加入自動化（join.py / join.yml / ruleset） |
| 4bbfc84 | join 之後自動邀請 collaborator（JOIN_ADMIN_TOKEN） |
| 0c3dbb0 | approved label 關卡、改名機制、下一步留言、成員名單 |
| 1285e38 | gh -R 修正 |

---

## 13. 可以再做嘅嘢（未做）

- 畫廊搜尋／按作者篩選
- 提示詞「一鍵生成同款」（開 AI 對答）
- 成員名單做個人主頁（頭像、作品數）
- 圖片分頁／縮圖（人多之後）
- 用 Image CDN 或者 WebP 壓細
- 「已批准但唔想畀 collaborator」嘅選項

---

## 14. 我的畫廊：自己作品嘅操作（長按拖拉／改提示詞／刪除）

- **改提示詞**：viewer 底部 `#vown`（只有 `it.owner === me` 才顯示）→ `#vedit` → textarea ＋ 儲存（`savePrompt`）
- **刪除**：`#vdel` → 內嵌確認（唔用 `window.confirm`，某啲 webview 會阻）→ `delOwn()`：先 commit 刪 item，再 `DELETE /contents/media/...`（要 sha）；檔刪唔到都唔影響 item
- **搬位**：`#vleft` / `#vright`（viewer 內）或者**長按 380ms 拖拉**（`#mineGrid`）→ 一律 `saveOrder(ids)` 重寫自己全部 item 嘅 `ord = 1..n`
- 三樣都要 `musea.token`（`needToken()`）；非協作者 → `saveGalleryEdit` 自動改行 `edit/<owner>-<ts>` branch ＋ PR，UI 講「已交，等主持批」
- 拖拉細節（唔好亂改）：`body.dnd` 時 `.cell{pointer-events:none}`（否則 `elementFromPoint` 會撞到被拖格仔）；ghost 用 `position:fixed` ＋ `pointer-events:none`；`touchmove` 非 passive `preventDefault()` 防捲動；放手後 400ms 內 `window.__dragEnd` 令 `shot.onclick` 唔開相；邊緣 90px 自動捲動
- 排序規則：`mineItems()` 先 `ord` 後 `at`；`sortedItems()`（全部頁）永遠 `at` 新 → 舊

---

## 15. 角色分工（2026-12-25 起）

| 角色 | 邊個 | 可以改 | 負責 |
|---|---|---|---|
| 主持 | Roy（GitHub `fung2222`） | 全部（admin 可繞過 ruleset） | 最終決定、加 collaborator、`approved` label |
| **項目經理** | Roy 嘅 **Apps 專員**（Hermes profile `apps`，有自己 SOUL.md／skills／記憶） | 經 `fung2222` 身分改 `index.html`／`tools/`／`.github/`／文件 | **網站設計／版面／UX 決定同實作**、測試、上線驗收 |
| 玩家（朋友） | 其他 owner key | 自己 item＋`media/<owner>-*` | 上載作品、改自己提示詞／刪／排位 |

- 項目經理嘅操作手冊＝apps profile 嘅 `skills/development/musea-gallery-design/SKILL.md`；佢改嘢前要讀呢份 `HANDOVER.md` ＋ `AGENTS.md`。
- 設計意見／新功能：任何人開 GitHub issue 講，由項目經理決定做唔做。
- 保護機制（ruleset／`guard.py`／CODEOWNERS）**冇變**：只信任 `fung2222` 同 `github-actions[bot]`。


## 2026-12-25 hotfix — stray upload modal markup

The Chinese and English pages contained a second, obsolete upload-dialog fragment immediately after the new `#upDlg` had already closed. Because that fragment was ordinary document markup (not inside a dialog), it rendered at the bottom of the Rules page on mobile. Removed the complete orphaned fragment from both `index.html` and `en.html`, leaving only the current upload dialog. Also bumped the service-worker cache key from `musea-v3` to `musea-v4` so installed PWAs fetch the corrected HTML. Verify that `#upDlg` occurs once per language page and that legacy upload labels/IDs (`上載作品` orphan, `Upload work` orphan, duplicate `aiShare`, `upPick`, `upFile`, `upBody`) do not occur outside the dialog. Automated Actions checks are expected after push; a real Android browser/PWA interaction pass is still required.


## 2026-12-26 — Join queue race-condition fix

Latest security branch follow-up: `ef329876ed8454f5775ff66bbf7b8face6beeddb` (plus handover documentation commit `76e9f2827510893af39d97a6d6f0202f4aa86156`).
- Join issue scan now uses paginated GitHub Issues API rather than a capped 1,000-issue list.
- Join automation now waits for the exact PR head SHA to receive `musea/trusted-validate=success` from `github-actions[bot]`, rather than guessing the newest workflow_dispatch run (which could belong to a different PR).
- Before merge it rechecks the PR remains open, targets main, and has not changed head SHA.
- Still not production-accepted: trusted workflow must first be present on main and exercised; ordinary member uploads still require a deployed GitHub App + Cloudflare Worker gateway and owner-controlled secrets.


## Latest security branch state — 2026-12-26

- PR #19 remains open and unmerged. Latest head before this handover update: `c5260be88fb6656ef02eac94efde82263d84de60` (the next documentation commit will advance it again).
- Join queue now paginates all open issues and selects the oldest exact-title application. It waits for `musea/trusted-validate` on the exact newly-created PR head SHA, rather than guessing a workflow_dispatch run ID.
- Branch smoke run `51899377702` succeeded for join/guard tests, inline JS syntax, gallery validation and Guard. This is not trusted-base acceptance because main has not yet received the new workflow.
- Temporary branch-only push triggers used for syntax/smoke validation have been removed.
- Do not set a global 1-approval rule blindly: it blocks the automated membership PR unless a narrowly controlled exception is designed. Preserve PR-required protection; after main trusted validation is proven, require the `musea/trusted-validate` status.
- Main and Pages are unchanged. The ordinary-member upload gateway is still not deployed; no friend should be told mobile upload is ready. Full production launch requires GitHub App + Cloudflare Worker setup, secrets, integration and real-device tests.


## 2026-12-26 — Secure Cloudflare backend implementation

- Added cloudflare/worker/src/index.js, D1 migrations, one-time seed and Wrangler config. Existing gallery is seeded (2 members, 17 works); legacy GitHub Pages media paths and the existing Roy avatar remain intact.
- New members are auto-provisioned on first GitHub OAuth sign-in. Identity is bound to GitHub numeric user ID; login changes update the existing member row. Existing Roy and Nyck IDs are seeded directly; username reuse cannot claim their legacy works. No repo collaborator access or PAT is required.
- D1 stores new work metadata and member identity; private R2 stores new JPEG works and avatars. Public gallery reads combine all members/items from D1.
- Frontend index.html and en.html now use the Worker API for upload, avatar, prompt edit, delete and reorder. Browser-held GitHub PAT writer code was removed. OAuth session is stored in sessionStorage for 12 hours.
- Worker validates JPEG, 2 MB max, minimum dimensions, near-9:16 ratio, prompt max 2,000 chars and max 20 uploads/member/24h. API verifies ownership server-side for every write.
- Added .github/workflows/worker-validate.yml; latest full branch smoke run must be checked from Actions before accepting this branch.
- NOT DEPLOYED: data/backend.json intentionally contains a placeholder Worker URL. Owner must create Cloudflare D1/R2/KV, create GitHub OAuth App, set GITHUB_CLIENT_SECRET and SESSION_SECRET as Worker secrets, apply migrations, deploy, then replace the placeholder URL. No secrets should be pasted into chat or committed.
- Main and live Pages remain unchanged. Do not invite friends until Worker + Pages config are deployed and end-to-end tests (login, join, upload, edit, delete, reorder, avatar, cross-account denial) pass on mobile browsers.


## Latest complete branch verification — 2026-12-26

- Current PR #19 head at handover: 20a0b0118e28ddf9215e14534fcca078422cb83b. PR remains open/unmerged; main and live Pages are unchanged.
- Full branch run 51901818593 completed SUCCESS: Worker JS syntax, join tests, guard tests, bilingual inline JS syntax, gallery data validation, architecture Guard, D1 schema/seed/security tests.
- This is repository branch CI only. It does not deploy Cloudflare, test real OAuth, test R2/D1 in a live account, or replace Android/iPhone device testing.
- Deployment remains gated on owner-created Cloudflare D1/R2/KV resources, GitHub OAuth App, Worker secrets, final API URL in data/backend.json, then full end-to-end test before merge and friend invitations.


## AI upload compatibility and member identity hardening

- The Worker syncs only newly-added valid records from protected main data/gallery.json into D1 (raw JSON capped at 2 MB; D1 writes chunked in batches of 50; Cloudflare edge cache 60 seconds). It accepts only items whose owner already exists in D1, with owner-prefixed safe IDs, safe media paths, valid timestamps and prompts <=2,000 chars.
- Existing D1 rows are INSERT OR IGNORE only: the host's AI/GitHub commits can add new Roy works, but cannot overwrite a prompt/order edited in the website or resurrect a deleted item.
- Ordinary members continue to upload/edit/delete/reorder/avatar via the Worker API; no PAT or repository access. AI prompt text now branches by owner: only host Roy's authorized AI may use the legacy repository upload workflow; ordinary members must use the website upload interface.
- Seeded existing accounts use immutable GitHub numeric IDs: Roy 228278311; Nyck 352342935. The Worker never maps a legacy account by mutable username.


## Current implementation snapshot — 2026-12-26

- Branch head before this handover note: b499b65476885489d9162d39b8fc88eb22747f0e.
- Full branch workflow run 51902675973: all substantive steps succeeded — Worker JS syntax, join/guard tests, bilingual inline JS syntax, gallery validation, architecture Guard and D1 schema/security tests. The run was still completing runner cleanup when checked.
- Frontend now removes browser PAT write code and uses GitHub OAuth; new members are auto-created by Worker; own-work upload/avatar/edit/delete/reorder all use authenticated API.
- Worker D1 seed includes immutable numeric IDs for Roy and Nyck; Worker sync imports only new validated host AI items from protected main gallery JSON and never overwrites existing D1 rows.
- Cloudflare resources and secrets remain owner-only setup; API URL is still a deliberate placeholder. No live Worker or Pages deployment has been performed, and no real-device integration test has been claimed.
