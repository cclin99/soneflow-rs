# WP4b D: V6 / V7 static portion / V9 independent review

Snapshot: D-pre `ac3d7611517dc8fba1959e1659c35d49c38de40b`; D-final `7fc9834772d546db5857fb873a4d004b2d08ce08`; baseline `6b4ff5d`. This is a code-based prediction review, **not ARM execution evidence**. All paths below are relative to `repo/` unless prefixed `inputs/`. No cargo commands, prohibited tests, ISO files, or `data/` programs were run by this reviewer. The coordinating verifier confirmed all input hashes passed the independent preflight.

**Static result: PASS; no blocking discrepancy found.** D-pre predicts 13 red and 10 green; D-final predicts all 23 green, subject to the real ARM CI run. Local compile/test gates and the x86 counter mutation are reported separately by the coordinating verifier.

## V6.1 Frozen 23 tests

The identities were reconciled against B section 6, B2 section 6 (G7 replacement and R13 addition), C section 6, and D section 6.1. `common::require_neon_or_skip` checks runtime `neon_available`, whereas `numeric_guard::test_env::{require_simd_or_skip,fast_path_backends}` checks hardware directly. Thus D-pre still fails integration guards under `REQUIRE_NEON=1` but can run explicit NEON kernel tests. D-final detection and `use_simd()` remove that distinction for automatic calls. Force-scalar continues to override dispatch.

In this table, red/green are predictions only. `tests/` means `soneflow/tests/`; `src/` means `soneflow/src/`.

| ID | Test | D-pre | D-final | Independent code check |
|---|---|---|---|---|
| G1 | `simd_parity::automatic_dispatch_is_the_detected_simd_backend` | Red | Green | Guard is `tests/simd_parity.rs:260` → `tests/common/mod.rs:157`; report says 259. Force-scalar block precedes it. Final auto TOL/NL uses the same NEON aliases as direct kernel calls at 267/273. |
| G2 | `simd_parity::filter_bank_neon_matches_scalar` | Red | Green | Guard at 348, not 347; same common assertion. Comparison is the ±0.01 LCG signal, equal frame count, rtol 1e-10 / atol 1e-12. C TOL recurrence and fused operations support the prediction; numerical ARM tolerance remains pending. |
| G3 | `simd_parity::nl_loudness_neon_matches_scalar` | Red | Green | Guard at 367, not 366. Both Zero/MosqitoTail compare NEON with scalar at 1e-12 / 1e-14. D only enables an already constructed kernel. |
| G4 | `simd_parity::stream_simd_matches_scalar_end_to_end` | Red | Green | Guard call at 392, not 391; helper at 59 reaches common:157. Same stream code runs forced scalar then automatic NEON on bursts/onset. No frozen SIMD value is imposed. |
| G5 | `simd_parity::batch_simd_matches_scalar_end_to_end` | Red | Green | Guard call at 411, not 410. Final automatic batch TOL and NL both use NEON; comparisons cover total/specific loudness at existing tolerances. |
| G6 | `simd_parity::filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64` | Red | Green | Guard at 443, not 442. Linux checks the six TOL output FNV hashes; macOS only prints. See P3 scope below. |
| G7 | `hash_gate::zwtv_backend_hashes_match_frozen_snapshot` | Red | Green | Linux call at 301 → 207 → common:157, after scalar assertions 277/279/299. macOS dump branch 269 → 207. Final NEON zero frozen tuples cause print-only, not a NEON snapshot assertion; forced scalar hashes still assert on Linux. |
| G8 | `stream_sharpness::stream_sharpness_equals_batch_sharpness_bitwise` | Red | Green | Guard at 415 → common:157. Final stream and batch use the same TOL and NL state recurrence, decimation and lane ordering. Test compares them rather than an old scalar snapshot. |
| G9 | `fp_environment::push_and_flush_restore_fpcr_and_fpsr` | Red | Green | Guard at 304 → common:157, then `use_neon()` assertion at 305. Forced-scalar check at 301 remains within its RAII override. FPCR/FPSR restoration belongs to unchanged environment guards. |
| G10 | `sharpness::sharpness_from_signal_equals_sharpness_from_loudness_bitwise` | Red | Green | Guard at 168 → local `neon_or_skip`:122. Both sharpness entry paths consume the same final automatic backend. |
| R1 | `numeric_guard::c4_tests::c4_negative_subnormal_with_daz_is_rejected_in_each_lane` | Green | Green | Assertion `src/numeric_guard/c4_tests.rs:66`; direct integer lane predicate and FP environment check, already C functionality, unchanged by D. |
| R2 | `numeric_guard::c4_tests::c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr` | Green | Green | Helper assertion at 135 with full environment assertion 136–140; C integer bit classification is unchanged. Hardware guard does not depend on dispatch. |
| R3 | `zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch` | Green | Green | Explicit `with_backend(true)` and NEON `TolKernel::Simd`; alignment assertion at `src/zwtv/stream/tests.rs:145` remains 16 on ARM. D does not change these kernel/state paths. |
| R4 | `simd_dispatch::neon_dispatch_follows_detection_and_force_scalar` | Red | Green | D-pre fails `tests/simd_dispatch.rs:52`; final detection equals hardware, force-scalar block 61–64 overrides `use_neon`, restored equality checked at 66. |
| R5 | `zwtv::batch_checked::tests::automatic_batch_backend_runs_simd_units` | Red | Green | D-pre automatic `levels` remains scalar and fails `batch_checked/tests.rs:208`; final records TOL SIMD at neon:393 and C NL SIMD counters. |
| R6 | `zwtv::stream::tests::automatic_stream_backend_runs_simd_fast_blocks` | Red | Green | D-pre gets ordinary spec blocks (92) but fails SIMD blocks assertion 93–96. Final new stream uses SIMD kernel and the existing architecture-wide stream recording site. |
| R7 | `zwtv::batch_checked::tests::order5_batch_simd_lane_isolation_tol_and_nl` | Green | Green | Explicit levels true at tests:997/1014 invokes NEON already in D-pre; tests:1003 sees qualified count. Hook edits selected lane only; sibling lane bit assertions at 1023–1033 and NL isolation stay intact. |
| R8 | `zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence` | Green | Green | Explicit backend loop at 284; qualified 7 groups assertion at 310; unqualified path separately counts false; scalar round remains 28. Entry counters precede hook routing, matching AVX2. |
| R9 | `zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore` | Green | Green | Explicit backend loop 470. Normal blocks count 7 at 513; natural overflow reaches product replay, restores entry environment before checked replay. End/start/mid and unqualified cases retain mapping/precedence. |
| R10 | `zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry` | Green | Green | Explicit NL true at tests:1116–1123; five groups plus scalar band 20 counts at 1135–1139 are unchanged C behavior. Slopes/TW are shared. |
| R11 | `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit` | Green | Green | Explicit TOL+NL true through run_stages:60/61; per-worker environments classify each of seven groups. Assertions at 116–121 cover counts and fast blocks. Directed rounding, DN and supported trap variants use checked path. |
| R12 | `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly` | Green | Green | Explicit TOL+NL true; checked twin first verified through assert_paths:116–121, then full stage bits at 234–235, then qualified counts. Fast/checked recurrence is the same in FZ environment. |
| R13 | `zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end` | Green | Green | Explicit `with_backend(true)` through helper:1111; scalar/SIMD tolerance loop 1147–1165, backend assertion 1170–1173. C backend and counters unchanged. |

D-pre: G1–G10 and R4–R6 remain red; R7/R8/R9/R11/R12 become green; R1/R2/R3/R10/R13 remain green. D-final: 23 predicted green. No change to the frozen tests or their tolerances was necessary.

### G6 and the P3 evidence boundary

`inputs/plan-excerpt-D.md:31` describes the Linux aarch64 NEON versus Linux x86 AVX2 filter-bank output hashes on five P1 synthetic signals plus the parity LCG signal. `inputs/IMPLEMENTATION-REPORT-C.md:247` identifies the unchanged TOL `advance` arithmetic as the P1/P3 prototype recurrence. The current test `simd_parity.rs:435–456` names exactly tones/noise/noise_-60dB/chirp/bursts/simd_parity_signal, invokes the architecture's direct TOL kernel, hashes its complete level output at 457 and asserts only on Linux at 463–466. It does not compare NL or end-to-end loudness hashes. Current `third_octave_levels/neon.rs:536–552` advances the same state each sample and samples each DEC_FACTOR, while the shell fixes 7 groups. Thus the claimed P3 subject and G6 subject agree. Original P3 files were not supplied; this does not newly establish their six numeric results or constitute an ARM re-run.

## V6.2 All 26 fast_path_backends call sites

`git grep` found exactly 26 invocations plus five imports and the definition. `numeric_guard/test_env.rs:357–366` returns `[false,true]` for NEON hardware even before final dispatch. All paths below are under `soneflow/src/zwtv/`. Each row describes the true round; the false round remains scalar. The green outcome is a static prediction.

| # | Call site | Enclosing test | True round |
|---|---|---|---|
| 1 | batch_checked/env_tests.rs:186 | worker_environment_decides_each_batch_unit | TOL NEON + NL NEON; scalar NL tail |
| 2 | batch_checked/env_tests.rs:224 | flushing_worker_takes_every_batch_fast_path_bit_exactly | TOL NEON + NL NEON; scalar NL tail |
| 3 | batch_checked/tests.rs:284 | order1_batch_tol_dispatch_counters_and_precedence | TOL NEON; input-precedence part rejects before dispatch |
| 4 | batch_checked/tests.rs:470 | order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | TOL NEON fast/checked/replay |
| 5 | batch_checked/tests.rs:647 | order5_batch_hooks_snapshots_due_cd_and_ie_case1 | TOL NEON hooks; subsection 5 remains scalar nl_band on ARM because direct avx2::nonlinear is x86 cfg; subsection 6 auto NL final is NEON before shared invalid-hook panic |
| 6 | batch_checked/tests.rs:1095 | order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | NL NEON five groups + scalar tail; shared slopes/TW |
| 7 | stream/env_tests.rs:168 | directed_rounding_at_call_or_creation_falls_back | Stream TOL/NL NEON; checked environment fallback |
| 8 | stream/env_tests.rs:203 | enabled_trap_falls_back | Stream TOL/NL NEON, macOS only on ARM; Linux compiles separate trap-not-writable test |
| 9 | stream/env_tests.rs:242 | cold_replay_starts_from_the_block_entry_flags | Stream TOL/NL NEON |
| 10 | stream/env_tests.rs:288 | cold_replay_in_a_later_block_starts_from_that_block_entry_flags | Stream TOL/NL NEON |
| 11 | stream/sharpness_tests.rs:336 | t6_qualified_and_checked_environments_write_the_same_bits | Stream TOL/NL NEON through run_in |
| 12 | stream/sharpness_tests.rs:370 | t6_cold_replay_keeps_loudness_and_the_sharpness_rules | Stream TOL/NL NEON through run_in |
| 13 | stream/sharpness_tests.rs:401 | t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin | Stream TOL/NL NEON through run_in |
| 14 | stream/sharpness_tests.rs:491 | t6_push_checks_run_first_in_order_and_change_nothing | Stream TOL/NL NEON; usage checks remain before mutation |
| 15 | stream/sharpness_tests.rs:641 | t6_flush_checks_run_first_in_order_and_change_nothing | Stream TOL/NL NEON |
| 16 | stream/sharpness_tests.rs:807 | t7_sharpness_calls_leave_loudness_unchanged_through_faults | Stream TOL/NL NEON through run_scheduled/run_in |
| 17 | stream/sharpness_tests.rs:865 | t7b_only_sharpness_calls_compute_specific_loudness | Stream TOL/NL NEON |
| 18 | stream/sharpness_tests.rs:951 | t9_extreme_inputs_and_the_premises_of_the_overflow_bound | Stream TOL/NL NEON |
| 19 | stream/tests.rs:124 | order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | Stream TOL/NL NEON |
| 20 | stream/tests.rs:245 | order4_downstream_restart_flush_and_due_ab | Stream TOL/NL NEON |
| 21 | stream/tests.rs:536 | ac2_d1_catches_post_last_emission_tol_fault | Stream TOL/NL NEON |
| 22 | stream/tests.rs:578 | ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame | Stream TOL/NL NEON |
| 23 | stream/tests.rs:622 | order5_stream_hooks_and_due_rule_c | Stream TOL/NL NEON |
| 24 | stream/tests.rs:799 | order6_stream_d0_dispatch_due_flush_and_levels_dedup | Stream TOL/NL NEON |
| 25 | stream/env_tests.rs:88 | flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | Stream TOL/NL NEON |
| 26 | stream/env_tests.rs:131 | default_nan_caller_falls_back_with_unchanged_bits | Stream TOL/NL NEON |

Rows 1–5 gain batch NEON TOL in D-pre. Row 6 and all stream rows retain the C kernel routing. The report's grouping of rows 7–26 is correct; row 8 is macOS-only on ARM. This enumeration is evidence of selection/call flow, not proof the bodies execute successfully on ARM.

## V6.3 First automatic-dispatch tests and reverse review

The checked/unchecked batch TOL entry and the stream use the same `TolGroupState` with lane order 0..3, zero initial state, sample order, DEC_FACTOR and `intensity_to_db`; NEON batch adds no independent arithmetic. `stream/reference.rs:17–19,34–35` now chooses the same backend for its TOL and NL. NL grouping is five groups of four plus scalar band 20; TOL is seven groups of four **without a tail band**. These properties support the exact stream/batch assertions rather than merely assuming that two SIMD implementations should match.

| Safe integration test file/group | Reverse review conclusion |
|---|---|
| api_errors | Rate/length/nonfinite rejects precede kernels. Additionally, subnormal/finite acceptance and stream sanitation cases do execute the backend; they assert acceptance/classification/finite output, not old scalar bits. The D report's blanket pre-dispatch explanation is too broad. |
| determinism | Sequential/Rayon and 20 repeated runs compare the same backend, then forced scalar separately. No scalar-versus-NEON bitwise equality is demanded. Groups are independent, with deterministic indexing. |
| fp_environment | Guards preserve caller state and worker qualification applies per unit. Final G9 exercises the same restoration on the NEON selection; no unsupported trap writes introduced by D. |
| l4_batch_fault | Fault path and reusable-processor recovery compare error class and fresh same-backend result. Coordinate/replay mapping is preserved. |
| low_freq_correction | Includes stream/batch exact comparison **and** relative-1e-9 numeric pins. Those tolerant pins are broader than bitwise identity; unchanged recurrence and existing SIMD behavior make green plausible, but actual ARM values remain pending. |
| nl_zero_init | Prefix causality, stream/batch exactness, processor reuse, silent prefix, both init modes; also absolute-1e-9 pins at 195/207 and looser historical comparisons. No newly contradictory pin was found; report's summary omits those tolerant pins. |
| output_grid | Exact frame/axis calculation plus causal prefix bits; all compared outputs share the selected backend. DEC_FACTOR/grid logic unchanged. |
| py_contract_dump | The ordinary test is a fixed hash-function known answer unrelated to dispatch; ignored dump prints automatic results and imposes no backend snapshot. |
| sharpness / stream_sharpness | Same-backend loudness-to-sharpness and stream/batch comparisons; G8/G10 analyzed above. |
| simd_parity / hash_gate / simd_dispatch | All known architecture and frozen-value behavior is covered by G1–G7/R4; NEON tuples remain deliberately unfrozen. |
| stream_alloc / stream_no_rayon / stream_fault_rt | Stream allocations happen at construction, not push/flush; the NEON state is constructed before the measured sections. NEON arithmetic performs no Rayon work or new per-call allocation. Fault recovery/diagnostics follow shared code. |
| stream_contract | New/reset/chunk runs compare same backend; offline reference is now NEON as well. Numeric recovery comparison uses tolerance; throughput test remains `#[ignore]` at 232 and is not counted as an executed green. |
| stream_scalar | Explicit force_scalar before stream/reference construction; both remain scalar and the `!use_neon()` assertion remains valid. |

`--lib` first-auto cases were inspected: the six changed `containment_tests` loop headers still compare trace/chunk/API results within each backend; no assertion was removed or relaxed. Their injected faults cover fallback, unioned diagnostics, held NL state and recovery. `stream/tests.rs:21,41` merely starts exercising its already implemented NEON true round. `checked_stages_preserve_normal_backend_bits` compares NEON TOL shell to checked batch TOL and NEON NL shell to checked NL. R5/R6 become green as above. Processor fresh/reuse and NL default-Zero comparisons keep one backend. Invalid batch hook coordinate `s == N` still panics in shared `batch_hooks.rs:251–254`; invalid stage is rejected at 243–246 before stage-specific dispatch, so the catch-unwind assertion at batch tests:926 remains meaningful. The copied `hook_snap.expect` is protected by `due_tol` becoming true only with a just-created post-hook snapshot in that iteration; no new unconditionally reachable panic was identified.

FFI tests (`ffi.rs`, `sharpness.rs`, `quality_v1.rs`) compare C ABI and Rust entries in the same process/backend, with additive layout/error-code/pointer/atomic-buffer and panic-boundary checks. The stream-to-batch TV sharpness comparison at sharpness.rs:454–476 has the same recurrence premise as G8. C smoke programs only require call success and shapes. D does not change the FFI wrapper or panic guards. Prediction is green, not an ARM execution result.

Reverse searches of dispatch flags, SIMD counters and frozen hashes found no surviving assumption that unforced aarch64 must be scalar. Remaining direct `use_avx2` tests at batch_checked/tests.rs:73 and nonlinear_decay/mod.rs:144 are x86-only. Explicit scalar tests continue requesting false/force-scalar. No additional predicted red test was found outside the known Python exceptions. This is a bounded static conclusion; excluded ISO tests and actual floating-point execution cannot be certified here.

## V6.4 Python and CI

The CI pytest list at `.github/workflows/ci.yml:429` contains exactly `test_smoke.py`, `test_stream.py`, `test_quality_v1.py`, and `test_sharpness.py`; `test_parity_mosqito.py` was neither read nor executed. The Linux ARM snapshot map still contains scalar hashes and the final default dispatch is NEON:

| Predicted Linux ARM failure | Assertion path |
|---|---|
| test_smoke.py::test_bitwise_contract_n_and_time_axis | line 89 calls check_n_hash; line 59 asserts old scalar zero-init N hash |
| test_smoke.py::test_bitwise_contract_mosqito_tail_init | line 97 calls check_n_hash; line 59 asserts old scalar tail-init N hash; later line 100 is not reached |
| test_sharpness.py::test_cross_language_sharpness_hashes | line 367 compares [ST, TV, TV-tail] hashes; ST is unchanged, automatic TV paths differ from scalar frozen tuples |

These exact names and lines agree with D section 6.4 and the authorized known exception. Other Python checks inspect shapes/dtypes, frame/time constants, error mapping, finite values, same-backend chunk/reset/stream/batch results, scalar sone2phon formula, fault flags, and typed diagnostics. The stream/batch tail convergence test has a 1e-9 tolerance rather than an old hash. No other stale NEON numeric snapshot was found. macOS has no frozen ARM map entry and `HASH_GATE_DUMP_ONLY=1`; these hashes print only. D does not itself prove the new values, and no Python suite was run here.

| CI job | Static disposition |
|---|---|
| test | Predicted green for reviewed safe tests and NEON guards, conditioned on ARM runtime. `annexb_validator --skip csv_` also occurs at ci.yml:114, outside this review. ARM --lib exact count was not measured. |
| ffi | Green prediction for shared API behavior; runtime pending. |
| py | Linux ARM red at exactly the three known snapshot assertions; macOS dump-only prediction green. |
| msrv | No independent static contradiction; cross-compilation evidence belongs to V3, not this review. |
| coverage-aarch64 | Safe test list and `REQUIRE_NEON=1` are consistent. It also runs the excluded annexb_validator at 168. Actual tests and lcov are pending ARM CI. |
| arch | Correctly needs coverage-aarch64, concatenates x86+ARM lcov at 236 and runs cargo-crap plus arch_check. Static green is plausible, never measured here. |
| semver / tools | No static regression identified; actual local gates and future CI supply evidence. |
| contracts | `needs: [test, ffi, py]` at 447; Linux ARM py failure makes the matrix job fail, so contracts is skipped. |
| wp4b-neon-red.yml | D retains the disposable workflow. Predicted formerly red guards/tests turn green; future removal belongs to the authorized later phase. |

Coverage rationale: the four new NEON product functions have visible callers in the coverage list: `levels` through auto and explicit batch calls, `levels_fast` through normal qualified signals, `levels_checked` through directed-rounding/DN workers, and `levels_cold_replay` through natural overflow (R9). Existing NEON state operations are covered by explicit stream/kernel and common E1.13 tests. No obvious new product function with zero callers was found. This is not a coverage measurement or a proof of CRAP ≤ 30. Using CRAP = CC²(1−coverage)³ + CC, the minimum coverage is about 22.284% for CC7 and 29.949% for CC8; D's 22.3% and 30.5% are sufficient conservative figures, with 30.5% not the exact minimum.

## V7 Counter locations and E4.9

`batch_checked/test_counters.rs` changes only the three cfg attributes at 130/144/154 to `any(target_arch="x86_64",target_arch="aarch64")`; function bodies are unchanged. They remain test-only by module containment. There is no newly added allow and no new unused recorder in an architecture where no caller exists. The static recording correspondence is:

| Record/function | AVX2 line | NEON line | Position |
|---|---:|---:|---|
| record_simd(true), levels | 400 | 393 | qualified entry, before hook/no-hook branch |
| record_simd(false), levels | 410 | 409 | unqualified entry, before hook/no-hook branch |
| record_simd_fast_block, levels_fast | 69 | 70 | product fast call entry |
| record_simd_fast_block, levels_fast_with_hooks | 324 | 314 | each fast hook-delimited block, after due-entry validation |
| record_simd_cold_replay, levels_cold_replay | 54 | 55 | before restoring entry environment and checked replay |
| record_simd_cold_replay, levels_cold_replay_from_snapshot | 211 | 214 | before restoring block-entry environment |
| record_simd_cold_replay, levels_cold_replay_reconstruct | 239 | 231 | before restoring environment and rebuilding fresh state |

The product fast counter is read by tests including R8/R9/R11/R12. The mutation proof is delegated to the coordinating verifier; this subreport claims only symmetric placement on ARM.

Counts were independently recomputed from `git show` on all 15 changed Rust files, before/after. The diff was also inspected to distinguish rewritten lines and lint attributes from method calls.

| E4.9 item | Baseline | Final | Change |
|---|---:|---:|---:|
| unsafe blocks | 31 | 46 | +15 |
| // SAFETY comments | 28 | 46 | +18 |
| unsafe fn | 26 | 27 | +1 |
| # Safety docs | 26 | 27 | +1 |
| old undocumented_unsafe_blocks expect attributes in the two mod.rs files | 2 | 0 | −2 |
| newly added allow attributes | — | — | 0 |
| newly added expect lint attributes | — | — | 0 |

New work: all 15 unsafe blocks and corresponding 15 comments are in batch_checked/neon.rs (9→24); all call existing target-feature state methods from NEON-enabled functions. Their unsafe block lines are 25,28,72,85,101,107,134,144,180,235,256,280,295,320,344. New unsafe fn `levels` at 381 has # Safety at 378–379 requiring NEON. Bounds are enforced by safe indexing/slices; callers supply seven groups and 4*n slots, so the safety comments correctly focus on the CPU feature. No unsafe arithmetic intrinsic wrapper was added.

Old-debt cleanup: one existing TOL module unsafe block and two existing NL module unsafe blocks receive three comments; their CPU-feature claims follow `simd`/`use_simd`/`use_avx2` guards. Two old module-level expects are deleted. The existing batch levels comment is rewritten to cover both architectures without changing its count. Existing unsafe-fn documentation additions: zero. `hook_snap.expect` at neon:302 is Option::expect, not a lint exemption. The reported counts are correct.

## V9 PD-1 through PD-7

| Item | Disposition | Reason |
|---|---|---|
| PD-1 reconstruct coverage | Parking lot / later E1.12 acceptance concern; not D blocker | `levels_cold_replay_reconstruct` is cfg(test), reached only when a hooked run faults before its first hook. Current counterexample schedule has hooks at 0/25/50 before natural fault at 100; ordinary no-hook overflows use the product replay. Thus the suspected coverage hole is plausible and must stay visible. arch_check skips test-classified functions before CRAP/CC checks (292–293), so this is not an obvious arch product-gate failure. E1.12 says every neon.rs function has nonzero coverage: this review does not waive that later requirement or declare it met. |
| PD-2 ARM NL due instrumentation in batch hook test | Parking lot; no new D blocker | subsection 5 directly invokes AVX2 only inside x86 cfg; on ARM it still uses scalar nl_band. True NEON NL has other C tests, but this specific coverage omission remains. |
| PD-3 stale scalar-only text | Parking lot assigned F | Metadata/source/test comments can misdescribe final dispatch, but D's required module comments and dispatch wiring are updated. No runtime contradiction; later E4.8 still required. |
| PD-4 use_avx2 || use_neon | Nonblocking equivalent spelling | In per-target compiled code one backend availability is false; FORCE_SCALAR gates both. It is equivalent to use_simd for these test loops. |
| PD-5 merged CRAP | Pending CI evidence, not an observed D defect | New product functions have coverage callers and low CC; no evident zero-covered product function. If CI fails, the actual failure must be examined; calling it automatically “not D's code error” would not be justified before seeing the result. Do not turn the static prediction into E1.12/E4.6 PASS. |
| PD-6 annexb_validator | User-only evidence boundary | Not read/run here. It appears in test at 114 as well as coverage at 168 and arch at 225. This broader job placement corrects the report's “only coverage/arch” wording. Its NEON behavior remains unverified in this review. |
| PD-7 Option::expect | Nonblocking lexical-tool caveat | Method call is not #[expect]/#![expect] or cfg_attr lint expectation; no new exemption. |

## Corrections and limits for the combined report

1. G1–G6 guard call lines are 260,348,367,392,411,443, each +1 from D section 6.1. Common failure line remains 157. These are correction-only.
2. `annexb_validator` is also in the test job at ci.yml:114. The excluded behavior cannot be certified; job-green statements remain predictions.
3. The report's first-auto rationale should explicitly retain api_errors valid-input execution and low_freq/nl_zero tolerant pins. They do not create a demonstrated contrary red prediction. TOL has 7×4 with no tail; NL has 5×4 plus one scalar tail.
4. CC8 needs approximately 29.949% for CRAP30 under the stated formula; 30.5% is a sufficient conservative threshold, not the mathematical minimum.
5. All ARM numerical parity, the 23 outcomes, Python exact new hashes, nonzero per-function coverage and merged CRAP remain pending actual ARM CI. No test result was inferred from a cross-compile.

Command exits for this subtask are in `static-predictions-commands.jsonl`. No received historical result was relabeled as a newly executed test.
