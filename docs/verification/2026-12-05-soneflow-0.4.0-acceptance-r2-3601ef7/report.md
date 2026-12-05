# soneflow 0.4.0 第二輪獨立驗收

**總判定：PASS（本輪授權範圍）；阻擋項 0。附驗收命令重現更正項 C1、C2。使用者本人項目另列，未冒稱已驗。**

受驗 `3601ef702b1ae71a548b075c9de0bc155ffc950e`；基準 `v0.3.0`（`ab4b6dfd1163f71d975bab0eb101ad9b64c0083d`）；CI `47524397813`；驗收者 Astra；2026-12-05，Asia/Taipei。

五項完成條件固定為：版本、文件與發布；輸出不變；介面不破；只核對既有效能紀錄；CI 與驗收。本輪採 BRIEF-r2 §0 的修訂：文件捨入／措辭錯誤列更正項；即使遇阻擋也完成其餘驗收。第一輪 FAIL 不帶入本輪。沒有改產品、測試、凍結值或門檻，沒有重測效能、push、tag、release 或觸發 CI。ISO／data 測試交使用者本人執行。

本輪 git 差異核對證明 `03ee16c..3601ef7` 只有 README 兩語各一行，產品、測試、工具、CI、其餘文件／中繼資料零差異。因此只沿用 BRIEF-r2 §1.3 明許的證據。以下「第一輪證據」均指 `../2026-12-05-soneflow-0.4.0-acceptance-03ee16c/evidence/`；保留原始受驗 SHA 意義，不將舊測試說成本輪實跑。

## 1. 版本、文件與發布 — PASS

本輪實跑：scope-stat／unchanged-code-tests-tools exit 0，差異限兩 README。兩語第 320 行現為 `8.1e-5`，與 T13 `8.146904925861459e-5` 直接取兩位有效數字相符，第一輪 B1 已修正。尖銳度每個數字重新核對：穩態絕對差 `0.0005244657804821529 → 5.2e-4`、相對差 `8.146904925861459e-5 → 8.1e-5`；TV tail 絕對差 `0.005808081624216754 → 5.8e-3`、相對差 `0.0006817898956110787 → 6.8e-4`；公式層 `2.616065224087066e-15 → 2.6e-15`；zero 全序列 `3.7194754979726774 → 3.7`。trim 100 frame 後最大差與 tail 相同；5 個穩態／4 個 TV 訊號、250/1000/4000/8000 Hz、N < 0.1 排除、MoSQITo S = 0 排除、`1e-3*S+1e-4` 邊界均符合合成工具與 JSON。證據：`evidence/readme-numeric-audit.json`、`sharpness-synthetic-spec.log`。

沿用第一輪：三 crate／Cargo.lock／CITATION 0.4.0、CHANGELOG 逐句對照與 Tools 原文、ROADMAP／RELEASE-CHECKLIST／套件描述、BEHAVIOUR-CONTRACTS 兩語及測試引用；證據 `static-audit.json`、`release-metadata-diff.log`、`doc-pairs.log`（exit 0）。T13 exit 0、`PASS formula_max_rel=2.616e-15 violations=0`，除 versions 外與輸入逐項相同（`t13.json`、`t13-comparison.json`）；舊 wheel 建自 03ee16c，本輪產品差異為空。TypeError 實測訊息為 `n must be a number or a C-contiguous 1-D float64 ndarray`。本輪無需重建 wheel／重跑 T13。tag／GitHub release 不在本輪範圍。

## 2. 輸出不變 — PASS

沿用第一輪：本機 Rust debug／release hash_gate exit 0，響度與尖銳度均 asserted；Python 白名單 84 passed、zero／tail／sharpness asserted on Windows；internals simd_parity 2 passed。證據 `hash-debug.log`、`hash-release.log`、`python-contract.log`、`rust-internals-tests.log`。Windows 凍結值只代表這台機器。

沿用第一輪凍結值 diff、`cf4e0a7..03ee16c` 產品碼零差異與兩份 MSTAT 相同；加上本輪產品碼零差異及新 CI 兩架構斷言，支持指定凍結輸出契約，並非所有輸入的數學等價證明。未執行需 data 的 MSTAT 程式。

本輪新 CI 核對：ubuntu-latest Rust 響度／尖銳度 log:6439–6440，Python :8121–8128；ubuntu-24.04-arm Rust :10886–10887，Python :9997–10004，均 asserted。macOS／Windows CI dump-only 是已知設計，沒有當成斷言通過。證據 `evidence/scope-ci-summary.json`。

## 3. 介面不破 — PASS

本輪 MSRV 三條自然退出：`cargo +1.88.0 check --workspace --all-targets --locked --offline` exit 0；`cargo +1.88.0 check -p soneflow --all-targets --features internals --locked --offline` exit 0；1.87 的 `--ignore-rust-version` 負向 check exit 101，`soneflow/tests/common/mod.rs:78:31` 的 `slice_as_chunks` 尚未穩定（E0658）。使用獨立 t188/t187；check 只編譯，不執行 ISO 測試。證據 `evidence/msrv*.log`。

本輪 `venv-py` 執行 `python tools/public_api.py --check` exit 0，`public_api: ok (297 lines)`。使用獨立 tapi 與 repo/target junction，所有產物仍在驗收根。SciPy 1.17.1 已由交辦者正式重裝，本輪 pip freeze 核對；未變更 venv-mosq。

本輪新 CI semver log:1923–1925 明確為 v0.3.0 → v0.4.0、patch、229 pass／31 skip、no semver update required。沿用第一輪 Rust API +31/−0、C header +103/−1（唯一修改為第 1 行 em dash → `--`）、cbindgen 0.29.4 重產零差異、ASCII/LF、Python requires-python／abi3-py39 不變及 allowed pytest 84 passed。證據 `api-diff.log`、`header-diff.log`、`cbindgen-comparison.json`、`python-all-allowed.log`。

## 4. 既有效能紀錄 — PASS

沿用第一輪 `static-audit.json` 與 `input-integrity.json` 的自行重算，沒有重新量測。四組相對 v0.3.0 README：批次 scalar +1.32445%、批次 AVX2 +2.02807%、串流 scalar −0.51806%、串流 AVX2 +0.78780%，都低於 3%。第二組 t1 AVX2 +3.672% 觸發記錄未隱藏。

30 輪成對探針 old/new 平均 90.947377400/90.833046961 ms；d̄ −0.114330439 ms，s_d 0.428092198 ms，SE 0.078158585 ms，上界 d̄+1.699·SE = 0.018460996 ms（+0.020298547%），低於 3%。30 對完整且交錯次序正確；提供記錄未見挑輪，但缺每輪原始 estimates/log，不能證明不存在未留紀錄的執行。D-P 甲不另設發版效能閘門；README 無 aarch64 耗時。

## 5. CI 與驗收 — PASS

本輪 CI headSha 正確，17/17 jobs success；`scope-ci-summary.json` 記錄來源 hash 與逐行定位。沿用第一輪架構規則未改、contracts 159/159、tools strict redact clean，以及本機 fmt、default/internals clippy、lib 186、docs 29+29、CLI 6、default integration 36+1 ignored、internals 44+1 ignored、tools unittest 244、doc_pairs、gen_tables 601／weights 240 零差異（皆 exit 0）。兩個 ignored 是手動凍結 dump 與 silence throughput，未冒稱執行。兩 feature release rlib 各 20 pow 重定位，另有 wheel 用 default rlib 亦 20；三個 llvm-objdump 均 exit 0。詳見第一輪 `commands.md`、相應日誌及 `static-audit.json`。

本輪實跑：FFI `cargo test --offline --features test-panic` exit 0，17+6+6 = 29 passed，unit/doc 各 0；release build exit 0。使用既有 VS2022 BuildTools（MSVC 14.44.35207）初始化命令環境；兩個 Windows `/W3` C smoke 編譯／執行均 exit 0。smoke 印 `sharpness ok`、`smoke ok: frames=500`；quality_v1_smoke 印兩項 native ABI/layout/sharpness PASS。`chcp` 為 950；唯一 C4819 是 `tests\smoke.c(1)`，`include\soneflow.h` 無 C4819，屬已登記 WP3 #7。證據 `evidence/ffi-test-panic.log`、`ffi-release-build.log`、`c-smoke-summary.json`、四個 c-compile/c-run 日誌。

本輪突變準備已完成：新 mut2 由 3601ef7 archive 建立，保留舊 mut。新 --list 固定 60 候選與第一輪逐項相同；未突變 `cargo test --offline --test hash_gate -- --nocapture` 自然 exit 0，響度與尖銳度均 asserted（HASH_GATE_DUMP_ONLY 未設）。mut2 git status/diff 乾淨。精確前景啟動命令與環境在 `evidence/mutation-command.json`；白名單固定 `--lib --test sharpness --test stream_sharpness --test hash_gate --test api_errors --no-fail-fast --offline`，單一 job。使用者確認安靜環境後，60 候選已全部自然完成：**59 caught、1 unviable、0 missed、0 timeout**。每個固定候選恰好一個 outcome，沒有依結果重跑或換候選。實際命令以 `--cargo-arg` 對 build/test 同時限制五目標與 offline，test 保留 no-fail-fast；所有實際 phase argv 已逐一核對。工具完整 baseline 為 199 tests 全過（lib 186、api_errors 10、其餘三目標各 1），依預設自設 test timeout 520 秒，未調門檻。

唯一 unviable：`soneflow/src/sharpness/mod.rs:255:5` 的 numeric_fault → Default::default()，build exit 101／E0277，因 SoneflowError 未實作 Default。它沒有執行 test，不算 caught，也不構成對已登記不可達映射分支的測試覆蓋。沒有 missed，因此等價／已登記不可達／測試缺口的存活分類皆為空；沒有 timeout，亦無無窮迴圈判定。候選生成器沒有產生 assignment-only sharpness 寫入分支候選，保留這項範圍限制；不把有限候選結果外推成所有可能突變的完備保證。mut2 最終 status/diff 乾淨。

逐支 outcome、自然退出碼、命令與輸出末尾在 `evidence/mutation-audit.json`、`mutation-phase-commands.md`、`mutation-classification.json`、`mutants.out/`；原始中止流程另存 `interrupted-mutants.out/`。

## 發現

阻擋項 0；五項完成條件於授權範圍成立。更正項 C1、C2 是驗收工具／命令紀錄，不是產品輸出、既有測試或效能失敗。第一輪 B1 已修正，不帶入新判定。

更正項 C1（命令重現）：第一輪去識別化後 command-records 的排除 regex 含 `<UNC_SHARE>`，直接沿用導致本輪初列 62 支；工具 exit 0，整理斷言 exit 1。以第一輪固定的兩個 omitted 名稱重建相同排除語意，改用 `[.]`／`[(]`／`[)]` 避免反斜線被辨成 UNC；重新列出 exit 0，60 名稱與第一輪逐項相同。省略的是 LoudnessStationary::sharpness_din 的 Ok(-1.0) 與 FrameEmitter::frame_sharpness 的 -1.0；保留各自 0/1 及所有數值運算／邊界。原初列與第一輪交付均保留，不按結果挑選。證據 `evidence/mutation-selection.json`、`mut2-list.log`、`mut2-list-selected.log`、`mutation-command-redaction-check.json`。

更正項 C2（啟動與命令範圍）：初次 `--in-place --jobs 1` 在參數解析 exit 1，沒有執行 cargo 或突變。移除多餘 jobs 後，工具前置 build 使用 `cargo test --no-run` 未帶白名單，與交辦字面限制不符；發現即中止。該 build exit 0，隨後只啟動授權白名單的 unmutated baseline test，未自然結束；沒有任何 mutant outcome、diff 或受限測試執行，mut2 乾淨。原始中止日誌完整保留。依本機 --help 與交辦者確認，改以正式 `--cargo-arg` 對 build/test 都傳相同五目標與 offline；新 --list 仍是同一60候選，並即時核對兩種實際命令。這是命令範圍修正，並非因突變結果不佳而重跑；後續完整 baseline 自然通過。證據 `mutation-setup-corrections.json`、`mutations.log`、`interrupted-mutants.out/`、`mutants.out/`。

環境／整理紀錄：vswhere 輸出為 CP950，初次 UTF-8 parser 失敗後改讀同一份 bytes；MSVC 在 chcp 950 下解讀 C source，但重導向診斷為 UTF-8，已從原始 bytes 恢復正確中文，不重跑編譯。VsDevCmd 的 vswhere PATH 訊息非致命，實際 compiler 與 smoke 通過。tests/smoke.c(1) 的 C4819 是既有 WP3 #7，不是新產品發現。

停車場：本輪未新增產品停車場；既有項目（含 WP3 #7）維持原登記，不在本輪修復。

## 待使用者執行

下列 U 項不計失敗，須由使用者本人於持有合法材料的受驗快照執行；代理沒有執行或處理其輸出：

1. `cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`
2. `python -m pytest soneflow-py/tests/test_parity_mosqito.py -v`
3. `python private/tools/iso_material_check.py --check`
4. 在防毒正常啟用下建置與掃描 release DLL／靜態庫／wheel，記錄產品版本及產物 SHA-256。

## 沒能驗證與交付邊界

Linux/aarch64/macOS 僅依提供 CI 原始紀錄；遠端設定、tag/release、官方材料與防毒未驗。新交付僅文字/JSON，不含 wheel/exe/obj/rlib、輸入副本或 ISO 材料。舊輸入／binary hash 保留原義；新 MANIFEST 對應去識別化後檔案。正式交付執行 normal redaction 與 --check --strict，輸出須為 clean／exit 0，逐一檢查 skipped、警告與格式後才產生 MANIFEST。實際紀錄見 commands.md 與 evidence/delivery-checks.json；另核對 regex、白名單與60名稱在去識別化後未被改寫。第一輪 MANIFEST 唯讀核對 98 entries，missing/mismatch/unlisted 均 0，SHA-256 仍為 `8bd579fa820c4faf71958a14853ddbe816f03e7816de8fcb76e9486d9f20f034`。交付逐檔檢查 UTF-8，沒有未涵蓋的二進位、ZIP 或非 UTF-8 檔；MANIFEST 對應最終交付文字 bytes。

突變自然結束時間（Asia/Taipei）：`2026-12-05T23:46:57.511359+08:00`。目錄日期採本輪開始驗收日 2026-12-05。

收尾來源狀態補充：cargo-mutants 自然結束後第一次 git status 顯示四個 M，但 diff exit 0。四檔工作樹 raw bytes 與 HEAD blob、hash-object --path 都逐一相同；一般 refresh 與單次 autocrlf=false refresh 仍 needs update。只對這四個已證明同 blob 的路徑重新記錄 index stat（單次 autocrlf=false add --renormalize），沒有 checkout/reset 或寫來源；前後 raw SHA-256 相同，之後一般 status 為空、diff exit 0。證據 `mutation-restoration-bytes.json`、`snapshot-metadata-audit.json` 與對應命令。

mut2 是由 3601ef7 archive 建立的獨立暫存 Git commit，不冒稱其 commit ID 等於受驗 SHA。產品三目錄（含全部白名單 tests）、CI、Cargo 與兩 README 的 Git objects 均與受驗 SHA 相同。唯一 tools tree 差異來自初始 git add 對 `tools/architecture-controls.json` 的 CRLF→LF 正規化（678個CR）；該檔工作樹 raw bytes 仍與受驗 Git blob 完全相同，不是正式 run 前後內容變更，也不是突變 build/test 輸入。初次整棵 tools tree 相等斷言的整理失敗 exit 1 已保留說明；沒有改產品或重跑測試。原生產物原始 hash 見 `native-artifact-provenance.json`。
