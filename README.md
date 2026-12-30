# pstack-codex

Lauren Tan 原版 pstack 的獨立 Codex 適配版本。保留技能名稱與原則架構，優先使用 Codex 原生工具；不是作者發布的官方版本。

- Upstream: https://github.com/lgs/lauren-plugins/tree/4dd1d05818d19792e7cd6e818f1667f95f7e1dbe/pstack
- 原版：0.15.36；固定 Commit: 4dd1d05818d19792e7cd6e818f1667f95f7e1dbe
- MIT License（保留 Lauren Tan 原版 copyright）
- 本包為 0.1.0 預覽版；已通過本機離線驗收，尚未完成所有 Codex 真實交互/外部服務整合驗收。

## 快速開始（macOS / Linux）

需要 Python 3.11+、Git 與已安裝/登入的本地 Codex。Node.js 24 建議用於計畫檢查；Bun、gh、Java/TLC 等按需，不自動安裝。Windows 原生未驗證。

在解壓後的 pstack-codex 目錄：
    
    python3 install.py --project /path/to/your/project

上列只是預覽，**不寫任何檔案**。檢查列出的有效配置及變更清單後：

    python3 install.py --project /path/to/your/project --apply

預設於指定專案安裝，不修改 ~/.codex 或你的其他專案。不覆蓋不相容配置，偵測到現存 [agents] 或 managed file drift 時停止，手動調整後再預覽。既有其他 TOML 欄位和 hooks 不會被整檔丟棄；安裝若需更新既有檔案，先備份到 .codex/pstack/backups/，失敗嘗試回滾。本工具不使用管理員權限。安裝時停止正在執行的 Codex 與其他安裝程序，以免同時修改檔案。

在該專案開啟 Codex、依原生信任機制確認專案與 /hooks 中的 hook 定義。未信任 hook 不會執行；不可跳過安全檢查。然後可直接呼叫 $poteto-mode 或 $poteto-help；不必先跑所有技能。

## 自訂配置

複製 config/overrides.example.toml 為專案外的 overrides.toml，僅填需要調整的欄位：

    python3 install.py --project /path/to/your/project --overrides /path/to/overrides.toml
    python3 install.py --project /path/to/your/project --overrides /path/to/overrides.toml --apply

第二行須在確認第一行結果後執行。只填已確定具備權限的 Codex 模型 slug；未指定模型則繼承。預設 medium，最多 4 子代理，無自動 PR/排程。模型/effort 是否可用由真實 client/方案決定；installer 只做本地結構檢查，不連線驗證帳號資格。全域/企業強制權限始終優先；專案 TOML 不得取代 sandbox。

## 工作流

- 33 個一般 Skills、24 個 Principles、22 個 Playbooks、2 個正式 Agent；索引：skills/poteto-mode/INDEX.md。
- 刪除 make-bot-ui 與 autopilot-full 路由；autopilot-stack 結束於人工審查。
- Hooks：精簡入口、前置檢查、驗證提醒、有限續行、子代理提示、checkpoint。Hook 是 defense-in-depth；不是完整 shell parser/沙箱；不能保證所有工具或包裝命令都被攔截。不同 client/版本需要實測。無遞迴為角色與 hook 策略，未證實所有 native spawn 路徑的硬封鎖。
- 自定 Agent 繼承 root sandbox。Comment Sicko 透過指示及部分可用 features 降權；並非獨立唯讀沙箱。需要強隔離時必須以真正唯讀會話或隔離 worktree 執行。四子代理上限由 native agents 設定，尚未實測。
- Scripts：Bun watch-pr 核心保留；bootstrap 不會自動安裝。check-plan 改成確定性 JSON DAG 校驗，舊版 checker 保留於 check-plan-upstream.mjs；worktree audit 唯讀且不 fetch；形式化 statechart 工具選用。
- 原生 Codex 執行調度；本包 pstack.py 僅負責持久化任務、lease、event dedup、log 與驗證證據，不是調度器。
- Automation：Benny 預設停用，手動 GitHub Issue/使用者輸入可依指示工作；外部排程、Slack/Linear 與 GitHub Issue webhook 需要自行配置、授權及整合驗證，並非隨包可執行服務。原版 adapter 範例保留作參考。影片模組只有 Skill 指令，使用已有渲染工具。

## 任務契約與驗證

由人類在專案內終端執行（需交互輸入 YES，Agent 不得替代）：

    python3 .codex/pstack/pstack.py begin --goal "Fix bug" --scope "src and tests only" --minutes 60 --iterations 10 --allow local-write --confirm-human
    python3 .codex/pstack/pstack.py status

只有特別需要才明確新增 --allow draft-pr、--allow merge（並提供 --pr N）、--allow background、--allow schedule 或 --allow install。契約不是權限提升，repo/branch/動作仍受原生管控。合併需要最新 PR 檢查、人工批准/分支保護與有效驗證；這些外部條件由 shipping Playbook 重新確認，hook 本身不是 GitHub 保護策略。不要把契約工具當成防止惡意本機程序自行寫狀態的安全邊界。

適用測試由 Agent 或使用者於驗證階段執行：
    
    python3 .codex/pstack/pstack.py verify -- python3 -m unittest discover -s tests
    python3 .codex/pstack/pstack.py status
    python3 .codex/pstack/pstack.py finish

verify 需要活動契約；保留命令名稱、exit code、head 及 working-tree 指紋。檔案改動讓先前證據失效；在測試期間寫入追蹤檔也會使驗證失效。非 Git 專案請先建立 Git repository，以便可追蹤的指紋。pause/resume 保留原契約到期限制，恢復後需核對證據。job-add/job-claim/job-finish 支援依賴及 lease；event-claim/event-finish 僅在選用 automation 和活動背景授權時可用；事件去重在本機專案狀態內有效，跨機器需外部共享鎖。狀態不記錄完整 transcript。

## 驗證

    python3 -m unittest discover -s tests -v
    node skills/poteto-mode/scripts/check-plan.mjs config/plan.example.json

離線 CI 已配置，GitHub Actions 會在上傳後執行（尚未運行遠端 Actions）。完整驗證報告：[docs/VALIDATION.md](docs/VALIDATION.md)。原版稽核與裁剪規格：[docs/cut-spec.md](docs/cut-spec.md)。歷史 guide、upstream-readme 與 upstream adapter 範例僅為原版歷史參考，不代表客製版可用的工具。

## 開發和上傳

將解壓後的整個 pstack-codex 目錄作為新 Git repository 的內容，上傳至 GitHub。不要上傳私有 task state、日誌、憑證、node_modules 或現有專案配置。原版授權 LICENSE 必須保留。
