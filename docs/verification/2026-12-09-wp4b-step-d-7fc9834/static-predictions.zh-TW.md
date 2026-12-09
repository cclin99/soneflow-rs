# WP4b D：V6／V7 靜態部分／V9 獨立審查

受驗快照：D-pre `ac3d7611517dc8fba1959e1659c35d49c38de40b`；D-final `7fc9834772d546db5857fb873a4d004b2d08ce08`；基準 `6b4ff5d`。本報告是依程式碼核對預測，**不是 ARM 執行證據**。以下路徑除以 `inputs/` 開頭者外，均相對於 `repo/`。本審查者未執行 cargo 命令、禁止測試或讀取 `data/` 的程式，也未處理 ISO 檔案。統籌驗收者已確認所有輸入檔雜湊通過獨立前置核對。

**靜態結果：PASS；未發現阻擋性不符。** D-pre 預測 13 紅、10 綠；D-final 預測 23 支全綠，仍須由實際 ARM CI 執行確認。本機編譯／測試閘門與 x86 計數器突變由統籌驗收者另行回報。

## V6.1 凍結的 23 支測試

測試身分已逐一對照 B 第 6 節、B2 第 6 節（替換 G7 並新增 R13）、C 第 6 節及 D 第 6.1 節。`common::require_neon_or_skip` 檢查執行期的 `neon_available`，而 `numeric_guard::test_env::{require_simd_or_skip,fast_path_backends}` 直接檢查硬體。因此 D-pre 在 `REQUIRE_NEON=1` 下仍會因整合測試守衛失敗，但可執行明確指定 NEON 的 kernel 測試。D-final 的偵測與 `use_simd()` 使自動呼叫也能選到 NEON。強制 scalar 仍可覆寫分派。

本表的紅／綠都只是預測。`tests/` 指 `soneflow/tests/`；`src/` 指 `soneflow/src/`。

| ID | 測試 | D-pre | D-final | 獨立讀碼核對 |
|---|---|---|---|---|
| G1 | `simd_parity::automatic_dispatch_is_the_detected_simd_backend` | 紅 | 綠 | 守衛位於 `tests/simd_parity.rs:260` → `tests/common/mod.rs:157`；回報寫成 259。強制 scalar 區塊在守衛之前。Final 的自動 TOL／NL 與 267／273 的直接 kernel 呼叫使用相同 NEON 別名。 |
| G2 | `simd_parity::filter_bank_neon_matches_scalar` | 紅 | 綠 | 守衛在 348，非 347；進入相同的 common 斷言。比較使用 ±0.01 LCG 訊號，要求 frame 數相同、rtol 1e-10／atol 1e-12。C 的 TOL 遞推與融合運算支持此預測；ARM 數值容差仍待執行確認。 |
| G3 | `simd_parity::nl_loudness_neon_matches_scalar` | 紅 | 綠 | 守衛在 367，非 366。Zero／MosqitoTail 都以 1e-12／1e-14 比較 NEON 與 scalar。D 只啟用已建好的 kernel。 |
| G4 | `simd_parity::stream_simd_matches_scalar_end_to_end` | 紅 | 綠 | 守衛呼叫在 392，非 391；59 的輔助函式進入 common:157。同一套串流程式先強制 scalar，再以自動 NEON 處理 bursts／onset。沒有要求符合既有凍結 SIMD 值。 |
| G5 | `simd_parity::batch_simd_matches_scalar_end_to_end` | 紅 | 綠 | 守衛呼叫在 411，非 410。Final 的批次自動 TOL 與 NL 都走 NEON；以既有容差比較總響度及比響度。 |
| G6 | `simd_parity::filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64` | 紅 | 綠 | 守衛在 443，非 442。Linux 檢查六組 TOL 輸出 FNV 雜湊；macOS 只印出。P3 範圍見下節。 |
| G7 | `hash_gate::zwtv_backend_hashes_match_frozen_snapshot` | 紅 | 綠 | Linux 呼叫為 301 → 207 → common:157，位於 scalar 斷言 277／279／299 之後。macOS 的 dump 分支為 269 → 207。Final 的 NEON 凍結 tuple 為零，因此只印出、不斷言 NEON 快照；Linux 仍斷言強制 scalar 的雜湊。 |
| G8 | `stream_sharpness::stream_sharpness_equals_batch_sharpness_bitwise` | 紅 | 綠 | 守衛在 415 → common:157。Final 串流與批次使用相同 TOL／NL 狀態遞推、降採樣與 lane 順序。測試比較兩條路徑，沒有比對舊 scalar 快照。 |
| G9 | `fp_environment::push_and_flush_restore_fpcr_and_fpsr` | 紅 | 綠 | 守衛在 304 → common:157，接著是 305 的 `use_neon()` 斷言。301 的強制 scalar 檢查仍在 RAII 覆寫範圍內。FPCR／FPSR 還原由未改動的環境守衛負責。 |
| G10 | `sharpness::sharpness_from_signal_equals_sharpness_from_loudness_bitwise` | 紅 | 綠 | 守衛在 168 → 同檔 `neon_or_skip`:122。兩條尖銳度入口路徑使用相同的 final 自動後端。 |
| R1 | `numeric_guard::c4_tests::c4_negative_subnormal_with_daz_is_rejected_in_each_lane` | 綠 | 綠 | 斷言位於 `src/numeric_guard/c4_tests.rs:66`；直接檢查整數 lane 判詞及浮點環境，已是 C 的功能，D 未改。 |
| R2 | `numeric_guard::c4_tests::c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr` | 綠 | 綠 | 輔助函式的斷言在 135，完整環境斷言在 136–140；C 的整數位元分類未改。硬體守衛不依賴分派。 |
| R3 | `zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch` | 綠 | 綠 | 明確指定 `with_backend(true)` 與 NEON `TolKernel::Simd`；`src/zwtv/stream/tests.rs:145` 的對齊斷言在 ARM 仍為 16。D 沒有改這些 kernel／狀態路徑。 |
| R4 | `simd_dispatch::neon_dispatch_follows_detection_and_force_scalar` | 紅 | 綠 | D-pre 在 `tests/simd_dispatch.rs:52` 失敗；final 的偵測與硬體一致，61–64 的強制 scalar 區塊覆寫 `use_neon`，66 檢查還原後的相等關係。 |
| R5 | `zwtv::batch_checked::tests::automatic_batch_backend_runs_simd_units` | 紅 | 綠 | D-pre 的自動 `levels` 仍為 scalar，在 `batch_checked/tests.rs:208` 失敗；final 在 neon:393 記錄 TOL SIMD，並由 C 的 NL 路徑記錄 SIMD 計數。 |
| R6 | `zwtv::stream::tests::automatic_stream_backend_runs_simd_fast_blocks` | 紅 | 綠 | D-pre 有一般 spec block（92），但 SIMD block 斷言 93–96 失敗。Final 新建串流使用 SIMD kernel 與既有、已涵蓋各架構的串流記錄點。 |
| R7 | `zwtv::batch_checked::tests::order5_batch_simd_lane_isolation_tol_and_nl` | 綠 | 綠 | tests:997／1014 明確指定 levels true，在 D-pre 就呼叫 NEON；tests:1003 可讀到合格計數。Hook 只改指定 lane；1023–1033 的兄弟 lane 位元斷言及 NL 隔離檢查均保留。 |
| R8 | `zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence` | 綠 | 綠 | 明確指定後端的迴圈在 284；310 斷言合格的 7 組；不合格路徑另記 false；scalar 那一輪仍是 28。入口計數先於 hook 分流，與 AVX2 相同。 |
| R9 | `zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore` | 綠 | 綠 | 明確指定後端的迴圈在 470。513 的正常 block 計數為 7；自然溢位會進入產品冷回放，先還原入口環境再執行 checked 回放。末端／開頭／中段及不合格環境的案例保留座標映射與優先順序。 |
| R10 | `zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry` | 綠 | 綠 | tests:1116–1123 明確指定 NL true；1135–1139 的五組加 scalar 第 20 帶計數是未改動的 C 行為。Slopes／TW 使用共用路徑。 |
| R11 | `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit` | 綠 | 綠 | 經 run_stages:60／61 明確指定 TOL＋NL true；依各工作執行緒的環境分類七組。116–121 的斷言涵蓋計數及快區塊。定向捨入、DN 與可用的 trap 變體走 checked 路徑。 |
| R12 | `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly` | 綠 | 綠 | 明確指定 TOL＋NL true；先經 assert_paths:116–121 驗證 checked twin，再於 234–235 比較所有階段位元，最後檢查合格計數。FZ 環境下 fast／checked 的遞推相同。 |
| R13 | `zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end` | 綠 | 綠 | 經 helper:1111 明確指定 `with_backend(true)`；scalar／SIMD 容差迴圈在 1147–1165，後端斷言在 1170–1173。C 的後端與計數器未改。 |

D-pre：G1–G10 與 R4–R6 仍紅；R7／R8／R9／R11／R12 轉綠；R1／R2／R3／R10／R13 維持綠。D-final：23 支預測全綠。不需要修改凍結測試或其容差。

### G6 與 P3 的證據邊界

`inputs/plan-excerpt-D.md:31` 描述 Linux aarch64 NEON 與 Linux x86 AVX2 在五種 P1 合成訊號及 parity LCG 訊號上的 filter-bank 輸出雜湊。`inputs/IMPLEMENTATION-REPORT-C.md:247` 說明未變的 TOL `advance` 算術就是 P1／P3 原型的遞推。目前測試 `simd_parity.rs:435–456` 列出的名稱正是 tones／noise／noise_-60dB／chirp／bursts／simd_parity_signal，直接呼叫該架構的 TOL kernel，在 457 對完整 levels 輸出計算雜湊，並只在 Linux 的 463–466 斷言。它不比較 NL 或端到端響度雜湊。目前 `third_octave_levels/neon.rs:536–552` 每個樣本推進相同狀態，每隔 DEC_FACTOR 取值，外殼固定為 7 組。因此 P3 所宣稱的比較對象與 G6 相同。未提供原始 P3 檔案；本核對沒有重新證明那六項數值結果，也不是 ARM 重跑。

## V6.2 全部 26 個 fast_path_backends 呼叫點

`git grep` 找到恰好 26 個呼叫，另有五個 import 及定義。`numeric_guard/test_env.rs:357–366` 在 final 開啟分派之前，就會對具 NEON 的硬體回傳 `[false,true]`。以下路徑都在 `soneflow/src/zwtv/` 之下。各列描述 true 那一輪；false 那一輪維持 scalar。綠燈結果屬靜態預測。

| # | 呼叫點 | 所屬測試 | true 那一輪 |
|---|---|---|---|
| 1 | batch_checked/env_tests.rs:186 | worker_environment_decides_each_batch_unit | TOL NEON＋NL NEON；NL 尾帶為 scalar |
| 2 | batch_checked/env_tests.rs:224 | flushing_worker_takes_every_batch_fast_path_bit_exactly | TOL NEON＋NL NEON；NL 尾帶為 scalar |
| 3 | batch_checked/tests.rs:284 | order1_batch_tol_dispatch_counters_and_precedence | TOL NEON；輸入優先順序部分在分派前拒絕 |
| 4 | batch_checked/tests.rs:470 | order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | TOL NEON 的 fast／checked／回放路徑 |
| 5 | batch_checked/tests.rs:647 | order5_batch_hooks_snapshots_due_cd_and_ie_case1 | TOL NEON hooks；第 5 小節的直接 avx2::nonlinear 呼叫受 x86 cfg 限定，故 ARM 仍走 scalar nl_band；第 6 小節在 final 的自動 NL 為 NEON，無效 hook 仍由共用檢查 panic |
| 6 | batch_checked/tests.rs:1095 | order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | NL NEON 五組＋scalar 尾帶；slopes／TW 共用 |
| 7 | stream/env_tests.rs:168 | directed_rounding_at_call_or_creation_falls_back | 串流 TOL／NL NEON；依環境回退 checked |
| 8 | stream/env_tests.rs:203 | enabled_trap_falls_back | 串流 TOL／NL NEON；ARM 上只有 macOS 編譯此測試，Linux 另編譯 trap 不可寫入測試 |
| 9 | stream/env_tests.rs:242 | cold_replay_starts_from_the_block_entry_flags | 串流 TOL／NL NEON |
| 10 | stream/env_tests.rs:288 | cold_replay_in_a_later_block_starts_from_that_block_entry_flags | 串流 TOL／NL NEON |
| 11 | stream/sharpness_tests.rs:336 | t6_qualified_and_checked_environments_write_the_same_bits | 經 run_in 使用串流 TOL／NL NEON |
| 12 | stream/sharpness_tests.rs:370 | t6_cold_replay_keeps_loudness_and_the_sharpness_rules | 經 run_in 使用串流 TOL／NL NEON |
| 13 | stream/sharpness_tests.rs:401 | t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin | 經 run_in 使用串流 TOL／NL NEON |
| 14 | stream/sharpness_tests.rs:491 | t6_push_checks_run_first_in_order_and_change_nothing | 串流 TOL／NL NEON；使用方式檢查仍先於狀態變更 |
| 15 | stream/sharpness_tests.rs:641 | t6_flush_checks_run_first_in_order_and_change_nothing | 串流 TOL／NL NEON |
| 16 | stream/sharpness_tests.rs:807 | t7_sharpness_calls_leave_loudness_unchanged_through_faults | 經 run_scheduled／run_in 使用串流 TOL／NL NEON |
| 17 | stream/sharpness_tests.rs:865 | t7b_only_sharpness_calls_compute_specific_loudness | 串流 TOL／NL NEON |
| 18 | stream/sharpness_tests.rs:951 | t9_extreme_inputs_and_the_premises_of_the_overflow_bound | 串流 TOL／NL NEON |
| 19 | stream/tests.rs:124 | order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | 串流 TOL／NL NEON |
| 20 | stream/tests.rs:245 | order4_downstream_restart_flush_and_due_ab | 串流 TOL／NL NEON |
| 21 | stream/tests.rs:536 | ac2_d1_catches_post_last_emission_tol_fault | 串流 TOL／NL NEON |
| 22 | stream/tests.rs:578 | ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame | 串流 TOL／NL NEON |
| 23 | stream/tests.rs:622 | order5_stream_hooks_and_due_rule_c | 串流 TOL／NL NEON |
| 24 | stream/tests.rs:799 | order6_stream_d0_dispatch_due_flush_and_levels_dedup | 串流 TOL／NL NEON |
| 25 | stream/env_tests.rs:88 | flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | 串流 TOL／NL NEON |
| 26 | stream/env_tests.rs:131 | default_nan_caller_falls_back_with_unchanged_bits | 串流 TOL／NL NEON |

第 1–5 列在 D-pre 起新增批次 NEON TOL 路徑。第 6 列與所有串流列維持 C 的 kernel 接線。回報對第 7–26 列的分組正確；第 8 列在 ARM 上僅適用 macOS。本清單證明後端選擇與呼叫流程，不證明函式本體已在 ARM 成功執行。

## V6.3 首次自動分派測試與反向審查

批次 TOL 的 checked／unchecked 入口與串流使用相同 `TolGroupState`、lane 0..3 順序、零初始狀態、樣本順序、DEC_FACTOR 及 `intensity_to_db`；批次 NEON 沒有另寫一套算術。`stream/reference.rs:17–19,34–35` 現在也為 TOL 與 NL 選擇相同後端。NL 是五組各四帶加 scalar 第 20 帶；TOL 是七組各四帶，**沒有尾帶**。這些性質支持串流／批次逐位元斷言，並非僅假定兩套 SIMD 實作應該相同。

| 可安全審查的整合測試檔案／群組 | 反向審查結論 |
|---|---|
| api_errors | 採樣率／長度／非有限值拒絕發生於 kernel 之前。此外，subnormal／有限值接受案例與串流輸入清理案例確實會執行後端；它們斷言接受／分類／有限輸出，不比對舊 scalar 位元。D 回報一概稱為分派前檢查，說明過於廣泛。 |
| determinism | Sequential／Rayon 與 20 次重跑比較同一後端，再另跑強制 scalar。沒有要求 scalar 與 NEON 逐位元相等。各組彼此獨立，索引具決定性。 |
| fp_environment | 守衛保存呼叫端狀態，工作執行緒的環境資格逐 unit 判定。Final 的 G9 在 NEON 選擇下驗證相同還原機制；D 沒有引入不支援的 trap 寫入。 |
| l4_batch_fault | 故障路徑與可重用 processor 的復原比較錯誤類別及同後端新物件的結果。故障座標／回放映射保留。 |
| low_freq_correction | 包含串流／批次逐位元比較，**也包含**相對容差 1e-9 的數值釘選。容差釘選比逐位元相同寬鬆；未變的遞推與既有 SIMD 行為使綠燈預測合理，但實際 ARM 數值仍待確認。 |
| nl_zero_init | 檢查前綴因果性、串流／批次逐位元相同、processor 重用、靜音前綴與兩種初始狀態；195／207 另有絕對容差 1e-9 的釘選及較寬鬆的歷史值比較。未發現新增的矛盾釘選；回報摘要省略了這些容差釘選。 |
| output_grid | 精確 frame／座標軸計算，加上因果前綴位元；所有受比較輸出都使用相同的選定後端。DEC_FACTOR／grid 邏輯未改。 |
| py_contract_dump | 一般測試使用固定的雜湊函式已知答案，與分派無關；ignored 的 dump 測試只印自動後端結果，不要求符合後端快照。 |
| sharpness / stream_sharpness | 比較同後端的響度轉尖銳度與串流／批次；G8／G10 已於上文分析。 |
| simd_parity / hash_gate / simd_dispatch | G1–G7／R4 涵蓋所有已知的架構與凍結值行為；NEON tuple 刻意保持未凍結。 |
| stream_alloc / stream_no_rayon / stream_fault_rt | 串流在建構時配置記憶體，push／flush 不配置；NEON 狀態在量測區段之前建立。NEON 算術不執行 Rayon 工作，也不新增逐次呼叫配置。故障復原／診斷走共用程式。 |
| stream_contract | 新建／重設／分塊執行都比較同後端；離線參考現在也是 NEON。數值復原比較使用容差；吞吐測試在 232 仍標記 `#[ignore]`，不計為已執行綠燈。 |
| stream_scalar | 在建立串流／參考之前明確設定 force_scalar；兩者維持 scalar，`!use_neon()` 斷言仍成立。 |

已檢視 `--lib` 的首次自動分派案例：六個改動的 `containment_tests` 迴圈表頭仍在各後端內比較 trace／分塊／API 結果，沒有刪除或放寬斷言。注入故障涵蓋 fallback、診斷聯集、保留的 NL 狀態及復原。`stream/tests.rs:21,41` 只是開始執行已實作的 NEON true 那一輪。`checked_stages_preserve_normal_backend_bits` 比較 NEON TOL 外殼與 checked 批次 TOL，以及 NEON NL 外殼與 checked NL。R5／R6 如前述轉綠。Processor 新建／重用及 NL 預設 Zero 的比較維持同一後端。無效批次 hook 座標 `s == N` 仍會在共用 `batch_hooks.rs:251–254` panic；無效 stage 在 243–246、特定階段分派之前即被拒絕，因此 batch tests:926 的 catch-unwind 斷言仍有意義。複製而來的 `hook_snap.expect` 受到以下條件保護：該次迴圈只有在剛建立 post-hook 快照時，`due_tol` 才會進入對應的 true 情況；未發現新增、必然可觸發的 panic。

FFI 測試（`ffi.rs`、`sharpness.rs`、`quality_v1.rs`）在相同行程／後端中比較 C ABI 與 Rust 入口，並檢查附加式布局、錯誤碼、指標、緩衝區操作的原子性與 panic 邊界。sharpness.rs:454–476 的串流對批次 TV 尖銳度比較具有與 G8 相同的遞推前提。C smoke 程式只要求呼叫成功及形狀正確。D 未改 FFI 包裝層或 panic 守衛。預測為綠，不代表 ARM 執行結果。

反向搜尋分派旗標、SIMD 計數器與凍結雜湊後，未發現仍假定「未強制 scalar 的 aarch64 必須走 scalar」的情況。batch_checked/tests.rs:73 與 nonlinear_decay/mod.rs:144 剩餘的直接 `use_avx2` 測試只適用 x86。明確指定 scalar 的測試仍要求 false／force-scalar。已知 Python 例外之外，沒有找到額外預測紅燈。本結論限於靜態範圍；排除的 ISO 測試與實際浮點執行無法在此確認。

## V6.4 Python 與 CI

`.github/workflows/ci.yml:429` 的 CI pytest 清單恰為 `test_smoke.py`、`test_stream.py`、`test_quality_v1.py` 與 `test_sharpness.py`；未讀取或執行 `test_parity_mosqito.py`。Linux ARM 快照表仍存 scalar 雜湊，而 final 的預設分派是 NEON：

| 預測的 Linux ARM 失敗 | 斷言路徑 |
|---|---|
| test_smoke.py::test_bitwise_contract_n_and_time_axis | 89 呼叫 check_n_hash；59 斷言舊 scalar 零初始狀態 N 雜湊 |
| test_smoke.py::test_bitwise_contract_mosqito_tail_init | 97 呼叫 check_n_hash；59 斷言舊 scalar 尾端初始狀態 N 雜湊；後續的 100 不會到達 |
| test_sharpness.py::test_cross_language_sharpness_hashes | 367 比較 [ST, TV, TV-tail] 雜湊；ST 不變，自動 TV 路徑與 scalar 凍結 tuple 不同 |

以上確切名稱與行號均符合 D 第 6.4 節及已授權的已知例外。其他 Python 檢查涵蓋形狀／dtype、frame／時間常數、錯誤映射、有限值、同後端的分塊／重設／串流／批次結果、scalar sone2phon 公式、故障旗標及具型別的診斷資料。串流／批次尾端收斂測試使用 1e-9 容差，而非舊雜湊。未發現其他過時的 NEON 數值快照。macOS 沒有凍結 ARM 表項，且 `HASH_GATE_DUMP_ONLY=1`；這些雜湊只印出。D 本身不能證明新數值，本審查也未執行 Python 測試套件。

| CI job | 靜態判讀 |
|---|---|
| test | 已審查的安全測試與 NEON 守衛預測為綠，仍須 ARM 執行確認。ci.yml:114 也有本輪不審查的 `annexb_validator --skip csv_`。未量測 ARM --lib 的確切測試數。 |
| ffi | 共用 API 行為預測為綠；執行結果待確認。 |
| py | Linux ARM 預測恰有三個已知快照斷言紅燈；macOS 為 dump-only，預測綠。 |
| msrv | 未發現獨立的靜態矛盾；交叉編譯證據屬 V3，不屬本子報告。 |
| coverage-aarch64 | 安全測試清單與 `REQUIRE_NEON=1` 一致。168 也會執行被排除的 annexb_validator。實際測試與 lcov 待 ARM CI 提供。 |
| arch | 正確依賴 coverage-aarch64，在 236 串接 x86＋ARM lcov，再執行 cargo-crap 與 arch_check。靜態綠燈預測合理，但未在此量測。 |
| semver / tools | 未辨識到靜態回歸；由實際本機閘門及後續 CI 提供證據。 |
| contracts | 447 為 `needs: [test, ffi, py]`；Linux ARM 的 py 失敗使矩陣 job 失敗，因此 contracts 被跳過。 |
| wp4b-neon-red.yml | D 保留拋棄式 workflow。原紅燈守衛／測試預測轉綠；未來移除屬後續已授權階段。 |

覆蓋率依據：四個新增 NEON 產品函式都能在覆蓋率清單找到呼叫來源：`levels` 由自動與明確指定批次入口呼叫，`levels_fast` 由正常合格訊號呼叫，`levels_checked` 由定向捨入／DN 工作執行緒呼叫，`levels_cold_replay` 由自然溢位（R9）呼叫。既有 NEON 狀態操作由明確指定的串流／kernel 測試及共用 E1.13 測試涵蓋。未發現明顯沒有呼叫者的新增產品函式。這不是覆蓋率量測，也不證明 CRAP ≤ 30。依 CRAP = CC²(1−coverage)³ + CC，CC7 的最低覆蓋率約 22.284%，CC8 約 29.949%；D 的 22.3% 與 30.5% 都是充分且保守的數字，其中 30.5% 並非精確最低值。

## V7 計數器位置與 E4.9

`batch_checked/test_counters.rs` 只把 130／144／154 的三個 cfg 屬性改為 `any(target_arch="x86_64",target_arch="aarch64")`；函式本體不變。由所屬模組的限制，它們仍只用於測試。沒有新增 allow，也沒有在缺少呼叫者的架構新增未使用的記錄函式。靜態記錄點對應如下：

| 記錄／函式 | AVX2 行 | NEON 行 | 位置 |
|---|---:|---:|---|
| record_simd(true), levels | 400 | 393 | 合格入口，先於有 hook／無 hook 分支 |
| record_simd(false), levels | 410 | 409 | 不合格入口，先於有 hook／無 hook 分支 |
| record_simd_fast_block, levels_fast | 69 | 70 | 產品 fast 呼叫入口 |
| record_simd_fast_block, levels_fast_with_hooks | 324 | 314 | 每個由 hook 分隔的快區塊，位於 due 入口驗證之後 |
| record_simd_cold_replay, levels_cold_replay | 54 | 55 | 還原入口環境與 checked 回放之前 |
| record_simd_cold_replay, levels_cold_replay_from_snapshot | 211 | 214 | 還原區塊入口環境之前 |
| record_simd_cold_replay, levels_cold_replay_reconstruct | 239 | 231 | 還原環境與重建全新狀態之前 |

產品 fast 計數器由包含 R8／R9／R11／R12 的測試讀取。突變證明交由統籌驗收者執行；本子報告只確認 ARM 的記錄位置對稱。

計數已從全部 15 個被改動 Rust 檔案的前／後 `git show` 內容獨立重算。另檢視 diff，區分改寫的行、lint 屬性與方法呼叫。

| E4.9 項目 | 基準 | Final | 差值 |
|---|---:|---:|---:|
| unsafe 區塊 | 31 | 46 | +15 |
| // SAFETY 註解 | 28 | 46 | +18 |
| unsafe fn | 26 | 27 | +1 |
| # Safety 文件 | 26 | 27 | +1 |
| 兩個 mod.rs 中既有 undocumented_unsafe_blocks expect 屬性 | 2 | 0 | −2 |
| 新增 allow 屬性 | — | — | 0 |
| 新增 expect lint 屬性 | — | — | 0 |

新增部分：15 個 unsafe 區塊及對應的 15 個註解全在 batch_checked/neon.rs（9→24）；全部都是從已啟用 NEON 的函式呼叫既有 target-feature 狀態方法。Unsafe 區塊行號為 25,28,72,85,101,107,134,144,180,235,256,280,295,320,344。381 的新增 unsafe fn `levels` 在 378–379 附有 # Safety，要求 NEON。邊界由安全的索引／slice 操作約束；呼叫端提供七組及 4*n 個槽位，因此安全註解將重點放在 CPU feature 是正確的。沒有新增包覆算術 intrinsic 的 unsafe 區塊。

清舊債：TOL 模組的一個既有 unsafe 區塊及 NL 模組的兩個既有 unsafe 區塊共補上三個註解；其 CPU feature 前提由 `simd`／`use_simd`／`use_avx2` 守衛支持。刪除兩個舊模組層級 expect。批次 levels 的既有註解改寫為涵蓋兩種架構，數量不變。替既有 unsafe fn 新增文件的數量為零。neon:302 的 `hook_snap.expect` 是 Option::expect，不是 lint 豁免。回報的計數正確。

## V9 PD-1 至 PD-7

| 項目 | 分類 | 理由 |
|---|---|---|
| PD-1 reconstruct 覆蓋率 | 停車場／後續 E1.12 驗收議題；非 D 阻擋 | `levels_cold_replay_reconstruct` 帶 cfg(test)，只有在有 hook 的執行於第一個 hook 之前發生故障才會到達。目前反例排程的 hook 位於 0／25／50，先於 100 的自然故障；一般無 hook 溢位走產品回放。因此所懷疑的覆蓋缺口合理，必須保留紀錄。arch_check 在 CRAP／CC 檢查之前跳過被分類為測試的函式（292–293），故這不是明顯的 arch 產品閘門失敗。E1.12 要求每個 neon.rs 函式都有非零覆蓋；本審查不豁免後續要求，也不宣稱已達成。 |
| PD-2 批次 hook 測試的 ARM NL due 記錄 | 停車場；沒有新增 D 阻擋 | 第 5 小節只在 x86 cfg 內直接呼叫 AVX2；ARM 仍用 scalar nl_band。真正的 NEON NL 有其他 C 測試，但這一段特定的覆蓋缺口仍存在。 |
| PD-3 過時的 scalar-only 文字 | 已排入 F 的停車場 | Metadata／原始碼／測試註解可能誤述 final 分派，但 D 要求的模組註解與分派接線已更新。沒有執行語義矛盾；後續仍須完成 E4.8。 |
| PD-4 use_avx2 \|\| use_neon | 等價寫法，非阻擋 | 每個 target 的編譯程式中，其中一個後端不可用；FORCE_SCALAR 同時約束兩者。對這些測試迴圈而言，與 use_simd 等價。 |
| PD-5 合併 CRAP | 待 CI 證據，並非已觀察到的 D 缺陷 | 新產品函式有覆蓋來源且 CC 低；未見明顯零覆蓋的產品函式。若 CI 失敗，必須檢視實際失敗；在看到結果之前，一概稱為「不是 D 的程式錯誤」並無依據。不可將靜態預測轉成 E1.12／E4.6 PASS。 |
| PD-6 annexb_validator | 僅由使用者執行的證據邊界 | 本輪未讀取／執行。它出現在 test 的 114，也出現在 coverage 的 168 及 arch 的 225。這些 job 位置比回報的「只有 coverage／arch」更廣，須更正文字。本審查仍未驗證其 NEON 行為。 |
| PD-7 Option::expect | 詞法工具注意事項，非阻擋 | 方法呼叫不是 #[expect]／#![expect] 或 cfg_attr 的 lint expectation；沒有新增豁免。 |

## 合併報告應保留的更正與限制

1. G1–G6 的守衛呼叫行號是 260,348,367,392,411,443，均比 D 第 6.1 節多 1 行。Common 失敗行仍為 157。這些只屬更正項。
2. `annexb_validator` 也在 ci.yml:114 的 test job。無法確認被排除的行為；job 全綠仍只是預測。
3. 回報的首次自動分派理由應明列 api_errors 的合法輸入執行，以及 low_freq／nl_zero 的容差釘選。它們沒有構成已證明與綠燈預測相反的紅燈。TOL 是 7×4、無尾帶；NL 是 5×4 加一個 scalar 尾帶。
4. 依所述公式，CC8 要達到 CRAP30 約需 29.949% 覆蓋率；30.5% 是充分且保守的門檻，不是數學最低值。
5. 所有 ARM 數值一致性、23 支結果、Python 精確新雜湊、逐函式非零覆蓋與合併 CRAP 都仍待實際 ARM CI。沒有由交叉編譯推定測試結果。

本子任務的命令退出碼記於 `static-predictions-commands.jsonl`。未將收到的歷史結果改標為新執行的測試。
