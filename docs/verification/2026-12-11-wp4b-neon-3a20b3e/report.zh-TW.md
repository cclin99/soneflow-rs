# WP4b 最終獨立驗收第二輪

**總判定 PASS。阻擋 0；環境阻擋 0。**

驗收者：gpt-6-astra。交辦日：2026-12-11，Asia/Taipei。 C** `3a20b3e5a20635f5921b255048e21157a7330b49`; parent `8224c17b44b46a5b9ecbc0cea357babcb7d369ef`. CI `48582400415`.

以 ASTRA-BRIEF-G2.md r2 為唯一判定依據；未修改受驗內容、inputs 或交辦檔，未 commit／push。本輪不量效能。PowerShell 啟動 Python subprocess 記錄器；各子命令環境不回寫父 shell。候選與三次紅燈實驗使用獨立 CARGO_TARGET_DIR。

Brief SHA-256 `8584c173f2ea97ebd2fa15105e1fb89ccf15c238b6d7c4dd77046102c1f82f12`; manifest SHA-256 `289ad51008555557f7607334b6cf427d5a93834c85e3285265e3ac8826bc5cb1`. 先核對清單本身及 2347 行，再核對 2347 個檔案，全部相符；交付前再核對一次，0 不符。 [Evidence](input-verification.json).

## P3 與沿用前提

|P3|Result|Evidence|
|---|---|---|
|0|PASS — HEAD=C**，開始時 status 空；最終 tracked diff 空。|commands/001,002,050–052 (or named JSON)|
|1|PASS — 父提交恰為 8224c17 完整 SHA。|commands/003 (or named JSON)|
|2|PASS — 唯一變更 tests.rs，+65/−0。|commands/004,005 (or named JSON)|
|3|PASS — batch_checked/mod.rs:37–38 是 #[cfg(test)] mod tests；該檔只由此模組宣告載入。|commands/006,007 (or named JSON)|
|4|PASS — 三個 crate 的 #[path]／include! 搜尋沒有引用該 tests.rs。|commands/008 (or named JSON)|
|5|PASS — diff 僅新增一個 #[test] 函式與註解，無 pub/cfg/ignore，也無新增 unsafe/allow/expect 屬性。|commands/009 (or named JSON)|
|6|PASS — 19 個 job 的 checkout SHA 全為 C**。|p3-ci-comparison.json|

使用者同意見主計畫 §13 最後一列（2026-12-11）。P3 全成立，沿用恰好 28 項；E3.5 的 data 測試及 pytest 沿用第一輪 user-local-report.md。E2.4、E3.6 沿用歷史 PASS，未重跑、未重算效能。

逐 job 移除時間戳後，64 個含 0x＋16 位十六進位值的原始行按順序完全相同；每個 Python job 有一個重複 zero 行，逐 job 去重後為交辦所述 60 行。8 個 hash gate: asserted 行（含 sharpness）亦完全相同。未只比集合而忽略重複或順序。 [Comparison](p3-ci-comparison.json).

## 全部 36 項

|Gate|Result|Finding|Evidence|
|---|---|---|---|
|E1.1|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:32, row E1.1; P3|
|E1.2|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:33, row E1.2; P3|
|E1.3|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:34, row E1.3; P3|
|E1.4|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:35, row E1.4; P3|
|E1.5|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:36, row E1.5; P3|
|E1.6|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:37, row E1.6; P3|
|E1.7|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:38, row E1.7; P3|
|E1.8|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:39, row E1.8; P3|
|E1.9|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:40, row E1.9; P3|
|E1.10|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:41, row E1.10; P3|
|E1.11|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:42, row E1.11; P3|
|E1.12|PASS (reverified)|86/86 對齊、覆蓋 >0、CRAP ≤30；三處 reconstruct 100%；原樣綠燈、兩次變異紅燈。|coverage/functions.md; coverage/reconstruct.json; redlight/; ci-evidence.json|
|E1.13|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:44, row E1.13; P3|
|E1.14|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:45, row E1.14; P3|
|E2.1|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:46, row E2.1; P3|
|E2.2|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:47, row E2.2; P3|
|E2.3|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:48, row E2.3; P3|
|E2.4|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:49, row E2.4; P3|
|E3.1|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:50, row E3.1; P3|
|E3.2|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:51, row E3.2; P3|
|E3.3|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:52, row E3.3; P3|
|E3.4|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:53, row E3.4; P3|
|E3.5|PASS (reverified)|19/19 成功；各平台兩組 feature 舊集合皆為新集合子集且僅多 1 支；ignored 不變。|tests-lists/comparisons.md; tests-lists/mac-provenance.json; ci-evidence.json|
|E3.6|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:55, row E3.6; P3|
|E4.1|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:56, row E4.1; P3|
|E4.2|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:57, row E4.2; P3|
|E4.3|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:58, row E4.3; P3|
|E4.4|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:59, row E4.4; P3|
|E4.5|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:60, row E4.5; P3|
|E4.6|PASS (reverified)|本機工具通過；三函式度量與第一輪相同；CI 架構／CRAP／測試清單閘門通過。|metrics-comparison.json; commands/015–017; ci-required-step-outputs.json|
|E4.7|PASS (reverified)|19/19 成功；僅保留 bench-ab.yml 與 ci.yml。|p3-ci-comparison.json; commands/018-workflows.log|
|E4.8|PASS (reused)|沿用第一輪 PASS；P3 全成立。|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.zh-TW.md:63, row E4.8; P3|
|E4.9|PASS (reverified)|無新增 unsafe／豁免；本機 6 組 clippy exit 0，四個 test job 的兩組 clippy 均通過。|commands/009-diff.log; commands/020–025; ci-required-step-outputs.json|
|E5.1|PASS (reverified)|總判定 PASS；阻擋 0、環境阻擋 0。|report.md; report.zh-TW.md|
|E5.2|PASS (reverified)|雙語報告與證據已交付；去識別化、strict docs 通過，清單對應處理後檔案。|delivery-validation.json; commands/060–064; SHA256SUMS.json|
|E5.3|交使用者與 Claude 執行|交使用者與 Claude 執行；不計阻擋。|User/Claude handoff below / 下方人工交付|

## E1.12 覆蓋與紅燈

|File|Functions|max CC|min coverage %|max CRAP|
|---|---:|---:|---:|---:|
|soneflow/src/zwtv/batch_checked/neon.rs|23|17.0|66.666666667|17.245727949|
|soneflow/src/zwtv/nonlinear_decay/neon.rs|22|7.0|88.888888889|7.011962891|
|soneflow/src/zwtv/third_octave_levels/neon.rs|41|6.0|92.857142857|6.000000000|

86 個具名函式與第一輪名稱、行號逐筆對齊；全部非 null、>0，CRAP ≤30。 [Per-function table](coverage/functions.md).

`levels.rs:171 levels_scalar_cold_replay_reconstruct`, `avx2.rs:231 levels_cold_replay_reconstruct`, `neon.rs:223 levels_cold_replay_reconstruct`: **100% / 100% / 100%**. ARM lcov 非空，與獨立 artifact 雜湊相同；NEON reconstruct 的 FNDA=1。

- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/crap.json` SHA-256 `38f2e8948f98877264ca309156361762f77832a361bae35adca014a4a3531800`
- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/lcov.info` SHA-256 `dfb513498e3e722d79a2860fbf6e135ffc96215c769c9d0b8c50efb4a2f9f0fa`
- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/lcov-aarch64/lcov.info` SHA-256 `4b2bd14c88a85534f72473ec795b8bb9c362d36a3bcd663e42c2525dc11300d0`
- `inputs/ci-fix/g-ci-48582400415/artifacts/lcov-aarch64/lcov.info` SHA-256 `4b2bd14c88a85534f72473ec795b8bb9c362d36a3bcd663e42c2525dc11300d0`

原樣 REQUIRE_AVX2=1 精確測試：exit 0，1 passed。scalar 的 levels.rs:181 改為 Ok(fresh)：exit 101，hooked vs unhooked simd=false，左 band Some(1)、右 Some(0)。還原後 AVX2 的 avx2.rs:242 改為 Ok(fresh)：exit 101，simd=true，左 band Some(4)、右 Some(0)。兩者 index=100、Filter/NonFinite，與實作者回報相符。每次只改指定的一行；變異後已按 archive 原始位元還原。archive 檔為 CRLF，與 Git blob 正規化為 LF 後相同。 [Changes and assertions](redlight/changes.json).

本機是 x86_64，未執行 NEON 變異。NEON 執行由 coverage-aarch64、test (ubuntu-24.04-arm)、test (macos-15) 的新測試 ... ok 加覆蓋證明；另三個指定 job（Ubuntu x86、Windows、arch）也各有一行 ... ok。 [Job/source/line evidence](ci-evidence.json).

## E3.5、E4.6–E4.9

All rows: old subset of new; exactly one addition; no removal. Addition: `zwtv::batch_checked::tests::order5_batch_hooks_unhooked_first_block_fault_replays_from_start`.

|Source|Old|New|Result|
|---|---:|---:|---|
|local x86_64 default|200|201|PASS|
|local x86_64 internals|200|201|PASS|
|ubuntu-latest default CI|200|201|PASS|
|windows-latest default CI|200|201|PASS|
|ubuntu-24.04-arm default CI|201|202|PASS|
|macos-15 default CI|201|202|PASS|
|x86_64 internals CI|200|201|PASS|
|ubuntu-24.04-arm internals CI|201|202|PASS|
|macos-15 default real lib lists|201|202|PASS|
|macos-15 internals real lib lists|201|202|PASS|

本機預設清單與 Ubuntu/Windows CI 交叉相同，internals 與 arch 清單相同；ARM internals 取 coverage-aarch64 的完整 lib 執行集合。macOS 的兩組 feature 均使用獨立實跑清單，所有非空行嚴格符合 : test；四個 ignored 檔為空；8224c17 四份與第一輪同名檔位元相同。所有 lib ignored=0，整合測試 ignored 名稱及來源與第一輪相同（py_contract dump 與 stream throughput 的既有 ignored），未執行任何被禁止的整合測試或其 --list。

maclist run 48585680811、job 149291311132 成功。bundle 的 b42a5ef 父提交為 C**，diff 只有新增 .github/lib-list-commits.txt 與 .github/workflows/maclist-wp4b.yml；workflow 與輸入位元相同，commit 清單恰為 P/C** 兩行。job log 證實兩提交、arm64 與 rustc 版本。 [Provenance](tests-lists/mac-provenance.json).

本機 fnmetrics --check 與 ci_test_lists --check exit 0；三函式 CC/ploc 與第一輪相同：tol_stage.rs:393 advance_sample_checked=14/38、nonlinear.rs:165 nonlinear_with_backend=10/72、levels.rs:304 levels_with_backend=11/58。arch 的 fnmetrics／arch_check --crap 與 tools 的 ci_test_lists 均通過。arch 列出 16 個 allowed unmatched test-only 模組，保留其原有規則；E1.12 另以所有 86 個 NEON 函式逐一查驗，沒有沿用該豁免。 [Metrics](metrics-comparison.json), [CI command outputs](ci-required-step-outputs.json).

6 組本機 clippy（host、aarch64-unknown-linux-gnu、aarch64-apple-darwin × default/internals）全部 exit 0、無警告。交叉編譯不宣稱 ARM 本機執行成功；ARM runtime 證據來自上述 CI。四個 test job 的 default/internals clippy 都成功。CI 共 19/19 success，log 無 ##[error]；workflow 只有 bench-ab.yml、ci.yml。

## 交付與人工項目

交付位置：repo/docs/verification/2026-12-11-wp4b-neon-3a20b3e/。所有交付文字為 UTF-8、LF；CRLF 檔數 0，毋須 .gitattributes 的 -text 補丁。SHA256SUMS.json 不含自己，對應去識別化後版本；source-hashes.json 與 input-verification.json 保留原始輸入雜湊意義。去識別化後 strict 資料夾及 strict docs 均 exit 0、skipped 0；格式逐檔 UTF-8 解碼、NUL／二進位檢查與殘留絕對路徑檢查均完成。系統工具安裝路徑與 CI runner 路徑不是使用者識別路徑，人工判讀保留。

E5.3：**交使用者與 Claude 執行，不計阻擋**。使用者在有私有工具的主工作區執行下列一行，回報結束碼與最後一行；此驗收 clone 沒有該工具，AI 未執行。Claude 另人工確認工具看不到的格式（改寫程式、換欄名數列、二進位、ZIP），不開啟 ISO 材料。data／pytest 已獲准沿用，不要求新 log 或重跑。

```powershell
python private/tools/iso_material_check.py --check
```

## 更正與停車場

64 原始雜湊行／60 逐 job 去重行是計數口徑釐清，不影響證明。maclist workflow 的舊註解仍寫 baseline 943c6f5，但實際兩行 SHA、worktree 指令與產物皆是 8224c17/C**，屬文字更正。驗收工具的 parser／首次 status 記錄程序更正見 commands/procedural-corrections.md；未修改受驗內容或門檻。Git clone 的 error 5 在獲准升權後成功，沒有環境阻擋。

PG-3：x86 檔案可能仍有只供測試輔助使用、沒有覆蓋率門檻的分支。本輪不擴大範圍；主線完成後交使用者決定是否為 cfg(test) 函式加全檔覆蓋 >0 門檻。
