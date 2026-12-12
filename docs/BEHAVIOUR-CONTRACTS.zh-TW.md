# 行為契約
> 對照／Pair: [English](BEHAVIOUR-CONTRACTS.md) · 來源：en · 同步 2026-12-13

下表每一列是本函式庫的一項承諾，以及承諾被打破時會失敗的測試。測試寫成 `路徑::名稱`（路徑從 repo 根目錄算起）。`python tools/contract_tests.py` 檢查表上每個測試都存在、中英兩版列的測試相同；CI 會跑這支腳本。

除了 §9 另有說明的以外，這裡列的測試都不需要外部資料，也都在 CI 裡跑。還沒有測試守住的承諾列在 §8，不放進表格。

## 1. 輸入

| 承諾 | 測試 |
|---|---|
| 只接受 48 kHz；其他取樣率是錯誤。 | `soneflow/tests/api_errors.rs::loudness_zwst_rejects_unsupported_sample_rate`、`soneflow/tests/api_errors.rs::loudness_zwtv_rejects_unsupported_sample_rate` |
| 批次輸入短於最短長度是錯誤；時變響度最短的合法輸入是 4,800 個樣本（50 個輸出點）。 | `soneflow/tests/api_errors.rs::loudness_zwst_rejects_short_signal`、`soneflow/tests/api_errors.rs::loudness_zwtv_rejects_short_signal`、`soneflow/tests/output_grid.rs::shortest_legal_input_is_4800_samples_and_50_points` |
| 輸入錯誤依固定順序回報：先取樣率，再長度，再非有限值。 | `soneflow/tests/api_errors.rs::sample_rate_and_length_errors_take_precedence_over_finiteness`、`soneflow/tests/l4_batch_fault.rs::stationary_input_error_precedence_stays_rate_length_finiteness` |
| 批次輸入有非有限值是錯誤（C ABI 代碼 4），並指出第一個出問題的樣本；次正規數、零和很大的有限值都接受。 | `soneflow/tests/api_errors.rs::batch_rejects_nan_and_infinities_at_head_middle_and_tail`、`soneflow/tests/api_errors.rs::batch_reports_the_first_offending_sample`、`soneflow/tests/api_errors.rs::nonfinite_error_code_is_frozen_at_4`、`soneflow/tests/api_errors.rs::subnormal_zero_and_large_finite_samples_are_not_rejected_as_nonfinite`、`soneflow-py/tests/test_smoke.py::test_batch_rejects_nonfinite_input` |
| 300 Hz 以下各三分之一倍頻帶的位準超過 120 dB 時，批次拒絕；第十二個頻帶起不設此上限。 | `soneflow/tests/core_characterization.rs::a_low_band_above_120_db_is_rejected_and_120_db_is_accepted`、`soneflow/tests/core_characterization.rs::bands_from_the_twelfth_up_are_not_limited_to_120_db` |

## 2. 輸出網格與因果性

| 承諾 | 測試 |
|---|---|
| `L` 個樣本的時變結果有 `ceil(ceil(L/24)/4)` 個點，第 `j` 點在 `96j/48000` 秒。 | `soneflow/tests/output_grid.rs::frame_count_is_ceil_of_ceil_for_every_field`、`soneflow/tests/output_grid.rs::time_axis_is_an_exact_2ms_grid_from_zero`、`soneflow-py/tests/test_smoke.py::test_zwtv_output_grid_contract`、`soneflow-ffi/tests/ffi.rs::out_frames_query_forwards_core_at_representative_boundaries` |
| 每個輸出點只取決於它的時間點以前的樣本：同一段前綴，後面接什麼都得到相同的點。 | `soneflow/tests/output_grid.rs::every_point_is_prefix_determined_under_zero_padding`、`soneflow/tests/output_grid.rs::every_point_is_prefix_determined_under_real_continuation`、`soneflow/tests/nl_zero_init.rs::batch_prefix_is_invariant_to_the_future_tail` |
| 批次的非線性時間衰減從零狀態開始；`NlInit::MosqitoTail` 重現 MoSQITo 的初值，只供比對用。 | `soneflow/tests/nl_zero_init.rs::silent_prefix_yields_exactly_zero_loudness_before_the_tone_starts`、`soneflow/tests/nl_zero_init.rs::mosqito_tail_init_reproduces_the_audited_pre_fix_numbers`、`soneflow/tests/nl_zero_init.rs::both_initialisations_agree_when_the_signal_ends_in_silence`、`soneflow-py/tests/test_smoke.py::test_bitwise_contract_mosqito_tail_init`、`soneflow-py/tests/test_smoke.py::test_nl_init_rejects_unknown_value` |
| 重複使用的 `ZwtvProcessor` 和新建的結果相同。 | `soneflow/tests/nl_zero_init.rs::processor_reuse_does_not_leak_state_between_calls` |

## 3. 串流

| 承諾 | 測試 |
|---|---|
| 串流從第一幀起逐位元等於批次結果；不論怎麼切塊，幀數都和批次相同。 | `soneflow/tests/nl_zero_init.rs::batch_matches_the_causal_stream_bitwise_from_frame_zero`、`soneflow/tests/stream_contract.rs::batch_zerostate_reference_and_stream_are_bitwise_identical_from_frame_zero`、`soneflow/tests/output_grid.rs::stream_frame_count_equals_batch_for_any_chunking`、`soneflow-py/tests/test_stream.py::test_stream_matches_batch_after_warmup`、`soneflow-ffi/tests/ffi.rs::stream_matches_rust_stream_bitwise` |
| 輸出和輸入怎麼切塊無關。 | `soneflow/tests/stream_contract.rs::chunk_size_invariance_is_bitwise`、`soneflow-py/tests/test_stream.py::test_chunk_invariance_bitwise` |
| 延遲是 24 個輸入樣本；前 580 個輸出幀標為暖機。 | `soneflow/tests/stream_contract.rs::stream_constants_and_single_push_reference`、`soneflow/tests/stream_contract.rs::warmup_constant_is_frozen`、`soneflow-py/tests/test_stream.py::test_constants_are_frozen` |
| 建構之後，`push`、`flush`、故障復原、品質輸出、`ack_diagnostics` 和 `reset` 都不配置記憶體，也不啟動 Rayon。 | `soneflow/tests/stream_alloc.rs::push_and_flush_do_not_allocate`、`soneflow/tests/stream_fault_rt.rs::fault_recovery_quality_ack_and_reset_allocate_nothing_and_do_not_enter_rayon`、`soneflow/tests/stream_no_rayon.rs::stream_does_not_initialize_rayon_pool` |
| 串流的非有限樣本當成零並標旗（`NONFINITE_INPUT`），不是錯誤；最後一個輸出幀之後的旗標以殘留旗標回報。 | `soneflow/tests/api_errors.rs::stream_still_flags_instead_of_failing`、`soneflow/tests/stream_contract.rs::nonfinite_input_flags_and_recovers`、`soneflow/tests/stream_contract.rs::tail_nonfinite_input_is_reported_as_residual_flag`、`soneflow-py/tests/test_stream.py::test_nan_is_flagged_not_raised`、`soneflow-py/tests/test_stream.py::test_tail_nan_surfaces_in_residual_flags`、`soneflow-ffi/tests/ffi.rs::stream_tail_nonfinite_is_exposed_as_residual_flag` |
| 串流中低頻帶超過 120 dB 的位準會被夾住並標旗（`CLAMPED_120DB`），串流繼續。 | `soneflow/tests/stream_contract.rs::over_120db_is_clamped_and_stream_continues` |
| `reset` 讓串流回到新建時的狀態，flush 過一段部分非有限的輸入後也一樣；`flush` 之後要 `reset` 才能再 `push`。 | `soneflow/tests/stream_contract.rs::reset_matches_a_new_stream`、`soneflow/tests/stream_contract.rs::flush_reset_after_partial_nonfinite_chunk_matches_a_new_stream`、`soneflow-py/tests/test_stream.py::test_push_after_flush_raises_and_reset_recovers` |
| 在 x86-64 上，`push` 和 `flush` 結束時，呼叫端的 MXCSR 維持原樣。 | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |
| aarch64 上，`push` 和 `flush` 執行期間設定 flush-to-zero（FPCR 的 FZ），結束時呼叫端的 FPCR 與 FPSR 維持原樣；進來時 FZ 與累積例外旗標有沒有設定都一樣。 | `soneflow/tests/fp_environment.rs::push_and_flush_restore_fpcr_and_fpsr`、`soneflow/src/zwtv/stream/denormal.rs::guard_sets_fz_and_restores_fpcr_and_fpsr` |
| `max_frames_for_chunk` 是一次 `push` 最多寫出的幀數。 | `soneflow-py/tests/test_stream.py::test_max_frames_for_chunk_bounds_push_output`、`soneflow-ffi/tests/ffi.rs::stream_max_frames_forwards_rust_contract`、`soneflow-ffi/tests/ffi.rs::stream_rejects_small_output_without_consuming_input` |
| 僅 Rust 提供 `push_with_specific_loudness` 與 `flush_with_specific_loudness`。兩者和尖銳度入口寫出相同的格、品質紀錄及 DIN 尖銳度，最後一個參數 `n_specific: &mut [[f64; 240]]` 每格接收一列比響度（sone/Bark）。 本次呼叫的第 `k` 列對應全域格號 `j = out[k].t_frame_index`。欄號 `i` 依批次 `bark_axis` 由 0.1 排到 24 Bark。`n_specific[k][i]` 對應 `batch.n_specific[i * frames + j]`，其中 `frames` 是整段訊號的總格數。 同聲場、平台及後端的零初始批次計算成功時，任意切塊的正常格從第零格到尾格均逐位元一致。SIMD 與 scalar 每點的差值上限為 `1e-12 + 1e-10 × abs(scalar)`。 | `soneflow/tests/stream_specific.rs::stream_specific_matches_batch_bitwise`, `soneflow/src/zwtv/stream/specific_tests.rs::t8_specific_simd_parity` |
| `push_with_specific_loudness` 先檢查 `AfterFlush`。兩者接著依序檢查 `TimelineExhausted`、`out`、`quality`、`sharpness`、`n_specific` 容量，再查建立與呼叫環境（`UnsupportedRoundingMode` 或 `UnsupportedEnvironment`）。push 每個緩衝區至少 `max_frames_for_chunk(chunk.len())` 格，flush 至少一格。`quality` 不足回 `QualityCapacity`，其餘皆回訊息只提到 frame 的 `OutputCapacity`。拒絕時不消耗輸入，四個緩衝區、狀態與診斷不變。成功只寫 `written` 之前的位置。 | `soneflow/src/zwtv/stream/specific_tests.rs::t2_atomic_checks` |
| 空輸入仍須兩格容量，回傳零。非空推送也可能無輸出。首次 flush 僅在保留的內部格落在輸出格線時寫一格，保留殘留旗標與診斷，不補格。重複 flush 仍做全部前置檢查，通過才回零。 | `soneflow/src/zwtv/stream/specific_tests.rs::t2_atomic_checks`, `soneflow/src/zwtv/stream/specific_tests.rs::t4_all_entries`, `soneflow/tests/stream_contract.rs::tail_nonfinite_input_is_reported_as_residual_flag` |
| 最終品質帶 `FAULT_FALLBACK`（品質值 3）時，`n` 為佔位零，240 點全寫 `+0.0`，涵蓋同一輸出間隔較早的故障與尾格故障。只有 `RECOVERING`（值 2）仍輸出當格計算值。即使 `n < 0.1` sone 也可能有非零點，靜音則可能自然全零。 非有限樣本替零並標 `NONFINITE_INPUT`，單獨替零不觸發備援。各點皆有限且非負。 | `soneflow/src/zwtv/stream/specific_tests.rs::t3c_nonfinite_samples`, `soneflow/src/zwtv/stream/specific_tests.rs::t3d_pending_and_tail`, `soneflow/src/zwtv/stream/specific_tests.rs::t3d_failed_result_is_never_copied`, `soneflow/src/zwtv/stream/specific_tests.rs::t9_extreme_rows`, `soneflow/tests/stream_specific.rs::stream_specific_matches_batch_bitwise` |
| 可安全對照時，快路徑與檢查路徑的四種輸出逐位元相同。入口回放、冷回放與下游重啟均保留已交付的格。故障期間格、品質、尖銳度與診斷仍與尖銳度入口相同。可能溢位者只在預設環境檢查。 | `soneflow/src/zwtv/stream/specific_tests.rs::t3a_faults_and_t4_tick_accounting`, `soneflow/src/zwtv/stream/specific_tests.rs::t3b_cold_replay` |
| 各入口可混用，只有新入口寫比響度，尾格也依採用的 flush 方法而定。兩種重設皆恢復初始訊號狀態、遞增 `session_id` 並保留建立環境有效性。`reset_with_diagnostics` 回傳舊摘要，session 耗盡時原子地回 `SessionExhausted`，`reset` 則 panic。 | `soneflow/src/zwtv/stream/specific_tests.rs::t5_mixed`, `soneflow/src/zwtv/stream/specific_tests.rs::t5_reset_sessions`, `soneflow/src/zwtv/stream/diagnostics.rs::exhausted_session_reset_is_atomic` |
| 兩個新方法在建立後不配置記憶體，也不進 Rayon。 | `soneflow/tests/stream_alloc.rs::push_and_flush_do_not_allocate`, `soneflow/tests/stream_fault_rt.rs::fault_recovery_quality_ack_and_reset_allocate_nothing_and_do_not_enter_rayon`, `soneflow/tests/stream_no_rayon.rs::stream_does_not_initialize_rayon_pool` |

240 點未經時間加權。點值加總乘 0.1 Bark 近似引擎分段積分所得的未加權總響度，輸出的 `n` 則經過時間加權。在測試訊號中，這個近似值與未加權總響度最多差 4.5%，起音時約達 `n` 的十倍，停音後遠低於 `n`，穩定純音暖機後約低於 `n` 1.2%。這些觀察值僅供舉例，無誤差上限保證。

## 4. 數值與後端

| 承諾 | 測試 |
|---|---|
| AVX2、NEON 和純量核心的結果在所列測試斷言的容差內相同，驗證範圍是那些測試的訊號；`simd::set_force_scalar` 優先於執行期偵測；自動分派到 CPU 的 SIMD 後端：x86_64 上是 AVX2，aarch64 上是 NEON。 | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`、`soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`、`soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`、`soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |
| 結果逐位元可重現：重複執行一致，參考輸出的凍結雜湊依平台（作業系統與架構）成立。macOS 沒有凍結值，雜湊檢查在那裡只印出、不斷言。 | `soneflow/tests/determinism.rs::zwtv_output_is_bitwise_deterministic_over_20_runs`、`soneflow/tests/hash_gate.rs::zwtv_backend_hashes_match_frozen_snapshot`、`soneflow-py/tests/test_smoke.py::test_bitwise_contract_n_and_time_axis` |
| 不是 round-to-nearest 時（x86-64 讀 MXCSR，aarch64 讀 FPCR），批次呼叫回傳 reason 為 `UnsupportedRounding` 的 `InternalNumericFault`，帶品質紀錄的串流呼叫回傳 `UnsupportedRoundingMode`，其 `creation` 指出是建立時還是呼叫時的模式不對；一般的 `push` 與 `flush` 照樣運算。main loudness 階段給出呼叫端捨入模式下即時計算的位元。 | `soneflow/tests/fp_environment.rs::batch_calls_reject_every_directed_rounding_mode`、`soneflow/tests/fp_environment.rs::quality_stream_calls_name_the_wrong_environment`、`soneflow/tests/fp_environment.rs::plain_push_and_flush_compute_in_every_rounding_mode`、`soneflow/tests/main_loudness_rounding.rs::toward_zero_first_then_round_to_nearest_match_run_time_values`、`soneflow/src/numeric_guard.rs::fpcr_rounding_modes_are_read_only`、`soneflow/src/core/calc_slopes/checked_tests.rs::rounding_rejection_is_atomic_and_follows_domain_checks_aarch64` |
| 低頻修正在第七個門檻以上用到最後一列，自由場和擴散場都一樣。 | `soneflow/tests/low_freq_correction.rs::core_band0_118_000001_db_reaches_the_last_dll_row`、`soneflow/tests/low_freq_correction.rs::core_band0_threshold_118_db_is_strict_and_last_row_applies_above_it`、`soneflow/tests/low_freq_correction.rs::core_diffuse_field_uses_the_same_row_selection`、`soneflow/tests/low_freq_correction.rs::stream_25hz_119db_sine_matches_batch_and_is_not_clamped` |
| 核心響度不會是負數，提高一個頻帶不會讓任何核心響度下降；遠低於閾值的位準得到零。 | `soneflow/tests/core_characterization.rs::core_loudness_is_never_negative`、`soneflow/tests/core_characterization.rs::raising_one_band_never_lowers_any_core_loudness`、`soneflow/tests/core_characterization.rs::levels_far_below_threshold_give_zero_core_loudness` |
| 斜率階段：總響度不會是負數，只算總量與連分布一起算的兩種版本逐位元一致，定義域外的輸入也會正常返回、不 panic。 | `soneflow/tests/core_characterization.rs::total_loudness_is_never_negative`、`soneflow/tests/core_characterization.rs::total_only_and_with_pattern_give_bitwise_equal_totals`、`soneflow/tests/core_characterization.rs::finite_input_beyond_the_bounds_returns_without_panicking`、`soneflow/tests/core_characterization.rs::non_finite_input_returns_without_panicking`、`soneflow/tests/zup_eps.rs::complete_writes_repeatability_and_three_total_apis_remain_bitwise` |
| `sone2phon` 依凍結的公式計算，負數或非有限輸入會被拒絕（Python）。 | `soneflow/src/sone2phon.rs::anchors_and_branch_monotonicity`、`soneflow-py/tests/test_smoke.py::test_sone2phon_matches_frozen_formula`、`soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_negative_sone`、`soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_nonfinite_sone` |

## 5. 內部數值故障

| 承諾 | 測試 |
|---|---|
| 管線內部的值超出有效範圍時是錯誤（`InternalNumericFault`，C ABI 代碼 5），不輸出部分結果，processor 仍可繼續使用。 | `soneflow/tests/l4_batch_fault.rs::temporal_extreme_fault_does_not_poison_reusable_processor`、`soneflow/tests/l4_batch_fault.rs::stationary_finite_extremes_are_internal_faults`、`soneflow-py/tests/test_quality_v1.py::test_internal_numeric_batch_fault_is_runtime_error`、`soneflow-ffi/tests/quality_v1.rs::batch_numeric_error_uses_code_five_without_output_writes` |
| 串流發生數值故障時輸出佔位幀，附每幀品質位元和會保留的診斷快照；不需要確認就會復原。 | `soneflow/src/zwtv/stream/containment_tests.rs::fault_trace_is_chunk_invariant_and_recovers_without_ack`、`soneflow-py/tests/test_quality_v1.py::test_numeric_fault_quality_and_sticky_snapshot_are_exposed`、`soneflow-py/tests/test_quality_v1.py::test_diagnostics_peek_stale_ack_reset_and_flush`、`soneflow-ffi/tests/quality_v1.rs::ffi_quality_matches_rust_on_signed_synthetic_chunks` |

## 6. C ABI 與 Python

| 承諾 | 測試 |
|---|---|
| C ABI 的結果逐位元等於 Rust。 | `soneflow-ffi/tests/ffi.rs::zwtv_happy_path_matches_rust_api_bitwise`、`soneflow-ffi/tests/ffi.rs::zwst_happy_path_matches_rust_api_bitwise`、`soneflow-ffi/tests/ffi.rs::zwtv_diffuse_field_matches_rust_api` |
| C ABI v1 的錯誤碼、常數和結構配置都已凍結；空指標回傳錯誤。 | `soneflow-ffi/tests/ffi.rs::error_mapping_matches_spec_table`、`soneflow-ffi/tests/ffi.rs::field_constants_are_frozen`、`soneflow-ffi/tests/ffi.rs::null_pointers_return_err_null`、`soneflow-ffi/tests/ffi.rs::stream_layout_flags_and_null_paths_are_frozen`、`soneflow-ffi/tests/quality_v1.rs::quality_layout_is_additive` |
| Rust 的 panic 不會穿過 C ABI，會變成錯誤碼，從 Rayon 工作執行緒或串流路徑發生的也一樣。 | `soneflow-ffi/tests/ffi.rs::injected_panic_returns_err_panic_not_abort`、`soneflow-ffi/tests/ffi.rs::rayon_worker_panic_is_caught_at_ffi_boundary`、`soneflow-ffi/tests/ffi.rs::stream_path_panic_is_caught_at_ffi_boundary` |
| 有檢查的 C 串流呼叫在改變狀態前先檢查版本和緩衝區。 | `soneflow-ffi/tests/quality_v1.rs::checked_buffers_versions_and_lifecycle_are_atomic`、`soneflow-ffi/tests/quality_v1.rs::null_precedes_version_and_zeroes_only_written`、`soneflow-ffi/tests/quality_v1.rs::environment_errors_preserve_payloads_and_creation_is_sticky` |
| Python 把每種錯誤對應到固定的例外型別；dtype 或 shape 不對時拒絕，不動串流的診斷。 | `soneflow-py/tests/test_smoke.py::test_error_mapping`、`soneflow-py/tests/test_smoke.py::test_strict_input_contract`、`soneflow-py/tests/test_quality_v1.py::test_dtype_shape_rejection_does_not_change_diagnostics` |

## 7. 尖銳度（DIN 45692）

| 承諾 | 測試 |
|---|---|
| 尖銳度的單位是 acum。0.1、0.2、…、24 Bark 這 240 個位置的 DIN 45692 權重是產生出來的編譯期常數表，各平台位元相同：15.8 Bark 以下每個權重逐位元等於線性權重，以上照指數提高，15.8 Bark 以上恰有 82 個點。 | `soneflow/src/core/sharpness.rs::t1_weights_up_to_15_8_bark_equal_k_times_z_bitwise`、`soneflow/src/core/sharpness.rs::t1_weights_above_15_8_bark_match_runtime_exp`、`soneflow/src/core/sharpness.rs::t1_exactly_82_bark_points_lie_above_15_8` |
| `S = (Σ w_i · N'_i) / N`，對 240 個比響度值求和；時變的每個 frame 與穩態公式套在該欄上的結果逐位元相同。 | `soneflow/src/sharpness/tests.rs::t2_below_15_8_bark_matches_closed_form`、`soneflow/src/sharpness/tests.rs::t2_single_point_equals_weight_times_value_over_n_bitwise`、`soneflow/src/sharpness/tests.rs::t2_uniform_specific_loudness_matches_independent_exp`、`soneflow/src/sharpness/tests.rs::t2_time_varying_frames_match_stationary_columns_bitwise` |
| 總響度低於 0.1 sone 的點 `S = +0.0`，穩態與時變相同，與比響度多大無關；0.1 sone 起照公式。 | `soneflow/src/sharpness/tests.rs::t3_total_below_0_1_gives_positive_zero`、`soneflow/src/sharpness/tests.rs::t3_total_at_and_above_0_1_follows_formula`、`soneflow/src/sharpness/tests.rs::t3_total_below_0_1_with_huge_specific_loudness_gives_zero` |
| 由響度結果算尖銳度時，先檢查整個輸入再計算，回傳第一個錯誤 `SharpnessInputError`（Python 是 `ValueError`；型別錯是 `TypeError`）：先 `Shape`，再逐 frame 檢查 `n` 的 `NonFinite` 或 `Negative`，然後依 Bark 順序檢查比響度（`-0.0` 不算負值），最後商不是有限值時為 `Overflow`。不回傳部分結果。 | `soneflow/src/sharpness/tests.rs::t4_stationary_with_239_values_is_shape`、`soneflow/src/sharpness/tests.rs::t4_time_varying_length_mismatch_is_shape`、`soneflow/src/sharpness/tests.rs::t4_zero_frames_with_nonempty_specific_is_shape`、`soneflow/src/sharpness/tests.rs::t4_zero_frames_with_empty_specific_is_empty`、`soneflow/src/sharpness/tests.rs::t4_non_finite_values_are_reported_with_their_position`、`soneflow/src/sharpness/tests.rs::t4_negative_values_are_reported_with_their_position`、`soneflow/src/sharpness/tests.rs::t4_negative_zero_is_not_an_error`、`soneflow/src/sharpness/tests.rs::t4_negative_infinity_is_non_finite_not_negative`、`soneflow/src/sharpness/tests.rs::t4_later_non_finite_precedes_earlier_overflow`、`soneflow/src/sharpness/tests.rs::t4_total_is_checked_before_specific_loudness`、`soneflow/src/sharpness/tests.rs::t4_two_bad_points_report_the_smaller_bark`、`soneflow/src/sharpness/tests.rs::t4_overflow_at_0_1_with_1e306_everywhere`、`soneflow/src/core/sharpness.rs::t4_core_ordinary_frame_returns_some`、`soneflow/src/core/sharpness.rs::t4_core_overflow_returns_none`、`soneflow/src/core/sharpness.rs::t4_core_nan_total_returns_none`、`soneflow-py/tests/test_sharpness.py::test_from_loudness_type_errors`、`soneflow-py/tests/test_sharpness.py::test_from_loudness_shape_errors`、`soneflow-py/tests/test_sharpness.py::test_from_loudness_value_errors` |
| `sharpness_din_st`、`sharpness_din_tv` 與 `loudness_zwst`／`loudness_zwtv` 接 `.sharpness_din()` 的結果逐位元相同，scalar、AVX2 與 NEON 後端都是；Python 在 `nl_init="mosqito_tail"` 時也一樣。 | `soneflow/tests/sharpness.rs::sharpness_from_signal_equals_sharpness_from_loudness_bitwise`、`soneflow-py/tests/test_sharpness.py::test_st_matches_from_loudness_bitwise`、`soneflow-py/tests/test_sharpness.py::test_tv_matches_from_loudness_bitwise` |
| 從第一個 frame 到 `flush_with_sharpness_din` 寫出的尾端，串流的尖銳度與同一段訊號的批次時變尖銳度（`NlInit::Zero`）逐位元相同；任何切塊方式、`reset` 之後、與其他 push 方法混用、快路徑與檢查路徑都是。 | `soneflow/tests/stream_sharpness.rs::stream_sharpness_equals_batch_sharpness_bitwise`、`soneflow/src/zwtv/stream/sharpness_tests.rs::t6_qualified_and_checked_environments_write_the_same_bits`、`soneflow/src/zwtv/stream/sharpness_tests.rs::t6_cold_replay_keeps_loudness_and_the_sharpness_rules`、`soneflow/src/zwtv/stream/sharpness_tests.rs::t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin` |
| 尖銳度的串流呼叫寫出的 frame、品質紀錄與診斷，與 `push_with_quality` 相同，數值故障期間也一樣；故障備援的 frame `S = +0.0`，與它的 `n` 為 0 相同。 | `soneflow/src/zwtv/stream/sharpness_tests.rs::t7_sharpness_calls_leave_loudness_unchanged_through_faults`、`soneflow-py/tests/test_sharpness.py::test_stream_matches_batch_and_push_with_quality`、`soneflow-py/tests/test_sharpness.py::test_fault_fallback_frames_have_zero_sharpness` |
| 一般與只要求品質的 push、flush 不計算比響度。尖銳度與比響度入口只在到達斜率階段的輸出 tick 各算一次，其餘零次，回放也相同。 | `soneflow/src/zwtv/stream/sharpness_tests.rs::t7b_only_sharpness_calls_compute_specific_loudness`, `soneflow/src/zwtv/stream/specific_tests.rs::t4_all_entries`, `soneflow/src/zwtv/stream/specific_tests.rs::t3a_faults_and_t4_tick_accounting` |
| 尖銳度的串流呼叫在建立之後不配置記憶體，也不啟動 Rayon。 | `soneflow/tests/stream_alloc.rs::push_and_flush_do_not_allocate`、`soneflow/tests/stream_no_rayon.rs::stream_does_not_initialize_rayon_pool` |
| `push_with_sharpness_din`、`flush_with_sharpness_din` 在改變任何狀態之前，依固定順序檢查引數與環境；被拒絕的呼叫什麼都不改變，經由 C ABI 也一樣。 | `soneflow/src/zwtv/stream/sharpness_tests.rs::t6_push_checks_run_first_in_order_and_change_nothing`、`soneflow/src/zwtv/stream/sharpness_tests.rs::t6_flush_checks_run_first_in_order_and_change_nothing`、`soneflow-ffi/tests/sharpness.rs::stream_push_errors_are_atomic`、`soneflow-ffi/tests/sharpness.rs::stream_flush_errors_are_atomic` |
| 極端輸入下，串流的尖銳度仍是有限、非負的值。 | `soneflow/src/zwtv/stream/sharpness_tests.rs::t9_extreme_inputs_and_the_premises_of_the_overflow_bound` |
| C ABI 的尖銳度與 Rust 逐位元相同，批次與串流都是；出錯時回傳 Rust 的錯誤碼，不寫輸出。 | `soneflow-ffi/tests/sharpness.rs::batch_matches_rust_bitwise_on_synthetic_signals`、`soneflow-ffi/tests/sharpness.rs::batch_errors_match_rust_codes_without_output_writes`、`soneflow-ffi/tests/sharpness.rs::stream_matches_rust_on_signed_synthetic_chunks`、`soneflow-ffi/tests/sharpness.rs::stream_matches_batch_tv_bitwise` |

模型的兩個性質，寫在這裡以免被當成錯誤：

- 低於 0.1 sone 時，soneflow 與 MoSQITo 1.2.1 的穩態尖銳度不同：MoSQITo 在 `0 < N < 0.1` 時照公式給值，`N = 0` 時是 `NaN`；soneflow 在這裡給 `S = +0.0`，所以輸出一定是有限值。
- 時變尖銳度在起音處有尖峰。分母是經過時間加權的總響度 `n`，分子用的比響度沒有時間加權（與 MoSQITo 相同），所以聲音剛開始的幾個 frame，`S` 會遠高於穩態值。

介面的兩個限制，記在這裡以免被當成錯誤回報：

- Bark 軸：比響度的 Bark 位置算成 `0.1 + (24 − 0.1)·i/239`（`soneflow/src/core/bark_axis.rs`），MoSQITo 用 NumPy 的 `linspace(0.1, 24, 240)`，所以有些位置的末位可能不同。影響只出現在公式層：`tools/compare_sharpness_mosqito.py` 公式層比對的相對差在 1e-15 量級，遠在它 1e-12 的上限內。改軸會改變既有的響度輸出，所以不改。
- Python `sharpness_din_from_loudness`：`n` 傳入超出 `float` 範圍的 Python 整數（例如 `10**400`）時拋 `TypeError`（`n must be a number or a C-contiguous 1-D float64 ndarray`），不是 `ValueError` 或 `OverflowError`。`n_specific` 只收 ndarray，不涉及。

## 8. 還沒有測試的承諾

- Python binding 在批次計算期間釋放 GIL。這可以在 `soneflow-py/src/lib.rs`（`detach`）看到，但沒有測試檢查。
- C 標頭 `soneflow-ffi/include/soneflow.h` 與 Rust 宣告一致。CI 用 cbindgen 重新產生並在有差異時失敗；那是 CI 步驟，不是具名的測試。
- 尖銳度與 MoSQITo 1.2.1 一致。這由 `tools/compare_sharpness_mosqito.py` 在本機量（需要 MoSQITo），不是 CI 測試。
- 在 x86-64 與 aarch64 以外的目標，`push_with_specific_loudness`、`flush_with_specific_loudness`、`push_with_sharpness_din` 和 `flush_with_sharpness_din` 通過前置檢查後與 `push_with_quality` 一樣回傳 `UnsupportedEnvironment`。CI 僅涵蓋 x86-64 和 aarch64。

## 9. 需要本機資料的測試

與 MoSQITo 1.2.1 的一致性（`soneflow/tests/golden_*.rs`、`soneflow-py/tests/test_parity_mosqito.py`），以及與 ISO 532-1 Annex B 測試訊號的一致性（`soneflow/tests/annexb.rs`、`soneflow/tests/stream_golden.rs`），由讀取 `data/` 的測試檢查；`data/` 不在 repo 裡。這些測試在本機跑，見 `README.zh-TW.md` 的「驗證範圍」。
