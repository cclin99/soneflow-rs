# Independent source assessment

Scope: ba5c85c versus 65b0edd. These are code predictions, not ARM execution results. The ARM runners are assumed to have NEON as specified by the frozen brief.

## V4 red inventory

All 22 named tests are reachable under their ARM cfg and intended feature sets. Ten guards fail under REQUIRE_NEON=1, three class-2a assertions fail, nine class-2b assertions fail. The lib set has 11 failures per feature set; integration has 11. Their categories and expected C/D transitions agree with source.

| ID | Test | Source | Prediction and first failure |
|---|---|---|---|
| G1 | `simd_parity::automatic_dispatch_is_the_detected_simd_backend` | `soneflow/tests/simd_parity.rs:259` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G2 | `simd_parity::filter_bank_neon_matches_scalar` | `soneflow/tests/simd_parity.rs:347` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G3 | `simd_parity::nl_loudness_neon_matches_scalar` | `soneflow/tests/simd_parity.rs:366` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G4 | `simd_parity::stream_simd_matches_scalar_end_to_end` | `soneflow/tests/simd_parity.rs:391` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G5 | `simd_parity::batch_simd_matches_scalar_end_to_end` | `soneflow/tests/simd_parity.rs:410` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G6 | `simd_parity::filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64` | `soneflow/tests/simd_parity.rs:442` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G7 | `hash_gate::zwtv_backend_hashes_match_frozen_snapshot` | `soneflow/tests/hash_gate.rs:230` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G8 | `stream_sharpness::stream_sharpness_equals_batch_sharpness_bitwise` | `soneflow/tests/stream_sharpness.rs:415` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G9 | `fp_environment::push_and_flush_restore_fpcr_and_fpsr` | `soneflow/tests/fp_environment.rs:304` | Guard; D. require_neon_or_skip assertion at common/mod.rs:157. |
| G10 | `sharpness::sharpness_from_signal_equals_sharpness_from_loudness_bitwise` | `soneflow/tests/sharpness.rs:168` | Guard; D. Local neon_or_skip assertion at sharpness.rs:122. |
| R1 | `numeric_guard::c4_tests::c4_negative_subnormal_with_daz_is_rejected_in_each_lane` | `soneflow/src/numeric_guard/c4_tests.rs:66` | 2a; C. lanes_valid4 returns true; !valid is false at lane 0. |
| R2 | `numeric_guard::c4_tests::c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr` | `soneflow/src/numeric_guard/c4_tests.rs:135` | 2a; C. For nonnegative=false the first infinite raw value is rejected by the scalar oracle but accepted by the shell. |
| R3 | `zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch` | `soneflow/src/zwtv/stream/tests.rs:145` | 2a; C. Explicit true still constructs TolKernel::Scalar; k_align=8 while expected_align=16. |
| R4 | `simd_dispatch::neon_dispatch_follows_detection_and_force_scalar` | `soneflow/tests/simd_dispatch.rs:52` | 2b; D; explicit-backend tests may turn green in C. Hardware NEON detection is true; neon_available() is false. |
| R5 | `zwtv::batch_checked::tests::automatic_batch_backend_runs_simd_units` | `soneflow/src/zwtv/batch_checked/tests.rs:208` | 2b; D; explicit-backend tests may turn green in C. Automatic levels is scalar; simd_qualified=0. |
| R6 | `zwtv::stream::tests::automatic_stream_backend_runs_simd_fast_blocks` | `soneflow/src/zwtv/stream/tests.rs:93` | 2b; D; explicit-backend tests may turn green in C. Automatic new is scalar; spec_blocks>0 but simd_fast_blocks=0. |
| R7 | `zwtv::batch_checked::tests::order5_batch_simd_lane_isolation_tol_and_nl` | `soneflow/src/zwtv/batch_checked/tests.rs:1003` | 2b; D; explicit-backend tests may turn green in C. Explicit true falls back to scalar; simd_qualified=0 before lane assertions. |
| R8 | `zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence` | `soneflow/src/zwtv/batch_checked/tests.rs:310` | 2b; D; explicit-backend tests may turn green in C. First qualified worker with true: SIMD qualified count 0 versus expected 7. |
| R9 | `zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore` | `soneflow/src/zwtv/batch_checked/tests.rs:513` | 2b; D; explicit-backend tests may turn green in C. First qualified worker with true: SIMD fast count 0 versus expected 7. |
| R10 | `zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry` | `soneflow/src/zwtv/batch_checked/tests.rs:1135` | 2b; D; explicit-backend tests may turn green in C. Explicit true uses scalar NL; nl_simd_qualified=0 versus expected 5. |
| R11 | `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit` | `soneflow/src/zwtv/batch_checked/env_tests.rs:116` | 2b; D; explicit-backend tests may turn green in C. For true, first directed-rounding worker yields SIMD pair (0,0), expected (0,7). |
| R12 | `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly` | `soneflow/src/zwtv/batch_checked/env_tests.rs:116` | 2b; D; explicit-backend tests may turn green in C. For true, first checked-twin assert_paths sees SIMD pair (0,0), expected (0,7). |

The guard helpers query the disabled public neon_available(), while lib require_simd_or_skip and fast_path_backends query hardware. No assertion in the listed scalar prelude was found to contradict the predicted first failure. R2 first rejects infinity in its nonnegative=false pass. R3 has an independent Scalar-only enum/layout proof; R8-R12 compare SIMD counters that cannot increment on ARM in B.

## All 26 fast_path_backends call sites

The baseline has 24; HEAD has 26. The two added sites are ARM FZ and DN tests. The function declaration is excluded from these counts. Each row below is independently assigned, rather than assuming the changed helper cannot affect existing tests.

| Source | Enclosing test | ARM prediction | Reason |
|---|---|---|---|
| `soneflow/src/zwtv/batch_checked/env_tests.rs:186` | `worker_environment_decides_each_batch_unit` | R11 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/batch_checked/env_tests.rs:224` | `flushing_worker_takes_every_batch_fast_path_bit_exactly` | R12 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/batch_checked/tests.rs:284` | `order1_batch_tol_dispatch_counters_and_precedence` | R8 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/batch_checked/tests.rs:470` | `order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore` | R9 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/batch_checked/tests.rs:647` | `order5_batch_hooks_snapshots_due_cd_and_ie_case1` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/batch_checked/tests.rs:1095` | `order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry` | R10 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/stream/env_tests.rs:88` | `flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/env_tests.rs:131` | `default_nan_caller_falls_back_with_unchanged_bits` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/env_tests.rs:168` | `directed_rounding_at_call_or_creation_falls_back` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/env_tests.rs:203` | `enabled_trap_falls_back` | macOS PASS predicted; Linux absent | cfg(any(x86_64,target_os=macos)); scalar path with trap-capability contract. |
| `soneflow/src/zwtv/stream/env_tests.rs:242` | `cold_replay_starts_from_the_block_entry_flags` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/env_tests.rs:288` | `cold_replay_in_a_later_block_starts_from_that_block_entry_flags` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:335` | `t6_qualified_and_checked_environments_write_the_same_bits` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:369` | `t6_cold_replay_keeps_loudness_and_the_sharpness_rules` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:400` | `t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:490` | `t6_push_checks_run_first_in_order_and_change_nothing` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:640` | `t6_flush_checks_run_first_in_order_and_change_nothing` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:806` | `t7_sharpness_calls_leave_loudness_unchanged_through_faults` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:864` | `t7b_only_sharpness_calls_compute_specific_loudness` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/sharpness_tests.rs:950` | `t9_extreme_inputs_and_the_premises_of_the_overflow_bound` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/tests.rs:124` | `order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch` | R3 | See corresponding red inventory assertion. |
| `soneflow/src/zwtv/stream/tests.rs:245` | `order4_downstream_restart_flush_and_due_ab` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/tests.rs:536` | `ac2_d1_catches_post_last_emission_tol_fault` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/tests.rs:578` | `ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/tests.rs:622` | `order5_stream_hooks_and_due_rule_c` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |
| `soneflow/src/zwtv/stream/tests.rs:799` | `order6_stream_d0_dispatch_due_flush_and_levels_dedup` | PASS predicted | Both explicit backend flags reach the unchanged scalar implementation; output, quality, fault or environment assertions do not demand SIMD counters/alignment. |

## Reverse check of changed/new tests

Beyond the red inventory and 26 call-site rows: numeric_guard c4_tw_prestate_fault_cannot_be_hidden_by_overwrite uses unchanged TwState rejection; scalar_batch_backend_runs_no_simd_unit and scalar_stream_backend_runs_no_simd_fast_block use explicit false and positive scalar counters; reset_matches_a_new_stream_on_every_backend and product_hooks_match_an_empty_hook_schedule use [false,false] on ARM B. They are predicted green. simd_dispatch::force_scalar_overrides_runtime_detection, stream_scalar::forced_scalar_stream_matches_scalar_zerostate_reference, and the other three fp_environment tests are predicted green; the added locks preserve their prior assertions. trap_enable_bit_is_not_writable is unchanged Linux-only coverage, predicted green. The ten moved checked-kernel tests are deliberately x86-only in B; they are absent on ARM, not silently passed. No changed ARM test is outside the red/pass/absent inventories, and no additional ARM failure was identified from the changes. This does not substitute for real ARM execution.

## E1.3 blocking coverage gap

`plan-excerpt-B.md`, E1.3 requires stream and batch scalar/SIMD comparisons of total and specific loudness. `soneflow/tests/simd_parity.rs:390-405` runs the stream through `common::run_chunked`, maps only `frame.n`, and asserts only that vector. `:409-425` correctly checks batch n and n_specific. `soneflow/src/zwtv/stream/frame.rs:42-48` has no specific-loudness array. The stream comparison therefore neither computes nor records the specific-loudness error required by the frozen evidence method. The behaviour contract also states that plain stream calls do not compute specific loudness. Batch specific-loudness results and stream total-loudness agreement cannot replace this missing stream observation without prior user approval (plan section 0 rule 4). This is missing test evidence, not a measured numerical defect; no implementation change was attempted.

## Workflow

`wp4b-neon-red.yml` triggers only on push to feat/neon, matrices ubuntu-24.04-arm and macos-15, uses the exact safe 12+8 integration lists from ci.yml plus lib and hash_gate, and never executes data-reading tests. All five test-execution steps have continue-on-error and --no-fail-fast. All five collection steps have continue-on-error and -- --list. Correction C1: the collection steps omit --no-fail-fast and setup actions omit continue-on-error, contrary to literal 'every step / every cargo test' wording and the workflow header. This does not suppress an expected red test: --list does not run test bodies and all compile configurations pass; it is not a blocker. Do not describe setup failures as tolerated or listing commands as carrying that option.

## V5 relocated assertions

All 10 preserve their assertion semantics and input dimensions. TOL routes_fault_vector and routes_nonnegative_flag retain lane 0 infinity/negative errors; cold_boundary_preserves_vector_flag_and_complete_mxcsr retains four roundings x four flush modes x 64 flag combinations x both nonnegative flags x four lanes x 15 raw values, exact result/reference/environment assertions; negative_smoother retains all seven groups and four lanes, exact negative reason and preserved bits plus the end-only negative control; field_first retains lane precedence, reason mask and wrong field-first control; lowest_lane retains lane 0 then lane 1; normal_vector retains all seven groups x 200 inputs and bit equality. NL field_and_lane_ties retains both fields and reason mask; lowest_lane retains lane 0; subnormal_interpolation retains all five input pairs and exact output bits. Array wrappers reverse the old _mm256_set_pd argument order into lane-0-first arrays correctly; Z0_0=0, Z1_2=5 and SM_2=8 match inject_raw_bits. FpEnv replaces hand-written environment control as explicitly required. Guard changes increase detection strictness and query hardware. No x86 product arithmetic/control instruction in the three avx2.rs files changed; batch changes are seven cfg(test) counter call renames.

## V6 safety

`safety-audit.json` lists every added unsafe site: six unsafe functions with # Safety, 28 unsafe blocks/expressions with a preceding // SAFETY:, 30 newly added SAFETY comment lines. The sole added lint attribute is the explicitly authorized tests/common require_neon_or_skip #[allow(dead_code)]. No new clippy/unsafe suppression exists. Existing exemptions are not credited as evidence for new unsafe code.

## V7 contracts and CI

Both contract versions have the same changed dispatch/sharpness semantics and synced date 2026-12-08. All 164 references agree and all corresponding source names exist. Source existence does not prove ARM collection; contracts CI is deferred by the frozen B scope. ci.yml changes are only the authorized ARM64 REQUIRE_NEON step, coverage-aarch64 env and comments. JOB_ENV admits REQUIRE_NEON; acceptance case job_env_require_neon and rejection case job_env_unlisted_name are exercised by tool unittest.
