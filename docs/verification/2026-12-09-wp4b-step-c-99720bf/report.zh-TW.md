# WP4b 步驟 C 獨立驗收

**PASS：阻擋 0、更正 2、停車場 9。** 此判定限 ASTRA-BRIEF-C 授權的本機 C 驗收；不代表 ARM 已實跑通過，也不代表 WP4b 全部完成。

驗收者 Astra（`gpt-6-astra`）；日期 2026-12-09 Asia/Taipei。受驗 `99720bf1cff91ea4777c676b4a6398aa66ff7060`，基準 `639f7cd`。交辦 SHA-256 開頭 44406285，11 個必要檔案雜湊均符合（`input-hashes.json`）。受追蹤來源與 inputs 均未改，沒有 commit／push。

## V1–V8 結果

| 項目 | 判定 | 證據與界線 |
|---|---|---|
| V1 範圍 | PASS | 恰為指定五個 commit；保護路徑 diff 全空；分派關閉、ARM batch levels 仍 scalar，NEON 凍結值及 bench 標籤不變。見 commits/protected-paths 日誌及靜態審查。 |
| V2 x86 | PASS | 必跑測試及工具完成；lib 兩組各 191、doctest 各 29、整合 37＋48 通過與既有 2 ignored、CLI 6、FFI 29。雜湊／差值及四組測試集合完全對上。 |
| V3 targets/MSRV | PASS | x86／兩個 ARM 的 12 組 clippy 均 0；8 組 MSRV 經環境重跑均 0。riscv lib 為 0/0，all-targets 為預期 101/101，每組 14 診斷含行欄與基準相同。FFI ARM check 為 0。 |
| V4 kernel 對照 | PASS（靜態） | TOL 8、NL 6 個 FMA 呼叫點、運算元、選擇／比較、lane 順序、對齊、介面、整數 predicate 與 unsafe 前提相符；P1 差異逐段列明。沒有宣稱 ARM 實測。 |
| V5 r3 | PASS（預測審查） | 23 支逐支、26 個 fast_path 呼叫點、E1.13 十支均核對；5 轉綠、18 仍紅、預測新紅 0；C 沒有明確 NEON stream 與 scalar batch 的逐位元比較。 |
| V6 共用／AVX2 | PASS | merge_fault 原樣搬移；殼層分組、尾帶與空輸入行為相同；load/write/store 依補遺 §3 授權，無未分類算術變動。 |
| V7 計數器／豁免 | PASS | 隔離突變 exit 101，189 pass、恰為指定 2 fail；未新增 allow/expect，刪除兩個舊檔頭 expect；新碼與清舊債分列。 |
| V8 指標 | PASS | 產品函式 627→707；全數 CC≤15、ploc≤80；新實作最大 8/35，全部改動檔案的非測試行數≤550。 |

## 本輪執行與比較

PowerShell 透過 Python subprocess 設定交辦的環境變數。stable 為 rustc 1.99.1、host 為 x86_64-pc-windows-msvc，MSRV 明確用 +1.88。候選、基準與突變使用獨立 target 目錄。`commands.jsonl`、`command-exit-codes.csv`、`logs/` 保留命令、結束碼、環境、耗時與完整輸出；`execution-notes.md` 說明重跑及沒有捕捉到 Cargo 結束碼的前置嘗試。原始環境失敗沒有刪除或冒充通過。

兩行 hash asserted 與本輪新跑的基準逐字相同：

```text
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
```

E1.3 六行與串流比響度兩行均和 B2 凍結文字逐字一致（平行測試可能改變輸出先後，每行內容完整比較）：

```text
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
stream n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
```

| 測試清單 | 基準 | 候選 | 消失 | 新增 |
|---|---|---|---|---|
| lib-default | 191 | 191 | 0 | 0 |
| lib-internals | 191 | 191 | 0 | 0 |
| integration-default | 38 | 38 | 0 | 0 |
| integration-internals | 49 | 49 | 0 | 0 |

完整集合在 `test-list-comparison.json`，差值在 `numerical-comparison.json`。`riscv-diagnostic-comparison.json` 保留兩邊完整錯誤碼、檔案、行、欄與訊息：fp_environment 的 13 條 E0433，加上 stream/env_tests.rs:30:5 的 frames 未讀。這是「沒有新增診斷」，不是宣稱 riscv all-targets 可用。

## 指標

| 指定函式 | 前 CC/ploc | 後 CC/ploc |
|---|---|---|
| `advance_sample_checked` | 14/39 | 14/38 |
| `nonlinear_with_backend` | 10/71 | 10/72 |
| `levels_with_backend` | 11/58 | 11/58 |

| 改動檔案（soneflow/src） | 非測試詞法行數 | 產品函式數 |
|---|---|---|
| `numeric_guard.rs` | 239 → 279 | 23 → 25 |
| `zwtv/batch_checked/mod.rs` | 13 → 15 | 0 → 0 |
| `zwtv/batch_checked/neon.rs` | 0 → 149 | 0 → 15 |
| `zwtv/batch_checked/nl_unit.rs` | 86 → 121 | 9 → 10 |
| `zwtv/batch_checked/nonlinear.rs` | 191 → 213 | 20 → 21 |
| `zwtv/batch_checked/shared.rs` | 37 → 37 | 4 → 4 |
| `zwtv/batch_checked/tests.rs` † | 39 → 39 | 0 → 0 |
| `zwtv/mod.rs` | 14 → 16 | 0 → 0 |
| `zwtv/nonlinear_decay/avx2.rs` | 316 → 294 | 21 → 22 |
| `zwtv/nonlinear_decay/mod.rs` | 44 → 48 | 3 → 3 |
| `zwtv/nonlinear_decay/neon.rs` | 13 → 244 | 1 → 22 |
| `zwtv/nonlinear_decay/scalar.rs` | 160 → 197 | 16 → 18 |
| `zwtv/nonlinear_decay/simd_kernel_tests.rs` † | 5 → 5 | 0 → 0 |
| `zwtv/simd_common.rs` | 0 → 32 | 0 → 4 |
| `zwtv/stream/nl_stage.rs` | 179 → 174 | 19 → 19 |
| `zwtv/stream/test_stream_hooks.rs` † | 186 → 186 | 0 → 0 |
| `zwtv/stream/tests.rs` † | 21 → 21 | 0 → 0 |
| `zwtv/stream/tol_stage.rs` | 341 → 337 | 31 → 31 |
| `zwtv/third_octave_levels/avx2.rs` | 265 → 255 | 18 → 17 |
| `zwtv/third_octave_levels/mod.rs` | 53 → 59 | 3 → 3 |
| `zwtv/third_octave_levels/neon.rs` | 6 → 347 | 1 → 35 |
| `zwtv/third_octave_levels/simd_kernel_tests.rs` † | 73 → 73 | 0 → 0 |

新實作最大值是 nonlinear_decay/neon.rs::advance_frame_checked，CC 8、ploc 35；third_octave_levels/neon.rs::numeric_reason_mask 也同為 CC 8（ploc 23）。627→707 是三個 crate 總和：soneflow 524→604、FFI 43→43、Python 60→60。單用檔名＋函式名集合會把搬移／改名函式也算新增，`metrics-comparison.json` 另行分類。原始前後資料為 fnmetrics-base/head.json。† 代表整檔屬測試模組：詞法 code_lines 仍可能計入輔助函式，但產品函式／有效產品行數是 0。這保留實作者的計數算法並說清楚 test-only 分類。

## 計畫 C 證明項

| 第 6 節 C 列 | 本輪對應 |
|---|---|
| 不開分派 | PASS，來源與 diff 證明。 |
| E3.2 共用搬移後 x86 輸出不變 | PASS，asserted 雜湊、常數無變及差值逐字相同；不宣稱機器碼不變。 |
| 2a／E1.7 | 實作、交叉編譯及整數契約靜態判讀 PASS；ARM 的 FZ/FPSR 實跑依本輪明文範圍仍待後續。 |
| E1.13 | 共用本體不變、x86 實跑與兩 ARM 交叉編譯 PASS；十支各自預測理由見 static-review，ARM 實際結果待後續。 |

`static-review.md` 詳列 V1、V4–V7，包括 23 紅燈、26 呼叫點、十支 E1.13 名稱／理由、P1 區段對照、AVX2 每類 diff、安全註記分列。E4.6/E4.9 本輪本機檢查通過；arch_check 的 --skip-crap 明確略過覆蓋率／CRAP。E5.2 去識別化及完整性見 delivery-audit；E5.3 仍交使用者。

## 發現與停車場

阻擋 0。更正 C1：實作者 §5.2 混用 FMA 原始碼呼叫點與迴圈執行次數；正確是每方法 section 本體 3 處、smoother 本體 1 處，合計 4＋4＝8。更正 C2：同節 AVX2「NaN 不設旗標」應限定 quiet NaN；signaling NaN 可設 invalid。兩項不影響整數入口檢查或 r3 判定，未修改輸入報告。

| 停車場 | 獨立判讀 |
|---|---|
| PC-1 | 補遺 §3 已授權 store4/load4/write4；呼叫端偏移合法，非阻擋。 |
| PC-2 | AVX2 load/write 的額外 slice 邊界檢查確實存在；輸出閘門通過，效能留 D，未量測。 |
| PC-3 | 直接 AVX2 的 due-hook 測試分支在 ARM 仍 scalar；R10 涵蓋部分，C 的 R7 尚到不了 NL 段。揭露缺口，測試擴充留後續。 |
| PC-4 | 剩餘 use_avx2 呼叫保留關閉分派的狀態；D 開分派時一併處理。 |
| PC-5 | 其餘舊 expect 未變，沒有新增豁免。 |
| PC-6 | nonlinear_with_backend 的 ploc 是 72/80，D 須留意餘裕。 |
| PC-7 | ARM 未實跑；r3 是有讀碼支持的預測，等後續 workflow 逐支比對。 |
| PC-8 | 本輪依交辦用 639f7cd，riscv 全診斷含行欄一致；較早 65b0edd 的行號不是本輪判準。 |
| PC-9 | upper 須為正有限值，現有產品呼叫滿足與 x86 相同前提；C 未要求新增斷言。 |

上述均非本輪 C 阻擋，後續是否處理由使用者逐項決定。

## 未做項目與使用者指令

下列只交使用者本人執行，**Astra 沒有執行**。請在本人合法持有材料的完整 checkout 執行；本驗收 clone 沒有私有 checker／材料。

| 工作目錄 | 使用者項目 | 單行指令 |
|---|---|---|
| checkout/soneflow | Annex B 與 validator，不 skip、不 list | `cargo test --test annexb --test annexb_validator` |
| checkout/soneflow | 全部五支排除的 golden suite | `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden` |
| checkout | MoSQITo 材料相依 parity | `python -m pytest soneflow-py/tests/test_parity_mosqito.py` |
| checkout | E5.3 私有材料檢查 | `python private/tools/iso_material_check.py --check` |

請使用者留下結束碼與最後輸出；目前均未取得回報。`tools/setup_env.sh`、`tools/gen_golden.py`、`tools/golden_manifest.py` 也未執行；它們是材料準備／再生工具，非本輪 C 必跑檢查，本報告不要求重建凍結材料。未讀 data/、未對禁止的二進位做 --list、未跑 bench、遠端 CI、commit 或 push。ARM runtime、完整覆蓋率／CRAP、後續 D/E/F 與效能均不在本輪。後續拋棄式 ARM workflow 應逐支對照 r3 的 23 支並核實 E1.13 十支，不能用 P1/P3 歷史通過替代。

既有 ignored、Windows 僅印出的跨架構 hash、刻意略過的 CRAP、突變 dead_code、環境重跑及去識別化過程均於 delivery-audit／execution-notes 分類。排除或 ignored 不能當成 ARM 或材料測試通過。
