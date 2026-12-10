# WP4b 最終獨立驗收

總判定 **FAIL**。阻擋項 1（E1.12 B1）、環境阻擋 0。E3.6 四組 PASS、E2.4 PASS。受驗內容沒有修正；未 commit／push。

交辦日: 2026-12-10 Asia/Taipei. Verifier: gpt-6-astra. C*: `8224c17b44b46a5b9ecbc0cea357babcb7d369ef`; baseline: `943c6f5fc21cf756eb212692c26515f090a1fcee`.

交辦檔 SHA256 `9c360301c2ae790ff7911b494c07b30d0df8b5bfe06513ea710a0239c66eeca8`. 輸入清單 `583e3868069c1087842709e362282968517cd7d1b02537ef86b3cd9191a1a318`:1061/1061 match. 原始來源雜湊： [source-hashes.json](source-hashes.json); 交付雜湊：去識別化後的 SHA256SUMS.json。

## 阻擋 B1

`soneflow/src/zwtv/batch_checked/neon.rs:223` 的 `levels_cold_replay_reconstruct` 覆蓋率 **0.0%**、CC1、CRAP2。它是 cfg(test) helper，但 E1.12／brief §4 明訂三個 neon.rs 每個函式皆須非零；沒有測試 helper 例外，不能放寬。這是驗收門檻失敗，未觀察到產品數值錯誤。86 個具名函式完整對上；85 個非零，全部 CRAP≤30。


|file|functions|max CC|min coverage %|max CRAP|
|---|---|---|---|---|
|soneflow/src/zwtv/batch_checked/neon.rs|23|17.0|0.0|17.5824662487243|
|soneflow/src/zwtv/nonlinear_decay/neon.rs|22|7.0|88.88888888888889|7.011962890625|
|soneflow/src/zwtv/third_octave_levels/neon.rs|41|6.0|92.85714285714286|6.0|

[逐函式表 / All functions](coverage/functions.md). ARM lcov 非空，與單獨 artifact 副本逐位元一致；ARM 專屬函式有實測覆蓋紀錄。

- `inputs/ci/g-ci-48550249333/artifacts/crap-report/crap.json` SHA256 `086e0a18f1626685667be9fc651cf893d88d711ddadacef70d9fae438cdf73d3`
- `inputs/ci/g-ci-48550249333/artifacts/crap-report/lcov.info` SHA256 `991df08da820254fb6acb99bffbc3d0dbde2c5f8bf90e6ddbd55654e42759b73`
- `inputs/ci/g-ci-48550249333/artifacts/crap-report/lcov-aarch64/lcov.info` SHA256 `7ec4a99dfe101a850d7d8e3ed4f91549b04fb2ff7af70a796bc93f6c5917311c`

## 逐項判定

最終 CI 為 run48550249333。[當輪證據](gate-current-evidence.json) 列出 job、來源、行號與測試 ok；[CI job 稽核](ci-job-audit.json) 提供原始 log SHA256。[歷史 B–F 報告](historical-reports.json) 僅為輔助，不取代本輪 ARM 執行證據。

|Gate|Result|Finding / 判讀|Evidence / 證據|
|---|---|---|---|
|E1.1|PASS|濾波器容差及 Linux AVX2/NEON 凍結雜湊通過。|gate-current-evidence.json; simd_parity filter_bank_neon_matches_scalar / filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64; historical B–D|
|E1.2|PASS|nonlinear parity 通過相對 1e-12／絕對 1e-14。|gate-current-evidence.json; nl_loudness_neon_matches_scalar; historical C/D|
|E1.3|PASS|兩個 ARM 的批次／串流、總響度／比響度、bursts／onset 皆過；最差容差使用率 0.07208。|e13-provenance.json; e13-job-proof.json; e13-metrics.json; final CI same three tests ok|
|E1.4|PASS|ARM 偵測 NEON，強制 scalar 關閉 SIMD；x86 分派行為保留。|gate-current-evidence.json; neon_dispatch_follows_detection_and_force_scalar; automatic_dispatch_is_the_detected_simd_backend|
|E1.5|PASS|批次及串流自動 SIMD 計數 >0；強制 scalar 計數 =0。|gate-current-evidence.json; automatic_* / scalar_* counter tests on both ARM runners|
|E1.6|PASS|兩個 ARM test 與 coverage 設 REQUIRE_NEON=1；新測試有收集並通過。|gate-current-evidence.json; tests-lists/set-comparisons.json; ci-evidence.json tools env guards|
|E1.7|PASS|FZ 下拒絕負次正規數；整數 predicate 保留浮點環境；temporal prestate 測試通過。|gate-current-evidence.json; c4_negative_subnormal_with_daz_is_rejected_in_each_lane / c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr / c4_tw_prestate_fault_cannot_be_hidden_by_overwrite|
|E1.8|PASS|四 lane 隔離保留舊斷言，另加兩個 SIMD 執行斷言。|tests-lists/renamed-test-bodies.json; order5_batch_simd_lane_isolation_tol_and_nl|
|E1.9|PASS|快／檢查回放與 FPCR/FPSR 還原通過；ARM 對齊 16、x86 32。|gate-current-evidence.json; flushing_worker / flush_to_zero_caller / order3 / push_and_flush_restore_fpcr_and_fpsr; historical C/D|
|E1.10|PASS|兩個 ARM 的尖銳度同後端及串流／批次逐位元檢查通過。|gate-current-evidence.json; sharpness_from_signal_equals_sharpness_from_loudness_bitwise / stream_sharpness_equals_batch_sharpness_bitwise|
|E1.11|PASS|92 結果與 26 重跑獨立重算；剩餘兩個等價；69 個 lib-only 已由使用者接受。|mutants/summary.json; outcomes-and-predictions.json; probe-tree.json; catching-tests-final-ci.json; plan §13|
|E1.12|FAIL|B1：levels_cold_replay_reconstruct 覆蓋率 0%。86 個具名函式皆有紀錄，CRAP 皆 ≤30。|coverage/functions.json; inventory.json; gate-failures.json; crap.json run 48550249333|
|E1.13|PASS|10 個共用 checked-kernel 測試在四個 test runner、arch、ARM coverage 都 ok。|gate-current-evidence.json; tests-lists/renamed-test-bodies.json|
|E1.14|PASS|ARM FFI 逐位元測試通過；Python/Rust 自動 NEON 值相同。|gate-current-evidence.json; hash-constants.json; ffi and py ARM jobs|
|E2.1|PASS|事前登記 hash 符合 e10452cf，2026-12-07 22:16 記錄早於正式量測。|source-hashes.json; inputs/prereg.md; plan §14|
|E2.2|PASS|623844d 為祖先；試跑兩輪交換順序並輸出配對／順序分組；同一執行檔。|commands/e22-ancestor.txt; inputs/e22/e22-trial-47840603993/{workflow.log,bench-ab-macos-15-47840603993/summary.md}|
|E2.3|PASS|ARM 標籤為 neon；x86 保留 scalar/avx2。|performance/aarch64/raw-validation.json; performance/x86/batch-1; historical step E; loudness.rs/core.rs|
|E2.4|PASS|30 輪原始 estimates 重算：上界 -110.176052 ms <0；平均倍數 2.906870。|performance/aarch64/summary.json; raw-validation.json; run 48550255698 job 149165048089|
|E3.1|PASS|步驟 A 改名/API diff 與歷史 19 CI jobs 已核對；凍結雜湊不變，快看僅描述。|commands/step-a-rename.txt; step-a-api.txt; step-a-ci.json; inputs/e31; plan §14|
|E3.2|PASS|本機 release hash_gate exit 0 且有指定 asserted；Linux test/arch 亦斷言通過。|commands/010-hash-gate.{json,log}; gate-current-evidence.json; user-local-report.md|
|E3.3|PASS|Linux ARM 強制 scalar Rust 凍結值保留。|gate-current-evidence.json; hash_gate scalar asserted in test/coverage; historical E|
|E3.4|PASS|Rust scalar 常數等於舊 Python；Rust NEON 等於新 Python 與 CI asserted 值。|hash-constants.json; gate-current-evidence.json; py_contract_hashes_scalar_and_neon_on_linux_aarch64|
|E3.5|PASS|最終 CI 19/19；11 個授權改名後舊 lib 集合保留；使用者回報 data 測試全過。|ci-recorded-conclusion.json; ci-job-audit.json; tests-lists/set-comparisons.json; inputs/user-local-report.md|
|E3.6|PASS|本機 x86 四組配對上界皆 ≤舊平均 1%；一批有效、未重跑、未剔除。|performance/x86/method.md; batch-1/analysis/summary.json; all 240 raw estimates|
|E4.1|PASS|公開 API 僅新增兩行；本機 doc/API exit 0（299 行）。|commands/api-diff.txt; 015-doc/016-public-api; final four test jobs|
|E4.2|PASS|CI semver patch 相容檢查通過；發版版本規劃另案。|gate-current-evidence.json; job 149165033675 semver|
|E4.3|PASS|FFI/error 來源 diff 空；無新增 extern C 或公開錯誤變體；再生標頭無差異。|commands/ffi-diff.txt; gate-current-evidence.json ffi ubuntu-latest|
|E4.4|PASS|Linux ARM NEON 響度／尖銳度凍結並斷言；macOS 仍僅列印。|hash-constants.json; gate-current-evidence.json; historical E|
|E4.5|PASS|contracts 在 test/ffi/py 成功後執行；雙語文件配對及日期檢查通過。|gate-current-evidence.json; contracts 149167001051; tools doc_pairs|
|E4.6|PASS|產品度量在 CC15/ploc80 內；指定三函式 14/38、10/72、11/58。測試 hooks CC18 等於 AVX2。|function-metrics.json; commands/017-fnmetrics-check/018-ci-test-lists/019-fnmetrics-out; arch job|
|E4.7|PASS|最終紀錄 19 jobs 全成功並以全文 log 交叉確認；僅剩 bench-ab.yml、ci.yml。|ci-job-audit.json; ci-recorded-conclusion.json; commands/workflows.txt|
|E4.8|PASS|步驟 F 已審文件／註解到 C* 未變；最終 doc_pairs 與 strict 路徑檢查通過。|commands/f-doc-diff.txt; historical-reports.json; gate-current-evidence.json; delivery checks|
|E4.9|PASS|無新增產品豁免；每個新增 unsafe block 有 SAFETY。六組本機 clippy 與 CI 檢查。|unsafe-added-lines.json; unsafe-new-files.json; commands/020–025-clippy|
|E5.1|FAIL|E1.12 B1 未解，獨立驗收不能 PASS。|This report / 本報告|


## E3.6 x86

[量測方法](performance/x86/method.md)。單位 ms；全部 30 輪。

|bench|old mean ms|new mean ms|dbar ms|sd(d) ms|SE ms|upper ms|limit ms|old-first d ms|new-first d ms|result|
|---|---|---|---|---|---|---|---|---|---|---|
|zwtv_10s_t1/scalar/480000|181.885347370|181.550600659|-0.334746712|2.210354285|0.403553634|0.350890913|1.818853474|-1.067471168|0.397977745|PASS|
|zwtv_10s_t1/avx2/480000|89.241376070|89.241373948|-0.000002122|0.836411376|0.152707126|0.259447285|0.892413761|0.152489918|-0.152494162|PASS|
|stream_push_10s_480chunk/scalar|173.658433583|173.432205524|-0.226228059|1.427865300|0.260691345|0.216686536|1.736584336|-0.010520271|-0.441935847|PASS|
|stream_push_10s_480chunk/avx2|73.691571796|73.789829521|0.098257726|0.739790862|0.135066714|0.327736073|0.736915718|-0.012998821|0.209514272|PASS|


|bench|side|mean ms|SD ms|median ms|min ms|max ms|
|---|---|---|---|---|---|---|
|zwtv_10s_t1/scalar/480000|old|181.885347370|3.176139580|181.783325952|175.899791667|188.068287500|
|zwtv_10s_t1/scalar/480000|new|181.550600659|3.261363233|182.306478125|175.869733333|189.611925000|
|zwtv_10s_t1/avx2/480000|old|89.241376070|2.683340941|89.817697902|84.994492857|94.797285714|
|zwtv_10s_t1/avx2/480000|new|89.241373948|2.320645119|89.873633214|84.800627381|93.353780556|
|stream_push_10s_480chunk/scalar|old|173.658433583|1.292698384|173.314306548|171.630401111|177.449665000|
|stream_push_10s_480chunk/scalar|new|173.432205524|1.547966601|173.289024405|171.313829861|179.604190000|
|stream_push_10s_480chunk/avx2|old|73.691571796|0.474691754|73.519911230|73.043133333|75.069140556|
|stream_push_10s_480chunk/avx2|new|73.789829521|0.610696532|73.677014583|73.084896429|76.468900000|


## E2.4 ARM

scalar mean=172.739411348ms; NEON mean=59.424546186ms; dbar=-113.314865162ms; SD=10.118887730ms; SE=1.847447689ms; upper=-110.176051538ms <0. Old-first=-115.697757711ms; new-first=-110.931972612ms. Speedup=2.906869676x; P1=1.42 倍僅為參考（只換 filter bank 的原型，方法不同）。

Run48550255698/job149165048089；macos-15 Apple M1 虛擬機、rustc1.100.1、RAYON1、同一 C* 執行檔、預設 CODEGEN_UNITS。每臂恰好選中一個指定 bench，60 個原始 estimates 與 CSV 一致，30 輪交換先後。本批沒有容量取消。[重算](performance/aarch64/summary.json)、[原始檔檢查](performance/aarch64/raw-validation.json)。

## E1.3 ARM / AVX2 metrics

探針 0c95d94 的父提交為 C*，僅新增 workflow；bundle 物件與 workflow 位元相等證據已保存。兩個 ARM 設 REQUIRE_NEON=1，Linux x86 設 REQUIRE_AVX2=1，三支測試皆 ok。Linux ARM 與 Linux x86 每列數字相同；macOS 亦在原門檻內。最差 0.07208 使用容差的 7.208%，與先前 x86 約 7.2% 參考一致。

|platform|mode|output|signal|max absolute|max relative|diff/tolerance|
|---|---|---|---|---|---|---|
|ubuntu-24.04-arm|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-24.04-arm|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-24.04-arm|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-24.04-arm|batch|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|ubuntu-24.04-arm|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-24.04-arm|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-24.04-arm|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-24.04-arm|stream|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|macos-15|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|macos-15|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|macos-15|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|macos-15|batch|n_specific|onset|4.974e-14|1.448e-12|0.006125|
|macos-15|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|macos-15|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|macos-15|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|macos-15|stream|n_specific|onset|4.974e-14|1.448e-12|0.006125|
|ubuntu-latest|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-latest|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-latest|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-latest|batch|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|ubuntu-latest|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-latest|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-latest|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-latest|stream|n_specific|onset|4.53e-14|9.414e-13|0.006271|


## 測試集合與改名

|comparison|old|new|unexplained missing|PASS|
|---|---|---|---|---|
|ubuntu-latest CI default|186|200|0|True|
|windows-latest CI default|186|200|0|True|
|ubuntu-24.04-arm CI default|173|201|0|True|
|macos-15 CI default|173|201|0|True|
|macos-15 raw default|173|201|0|True|
|macos-15 raw internals|173|201|0|True|
|ubuntu-24.04-arm CI internals lib|173|201|0|True|
|ubuntu-latest CI internals lib|186|200|0|True|
|Windows local default|186|200|0|True|
|Windows local internals|186|200|0|True|


[11 支函式本文對照](tests-lists/renames.md) 保留全部原斷言及 C5 環境迴圈。macOS 八份原始清單使用完整正確 SHA，嚴格解析 : test；四份 ignored 清單為空。macOS log149161954281 記錄 arm64、rustc1.100.1。僅 internals 編入的模組沒有測試；其他專屬位置為重新匯出／包裝，cfg(any(test,internals)) 本來就在 --lib 編入。coverage/arch lib ignored 為 0；整合測試忽略的 `dump_py_bitwise_contract_hashes`、`silence_throughput_within_20pct_of_sine` 與基準相同。

## 變異測試與度量

[變異稽核](mutants/audit.md) 附 92+26 逐項預測／結果、69 個 lib-only 重算、42 支抓到突變的測試證明。本機未重跑 cargo-mutants。

|file|function|CC|ploc|test|
|---|---|---|---|---|
|soneflow/src/zwtv/batch_checked/avx2.rs|levels_fast_with_hooks|18.0|128.0|True|
|soneflow/src/zwtv/batch_checked/levels.rs|levels_with_backend|11.0|58.0|False|
|soneflow/src/zwtv/batch_checked/neon.rs|levels_fast_with_hooks|18.0|112.0|True|
|soneflow/src/zwtv/batch_checked/nonlinear.rs|nonlinear_with_backend|10.0|72.0|False|
|soneflow/src/zwtv/stream/tol_stage.rs|advance_sample_checked|14.0|38.0|False|


[新增 unsafe 計數](unsafe-new-files.json)：批次 NEON24/24、nonlinear7/7、third-octave9/9、共用 nonlinear 測試3/3、共用 filter 測試9/9（unsafe／SAFETY）。無新增產品 allow/expect；唯一新增 allow 是先前允許的測試 helper tests/common/mod.rs:152 dead_code。

## 證據界線、更正與停車場

本機執行：E3.6、hash_gate、四組 lib 清單、doc/API、fnmetrics、ci_test_lists、六組 clippy。ARM runtime、MSRV、FFI/Python 由當輪 CI 佐證；交叉 clippy 不宣稱 ARM 執行。未跑 maturin／pytest／cargo+1.88／cargo mutants，未碰 ISO 材料或 data。

更正：prereg 寫 10 個改名，實際 11 個由 E1.8 授權。fnmetrics hooks CC18（兩架構相同）與 CRAP 分析器 CC17 是不同度量；cfg(test) 只免產品 CC 門檻，沒有免 E1.12 覆蓋率。jobs.tsv 只有名稱／ID，沒有結論欄；G5 的 19/19 成功已與全部 job 全文交叉確認。稽核程式 040b 的文字由 040c 更正；早期清單解析漏 should-panic 且舊模組名錯誤，043c 已修正為完整計數。原失敗嘗試仍保存在 commands，明列取代證據；這些是驗證者更正，不是產品失敗。

停車場：PG1 已接受的 69 個 lib-only 突變缺整合層第二道防線；PG2 hooks／產品 NL parity 仍限 x86。主計畫 G1 發版文件／版本用語；G2 UNQUALIFIED 命名、debug T7 時間、contracts 本機清單；G3 bench 標籤／C4 ARM 覆蓋由 E2.3／E1.7 處理，未碰到的環境註解續留；G4 FEAT_AFP／讀寫環境的可攜性；G5 工具／CI 警告及收集缺口；G6 kernel／hooks／FFI／SAFETY／ASan／Miri／proptest；G7 未來泛型 kernel 與 codegen 調查。歷史 PC1–9、PD1–7、P1–6、PF1–7 與更正仍待使用者逐項處置；不開新驗收矩陣，也不能以停車場豁免 B1。

## 交付與待使用者執行

E5.2：commands 保存完整指令、時間、退出碼及輸出尾端／完整 log；效能原始 estimates 保留。去識別化修改、strict 交付、strict docs 三步記錄在 commands。文字格式／UTF8 與 CRLF 清單已檢查；`.gitattributes * -text` 保留位元。SHA256SUMS.json 不含自身，針對去識別化後版本；來源 hash 保持原始輸入含義。未宣稱已核對 staged／committed blob。

E5.3 仍由使用者本人執行，不列環境阻擋：在其專案根目錄跑 `python private/tools/iso_material_check.py --check`，回報退出碼及末行。Claude 必須不開啟 ISO 材料而人工檢查工具未涵蓋格式，後續獲准提交前再核對 staged blob 與 manifest。本次 FAIL 不授權發佈。

以下測試已由使用者回報 C* 通過（未重跑、未讀其 log）：在 `soneflow/`， `cargo test --test annexb --test annexb_validator`; `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`; 使用者 .venv `maturin develop --release -m soneflow-py/Cargo.toml`, 接著在 `soneflow-py/`， `python -m pytest tests/test_parity_mosqito.py`. 本機要求的命令全部 exit0，沒有額外交使用者執行的環境解阻指令。

格式稽核：檢查的 2169 檔皆可解碼為 UTF-8（允許 BOM），其中 232 檔含 CRLF，逐檔清單見 format-inventory.json。交付無二進位／ZIP 或未涵蓋格式。刻意未執行官方材料掃描器；E5.3 仍待使用者。

最終封存：commands053–058 全部 exit0，strict 交付／docs 皆 clean、無 skipped；1061 個輸入再次相符，tracked／index diff 皆空。詳見 delivery-audit.json 與最終 format-inventory.json；上列格式數字為封存前盤點。
