C1 PASS；C2 PASS（允許範圍）；C3 PASS；C4 PASS；C5 PASS（允許範圍）；F6 PASS（使用者已接受只有單元測試守 FZ 的限制）。

證據全部由 GitHub 重新抓取，未使用備份作判定。受驗 run 46254458749 的 head SHA 為 d2219079c5167a3c8801c814280e2ce121446cd6，15 jobs 全部 success。完整 run 與逐 job 結論見 runs-table.md。probe A/C 與 B 補跑的產品碼未變：live compare 顯示前者僅多 workflow，後者多 workflow 與 14 個探針 diff 檔。

C2/C5 的逐檔統計及原始行號在 ci-test-counts.csv。兩 ARM 的 Rust 核心單元測試 118，doctest 20（default/internals 各一次）；19 個允許的整合測試檔每檔至少 1 個成功，CLI 6。FFI 兩個真正的測試檔 ffi.rs=17、quality_v1.rs=6；lib 與 doctest harness 的 0 是沒有測試定義，並非被 cfg 排空的測試檔。C smoke 兩平台都自己印 smoke ok。Python 每平台 test_smoke.py=34、test_stream.py=8、test_quality_v1.py=5，合計47，無忽略。coverage-aarch64 使用 --release，118 個核心單元及相同19個整合檔全過；FFI release 為14+6，未啟用 test-panic 的3個測試，與 workflow 相符。annexb_validator（包括 --skip csv_）不採其執行結果，交使用者執行。

忽略逐一判讀：py_contract_dump::dump_py_bitwise_contract_hashes 是人工凍結值的輸出工具；同檔另一測試已跑，Linux ARM 還另以允許的 --ignored 步驟成功實跑 dump。macOS 不凍結，無需執行這個工具。stream_contract::silence_throughput_within_20pct_of_sine 是人工計時測試；本輪不量 ARM 效能，X4另判。這兩個忽略在一般 ARM 與 release coverage 都一致，沒有其他忽略。

C3：受驗 test Linux ARM 原始 L5118 明寫 asserted ["scalar", "scalar mosqito_tail"]；macOS L2663 明寫 dump only, not asserted。Python Linux ARM L8271/L8274 分別明寫兩種初始狀態 asserted on ('linux','aarch64')；macOS及Windows原始行明寫dump only。coverage-aarch64/arch 的 hash_gate 測試成功，但捕獲輸出未印；斷言模式只能由 workflow HASH_GATE_DUMP_ONLY=0 與原始碼推論，不能當成觀察到同一訊息。

C4：逐數值比較確認既有 Windows/Linux x86_64 全8組 Rust常數未改；Linux ARM兩組 scalar 與Linux x86 scalar完全相同，各存一份。Python原有兩筆4個值未改。live run 46253846890 與46254458749 的Rust dump各自印0xe620694f2130d45b、0xe234c0d052d7e3bd，與新Linux ARM兩筆值一致。見 hash-source-comparison.json 與 hash-ci-excerpts.txt。

F6：本機只執行 cargo-mutants 27.1.0 --list --diff，獨立列出的17個與artifact逐名稱集合相同。A 15個：14 caught，1 unviable（RoundingEnvironment未實作Default，E0277）；12個被整合層抓到。write_fpcr變空與FZ的<<變>>（結果為0）只被guard_sets_fz_and_restores_fpcr_and_fpsr抓到，失敗訊息明指防護內FZ未設定，屬已接受限制。其餘失敗依原始逐突變log重新列出，未用交辦人的per-mutant-failures-a.json。C兩個x86第175行對照都是missed：ARM不編入該分支，因此等價於原碼，沒有非等價missed。工具涵蓋讀捨入模式、設FZ、還原FPCR/FPSR的契約，不另提patch。

B舊輪依交辦排除，沒有判讀其基準失敗的禁項輸出。補跑基準23成功，14個diff套用成功且均編譯；8個捨入突變被C ABI抓到，6個防護突變未被抓到（C ABI層沒有還原契約測試，不影響F6）。environment_aarch64指定測試在5個突變失敗：rounding_bits=None/Some(0)/右移改左移、read_fpcr=0/1；Some(1)、&改|、&改^三個一律拒絕突變沒有令該拒絕專用測試失敗，卻令同層6個正常路徑測試失敗。完整名稱在 mutation-table.md/ffi-mutants-independent.json；依使用者決定列停車場不補。

限制：ARM執行結論來自CI，並非本機ARM執行；本機沒有跑突變。禁項不讀、不統計、不作判定。原始輸入sha256清單與最終去識別副本完整性是不同含義，最終交付仍須root統一跑去識別與完整性。

F6 判定明確依交辦第3節使用者已接受的例外：不是原始「每個caught都有integration失敗」的嚴格門檻全滿足。無追加突變patch：現有工具集合已提供四項WP1契約被破壞的實際紅燈；唯一unit-only兩項已由使用者決定不補，不以新patch繞過該決定。
