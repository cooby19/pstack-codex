# pstack → Codex 裁剪規格與原始碼稽核

**日期：2026-12-29（台灣）｜規格候選 v1.0｜唯讀｜尚未實作**

## 0. 基線、證據與限制

- 上游：Lauren Tan 的 [lgs/lauren-plugins，固定 SHA](https://github.com/lgs/lauren-plugins/tree/4dd1d05818d19792e7cd6e818f1667f95f7e1dbe/pstack)；Commit `4dd1d05818d19792e7cd6e818f1667f95f7e1dbe`（2026-10-29 查得的提交）。不以可移動的 main 作後續基準。
- [原版 plugin.json](https://github.com/lgs/lauren-plugins/blob/4dd1d05818d19792e7cd6e818f1667f95f7e1dbe/pstack/plugin.json) 標示 0.15.36、MIT；[原版 Cursor manifest](https://github.com/lgs/lauren-plugins/blob/4dd1d05818d19792e7cd6e818f1667f95f7e1dbe/pstack/.cursor-plugin/plugin.json)；[完整 Git Tree](https://api.github.com/repos/lgs/lauren-plugins/git/trees/4dd1d05818d19792e7cd6e818f1667f95f7e1dbe?recursive=1) 回傳 truncated=false。
- Tree 內 pstack 573 個 blobs：58 核心 SKILL.md（34 一般、24 principles）、23 playbooks、12 Benny 檔案（含 3 skills）、48 非 statechart test 目錄腳本/配置/測試、376 statechart test 子樹、30 references、26 其他（文件、manifest、資產等）。分類互斥，非「573 個可執行功能」。
- 附件 evidence CSV 記錄 157 個已取得原文的檔案與 blob SHA，含全部 58 核心 Skills、23 Playbooks、2 Agent、全部 48 非 statechart test 子樹腳本與配置、Benny 全 12 檔案和部分測試/參考文件及 repo 根生成器。原文取得不代表逐行審查或通過測試；其餘文件/fixtures/資產未逐檔閱讀，完整靜態稽核尚未封板。未讀取使用者原有工作流，未執行任何上游腳本、未安裝、未改動原始碼或配置。
- 版本差異：pstack 最後相關修改 [c742dd61706fbacc1b95f1a20b7b988cf096ce6c](https://github.com/lgs/lauren-plugins/commit/c742dd61706fbacc1b95f1a20b7b988cf096ce6c) 將 orchestration 改成 agentic、移除 orch scripts。該固定樹沒有 pstack 根 scripts/、hooks/、config.toml、專屬 orchestration daemon。其他 sibling plugins 有 hooks，不能算 pstack 原版。Claude Code 轉譯見 docs/harness/claude-code.md 與根 scripts/generate-pstack-harness-trees.mjs；不是 Codex 原生 adapter。僅確認這個版本與該變更，未做完整跨 tag 歷史比對。
- 狀態標記：**原版**＝固定版本原文/樹證據；**客製**＝本對話確認的設計方向；**待核**＝尚未完成平台/行為/細節驗證。P0–P4 是建議優先級，並非使用者已授權實作。以下未特別討論的保留項目為規格建議、待確認。路徑預設相對 pstack/，可將其加到固定 blob URL 開啟。

## 1. Skills（34，另 24 原則於第 3 節）

每列對應 skills/<名稱>/SKILL.md。原有目錄/命名及獨立發現維持；僅路由入口和索引常駐，完整文件按需載入。原版 poteto-mode 是明確呼叫的 Skill，含多個自動路由條件；新增 Codex 啟動注入不等於原版功能。

| Skill／原版功能 | 裁剪規格及取捨 | 優先級／驗收 |
|---|---|---|
| poteto-mode：入口、原則、路由、角色路由、交付 | 改寫 Cursor Task/模型/AskQuestion；根不全量讀取，委派的 poteto-agent 仍完整讀 | P0；小任務不讀全部 skills，複雜命中正確路由 |
| setup-pstack：偵測模型、寫 Cursor MDC 規則 | 改寫為 TOML sparse overrides＋原生 config projection；預覽批准 | P0；未確認不變更、未知模型拒絕 |
| poteto-help：技能目錄與使用教學 | 保留，更新 Codex 路由/刪除項；references/prompting.md、recipes.md 待逐讀校對 | P1；只列可用功能與真實限制 |
| bro：快速直接的溝通提示 | 保留 | P1；不觸發工程改檔 |
| in-your-own-words：重述理解 | 保留 | P1；歧義時指出而非編造 |
| sharpen：精煉表達 | 保留 | P1；不變更事實 |
| figure-it-out：針對目標規劃一次性複雜工作流 | 改寫授權/預算；不等於背景無限自動化 | P2；可停止且有驗收目標 |
| how：調查機制、解說 | 改寫 explorer/explainer 模型角色，按複雜度啟動 | P1；引用可對照程式 |
| why：多調查者追根因 | 改寫為 Codex 角色；證據優先 | P1；根因與推測分離 |
| recall：恢復過去討論/證據 | 替換 Cursor transcript locator，原生恢復優先，只讀指定記錄 | P2；找不到明說 |
| ketchup：向使用者快速交代進度 | 保留，適配 Codex artifact/來源 | P1；區分已完成及待選 |
| ketchup-video：圖像摘要與字幕影片 | 選用；原版為渲染指示、沒有套件化專用影片 script | P4；不裝影片工具；失敗以文字回報 |
| teach：以實際內容教學 | 保留 | P1；不把教學當實作 |
| blast-radius：分析影響範圍 | 保留 | P1；列影響路徑與未知 |
| architect：設計、方案比較、風險 | 改寫多 agent；複雜才啟動兩案，runner references 保留 | P2；同驗收標準比較 |
| arena：多模型競案及交叉判定 | 改寫兩個 Codex 獨立 context；原版不同模型家族評審的能力不能宣稱等價 | P2；互不讀方案、主 Agent 依證據裁決 |
| swarm：平行 worker | 改寫 native dispatch；最多 4、禁止遞迴、依賴排序 | P2；同檔不競寫 |
| interrogate：獨立挑戰判斷 | 改寫風險驅動 review panel | P2；每結論有證據 |
| tdd：行為測試、紅綠重構 | 保留，依專案可用測試 | P1；正常、邊界、回歸證據 |
| benchmark-checklist：效能量測 | 保留 | P1；可重現基準、同環境比較 |
| no-comments：註解審查 | 改寫只刪重述程式、無價值/過時噪音；保留 why、契約、限制、授權及公共 API 文件 | P1；一般 review 納入，專家按需 |
| typescript-best-practices：TS 型別與品質 | 保留，僅 TS 任務 | P1；不能在其他語言盲目套用 |
| create-verification-skill：建立專案操作驗證 | 保留；偵測缺少主動建議，不擅建 | P1；確認後建，示範真實行為 |
| maintain-verification-skill：更新驗證方式 | 保留；追隨功能變更 | P1；修訂有新證據 |
| create-formal-verification-skill：建立模型檢查/證明方法 | 選用，按風險；依賴先確認 | P4；明確模型與 invariant |
| maintain-formal-verification-skill：維護形式化驗證 | 選用；與模型/實作同步 | P4；改動後重驗證 |
| statechart：TLA+/TLC 模型圖、反例與報告 | 選用；保留原始工具鏈 | P4；小模型與反例 fixture 正確 |
| correct：對錯誤更正 | 保留，修正以證據為基礎 | P1；不掩蓋前次錯誤 |
| reflect：調查聊天與工作流，review/synthesis | 改寫先提出改進、顯示 diff，使用者批准才更新；不編輯 plugin cache | P3；未批准無持久化修改 |
| automate-me：辨識與提煉重複工作 | 改寫為選用 automation 提案，不自動部署 | P3；批准才新增 |
| show-me-your-work：記錄重要進展/快照 | 改寫原生可觀測性＋精簡 decision log；不預設錄製敏感資料 | P2；有可追蹤輸出 |
| make-bot-ui：特殊 bot web UI/環境整合 | 刪除；不拉 Tailscale 或專屬 bot 整合 | P0；索引和呼叫均無殘留 |
| unslop：去除冗長或機械化表達 | 保留 | P1；不刪除關鍵資訊 |
| technical-writing：技術寫作、讀者負擔 | 保留 | P1；能追溯事實 |

外部前提：deslop、control-ui、control-cli 等來自 cursor-team-kit，不是這 34 列；create-skill 可由平台能力替換。保留行為，不安裝 Cursor 專屬 plugin；凡依賴外部技能的路由都要改為 Codex 可用工具或清楚降級。當前規格不新增正式 Skill 取代整個原版結構。

## 2. Playbooks（23）

路徑 skills/poteto-mode/playbooks/<名稱>.md。原版主要為 Agent 指示，不是當然具備機械執行的狀態機。

| 檔案（省略 .md）／原版功能 | 客製規格與理由 | 優先／驗收 |
|---|---|---|
| investigation：調查 | 保留只讀與引用 | P1；調查不任意改碼 |
| bug-fix：重現、修復、回歸 | 保留；先重現或說明不可重現 | P1；回歸證據 |
| feature：需求到驗證 | 保留；超出範圍詢問 | P1；驗收需求對照 |
| refactoring：改結構/維持行為 | 保留；不隱藏行為變更 | P1；行為前後一致 |
| prototype：實驗驗證設計 | 保留複雜兩案 | P2；同標準、用結果選 |
| visual-parity：畫面對照 | 保留合法自有/授權 UI 的驗證；避免複製未授權專有介面 | P2；實際畫面證據 |
| perf-issue：量測、定位改善 | 保留 | P1；基準、回歸、噪音 |
| hillclimb：反覆改良 | 改寫時間/迭代/資源等上限；不因無改善持續 | P2；到限停止並保留最好結果 |
| runtime-forensics：真實執行調查 | 改寫 Cursor 工具通道 | P1；有 runtime 證據 |
| trace-forensics：trace 分析 | 保留；資料不足說明 | P1；證據鏈 |
| authoring-a-skill：建立技能 | 保留，工作流變更需批准 | P1；結構與可用性檢查 |
| eval：評估 Agent/方案 | 保留；固定樣本和準則 | P2；可重現 |
| opening-a-pr：開 PR、描述、驗證 | 改寫依專案判定；未設策略先本機/不發布（建議） | P2；未授權不 push |
| babysit：監控 PR、判讀 CI/review | 改寫按需到 merge-ready；Bugbot triage 換通用 review | P2；checks 未知不判綠 |
| shipping：合併及後續 PR stack | 改寫一次性授權，綁 repo/分支/PR/scope/期限；禁止超範圍 rebase、force-with-lease 等 | P2；head 變更重驗；未授權不 merge |
| worktree-cleanup：稽核清理 | 改寫只在平行變更需隔離時建立；清理前確認 | P2；dirty/unpushed worktree 不刪 |
| autonomous-run：目標謂詞與執行契約 | 保留、明確範圍/預算/高風險禁止/停止 | P3；遇授權外操作停 |
| orchestrate：長期大型 program，owner/verifier/依賴 | 改寫最多 4、無 sub-coordinator；Codex 原生調度；原版 10 左右/協調者及三層不採用 | P3；每 PR 一 owner、head 綁 verdict、重啟能恢復 |
| autopilot-full：全自動 build/verify/ship | 刪除；將 stack 仍引用的共同驗證步驟獨立提取 | P0/P2；無斷鏈、無自動 merge |
| autopilot-stack：完成一組 PR stack | 改寫成審查前交付，不能沿用 full 的合併權限 | P2；交付 stack、link/證據，人工審查 |
| session-pickup：工作續接 | 改寫持久化 checkpoint＋重新核對證據/授權 | P2；過期結果不當作完成 |
| pause-safely：安全停機/交接 | 保留；不附帶危險 cleanup | P1；明確未完成清單 |
| multi-phase-plan：分階段和機械檢查 | 保留 check-plan；按依賴、驗證點 | P2；違規計畫拒絕或明示 |

合併、push、部署、刪除等不是「完成任務」就自動得到權限；PR 的 merge-ready 需分支保護、必要 CI、review、無阻擋和目前 head 證據。失敗/不可用明確標 blocked，不以文字好看取代證據。

## 3. Principles（24）

路徑 skills/principle-<slug>/SKILL.md。原版皆為獨立文件；入口以原則連到行為。強制的是品質證據和權限底線；其他視任務取捨，不硬觸發每個原則。

| slug／原意 | 裁剪方向／驗收 |
|---|---|
| laziness-protocol：避免無謂工作 | 保留；最短有效流程，不減少必要驗證 |
| foundational-thinking：基礎思考 | 保留；可解釋實際機制 |
| redesign-from-first-principles：從根本重設計 | 改寫；超出任務範圍先確認，不擅自改架構 |
| attack-the-premise：挑戰前提 | 保留；指出錯誤與證據 |
| subtract-before-you-add：先減再加 | 保留；檢查能否消除複雜性 |
| minimize-reader-load：減少閱讀負擔 | 保留；不省略關鍵風險 |
| outcome-oriented-execution：結果導向 | 改寫；成果不能越權，對照驗收 |
| experience-first：真實體驗 | 保留；可執行驗證替代純猜測 |
| exhaust-the-design-space：多方向探索 | 改寫；複雜問題兩個獨立方案為預設 |
| build-the-lever：建立可複用工具 | 改寫；重複性/可重現性/風險足夠才建 |
| model-the-domain：領域建模 | 保留；實體/狀態契約明確 |
| boundary-discipline：邊界紀律 | 保留；不跨越未授權資料和模組邊界 |
| type-system-discipline：型別紀律 | 保留，具型別語言適用 |
| make-operations-idempotent：冪等 | 保留；重試不重複副作用 |
| migrate-callers-then-delete-legacy-apis：遷移後刪舊 API | 改寫；公開/已上線先相容和遷移，未上線可直接替換（確認使用方） |
| separate-before-serializing-shared-state：分離共享狀態 | 保留；明確資料 owner/同步責任 |
| prove-it-works：證明有效 | 強制；驗收證據、失敗和未知明示 |
| fix-root-causes：修根因 | 保留；未知根因先調查 |
| sequence-verifiable-units：可驗證小單元 | 保留；每階段能被測試 |
| test-behavior-not-implementation：測行為 | 保留；避免 brittle 測試，適用時強制行為證據 |
| explain-the-number：解釋數字 | 保留；數據含來源、單位、限制 |
| guard-the-context-window：保護上下文 | 改寫；主 Agent 動態委派，摘要附證據；不可因摘要丟失授權 |
| never-block-on-the-human：不為低風險阻擋使用者 | 改寫；可逆且授權內自主；越權、不可逆、重大選擇詢問 |
| encode-lessons-in-structure：教訓固化 | 改寫；提出變更並預覽，批准後才寫 |

P0：權限、證據、路由核心；P1：其餘原則逐項更新；P2：多方案/委派。驗收：每個原則有適用/不適用例；只引用本次已讀的原則；不能把流程偏好升格成超越原生安全政策的硬限制。

## 4. Subagents

| 上游檔案/位置 | 原版 | 客製規格 |
|---|---|---|
| agents/poteto-agent.md | 讀取 poteto-mode 完整文件，執行分派工作 | 保留名稱與原定義意義，Codex TOML custom agent adapter；完整讀入口，其他按需 |
| agents/comment-sicko.md | 獨立嚴格註解審查角色 | 保留正式角色，僅無意義註解；預設限制寫權，提供建議 |
| poteto-mode/SKILL.md、setup-pstack/SKILL.md | Grok 4.7 xhigh fast / Opus 5.5 xhigh 角色配置 | 角色預設 Codex 可用模型及 medium；按任務升級 high 等，不猜測 slug |
| how/references、architect/references、reflect/references、arena/SKILL.md、swarm/SKILL.md、interrogate/SKILL.md | 動態角色 prompt、不同模型家族、扇出 | 動態分派 explorer/implementer/judgment/arena/swarm/reviewer 等；不為每個建正式檔 |
| orchestrate.md、swarm/SKILL.md | worker 自驗、PR verifier | 客製獨立 Verifier 角色；高風險/複雜由非作者檢驗當前 head |

- 主 Agent 最多 4 個同時運行子代理（不含主 Agent），禁止再次建立子代理；用 native 限制及調度檢查雙層實現。當前官方文件明列 agents.max_concurrent_threads_per_session、舊 max_threads 別名；該計數是否包括 root，以及遞迴硬限制對選定版本的精確鍵，**待實測**；不盲寫 max_depth。
- 本地 custom agent TOML 放使用者或專案 Codex agent 配置目錄；角色模型/effort、sandbox 等以官方 schema 支援為限。動態角色是 task prompt，不是假造新模型。模型升級記錄原因、剩餘預算；若原生不支援執行中更換，結束/重啟角色，保留前次證據。
- Reviewer/Verifier 預設唯讀；實作者只寫指定目錄/分支；是否能細粒度隔離 MCP、網路、path 白名單需實測，prompt 約束不是 sandbox。必要時用隔離 worktree＋外層權限。
- P2 驗收：並行第 5 個排隊、子代理不能再 spawn、寫越界拒絕或不派發、Arena 兩獨立 context、風險 panel 數量動態、同一 head verifier 獨立證明。失敗無可用模型時明確降級而非悄悄換平台。

## 5. Scripts（實際路徑和版本差異）

根為 skills/poteto-mode/scripts/（S）、skills/statechart/scripts/（F）、skills/show-me-your-work/scripts/（D）。原版腳本非全部 Bun：check-plan 是 Node .mjs，worktree-audit 和 log 是 Bash，statechart launcher 可選多 runtime。保留相容性優先，不強制統一每個腳本語言。

| 原檔 | 機制/依賴 | 裁剪／驗收 |
|---|---|---|
| S/bootstrap.ts | Bun、package.json/bun.lock SHA256；缺依賴自動 bun install --frozen-lockfile 後重啟 | 改寫：缺依賴只報告，批准才安裝；P0，拒絕時無網路安裝 |
| S/package.json、bun.lock | commander 14.0.0；bun-types/TS 開發依賴，原 lock | 保留，鎖版並檢測；P0，環境可重現 |
| S/check-plan.mjs、check-plan.test.ts | Node CLI 解析多階段計畫，機械檢查格式/規則，測試 Bun | 保留；P2，正常/非法計畫及 exit status |
| S/worktree-audit.sh | Bash、Git worktree 盤點與狀態 | 改寫為明確唯讀；P2，dirty/unpushed/對應 repo 正確，無刪除/修復 |
| S/watch-pr/watch-pr | Bun launcher、bootstrap | 保留入口，適配批准 | 
| S/watch-pr/cli.ts | CLI 參數、輪詢/timeout、render | 保留核心、預算和取消；P2 |
| S/watch-pr/github.ts | gh CLI、GitHub 資料、併發查詢、正規化 checks | 保留，連線/權限錯誤不得視為通過；P2 |
| S/watch-pr/policy.ts | PR snapshot、merge 條件、stack 判定 | 保留核心判定；P2，明確等待/阻擋/ready |
| S/watch-pr/render.ts | 可讀表格與 JSON | 保留，供 native Agent 結構化讀取；P2 |
| S/watch-pr/types.ts | PR 型別與狀態模型 | 保留，區分 unknown/error；P2 |
| S/watch-pr/cli.test.ts、github.test.ts、policy.test.ts、fakes.test-helper.ts | Bun 測試、fake runtime | 保留 fixture 回歸；P2，無必要網路 |
| S/watch-pr/tsconfig.json、types.compile.ts | TS strict 型別驗證 | 保留，P2 |
| D/log.sh、references/decision-log-template.tsv（skills/show-me-your-work/ 下） | Bash TSV 記錄 | 改寫保留關鍵決策、驗證、SHA、時間；P2；機密不入 log、並行寫一致 |
| snapshot.sh | show-me-your-work 指示中提到，但該 pin Tree 無此檔 | 待核缺失/歷史版本；原生可觀測性優先，不宣稱可執行 |
| Orchestrator scripts | 固定 pin 已刪除 | 不移植已不存在的 orch/；新增最小持久化狀態/相依管理而非另寫調度器；P3 |
| Session Transcript | recall/reflect/session-pickup 等文字行為；無單獨 transcript parser 於該 Tree | 原生 resume/事件先用；必要時讀指定本機記錄，格式版本測試；P2 |
| Ketchup Video | 影片 Skill 指示，無獨立 runtime script | 選用 P4；只在需要時使用已批准渲染工具 |

### 形式化驗證（F，P4）

原版核心架構支援 Node ≥22.18、Bun ≥1.1.5、Deno ≥2 的 launcher 選擇；真正模型檢查依賴 TLA+ / Java / TLC 等環境，確切安裝方式、版本和平台相容性待實測。不把 check-plan 當形式化證明。

| 原檔 | 責任及處理 |
|---|---|
| statechart、statechart.ts | CLI/runtime 選擇、參數、子程序；維持 |
| run.ts、worker.ts、pipeline.ts、ir.ts | 執行/程序管理、編譯、共同 IR；維持，限制資源及取消 |
| frontends/config.ts | TLC config 解析 |
| frontends/dot.ts | DOT graph 解析 |
| frontends/messages.ts | TLC 訊息解析 |
| frontends/marks.ts | 查驗標記、反例抽取 |
| frontends/spec.ts | 規格/SANY 資訊 |
| frontends/trace.ts | 反例 trace |
| frontends/value.ts | 模型值解析 |
| frontends/verdict.ts | 工具輸出判定 |
| frontends/view.ts | view 設定檢查 |
| passes/annotate.ts | 反例/標記與終止註解 |
| passes/label.ts | 圖標籤/父子狀態 |
| passes/lift.ts | 分層提升轉移 |
| passes/loop-check.ts | loop 檢查 |
| passes/paths.ts | 路徑圖 |
| passes/reach.ts | 可達性 |
| passes/region-check.ts、regions.ts | region 劃分與檢查 |
| backends/cfg.ts | 產生 TLC config |
| backends/mermaid.ts | Mermaid 視覺輸出 |
| backends/plain-text.ts | 文字/訊息輸出 |
| backends/report.ts | 報告 |
| package.json、tsconfig.json | 工具/型別配置 |
| test/ConfigOracle.java、chart.test.ts、cli.test.ts、config-fuzz.test.ts、corpus.test.ts 等 | oracle、unit、CLI、fuzz、corpus；保留全部 fixtures 不裁掉；本輪未逐檔讀 376 個 test 子樹項目 |

驗收：未安裝 Java/TLC 時清楚建議，批准後採版本固定工具；正反例、死鎖/違例、超時、取消、記憶體限制、輸出圖與反例一致；不允許模型低估真實系統後宣稱已證明全部實作。

## 6. Hooks（全部是新增的 Codex 客製層，不是原版移植）

固定樹無 pstack/hooks 或 hooks.json。原版對應來源為 poteto-mode 路由、opening-a-pr/babysit/shipping、pause-safely/session-pickup、prove-it-works、show-me-your-work 等文字指示。Sibling advisor、continual-learning 等有自己的 hooks，排除，不引入。Codex [Hooks](https://developers.openai.com/codex/hooks) 文件確認當前本地客戶端事件；版本/使用介面差異仍要測。

| 事件／類別 | 客製規格與原版語義來源 | 優先／驗收 |
|---|---|---|
| SessionStart／注入 | poteto-mode 路由、索引精簡；startup/resume 時提供模式與狀態 | P0；輸入短、無全量 skills |
| UserPromptSubmit／注入 | 只模式切換/恢復；一般 prompt 不重複載入 | P0；普通 prompt 無噪音 |
| PreToolUse／阻擋或提醒 | 原生 sandbox/approval/rules 優先；補高風險操作與 PR size policy | P0；受保護工具在執行前被拒；不足覆蓋明示 |
| PR Size Gate／提醒或阻擋 | opening-a-pr、blast-radius；不是原生獨立事件；專案可 set strict；threshold 按設定 | P2；未設定不阻擋，超標顯示原因；strict 可拒相應發布操作，不能保證攔所有工具 |
| PostToolUse／狀態/提醒 | 更新驗證有效性；階段末跑適用測試，不每個工具執行必跑 | P1；新變更令舊結果失效；重複事件冪等 |
| Stop／有限續行 | prove-it-works；任務型態驗收，缺必要證據才要求下一輪 | P1；no-change/read-only 不誤觸發；stop_hook_active、次數/預算；
| Stop retry／有限續行 | autonomous-run/hillclimb；預算耗盡或 blocker 回報，禁止無限循環 | P1；到上限一定停，不假裝完成 |
| SubagentStart／注入 | poteto-agent 完整入口、role scope/權限原生定義 | P2；角色有上下文，沒有遞迴 |
| SubagentStop／結果檢查 | 工作範圍、證據、verdict；只必要時有界續行 | P2；缺證據可回補，重複失敗停 |
| PreCompact/PostCompact／狀態 | guard-context、session-pickup；checkpoint 及恢復必要資訊 | P2；驗證權限/基準 SHA 未丟，具體注入/恢復機制按版本測 |
| SessionEnd/Interrupt／狀態 | pause-safely、決策 log；快速保存交接，不做不可逆操作 | P2；最多 3 秒終止 hook 預算，無 merge/delete |

官方特別限制：PreToolUse 可阻擋支援工具；PostToolUse 發生於副作用之後，不能回滾；Stop 的 block 是要求續行而非否決已完成 turn。多符合 hook 可同時執行並疊加，故狀態需鎖/冪等。新或變更的非 managed hook 需要使用者 trust；不能用指示假裝已信任；不使用 bypass。Cloud orchestration 與 local execution 支援面不同，不能假設本機 hooks 會在所有雲端任務生效。

## 7. Configuration

| 上游證據／原版配置 | 客製規格、原生能力 | 優先／驗收 |
|---|---|---|
| plugin.json、.cursor-plugin/plugin.json | 原版 metadata；Codex plugin manifest adapter 待選；保留 MIT、命名和歸屬 | P0；不冒充作者發布 |
| setup-pstack/SKILL.md | 原版 ~/.cursor/rules/pstack-models.mdc alwaysApply、整檔重寫；large=xhigh；原版 medium 預算對應 high，不等於客製 medium effort | P0；原生 config.toml model_reasoning_effort=medium 可用才設 |
| poteto-mode 角色預設與 setup role 表 | 改為角色預設＋動態升級；用原生 agents 設定和 agent TOML | P2；角色有可用模型，無跨平台依賴 |
| arena/architect/interrogate runner list；reflect panel | 原版 panel 依 list 長度固定，本規格按風險/數量 ≤4 | P2；複雜兩方案，其他按需 |
| 原版無 pstack TOML | 客製 TOML 單一政策來源，僅使用者 overrides＋schema 版本；預設值留於有版本的規格 | P0；空 override 得到預設、unknown keys 拒絕 |
| 原版 Cursor MDC 覆寫與 plugin defaults | 客製 trusted project 可覆寫工程策略，不放寬強制限制；原生 managed security/approval/sandbox/rules 高於自定規則 | P0；不受信任專案不載入其覆寫，越權失敗 |
| Hooks 無原版 | 客製集中 native hooks.json，避免 config.toml 同時宣告同 handler；支援 user/trusted project/system scope | P0；每個事件只執行一次設計 handler，trust 未完成有提示 |
| Benny templates/configuration.example.yaml | 原版 Slack/Linear 選項、路由、預算、模型、Draft PR；將使用者邏輯配置集中 TOML、adapter 產出必要映射 | P3；預設不安裝、不啟動 |
| docs/harness/claude-code.md、repo scripts/generate-pstack-harness-trees.mjs | 原版生成 harness tree 支援 Claude Code；新增 Codex adapter，不能視為原本支援 Codex | P0；來源與產物可追蹤 |

邏輯優先級（建議）：原生強制政策/平台實際權限 > 任務明確授權（只可縮限） > 受信任專案的工程覆寫 > 使用者 pstack 覆寫 > 有版本的預設；原生 config precedence 與政策合併仍依官方 schema，不能靠一個 TOML 取代。統一管理指「pstack 是政策來源」，不是覆蓋所有 Codex 其他設定。原生檔是投影，保留非 pstack 管理欄位。Setup 流程：檢測 → schema/模型/版本驗證 → effective config diff → 人工批准 → 備份/原子更新 → 驗證/rollback；初次更新與遷移同規。若檔修改與預覽時不同，停止重算。不能在研究階段生成有效設定/安裝。

## 8. Automation

Benny 路徑 automations/benny/；原版有 12 檔（3 Skill、4 references、3 templates、2 root docs），是安裝/自動化 prompt 與 adapter 規格，並非 pstack daemon。原版 Slack 來源、Linear tracker、Cursor Automations/Actions 與安全控制軟體；預設樣板含 poll 45 秒、repro 60 分鐘、fix 90 分鐘等，不直接沿用成客製固定預算。

| 原檔 | 原版功能 → 客製處理 | P／驗收 |
|---|---|---|
| README.md、FOR_AGENTS.md | 安裝與 triage→reproduce 自動流程；改為 Codex 選用模組 | P3；未啟用 0 工作 |
| skills/setup-benny/SKILL.md | 設定 Cursor automations、Slack、repo tracker、control skills；重寫 native-first | P3；缺連線僅提案、不裝 |
| skills/triage-issue-reports/SKILL.md | 問題分類、來源回應、tracker/routing；改 GitHub Issues 或直接描述，Slack 選用 | P3；重複事件不重複建 ticket |
| skills/reproduce-and-fix-issues/SKILL.md | 重現→修正、驗證→Draft PR；保持契約，分類/重現後經授權才修 | P3；無授權不改碼/no PR；已授權 draft-only |
| references/control-adapter.md（reproduce skill 下） | 安全目標 app 操作 adapter；換 Codex/專案允許工具 | P3；受限環境驗證 |
| references/feature-map.example.md（同上） | 對應功能與驗證 | P3；專案化 |
| references/verify-existing-fix.md（同上） | 現有修復驗證 | P3；避免重複修復 |
| references/routing.example.md（triage skill 下） | 路由與 owner | P3；無擅自通知 |
| templates/configuration.example.yaml | 原配置；轉 TOML，以 adapter 生成必要原生配置 | P3；Slack/Linear 缺省 disabled、draft-only |
| templates/triage-automation-prompt.md | 觸發 triage | P3；手動/明確配置事件 |
| templates/reproduce-automation-prompt.md | 觸發 repro worker | P3；驗證授權/租約 |

其他整合逐項：
- PR 監控＝watch-pr + babysit；原生連線/事件優先，必要時 bounded polling。直到 merge-ready，不暗中 merge。
- 背景任務＝autonomous-run/orchestrate；啟動前確認目標、repo/ref、允許動作、預算、到期/停止條件、交付物。不預設新 daemon。
- 定時＝選用明確排程；原生 App Scheduled 支援則優先。CLI 無 Scheduled UI，必要時外部排程呼叫 codex exec，需額外批准；本機排程需機器及 App 可用。
- 事件＝原生 GitHub 支援的事件類型優先。**官方目前列出 PR activity，而非 GitHub Issues 事件**；Issue 來源可以讀，但新 Issue 自動觸發尚無文件證明。需要選用 webhook/外部排程、最小權限、事件去重、租約及恢復。
- 跨 session＝session-pickup、pause-safely、decision log。原生 resume + 自己的 durable checkpoint；重啟重查 HEAD、worktree、PR、驗證基準、授權是否過期/撤銷。
- 自我改善＝reflect、automate-me；只自動發現與提案，方案 diff 批准後才由 setup 安全更新。
- L0–L1（建議定義）預設：L0 手動觸發/唯讀；L1 任務授權下的有限本機讀寫或只讀監控，不預啟排程。L2 授權背景/PR、L3 自主 shipping 若另有明確契約，不屬於預設。等級名稱及界線仍待使用者確認；不取代平台權限。
- 事件資料來自外部、不可信；issue/comment/prompt injection 不得取得額外權限。鎖 key = repo＋issue/PR，事件 id 或 fingerprint 去重；atomic claim/lease 到期/reconcile；即使 crash 重試不能創建重複 Draft PR。無 daemon 以原生執行器或明確排程為主。

## 9. 整體架構與共用契約（設計，非實作）

1. Configuration 提供有效工程策略與原生權限投影。
2. Hooks 啟動只注入入口路由和 checkpoint，執行前/後核對安全和證據。
3. Skills 負責單一能力；Principles 定義決策品質；Playbooks 組合能力，以驗收點前進。
4. 父 Agent 決定風險/複雜度；Subagents 原生調度、角色隔離、結果證據。
5. Scripts 處理確定性檢查/監控/持久化；不能另寫一套 Codex agent 調度器。
6. Automation 最後建立在相同安全/驗證/狀態之上，預設不啟用外部觸發。

共用任務記錄（建議欄位，不是新 schema 實作）：task_id、上游/專案 repo/ref、goal、scope、allowed actions、actor、budget/expiry、phase/dependencies、worktree、changes/head SHA、verification command/result/timestamp、review/verdict、pending user decisions、last event/lease。不可記錄 token、密鑰、完整聊天或敏感 issue 原文。任何寫入、commit、PR、merge、網路與排程依各自授權。狀態只用 pending/running/blocked/verified/handed-off/failed 等可解釋狀態，verified 綁當前證據，不等於 merged。任務更動、head 變更、授權過期都重新驗證。

## 10. 實作優先級與階段驗收（尚未開始）

| 順序 | 範圍 | 依賴 | Gate／必要負面測試 |
|---|---|---|---|
| P0 | pin、完整 manifest/缺漏補核、授權、config/入口、原生 sandbox、去除 Cursor 強耦合路由及 make-bot-ui/autopilot-full | 無 | 固定 SHA、MIT；預覽不動檔；越權拒絕；未知模型/設定安全失敗；無 dangling references |
| P1 | 日常 Skills、Principles、bug/feature/refactor/investigation、no-comments、TDD、驗證 Skill 提示、基本 Stop | P0 | 小任務不召喚多代理、不執行不相關測試；無效註解才能刪；失敗/缺證據不報成功 |
| P2 | native Subagents，Arena、review/Verifier、watch-pr、worktree audit、check-plan、log、session pickup、有限 shipping/babysit/stack | P0–1 | 4 併發、no recursion、唯讀權限、PR head 綁驗證，dirty 不刪；取消與跨 session crash 恢復；timeout |
| P3 | Orchestrate、Autonomous run、Benny、reflect/automate-me、事件排程可選 | P0–2 | 無 contract 不啟動；重複事件/lease 失效不重複 PR；draft-only；未經人審不更新配置；不建 daemon |
| P4 | 形式化驗證、statechart、ketchup-video 等選用模組 | P0–2 | 缺依賴不自裝，批准後可重現；負例/模型限制；無影片工具清楚降級 |

全域驗收條件：所有保留檔案或改寫後的等價路由都在索引中、無已刪功能引用、可追溯上游 path/blob、至少正例與負例、原生工具權限以實際測試證實、更新可 rollback、適用 client/最低版本記錄清楚。P0 必須封閉待核安全事項才允許後續部署；這份規格不授權任何實作。

## 11. 尚未核實、不能標為已完成

| ID | 待核項目 | 完成條件 |
|---|---|---|
| U01 | Tree 完整但原文未全覆蓋（157 已取得且包含 repo 根 generator；其餘 references/guide/corpus/doc/assets），尚未逐檔逐行審查 | 針對 573 blob 逐項標記 code/docs/fixture/asset，剩餘必要文本取回、審查；資產/生成物以 hash 和用途歸類 |
| U02 | 全部歷史版本差異 | 選定舊版 SHA，逐檔 diff；不假設此前提到的 orch script/Hook/parser 存在 |
| U03 | 實際 Codex CLI/App 版本、登入/方案、OS、可用模型 slug/effort | capability matrix 和最小試驗；不讀使用者舊工作流 |
| U04 | native concurrent threads 計數是否包含 root、遞迴硬限制及 dynamic spawn 參數 | 選定 client/version 實測，第 5 子代理拒絕/排隊，子代理不得 spawn |
| U05 | Hook event/匹配器/工具名/語義/失敗模式、local/cloud 支援 | 按版本正負測試與 trust，驗證不被 wrapper/其他 tool 繞過；安全政策未達就不標硬阻擋 |
| U06 | config precedence、project trust、角色 sandbox/tool connector 細粒度、投影安全 | 真實 isolated fixture；不可放寬 enforced policy、無關欄位保持 |
| U07 | Python/Node/Bun/Bash/Git/gh/Java/TLC 等可用版本、platform portability | 固定 lockfile、依賴核可、測試矩陣；不執行未批准安裝 |
| U08 | watch-pr 權限/分支保護/GitHub checks、merge-ready 和 PR 發布規則 | 測試 repo 模擬 pending/failed/unknown/conflict/stale head，不用真實 PR 寫入 |
| U09 | 原生 Scheduled GitHub Issue trigger、運行條件以及 event dedup | 先確認官方支援的事件與可用方案；unsupported 則明示需 opt-in adapter |
| U10 | persistence schema、競爭鎖、資源預算、PR size threshold、L0/L1 定義 | 使用者確認策略，測 duplicate/crash/expiry/retry；不替使用者猜固定值 |
| U11 | source refs 中 snapshot.sh 缺失、刪 full 後 stack 共用流程、sibling external call、生成器 | 全部 retained references resolve；缺失以 native 機制替代並標記 |
| U12 | 全部 runtime tests | 未執行。未來在批准的隔離環境跑原版與客製回歸、前後對照；禁止將靜態證據充當運行成功 |

## 12. 官方技術文件（2026-12-29 查閱的線上版本，非 immutable）

- [Skills](https://developers.openai.com/codex/skills)：按需載入/技能發現；本地 .agents/skills，plugin 形式另有規範。
- [Subagents](https://developers.openai.com/codex/subagents)：本地自定 Agent、模型、推理、並行設定；依實際 client 版本。並行會增加 token 使用。
- [Configuration reference](https://developers.openai.com/codex/config-reference)：模型、推理、sandbox/approval、受控要求、cloud/local scopes；支援值隨模型變化。
- [Hooks](https://developers.openai.com/codex/hooks)：事件、trust、阻擋/續行、合併多 hook 來源。
- [Non-interactive](https://developers.openai.com/codex/noninteractive)：codex exec、JSONL、預設唯讀、CI 和 auth；不需要自行打造 agent runtime。
- [Scheduled tasks](https://developers.openai.com/codex/app/automations)：App/Web 排程、支援的事件、CLI 限制，以及本機任務運行條件。

**稽核結論：**八模組的裁剪方向已整合，但「正式規格候選」不等於「完整逐檔審查通過」；源樹清單已固定且核心技能/原則/Playbooks/腳本已取回，尚需補核 U01–U12，尤其是 runtime 授權能力。在使用者確認前不開始實作。
