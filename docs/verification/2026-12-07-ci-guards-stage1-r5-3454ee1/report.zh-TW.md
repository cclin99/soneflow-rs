# CI 防漏網階段一：第五輪獨立驗收

**總判定：PASS。阻擋 0；R4-U1 已關閉；更正項 C5-1 為 docstring 用詞精確性，不影響完成條件。** 本輪未修受驗碼、commit 或 push。

日期：2026-12-07（Asia/Taipei）；驗收者：Astra。固定受驗 `3454ee1c53f0d7e96b92dd6889b5f801cb67e660`，前輪 `6beda5e`，產品基準 `615d65b`。HEAD 已自行核對；detached HEAD 是隔離驗收準備方式，沒有 remote，非錯誤快照。

BRIEF-r5 SHA-256：`5f3de450e419f33d2a18c14affcae2710e0ac29fc1d27c6f7982938dce2b0e81`。原 brief 的 CI 欄仍為 placeholder；協調端補入 **47716350589** 的原始 REST metadata/jobs、normalized jobs、完整 log 與 annotations。本輪獨立確認 head SHA、workflow_dispatch、completed/success、raw total_count=19=raw jobs=normalized jobs；未修改原 brief bytes，也未把最初缺件繼續列 BLOCKED。execution-log-r5 僅當作待驗說法。

固定五條完成條件及 X/Y 決策已在開工前記於 `scope-and-decisions.md`；未放寬。威脅範圍限 workflow 頂層、受檢 job 與計入步驟中的靜默漏跑；非計入步驟改環境、平台本身行為、會令 CI 變紅的寫法不列靜默繞過。本輪結果不等於窮盡所有可能的 YAML/shell 程式。

## 驗收結果

| 項目 | 判定 | 證據 |
|---|---|---|
| R5-V2 | PASS，R4-U1 CLOSED | 本機 88/88 unittest、現況 checker exit 0；33 個歷史 mutation、兩份 U1 輸入及三個新窄範圍寫法共 38 次 checker 全被拒絕（exit 1/2）。新 CI 主組 322 tests（含此檔 88）、另組 10，checker ok。 |
| R5-V5 | PASS，附 C5-1 | docstring/CONTRIBUTING 的計入步驟純淨化、結構及非計入步驟限制與實作一致；只有 selector 變數用詞比實作的合法路徑選項更窄。CHANGELOG 四條逐句核對成立。 |
| R5-V1 | PASS（CI）；本機為使用者自跑回報通過 | 新 CI 兩個 Linux MSRV job 的兩條 locked checks 各有 Finished；msrv 區段對 6beda5e 完全相同。明示沿用第一輪 1.87 紅燈證據，本輪沒有本機 cargo check。 |
| R5-V3 | PASS | cargo-deny 0.20.2 四項 exit 0；deny.toml/Cargo.lock 零差異；明示沿用首輪移除 BSD-2-Clause 時 numpy 被拒絕的金絲雀。新 CI 授權命令成功。 |
| R5-V4 | PASS | 六個產品路徑對 615d65b 空 diff；只四個預期檔變動。19/19 CI jobs success、21 個 skipped 與第四輪一致；無新豁免、兩 annotations 為空。獨立比較所有實際 run 命令，沒有減少測試或其他舊命令。 |

## R4-U1 與結構修正

`tools/ci_test_lists.py:631–676` 對 cargo-test/collect 計入步驟逐命令檢查類別；`679–699` 對 coverage 同樣要求每條都是計入的 llvm-cov --test；`702–715` 對 tools 僅允許直譯器開頭的 unittest；`718–750` 對 py 僅允許合法 selector 與唯一 pytest。已無任意 cargo/python 開頭即可放行或 ASSIGN_RE 的分支。

歷史 `new-mixed-cargo-runner` 與另附 `input-astra-r4u1-cargo-runner` 均 exit 2，原因明確為計入 unittest 步驟只能有 unittest 命令。`input-claude-r4u1-python-c` 亦因同一規則 exit 2。這些 payload 只作為 workflow 字串保存及解析，沒有執行任何 runner 或 python -c 寫檔內容。R4-U1 的指定兩案與寬鬆放行根因已關閉。

selector 的 regex 與 `parse_py_job:728–745` 要求 cond=path1、兩分支同變數、兩路徑符合 PY_PATH_RE、僅能在 pytest 前出現一次；因此該特例不接受命令替換或非 Python 路徑，也沒有執行非測試外部程式的例外。C5-1 的文字差異另列。

結構核對：`check_top_level:217–232` 拒絕 leading tab、重複頂層鍵與帶值 jobs；`split_jobs:236–264` 拒絕 jobs 下的引號/異常 job 鍵與重複 job；`split_steps:271–300` 拒絕孤立 dash/異常縮排；`step_commands:310–358` 防重複 run 與不受支援的 scalar/continuation；`require_step_keys:490–518` 與 `require_job/require_block:521–592` 防計入步驟、job、env/defaults/strategy 重複或未知鍵，並綁定 job 工作目錄。`require_collect_args:422–458`、`module_args:389–405` 限參數、junitxml 純路徑及至少一支測試檔。新增的 25 個拒絕案例與 1 個接受對照包含於 88/88；沒有把單元測試數當成完整威脅證明。

## 重放與三個新探針

33 個歷史案例均有 `*-original.diff` 與 `*-applied.diff`、checker 輸出及 `mutation-results.json`。空檔案例按原 diff 的 `Added empty file:` 建同名空檔；只在 tmp archive 副本，repo 未加金絲雀檔。

以下五案保留完全相同的單行變異，只適配拆分後上下文：

- replay-new-pytest-collect-only
- replay-replay-r1-canary-echo-pytest
- replay-replay-r1-canary-r4（只改 arch 中的對應行）
- replay-replay-r2-d1-and-tail-pytest
- replay-replay-r2-replay-canary-echo-pytest

其餘有 patch 的案例原樣 git apply（exit 0）；純空檔案例不虛構 apply。`replay-new-yaml-multidocument` apply 印出一則 trailing-whitespace warning，保留於紀錄；patch 成功且 checker exit 2，未忽略失敗。

另查兩份 U1 input，故為 **33 + 2 + 3 = 38 次執行**。附來的 cargo-runner 與 33 案中的 U1 是同一案例，不宣稱為不同根因。三個新寫法均 exit 2：

| 新探針 | 結果與意義 |
|---|---|
| 計入 unittest 後加 python3 -c "pass" | 禁止同一步驟非計入輔助命令 |
| py selector 後加單獨 VP=sv/bin/python | 移除任意 assignment 放行已生效 |
| 計入 step 後加引號第二個 run 鍵 | 引號/第二 run 形式在計入步驟被拒 |

D5 開始前定義「拒絕則支持有限範圍防線，exit 0 時先判斷是否實際令 CI 綠而漏跑，再決定阻擋」；共三支，未超預算、未回頭展開矩陣。被拒的語法探針不自動證明它在 GitHub 上本會形成綠燈漏洞；尤其 CI 本身會報錯的形式未被當成新漏洞。沒有新的已證實靜默繞過或未解主線驗收項。

## 拆分前後實際命令與執行完整性

本項未依賴受驗 checker 的清單比較。使用獨立 PyYAML 解析兩個固定 Git workflow，展開每個 job 的所有 run logical commands，連同有效 shell、working-directory、env、if/continue-on-error 比較，保存於 `workflow-command-comparison.json`。

八個 jobs（test、coverage-aarch64、arch、semver、msrv、tools、ffi、contracts）的命令序列完全相同。py 所有舊命令順序仍相同，唯一新增是在新 run smoke suite step 重新設定 VP 的固定 selector；原 venv 建立與 pip install 仍執行。job 層設定與帶條件/豁免的 step 皆未改。

| 範圍 | 保留的實際工作 |
|---|---|
| test | 22 個具名 integration/internals/hash/validator targets，以及 lib、兩組 doc、CLI example、Linux ignored hash dump、對應 collect，全部原樣 |
| coverage-aarch64 / arch | clean、含 lib 的主20 targets、hash_gate、validator、完整 FFI coverage、lcov report，六條命令與順序均保留，只拆成三步 |
| tools | 同12支 unittest檔；本 checker 內新增26案例，使主組由296增至322，另組10不變 |
| py | venv、pip安裝與同四支pytest檔/所有旗標、JUnit輸出與收集均保留；新step補一次VP選擇 |
| ffi / contracts / msrv / semver | 原命令與有效執行條件不變 |

CI 原始資料再提供執行面的交叉核對：兩 coverage jobs 的三個拆分 step 均 success，兩輪各 job 的 27 個 Rust result 摘要序列完全相同（計入coverage 23個、FFI/report 4個）；四平台 pytest 各 **84 passed**，install/smoke/collect 皆 success；24 份 contracts 收集清單的測試數逐項與前輪完全相同，最終 **159/159 references matched、contract_tests ok (159 tests)**。見 `ci-runtime-completeness.json`、`ci-summary.json` 與附原始行號的 `ci-excerpts.txt`。既有21個 skipped（平台條件等）完全相同，沒有用新增skip或豁免取得綠燈。

## 文件逐項與更正 C5-1

CONTRIBUTING 69–82 已明列 tools 無 local-only、只有計入命令、py 固定選擇行、唯一純鍵及不支援寫法 fail-closed，並指向 docstring 的非計入步驟已知限制。docstring 85–92 明列 venv/pip/clean/report 等拆出步驟可改 workspace/environment；此限制與實際拆分一致，不冒稱防禦範圍擴大。

CHANGELOG Unreleased Tools 四條：Linux兩架構MSRV有新CI證據；三類清單/白名單規則有本輪單元與mutation證據；permissive allowlist有本機/CI通過；download-artifact v7/Node24由新CI解析的action SHA與首輪已查官方action.yml相同而沿用固定來源驗證，詳 `action-runtime-retained.json`。CHANGELOG本輪零差異。

**C5-1（更正項，非阻擋）**：docstring 第65行說 pytest 使用 selector 設定的同一變數，但第744行實作也允許直接寫符合 PY_PATH_RE 的 Python 路徑，即使前面存在 selector。建議文字精確寫成「直接合法 Python 路徑，或在此步驟先設定的變數」。這是靜態碼讀出的選項敘述差異；未以新payload探針擴張矩陣，沒有證實它會跳過測試且維持CI綠燈，也不允許任意非Python程式，因此不影響本輪完成條件、不要求改碼才能PASS。

## 證據邊界、警告與交付保護

MSRV本機只記 **「使用者自跑回報通過」**；本輪完全沒有 cargo check。1.87紅燈沿用第一輪run47649908798，意義仍是rust-version宣告拒絕，不冒稱新CI編譯錯誤。本輪msrv job區段逐字相同，保留沿用依據。授權負例沿用第一輪移除BSD-2-Clause唯一拒絕numpy0.30.0；本輪deny.toml/Cargo.lock未變，新跑四項exit0。這些歷史負例沒有被寫成本輪重跑。

本機deny與新CI既有syn重複版本警告完整保留；新CI另印出既有pin-project-lite yanked警告，依原輸出記錄，不展開前幾輪停車場。去識別化工具的skipped/警告另以交付稽核為準。前幾輪停車場與非計入步驟修改環境的限制只保留，不新開矩陣。

前四輪490個payload、4個manifest與4個DONE摘要在開始/結束唯讀核對均相同，見 `prior-rounds-unchanged.json`；不讀其他舊verification目錄。原始輸入hash、固定checkout工作檔hash與去識別化後交付hash分開標記；不宣稱redacted副本與原始輸入位元相同。

未做：不跑本機cargo check/test、pytest、annexb/validator（含--list）、ISO/private/data工具或任何mutation payload，不讀官方材料、不改ACL/防護設定，不修產品、commit、push或自行觸發CI。私人工具仍交使用者於有該工具的本機repo執行 `python private/tools/iso_material_check.py --check`。本輪只驗CI防漏網契約，不宣稱ISO/數值/runtime產品驗收。

交付命令均記exit code；文件為UTF-8文字，不含binary/ZIP/工作簿。`delivery-audit.json` 記去識別化pass/check/strict、unsupported/skipped補查與diff檢視；`SHA256SUMS.json` 對處理後payload雜湊，依設計不自我循環。
