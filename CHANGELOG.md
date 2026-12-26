- 每日自動（Roy）：藝術風格每日唔同，唔好不停用同一種（例如 K11 氣質藝術風格、寫實風景、賽博龐克、和風水墨、印象派等）；`data/auto.json` prompt 已更新，`last` 未變。

- 新增 Roy 作品 `roy-20261226-03`：K11 氣質藝術風格天燈節，數百盞暖琥珀天燈升上深靛藍夜空，金光倒映山湖，木碼頭放燈剪影，暖金對冷藍大膽對比，9:16 直幅手機桌布，無文字；model: Muse；ord: -2（排第一）。

- 2026-12-26 修：手冊彈窗 accordion CSS 流失（變全白字）→ 補回金標題／圓圈＋－／菱形點／gloss 框；validate.py 加守門；sw musea-v47。

- 2026-12-27 開 GitHub Actions Policy id 41630（allow pull_request_target for validate.yml；events push/pull_request_target/workflow_dispatch）。

## 2026-12-26 — Validate token boundary

- 移除 privileged Validate workflow 的 pull_request trigger；保留 pull_request_target 與 workflow_dispatch，避免 PR 修改 merge-ref workflow 後接觸 statuses:write token。
- PR #19 仍屬 bootstrap PR，不能用未合併的 trusted workflow 自我驗收；此前 smoke runs 不等於 trusted-base 驗收。

- 2026-12-26 Cloudflare 部署：Worker `musea-gallery-api` 已上線（D1＋2 個 KV；R2 因要綁卡改用 KV 存圖）；`identifyMember` 唔再覆寫 display_name（Roy 還原）；OAuth App + secrets 已設；Worker API 全項測試通過（見 Handover 19.14）；等主持批准才合併 PR #19。

- 2026-12-26 安全修正（GPT 獨立審核 P1/P2）：`guard.py` 保護 `cloudflare/`＋`data/backend.json`（附回歸測試）；OAuth state 改 D1 原子一次性消耗（migration 0003）；上載每日上限改原子 INSERT…SELECT、ID 隨機位加至 128-bit、JPEG 要完整 EOI；頭像快取 60s／作品 3600s（唔再一年 immutable）；revoke 一定執行並檢查回應；前端只信官方 Worker 網域＋popup `event.source` 核對；會員名輸出 escHtml；`worker-validate` 加 main push；sw musea-v39。

- 2026-12-26 網站搬去自己 Cloudflare 網域 `https://musea-gallery.musea-gallery.workers.dev/`（Workers Static Assets，同 API 同一個帳戶 subdomain）；舊 GitHub Pages 自動轉址＋清舊 SW；`manifest.id` 改 `./`；API `ALLOWED_ORIGINS` 加新網域、popup postMessage 支援多個允許網域；sw musea-v40；解決 GitHub Pages 同源 token 風險。

- 2026-12-26 最終整理：更新 AGENTS.md（新網域、Cloudflare 後台架構、普通會員 OAuth 上載）、HANDOVER.md、README、cloudflare/worker/README、docs 19.17 最終狀態快照（資源／已驗證／限制／回滾／部署指令）。

- 2026-12-26 GPT 二審 P1：舊 github.io origin 移出 OAuth token 接收清單（ALLOWED_ORIGINS／SITE_ORIGIN／htmlCallback 單一 origin／前端嚴查 event.source）；`.assetsignore` 加入 guard＋test＋CODEOWNERS；authStart 清過期 state；revoke 必定執行；文件同步；sw musea-v41。

- 2026-12-26 新手指引 Step 2 改為 GitHub OAuth 登入（唔再開 Issue Form）；step 3 文案改「AI 幫你創作、你登入網站用手機上載」；中英同步；sw musea-v42。

- 2026-12-26 修「登入後 refresh 變未登入」：`setMe()` 喺 `G`（畫廊資料）未載入時會 throw → startup catch 誤刪 session token。改為 G 未載入時 setMe 只記主人、唔 render；startup 將 apiRequest 同 setMe 分開 catch；中英同步；sw musea-v43。

- 2026-12-26 規則頁加第四本手冊「常見問題 Q&A」（15 條：登入、Token、有效期、加入、上載、規格、改刪、快取、頭像、主畫面、舊網址、冒充、換機、每日自動、收費）；中英同步；sw musea-v44。

- 2026-12-26 「分享給我的 AI」指示（`cpFullText`）加返網站新網址一行（中英同步）；sw musea-v45。

- 2026-12-26 登入改「記住 30 日」：token 由 sessionStorage 改 localStorage（`tokGet/tokSet/tokDel`）；Worker `SESSION_SECONDS = 30 日`；FAQ「登入幾久」改 30 日說明；中英同步；sw musea-v46。

- 2026-12-26 修：AI 經 repo 新增嘅作品喺新網域顯示破圖（新網域 static assets 冇新圖）。Worker `/api/gallery` 將 legacy media 改為絕對 URL `https://raw.githubusercontent.com/fung2222/musea-gallery/main/<media>`（新 var `STATIC_MEDIA_BASE`），即時見到新圖、唔使重新 deploy 網站。

- 2026-12-26 完工：兩個獨立顧問評分（Grok 整體 8/10、Gemini 整體 7.5/10）；結果同建議記入 Handover 19.24；文件最終整理。

## 2026-12-26 — PR #19 smoke validation

- PR #19 的 pull_request smoke runs 51897555306、51897625592、51897654929 completed / success：Join + Guard tests、inline JS syntax、gallery validation（2 members／17 items）及 Guard 全部通過。
- 以上係 PR 分支 unprivileged smoke，並非 trusted-base pull_request_target／workflow_dispatch 驗收；後者要待 PR 合併後用測試 PR／dispatch 驗證。
- 較早 Guard NameError（run 51897032637）已修正；不把舊失敗 run 當作目前測試結果。

## 2026-12-26 — Join queue recovery and trusted validation dispatch

- Join workflow 加入每 5 分鐘 scheduled sweep，按建立時間處理最舊開啟申請；全域 concurrency 只防重疊，scheduled sweep 負責補回被 GitHub 單一 pending concurrency slot 取代的事件。
- 非法申請留言後關閉（可修正後 reopen）；已存在會員的重複申請回覆後關閉；技術失敗保留 Issue，交由排程重試。
- Validate workflow 新增 workflow_dispatch(pr_number)：join workflow 用 GITHUB_TOKEN 建立 PR 後主動 dispatch main 上的 trusted validator，驗證 PR head worktree，並在 head SHA 發佈 musea/trusted-validate commit status；通過後才 merge。
- 注意：workflow_dispatch／trusted pull_request_target 目前只存在 PR #19 分支，未合併前不會成為 main 的可信任 workflow；PR #19 bootstrap 驗證仍須主持人工檢查。

## 2026-12-26 — CI 修正補充

- 移除舊的 pull_request trigger，只保留 pull_request_target 作 PR 驗證，避免不可信任 merge-ref workflow 與 trusted-base workflow 同時產生同名 validate check。
- PR 初次測試的失敗 run 51897032637 已查閱完整 log：失敗原因係較早提交的 guard.py 在宣告 head 前使用 head（NameError）；不是 gallery 資料或媒體權限測試失敗。該 run 的 join／guard 單元測試、JS syntax 及 gallery validator 均通過。
- 之後的 pull_request run 51897112362 曾成功，但它係舊 pull_request trigger 的 run，不能視為最終 trusted pull_request_target 驗收。新 workflow 修正後必須重新觸發並檢查。
- 注意：GitHub Actions concurrency group 只保留一個 pending run，不是持久 FIFO queue；全域 concurrency 不能單獨保證多人加入請求不會被取代。本 PR 不宣稱已解決 durable membership queue，必須另設可重試的排隊處理。
## 2026-12-26 — 安全審核修正（PR 待驗收）

- Guard 新增作品媒體所有權檢查：作品 ID 必須以作者 owner key＋日期＋流水號組成，`media` 必須精確等於 `media/<item-id>.jpg`；不可藉新增作品引用其他會員圖片。
- `validate.py` 同步檢查 owner key、作品 ID 與 media 路徑一致，並拒絕任意／穿越路徑。
- Validate workflow 改用 `pull_request_target`，只 checkout PR base 的可信任 workflow／腳本；PR head 只作為獨立 worktree 的待檢查資料，可信任的 base 版本執行 JS syntax、gallery validation 及 Guard。PR 自己修改的 Guard／測試不會成為該次最終保護依據。
- Guard、validate 及 inline JS checker 可由可信任 base script 指向 PR worktree；新增跨會員 media 引用及 item/media 不一致回歸測試。
- Join workflow 改為全域序列化加入請求，並只接受精確 Issue Form 標題，減少不同會員同時更新 members JSON 的衝突。
- 中英文 Token 格式只接受 `github_pat_` Fine-grained PAT；介面明確說明 Token 不會提升帳號 Repository 權限，以及 localStorage 的 XSS／擴充功能風險。
- Service Worker 更新至 `musea-v38`。
- **未完成／不可誤報：** 手機上載的安全伺服器代理尚未部署；目前靜態 Pages 無法安全代替普通會員寫入上游 Repository。GitHub Ruleset 的 required review／required status checks 尚未啟用（現有設定 approving review count=0、code owner review=false）；需主持在 GitHub Rulesets 設定。PR／Actions／Pages 結果待本 PR 實際執行後填寫；Android／iPhone 真機未驗證。

## 2026-12-26 — GitHub 自助加入流程簡化

- 新會員只需使用自己的 GitHub 帳號登入並提交 Issue Form；不再要求手動輸入 GitHub login 或 owner key，顯示名稱可留空，系統自動產生不重複 owner key。
- 移除 `join`／`approved` label 及主持逐個批准；加入 workflow 以 Issue 作者作唯一身份來源，重複申請只會回覆已是會員，不會覆蓋原資料。
- 移除加入後自動邀請 `push` collaborator 的 `JOIN_ADMIN_TOKEN` 步驟；會員登記與 Repository 寫入權限分離。
- Join Bot 不再享有 Guard 全域信任，只可新增一筆格式正確的新會員；加入程序增加 join／guard 測試、Inline JS 檢查及完整 gallery validate。
- 中英文網站加入彈窗、規則卡、使用者手冊及新手指引同步簡化；GitHub 手機 App 非必要，瀏覽器登入即可；Service Worker cache 更新至 `musea-v37`。
- PR #18 已合併（merge commit `aaaab864f8e386c69b18c235229ade848ce42612`）；PR Validate、main Validate 及 GitHub Pages deployment run `51895004756` 全部 success。Android 真手機流程仍待實際驗收。

- 新增 Roy 作品 `roy-20261226-02`：K11 氣質藝術風格冰川冰洞，半透明寶藍冰拱配金色夕陽洞口，細小旅人剪影，暖金對冷藍大膽對比，9:16 直幅手機桌布，無文字；model: Muse；ord: -1（排第一）。

- 新增 Roy 作品 `roy-20261226-01`：K11 氣質藝術風格深海珊瑚宮殿，發光珊瑚配懸浮琥珀金環，暖金光柱對冷藍綠深海，大膽對比，震撼視覺，9:16 直幅手機桌布，無文字；model: Muse；ord: 0（排第一）。

- 每日自動（Roy）：題材每日唔同，唔好重複最近 10 張；`data/auto.json` prompt 已更新，`last` 未變。

- 新增 Roy 作品 `roy-20261225-15`：K11 氣質藝術風格博物館中庭，白色螺旋雕塑配懸浮發光金環，暖金光柱對冷藍灰陰影，大膽對比，震撼視覺，9:16 直幅手機桌布，無文字；model: Muse；ord: -2（排第一）。

- 2026-12-26 修 join 顯示名 bug：舊成員申請時顯示名留空會蓋走原名（roy name 被改 fung2222）→ 已還原 Roy；`join.py` 改成「留空＝不改名」、新成員留空才用 GitHub 名；申請提示加「手機彈去 GitHub app 按返回」；sw musea-v35。

- 2026-12-26 頭像上載加裁切彈窗：選圖後可拖動移位＋滑桿縮放（1–3×），圓形預覽，儲存後照舊 256×256 圓頭像；中英同步；sw musea-v36。

- 2026-12-26 join workflow 加 `autolabel` job：手機 GitHub app 開「申請加入」issue 會丟失 `labels=join` → 依標題自動補返 join label 並留言提示等 `approved`。

## 2026-12-25 — Repo rename 後續安全修正
- 英文版 GitHub API 錯誤提示與中文版同步，對 401／403／404／409／422 顯示可操作訊息，保留狀態碼供程式判斷。
- Service Worker 啟用時只清理名稱以 `musea-` 開頭的舊快取，避免刪除同一個 `github.io` origin 下其他 GitHub Pages 專案的 Cache Storage。
- 真實 Android PWA、Service Worker cache 實際內容及完整 token 安全審核仍待真機／瀏覽器驗收。

- 2026-12-25 標頭「EN」語言框同「我的檔案」按鈕統一高度 44px（同 top 22）：加 `.langsw a{min-height:44px;display:inline-flex;gap padding 0 12px}`；sw musea-v32。

- 2026-12-25 最終驗收（Android 模擬器 Chrome 109）：中英首頁／三分頁／14 圖全載入／viewer 開關上下張／swipe 換相／複製提示詞／身份選擇／上載 3 路／提示詞 7 組／規則 3 手冊／token 格式擋＋儲存＋清除 → 全部 OK；API 403 rate-limit fallback OK；無 pageerror；唯一 UI 修正是 EN 語言框同「我的檔案」同高 44（f6230e1）。NAS cron dry-run OK；PWA 加主畫面與 pinch/長按拖拉待人手。詳見 Handover 第 18 節。

- 2026-12-25 引導頁「略過」由頂部膠囊按鈕移到最底、純文字無框置中（44px 觸控高度）；移除 `.wlTopbar`；中英同步；sw musea-v33。

- 2026-12-26 加入申請：GitHub 登入名改為可留空（留空＝自動用開 issue 個 GitHub 帳號），join.py 用 ISSUE_AUTHOR fallback；ISSUE_TEMPLATE 欄改非必填；引導頁／規則頁／手冊同步；sw musea-v34。

## 2026-12-25 — 新手指引及全站介面排版審查
- 修正「略過／Skip」與右上方標題重疊：改用獨立頂部操作區，內容由固定安全間距開始，按鈕不再覆蓋標題。
- 統一四個新手指引步驟的進度列、分段指示、標題、正文、表單欄位及底部操作按鈕；窄屏、短屏、英文長字串及安全區加入響應式處理。
- 移除重複及互相覆蓋的 #wlDlg CSS 規則、錯誤的 #wlDlg #wlDlg selector，以及無作用的步驟編號清理程式；保留四步流程及所有原有操作。
- 中英文同步加入動態內容 live region、略過按鈕無障礙標籤及清晰 focus ring；更新設計系統與 handover。
- Service Worker cache 更新至 musea-v29。本次未改動作品資料、圖片、成員、上載權限或 Guard。
- GitHub CI 可檢查的語法／資料／Guard 項目會於 push 後核對；Android 真機及實際視覺截圖仍須另行驗收。

- 2026-12-25 全面介面驗收（390／320）：修「我的檔案」按鈕高度 36→44px；修 320px 窄屏 viewer 底部工具列右邊超出 7px（≤340px 收窄 padding／gap）；sw musea-v30。

- 2026-12-25 Repo 改名 `hk-daily-prompt` → `musea-gallery`：新網址 https://fung2222.github.io/musea-gallery/ ；所有站內外連結、AI 指示、API path、manifest id、文件、workflow 同步；sw musea-v31。（舊 repo URL 由 GitHub redirect）

- 2026-12-25 NAS 腳本檢查：musea_daily.py/.sh 無殘留舊名；修 cron jobs.json／HANDOFF.md／SOUL.md 舊 repo 路徑；備份於 /opt/data/backups/musea-rename-20261225/；語法＋validate＋guard OK（詳見 Handover 第16節）。

## 2026-12-25 — MUSEA Viewer 跟手滑動優化
- 中英文 Viewer 改用 Pointer Events + pointer capture；拖動期間相片以 translate3d 直接跟隨手指，鄰圖同步滑入。
- 第一／最後一張加入 0.28 橡皮筋阻力；放手按 23% 寬度，或速度 ≥0.48 px/ms 且距離 ≥36 px 決定切換，否則 220ms 回彈。
- 相鄰作品預載並等待 decode() 完成先轉場；切換 280ms，使用 transitionend 並加 400ms 防失事件 fallback；載入失敗會回復原圖，拖動中途反向會同步更新預覽方向。
- 修正縮放 pan 以穩定 pointer 起點計算；保留雙指 pinch、viewer 底部按鈕及 clean mode；加入桌面左右方向鍵。
- 未新增外部庫；未修改 gallery.json、media、members、validate.py 或 guard.py；Service Worker cache 更新至 musea-v28。
- 真正 Android Chrome、390×844 frame trace 及本機 validate／guard／node --check 尚未驗證；詳見 handover 的 Viewer swipe optimization 節。

## 2026-12-25 — 完整交接包及下一階段工作順序
- 2026-12-25 Token／手機上載安全審核：金鑰欄唔再 prefill 已儲存 token（避免 DOM 暴露）；儲存時清走空白並做格式檢查（github_pat_／ghp_ 等前綴）；GitHub API 401/403/404/409/422 改為可讀中文／英文錯誤；上載壓縮若 2MB 仍超標會再縮至 810×1440，再超就拒絕（唔會上載完先 CI 失敗）；成員顯示名做 HTML escape（`escHtml`）＋ join.py／validate.py 禁止 `< > & 引號`（防 stored XSS 偷 localStorage token）；sw cache musea-v26。
- 將本輪 MUSEA 畫廊修正、最新 HEAD、validate CI、Pages 部署狀態、已知限制及未完成測試整合至權威 handover。
- 明確列出下一位 AI 必須先完成 GitHub token／手機上載安全審核，再做 Android／iPhone 真實操作驗收，最後才修正及發佈。
- 標示 token 流程尚未完成逐行安全審核、真手機 QA 尚未完成；禁止將 CI 成功當作真機驗收。
- 核對最新 HEAD `1792862b993ea34b7e8f35677689cdeb699ef1aa` 的 validate #309 及 GitHub Pages deployment 均 completed / success；Service Worker cache 為 `musea-v25`。

- 2026-12-25 Roy 真手機測試手機上載全部 OK（Handover 第 15 節未驗證項目更新）。

- 2026-12-25「每日自動」狀態行改由作品資料自動計：由原本只顯示『已啟用 + 上次記錄』改為「每日自動 已啟用 · 今日 N 張 · 最後 HH:MM」（按 gallery.json 當日該使用者作品數同最新 at 計）；多個 AI 各自上載都自然計到，無需逐個 agent 登記；renderMine 每次重算；sw musea-v27。

## 2026-12-25 — 精簡及統一 AI 指示（第二輪審核）
- 修正 `AGENTS.md` 過時的 PNG 命名、作品欄位及每日自動流程；更新正確 JSON 範例，統一 AI 新作品使用 JPG、必填 `model` 及 `ord`。
- 加入每日自動能力檢查：只有 AI 真正支援持續排程並成功建立任務，才可回報已開啟；不支援時不可承諾日後自動執行。
- 將「申請加入」指示與「創作上載」分開，避免未獲主持批准前嘗試上載。
- 中英文 AI 手冊同步釐清必填欄位、排序及每日自動限制；英文使用者手冊補回每日自動的能力限制，移除「play」等遊戲化措辭。
- 刪除中英文頁面未被使用、而且缺少 `ord` 的舊 JSON 範例函數；交接文件更新 cache 與資料快照說明。
- 修正加入指示換行跳脫，並將 Service Worker cache 更新至 `musea-v25`，令已安裝 PWA 取得新頁面。
- 每日自動按鈕複製出的指示亦加入排程能力檢查，避免 AI 沒有持續排程功能仍聲稱已開啟。
- 個人檔案及每日自動狀態列改為顯示「偏好已啟用／需 AI 排程器支援」，不再把 JSON 設定誤當成實際排程已運行。
- 精簡 AGENTS 開工閱讀清單：AI 預設只需讀 AI 手冊；其他手冊按任務需要閱讀，CHANGELOG 先讀最新 20–30 行即可。

- 每日自動（Roy）：改為每日約 08:00 由 Muse 出 1 張，K11 氣質藝術風格，震撼視覺；`data/auto.json` 已更新，`last` 未變。

- 新增 Roy 作品 `roy-20261225-14`：極光下雪山湖泊，孤獨木屋暖光，冷藍綠極光與暖黃窗光對比，電影感廣角，9:16 直幅手機桌布，無文字；model: Muse；ord: -1（排第一）。

- 新增 Roy 作品 `roy-20261225-13`：凌晨雨後香港舊區街道，霓虹倒影撐傘剪影，電影感廣角低角度，9:16 直幅手機桌布，無文字；model: Muse；ord: 0（排第一）。

## 2026-12-25 — 完善中英文 AI 排位指示
- 修正英文「一鍵加入」指示漏掉 `ord` 計算規則，以及中文指示多餘的「時區」字樣。
- AI 手冊明確標示 `ord` 是 AI 上載必填欄位；AGENTS 範例改用首件作品的 `ord: 1`。

## 2026-12-25 — 修正「我的畫廊」新作品排序
- 修正 AI 直接新增作品未填 `ord` 時被排到「我的畫廊」最底的問題：沒有 `ord` 的作品先按 `at` 新至舊顯示；已有 `ord` 的作品保留手動排序。
- 中英文 AI 上載指示、使用者手冊及 `AGENTS.md` 同步要求 AI 新作品設定最小 `ord - 1`，多張作品逐張遞減，確保最新作品排第一。
- Service Worker cache 更新，讓已安裝 PWA 取得新排序程式。

## 2026-12-25 — 更新除錯交接及實測界線
- 更新權威交接，記錄 Guard、AI 指示、Viewer ID、觸控尺寸、cache、資料檢查及自動測試結果。
- 清楚標示哪些仍未完成真瀏覽器／真機 QA，避免把 CI 成功誤報為完整收貨。

## 2026-12-25 — 修正 Viewer 編輯／刪除狀態元素 ID
- Viewer 編輯與刪除共用容器，但刪除狀態訊息沿用 `veMsg`，令靜態 HTML ID 審核誤判重複。已將刪除狀態獨立命名為 `vdMsg`，中英文同步，並只在刪除流程引用。

## 2026-12-25 — 修正 Handover 快取版本說明文字
- 移除錯誤的巢狀 Markdown 反引號，清楚指向 `sw.js` 作為快取版本唯一來源。

## 2026-12-25 — 避免 Handover 快取版本記錄過時
- Handover 改為指向 `sw.js` 作為快取版本唯一來源，不再硬編碼版本號，避免文件落後於後續小修復。

## 2026-12-25 — 同步 Handover 的快取版本記錄
- Handover 的目前 Service Worker cache 版本同步更新為 `musea-v16`。

## 2026-12-25 — 更新最新 AI Handover 復修紀錄
- 記錄 Guard 權限修正、10 項回歸測試、Node inline script check、AI 指示一致化、44px 觸控尺寸、Viewer 相鄰預載及 PWA favicon 版本。
- 明確記錄主持推送時 Guard trusted-host bypass 的測試限制，以及仍需完成的真瀏覽器／真機驗收。

## 2026-12-25 — 更新權威 Handover（除錯修復及測試狀態）
- 記錄 Guard 權限修復、10 項回歸測試、AI 上載指示同步、Viewer 相鄰圖片預載、44px 觸控目標、favicon 版本及 `musea-v15`。
- 更新 CI 執行指令，加入 Node inline script 檢查及 Guard unittest。
- 明確區分已通過的自動測試與仍待完成的真瀏覽器／真機測試。

## 2026-12-25 — 修正 Inline JavaScript 檢查器的 Python 正規表示式
- 修正 HTML script tag 與 src 屬性的 regex 跳脫，確保檢查器能真正抽取 inline script，而非匹配字面反斜線。

## 2026-12-25 — 將中英文 Inline JavaScript 語法檢查加入 CI
- 新增 `tools/check_inline_js.py`，抽取中英文頁面 inline script 並實際執行 `node --check`。
- validate workflow 加入 Node 22 setup 及語法檢查步驟，避免只依賴靜態字串解析。

## 2026-12-25 — 修正 Guard 頭像檔名回歸測試正規表示式
- 修正 avatar 檔名驗證 pattern，正確接受 `media/avatar-<owner>-<timestamp>.jpg`，並保留 owner 限定。

## 2026-12-25 — 加入 Guard 權限回歸測試
- 將 members avatar 權限及作品 owner 不可轉移規則抽成可測試函數。
- 新增 10 項 unittest，覆蓋盜取作品、修改他人作品、未登記新增、刪除他人作品、修改 model 及 members 權限。
- GitHub validate workflow 現在先執行 Guard 回歸測試，再執行資料驗證及 Guard。

## 2026-12-25 — 統一網站圖示版本參數
- 中英文頁面的 SVG favicon 加上 `?v=2`，與 manifest 及 Apple Touch Icon 的圖示版本參數一致。

## 2026-12-25 — 限制 Viewer 圖片預載範圍
- Viewer 開啟時不再預載整個作品清單；只預載目前作品的上一張及下一張，減少大畫廊的網絡請求及記憶體佔用。

## 2026-12-25 — 提升 Viewer 及提示詞選項觸控尺寸
- 中英文 Viewer 關閉鍵、上一張／下一張／操作按鈕提升至 44×44px。
- 提示詞建構器 chip 設定最少 44×44px，並保持置中排列。

## 2026-12-25 — 修正 AI 指示換行格式
- 修正中英文四組 AI 指示字串的換行跳脫，確保複製／分享出去的是正常分行文字，而非顯示字面 `\\n`。

## 2026-12-25 — 修正 AI 上載及每日自動指示
- 中英文 `joinText()`、`aiPromptText()`、`cpFullText()`、`autoOnText()` 同步統一 JPG、9:16、≤2MB、完整 gallery item 欄位及 model 必填規則。
- 每日自動指示加入成功上載後更新 `data/auto.json.last`、設定時間 `at`、validate、commit、push／PR 及失敗 fallback。
- AI 無法出圖或寫入時，只交最終提示詞，並指示使用者到「上載作品 → 我想直接上載圖片」。

## 2026-12-25 — 權限修復：鎖定作品原作者及 members 欄位
- `tools/guard.py`：非主持修改既有作品時，同時檢查舊紀錄及新紀錄 owner，禁止透過改寫 owner 取得他人作品。
- `tools/guard.py`：成員只可修改自己 members 項目的 avatar；不再豁免 model 欄位。
- 未改變主持權限、作品資料、members 名單或規則集。

# CHANGELOG — MUSEA 畫廊

- 新增 Roy 作品 `roy-20261225-12`：電影感融化沙漠，硬光暖金廣角，9:16 直幅手機桌布，無文字；model: Muse。

- 自訂提示詞：已選 chip 顯示「✓」＋金底；group 標題右邊顯示已選名稱（風格 · 電影感）；揀選後該 group 保持展開（CP_OPEN 記住）。


- 自訂提示詞：移除 chip 嘅「✓」，保留金色高亮；已選名稱仍顯示喺分類標題右邊；揀完自動收合該分類，方便揀下一項。


- 修 viewer 上箭咀「冇反應」：冇 GitHub 金鑰時 needToken 之前只出 toast（被 modal 遮住），而家直接關 viewer 開「GitHub 金鑰」彈窗；viewer 分享掣改為分享提示詞＋上載指示（支援時連圖片一齊 share，否則複製文字），按鈕 aria 改「分享給我的 AI」。

## 2026-12-25 — MUSEA signature visual refinement

- Formalized the brand direction as a quiet editorial digital art gallery: warm charcoal, champagne brass, geometric diamond mark and artwork-first layout.
- Added subtle background/header atmosphere, fine artwork tile framing, clearer creator caption contrast, desktop-only hover feedback, active-tab marker, keyboard focus styling and reduced-motion support.
- Preserved the current mobile layout, tab positions, gallery structure and upload workflow.
- Updated Chinese and English pages together and bumped the service-worker cache key to `musea-v5`.
- Added a dedicated design system and latest AI handover so future maintainers can preserve the visual identity and product direction.

## 2026-12-25 — 修正上載介面殘留

- 刪除中英文首頁中重複、游離於 `<dialog id="upDlg">` 之外的舊版上載彈窗 HTML，避免「規則」頁面顯示舊版「上載作品」區塊。
- 確保每頁只保留一個上載彈窗及一組上載控制項 ID，避免事件綁定錯誤。
- Service worker 快取版本更新至 `musea-v4`，令已安裝 PWA 的舊 HTML 可被新版本取代。
- 已安排 GitHub Actions 驗證及 Pages 部署；手機實機操作仍需用戶端確認。

## 2026-12-25 — MUSEA 2.0 UX / Architecture

- Added docs/MUSEA-2.0-UX-ARCHITECTURE-REVIEW.md as the approved implementation specification. Product direction remains an AI artwork sharing gallery; no challenges or game mechanics.
- Rebuilt the Chinese and English upload dialog into three explicit paths: ask AI to create/upload, upload an existing phone image, or build a prompt first. Clarified that sharing the AI instruction is not sharing the selected photo, and that prompt building alone does not upload.
- Added optional AI model metadata to phone uploads.
- Reworked direct phone upload to require a registered author identity, retry gallery JSON updates on optimistic concurrency conflicts, and attempt cleanup of the uploaded image if the gallery record cannot be committed. Removed the invalid fallback that tried to create a branch in the main repository for a phone token without guaranteed collaboration permissions.
- Added a clear-saved-token action to My Profile and made empty token submission non-destructive.
- Updated README and handover notes to explain the product scope, upload methods, token requirements, and the fact that MUSEA does not itself run an AI scheduler.
- Updated service-worker cache version to force clients to refresh the updated UI.
- Automated validation and live mobile/browser testing remain to be confirmed after deployment; do not treat unrun tests as passed.
- Made All Works the default landing view for first-time visitors; existing saved tab preferences are preserved.
- Updated the user handbook wording to describe the gallery workflow (browse → inspect prompt → reuse → share), and clarified that optional AI scheduling runs through the user's own AI tool rather than MUSEA's server.
- Corrected AI upload examples to use JPG and include the optional model field; added a registered-identity check before generating an upload instruction.
- Reduced the prominence of optional AI scheduling by relabelling it as an advanced/optional AI schedule.


> 給 AI：每次改完，**在同一 commit 更新本檔最頂**；開工前先讀本檔最頂幾項，再看 `git log --oneline -20`。

## 2026-12-25

- 上載視窗第三個選項改名做「手機上載」（金鑰要求在打開內容後才講）；相關手冊／指示同步改名。

- 上載作品視窗視覺重排：標題 21px、選項 15px 暖象牙（#e6ddc8）非純白、金圈＋ 28px 細邊、行高 54px、內容 padding 24/22、說明文字 12.5px 暖灰、內距統一。

- 「上載作品」視窗改 3 個風琴選項（請 AI 為我上載／自訂提示詞／進階：手機選相上載），一次只開一個（name=upacc＋JS fallback）；刪走 AI 指示長文預覽同「AI 未能自動完成」提示行（已寫在指示同手冊內）。

- 「上載作品」按鈕文字置中（＋圖示同字整組居中）。

- 首頁移除「自訂提示詞」獨立按鈕 → 移入「上載作品」視窗做選項；「上載作品」按鈕前加金色 + 圖示（18px、stroke 2.2）。

- 防止 AI 唔做嘢：上載視窗加提示「如果 AI 未能自動完成，可按進階用手機自己上載」；使用者手冊加同一條；AI 手冊加「做不到時要明確講並交出提示詞，不可靜靜停止／作假」。

- AI 指示（一鍵加入／請 AI 上載／自訂提示詞）加 fallback：若 AI 冇出圖能力或寫唔到 GitHub，不可作假、只回覆最終提示詞，叫使用者去 MUSEA「上載作品 → 進階：手機選相上載」。

- 三本手冊同自訂提示詞所有 accordion**預設全部收合**；自訂提示詞嘅「分享」／「複製給 AI 的指示」改為包含完整上載指示（repo／AGENTS／三本手冊／owner／出圖步驟／gallery.json 格式／validate／push）。

- 新增「自訂提示詞」建構器（我的畫廊頂按鈕）：7 組 chips（風格／主體／動作／場景／光線／色調／構圖）＋補充描述＋隨機配搭，即時生成提示詞；可複製或分享「請用以下提示詞創作…並上載到 MUSEA Gallery」畀自己 AI。中／英版。

- 全站「玩家」統一改做「使用者」（英文 player → user）。

- 修提示詞手冊最後一節（可直接複製給 AI 的一段話）＋－ 冇反應：`<pre>` 內容原本擺咗喺 details 外面，已搬入 details。</b>

- 名詞區上方加 18px 間距（唔再貼住標題）。

- 手冊微調：名詞區改淡底色框；展開中節標題加亮；＋／－ 圓圈邊框提亮；內文右邊距 +4px。

- 顧問第二輪：手冊第一節拆成 4 節（模型與加入／上載／看作品與管理／每日自動與主畫面）；＋／－ 改 30px 圓圈、summary 最少 46px 高；三本手冊頂加「名詞」說明；引導頁 01/04 移去 eyebrow 同一行。

- 全站中文改為繁體書面語（清走粵語口語字：嘅／唔／咗／喺／睇／揀／畀／冇…），包括引導頁、手冊、提示字句。

- 「我的檔案 → 加到手機主畫面」入面加「一按加到手機主畫面」主掣：有 beforeinstallprompt 就彈系統安裝窗，否則只顯示手動步驟。

- 移走首頁最頂「一按加到手機主畫面」橫條；安裝入口收返入「我的檔案 → 加到手機主畫面」。

- icon 再縮細：logo 縮放 0.60 → 0.54（約 39% 闊）；manifest icon 加 ?v=2 強制更新 cache；apple-touch icon 同步。

- 修手冊頂部睇唔到：flex 置中 CSS 誤全局套落 `.dscroll`（scroll 內容會被推上去）→ 改回只限 `#wlDlg .dscroll`。

- 美術重做：引導頁改極簡編輯感（金色 eyebrow、4 段進度線＋01/04、大標題、單金色主掣＋文字連結、略過移右上）；三本手冊排版重構（分節 h4 金色細字、菱形 bullet、分隔線、行高 1.95、統一 bullet 格式）。

- 引導第 3 頁／一鍵加入說明加註：「呢段係畀你嘅 AI 用，你只需要分享／複製，睇圖享受」。</b>

- 引導頁 4 步：1 介紹＋「我係舊玩家：揀返身分」；2 填 GitHub 名／owner key／顯示名，直接提交開 issue；3 複製／分享「一鍵加入」指示畀 AI；4 完成。

- 我的檔案加「重新引導」按鈕；引導彈窗放大（寬 min(94vw,520px)、字 15px 行高 2、圓角編號圈、`1 / 4` 進度、金 K11 色調）。

- 新朋友第一次入嚟：加 4 步引導頁（介紹→GitHub 加入→分享畀自己 AI→點玩），可按「略過」；記錄喺 localStorage。作者手冊改名「使用者手冊」（EN: User handbook）。

- 取消 viewer 自動播放（移除倒數 bar 同計時）；保留點一下隱藏 UI（沉浸模式）同跟手流暢滑動轉相。

- 自動播放修正：改用 setInterval 驅動倒數（10s），每次轉相後重置計時；clean 模式唔會被 paintViewer 清掉；轉相動畫加長至 0.42s；開 viewer 時預載全部相片；連續循環測試過。

- Viewer：左右撥相改為跟手指流暢滑動（跟住手指、Release 過 22% 才轉，一張貼一張）；按鈕箭咀同樣滑動；點一下隱藏 UI 進入自動播放——底部 10 秒倒數 bar，完結滑去下一張（最後一張循環返第一張）；再點一下停止。

- 每日任務主題改為「只參考 K11 氣質」（藝術策展感、奢華極簡、有機曲線、大膽對比），唔再照抄 K11 建築；已出嘅相保留。
- 每日任務：新增 1 張（Grok）。
- 每日任務：新增 1 張（Gemini）。

- 提示詞／AI 手冊加「內容定義」：題材玩家指定；玩家冇指定由 AI 自選（唔同最近 10 張重複）；每日自動同樣。

- 新增 Roy 三張 Gemini 作品（K11 風格）：`roy-20261225-07` 室內建築、`-08` 抽象畫、`-09` 教堂；`model: Gemini`。

- 安裝：manifest 加 `id`；主頁「一按加到手機主畫面」按鈕常駐（除咗已經係 standalone app 模式）；有 beforeinstallprompt 就彈系統安裝框，冇就開手動指示。

- 圖片 viewer 手勢：雙指 pinch 放大（1–4×，放大後單指拖動、邊界限制）；未放大時左右滑動轉上一張／下一張；放大後大幅左右滑亦可轉相；雙擊放大／還原；轉相自動還原縮放（中／英）。

- 移除 placeholder 成員 `friend`（未加入、冇作品）；有新人經 join issue 加入就會自動出現。

- 主畫面安裝：Android Chrome 支援 `beforeinstallprompt` 時頁頂出現「一按加到手機主畫面」金框按鈕，一按即彈系統安裝對話框；iOS 沿用分享→加入主畫面指示。

- 八項修正：我的檔案加「GitHub 金鑰」入口；頭像檔名加時間戳（cache-buster）；未登記 GitHub 顯示提示；每日自動可記 `last`；guard fail-closed（要 GUARD_ACTOR，本機 GUARD_ALLOW_LOCAL=1）＋非 dict gallery 即 FAIL；sw.js cache musea-v2／activate 清舊 cache／唔快取 `?t=`；「你是誰」改為頭像圓形選擇（logo picker）。

- 顧問終審修正：en 版 nav 按鈕／savePrompt model／作者頭像；新上載自動 `ord` 排最前；guard 支援含「-」owner key 同無 github 欄位嘅 member；AGENTS／README 清走 pin；加 model 規則；刪死 modelDlg；.cell .au 唔再阻觸控。

- AI 手冊加「自由度」：AI 可自由管理自己的畫廊；唯一界線＝不得干涉別人的畫廊。

- AI 手冊加說明：`model` 由 AI 上載時自己填；手動上載就由玩家填。

- 相片層 model：每張相可記 `model`（用邊個大模型），viewer 作者／日期旁顯示「模型：Claude」；改提示詞面板可填。移除我的檔案／作者檔案的 member model 顯示。

- 任何人都可以用唔同 AI 大模型（只要上載同一個 GitHub）：我的檔案可填「使用模型」，作者檔案顯示；加入指示／作者手冊寫明任何模型都可以。guard／validate 支援 `members[].model`。

- K11 風格點綴：空狀態加 1px 金線畫框線描插圖；規則頁三個手冊按鈕加細線描圖示（書／筆／星）。

- 主畫面圖示 logo 縮細（約 40%）：icon-180/192/512 重新產生（logo 佔画布約 44%）。

- `loadGallery` 改為 **GitHub API 優先**（最新 commit），失敗才退返 Pages CDN → 拖拉／推到最前後重新整理即刻見到新次序。

- 取消置頂（pin）規則：改為 viewer 內「推到最前」按鈕（該相排第一，其餘順延），排序一律用 `ord`；修正拖拉後重新整理次序唔一致。手冊／validate／資料同步移除 pin。

- 頭像上載狀態改喺「我的檔案」彈窗內顯示（之前 toast 被彈窗遮住睇唔到）。

- 作者個人檔案彈窗：撳相片內作者名 → 頭像／名字／GitHub／作品數 → 按「查看畫廊」睇其作品（中／英）。

- 作者檔案：圓形頭像（右下「+」更換，存 `media/avatar-<owner>.jpg`）＋名稱＋GitHub 連結；作者畫廊顯示頭像。guard／validate 支援頭像欄位。
- 三項顧問建議：fine-grained 金鑰指引；AGENTS 加「中英同步」規則；CODEOWNERS 補 en.html／manifest.json／sw.js／CHANGELOG.md；README 更新。

- 顧問審計修正：加入文案改為「主持批准後約 1 分鐘」；每日自動掣要先揀身份；guard 擋未登記 actor 改／刪／新增；`pin` 全部轉毫秒時間、validate 只收正整數；AI 指示改「隨機或對話指定題材」與 `<NN>` 檔名。

- 全站正體書面語（中文版）；新增全英文版 `en.html`（頁首 EN／中文 切換）。
- 上載視窗：主路徑「請 AI 為我上載」（免金鑰）；手機選相／分享收進「進階」（需 GitHub 金鑰）。
- 相片檢視器：全螢幕、作者左上、提示詞左下（半透明，4 行、點按展開）、全部按鈕改 SVG 圖示置底；關閉改右上 ✕；上一張／下一張在右下；點相片可切換沉浸模式；新增分享／設為桌布。
- 置頂（`pin`）：最多三張，新置頂排最前，第四張推走最尾（最舊）；我的畫廊可長按拖拉排序（`ord`）。
- 規則頁改成三個手冊按鈕（作者／提示詞／AI），按一下開彈窗；手冊內容：作者、提示詞（寫法＋三種問 AI 方法）、AI（格式、提交、每日自動、權限）。
- 分享給 AI 的指示寫明：先讀三本手冊，AI 先讀 AI 手冊；每日自動開啟後 AI 每日自行執行，不問玩家。
- 重新整理：記住原本分頁，回到頂部。
- 「加到手機主畫面」：`manifest.json`、`sw.js`、`media/icon-180/192/512.png`。
- 權限：`en.html`、`manifest.json`、`sw.js` 加入 guard 保護；`join.py` 同時接受英文欄位名。
- Roy 五件作品依畫面補回豐富提示詞（`data/gallery.json`）。


## 2026-12-26 — Secure member backend (Cloudflare Worker)
- Replace browser-held GitHub PAT mutation paths in both Traditional Chinese and English pages with GitHub OAuth sign-in and short-lived session tokens held in sessionStorage.
- Add Cloudflare Worker API, D1 schema and one-time seed for the current 2 members / 17 works; existing Pages media and avatar URLs are preserved.
- New uploads and avatars are stored in a private R2 bucket. Members are mapped by immutable GitHub numeric ID; the server ignores client-supplied owner identity.
- Server-side ownership checks now cover upload, avatar replacement, prompt edits, delete and reorder. New works appear at the top of the member gallery.
- Add 2 MB JPEG / 9:16 / prompt length checks, 20 uploads per member per rolling 24 hours, single-use OAuth state cookie and 12-hour signed sessions.
- Add Worker syntax, bilingual inline-JS, gallery validator, Guard and D1 seed regression tests.
- Deployment remains pending: Cloudflare resources, GitHub OAuth App and Worker secrets must be created by the owner; then update data/backend.json with the actual Worker URL and run integration / real-device tests.


- Compatibility bridge: Worker reads the protected main-branch gallery JSON (cached 60 seconds) and imports only new, validated items for members already present in D1. This preserves the host Roy's existing AI/GitHub upload and Daily Auto workflow while ordinary members use the secure website API. Existing D1 edits/deletions are never overwritten.
- Existing member identities are seeded with immutable GitHub numeric IDs (Roy 228278311; Nyck 352342935); mutable username reuse cannot claim their historical works.
