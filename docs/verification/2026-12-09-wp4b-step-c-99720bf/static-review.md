# Static review evidence / 靜態審查證據

Snapshot: `99720bf1cff91ea4777c676b4a6398aa66ff7060`; baseline: `639f7cd`. This document records source review, not ARM execution. All paths below are relative to `soneflow/src/` unless prefixed otherwise. / 本檔記錄讀碼結果，不代表 ARM 實測。

## V1: scope and dispatch

The five commits and 22 changed `.rs` files are recorded in `logs/commits.txt`, `logs/scope-stat.txt`, and `source-hashes.json`. `logs/protected-paths.txt` is empty: docs, workflows (including the disposable red workflow), integration tests, public API snapshot, lockfile, FFI, Python, tools, benches and `simd/` are unchanged between the two commits.

`simd::neon_available()` remains `false`; `use_neon()` only delegates to it plus the unchanged force-scalar flag. Outside these definitions, source references occur only in tests. Product automatic selection still calls `use_avx2()`, which is false on aarch64. `batch_checked/levels.rs:300` is unchanged: its SIMD arm is x86-only, and other architectures ignore `use_simd`. The three `EXPECTED_NEON*` constants remain `(0,0,0)`. No freeze or bench label changed.

## V4: operation-by-operation mapping

### TOL (both advance paths)

For each lane, `third_octave_levels/{avx2,neon}.rs` execute this exact sequence:

1. `xs = splat(sample)`; `y = xs * gain`.
2. For sections 0, 1, 2: retain `xin = y`; `y = xin + z0[s]`; broadcast `b1s[s]`; `t = fmadd(b1v, xin, z1[s])`; `z0[s] = fnmadd(a1[s], y, t)`; broadcast `b2s[s]`; `z1[s] = fnmadd(a2[s], y, b2v * xin)`.
3. `y = y * y`.
4. For each of the three smoothing stages: `stage = fmadd(sb0, y, sa1 * stage)`; `y = stage`.

There are **four source FMA call sites in `advance` and four in `advance_checked`, total eight**. This counts call sites, not dynamic loop executions. In `advance_checked`, entry validation precedes all arithmetic; checks follow initial multiplication, each section's `y/z0/z1`, squaring, and each smoother, in the same order and with the same nonnegative flags. `merge_fault` preserves the lowest lane and keeps the earlier field on ties. Reset, exact copy, synchronization, coefficient construction and test field numbering match.

### Nonlinear

`NlConsts` broadcasts the same six coefficients, `1 / NL_SUBSTEPS` and epsilon. Both implementations use `(next - row) * inv_iter`, then `ui = fmadd(delta, splat(k), row)` for each substep. Six source FMA sites are present: interpolation in checked and fast advancement; Mosqito seed; coupled `next_uo`; coupled and charging `next_u2`.

| Operation | AVX2 semantics | NEON implementation |
|---|---|---|
| FMA | `a*b+c` | `vfmaq_f64(c,a,b)` in both halves |
| negative FMA | `c-a*b` | `vfmsq_f64(c,a,b)` in both halves |
| select | `blendv(false,true,mask)` | `vbslq_f64(mask,true,false)` |
| mask AND-NOT | `!a & b` | `vbicq_u64(b,a)` |
| absolute difference | clear sign bit of `ui-prev_uo` | reinterpret integer bits and clear `1<<63` |

`next_uo`: coupled `prev_uo*b2-prev_u2*b3`; choose it on `(prev_uo>prev_u2)&&(coupled>=ui)`, otherwise `ui`; then choose single `prev_uo*b4` on `(prev_uo<=prev_u2)&&(single>=ui)`.

`next_u2`: coupled `prev_uo*b0-prev_u2*b1`; choose on `((ui<prev_uo)&&(prev_uo>prev_u2))&&(coupled<=uo)`; compute `charging = fmadd(prev_u2-ui,b5,ui)`; choose charging on `!(abs(ui-prev_uo)<eps && uo<=prev_u2) && ui>=prev_uo`. Parenthesization and sequence match. `advance_frame_checked` retains the AVX2 duplicate writes before and after checks and chooses the lowest failing lane. Seed subtraction, scaling and FMA order match.

The comparisons return false for NaN on both architectures. Their status effects are **not** identical for quiet NaN: ARM can set FPSR.IOC where AVX2 ordered-quiet comparisons do not. Checked NL validates stored state, row and next with integer predicates before the comparisons; accepted bounds keep these intermediate expressions finite. TOL checks use integer-first validation and the same cold scan. Stream speculative failures restore the block-entry environment before checked replay; the outer guard restores caller state. This is source-level support for the prediction, not an ARM status-register measurement. Signaling NaN must not be covered by the broad phrase “AVX2 NaN never sets flags.”

### Vector representation, interfaces and bounds

`F64x4(float64x2_t,float64x2_t)` stores lanes 0–1 then 2–3. Array load/store uses offsets 0 and 2; test bit conversion uses two `[u64;2]` containers in the same order. Natural aarch64 vector alignment is 16, so `F64x4` and the all-vector `TolGroupState` require 16-byte alignment; `Box` respects that type alignment. No 32-byte alignment override exists. `static-summary.json` independently lists identical AVX2/NEON method sets for `TolGroupState`, `NlConsts`, and `NlGroupState`. Array helpers have the same names and field/lane semantics; the shared test bodies are unchanged.

The aarch64 `numeric_guard.rs:79` predicate calls `invalid_lanes` on each half and OR-reduces all lane flags. Its exact scalar interpretation is:

`m = bits & 0x7fff_ffff_ffff_ffff; invalid = m > 0x7fef_ffff_ffff_ffff; if nonnegative: invalid |= (sign && m != 0) || (m > upper.to_bits()); all four invalid flags must be zero.`

This is the x86 implementation step for step, including accepting `-0`, rejecting a negative subnormal under FZ, rejecting infinity/NaN, and applying the upper bound only when `nonnegative`. Every NEON instruction here is integer or a bit reinterpretation; it neither reads nor writes FPSR. Bounds are fixed finite positive values, as stated by the enclosing module. Product F64x4 callers use `f64::MAX` and `CORE_MAX`; tests additionally exercise TW bounds.

`F64x4` lives in the populated `third_octave_levels/neon.rs`, not an inline-only new file. That file also has non-inline product functions; the other new files likewise have real product functions, so the specific unmatched-inline-only-file risk is avoided. Local `arch_check --skip-crap` alone cannot prove CI coverage or CRAP.

All new unsafe blocks and unsafe functions were inspected for matching safety comments/docs. Array operations establish lengths before raw loads/stores; stream NL offsets are 0,4,8,12,16 into arrays of length 21. Group kernels receive complete groups; `n==0` exits before `n-1`. Feature assumptions flow from explicit backend construction/hardware guards or the unsafe internals entry contract. Arithmetic intrinsics are safe calls within the matching target-feature context. This is not a proof that arbitrary malformed internal calls are safe; those remain internal preconditions.

### Comparison with supplied P1 prototype

| Region | C relative to P1 |
|---|---|
| imports/representation | tuple fields replace named lo/hi without lane reordering; cfg narrows the internals-only batch entry; imports now share helpers |
| basic arithmetic | identical per-half add/multiply/FMA operands; `#[inline]` plus `#[target_feature(neon)]` replaces unrestricted safe functions with blanket unsafe intrinsic calls |
| load/store | array-by-value helpers with offset-2 slices replace pointer add(2); same four lanes; only pointer operations need unsafe |
| added operations | subtraction, abs-bit clearing, comparisons, selects, mask helpers and integer validation support the newly added NL kernel; they were absent from P1 |
| lane check | integer fast predicate plus cold scan replaces P1's unconditional store-and-scan; cold lane order and error classification preserved |
| merge_fault | exact shared function body replaces private copy |
| coefficient creation | explicit section loop replaces array::from_fn; same coefficient calls, band/lane placement and values |
| advance/checked | b1v/b2v locals replace nested broadcasts; arithmetic order unchanged; target-feature/unsafe contracts added; checked path is reviewed against AVX2, not treated as P1-tested |
| state/test helpers | raw bit conversions preserve payloads; zip replaces indexed traversal with identical order; same field mapping; E1.13 array helpers added |
| batch entry | shared empty-input/chunk shell and unsafe entry replace P1's standalone safe shell; same seven groups and frame emission grid |

P3/P1 parity is historical supplied context. It is not reused as current C execution evidence. In particular P1 never established the checked/fault/cold-replay paths or nonlinear behavior on ARM.

## V5: frozen 23-test prediction audit

Names, IDs and expected failure locations were cross-checked against B, B2 and current source. G7 uses B2's revised order. The following verdicts mean **prediction supported by source**.

| ID | Test (module prefix abbreviated) | C prediction / checked location |
|---|---|---|
| G1 | simd_parity::automatic_dispatch_is_the_detected_simd_backend | RED; tests/simd_parity.rs:259 → tests/common/mod.rs:157 |
| G2 | simd_parity::filter_bank_neon_matches_scalar | RED; :347 → common:157 before kernel call |
| G3 | simd_parity::nl_loudness_neon_matches_scalar | RED; :366 → common:157 |
| G4 | simd_parity::stream_simd_matches_scalar_end_to_end | RED; :391 → :59 → common:157 |
| G5 | simd_parity::batch_simd_matches_scalar_end_to_end | RED; :410 → :59 → common:157 |
| G6 | simd_parity::filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64 | RED; :442 → :59 → common:157 |
| G7 | hash_gate::zwtv_backend_hashes_match_frozen_snapshot | RED; Linux tests/hash_gate.rs:301 → :207 → common:157; macOS :269 → :207 → common:157; Linux scalar assertions precede guard |
| G8 | stream_sharpness::stream_sharpness_equals_batch_sharpness_bitwise | RED; tests/stream_sharpness.rs:415 → common:157 |
| G9 | fp_environment::push_and_flush_restore_fpcr_and_fpsr | RED; tests/fp_environment.rs:304 → common:157 |
| G10 | sharpness::sharpness_from_signal_equals_sharpness_from_loudness_bitwise | RED; tests/sharpness.rs:168 → :122 |
| R1 | c4_negative_subnormal_with_daz_is_rejected_in_each_lane | GREEN; c4_tests.rs:66 now rejects the sign/nonzero bits in all lanes |
| R2 | c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr | GREEN; c4_tests.rs:135 equivalent predicate, no FP/status operations |
| R3 | order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | GREEN; stream/tests.rs:145 now receives 16-byte SIMD state; remaining copy/reset/swap/replay/environment assertions preserve their semantics |
| R4 | neon_dispatch_follows_detection_and_force_scalar | RED; tests/simd_dispatch.rs:52 because availability remains false |
| R5 | automatic_batch_backend_runs_simd_units | RED; batch_checked/tests.rs:208 because automatic levels are scalar |
| R6 | automatic_stream_backend_runs_simd_fast_blocks | RED; stream/tests.rs:93–96 because automatic stream is scalar |
| R7 | order5_batch_simd_lane_isolation_tol_and_nl | RED; batch_checked/tests.rs:1003, TOL counter; later NL portion is unreachable |
| R8 | order1_batch_tol_dispatch_counters_and_precedence | RED; batch_checked/tests.rs:310, scalar levels report no SIMD units |
| R9 | order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | RED; batch_checked/tests.rs:513, scalar levels report no SIMD fast blocks |
| R10 | order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | GREEN; :1135 and remaining assertions: five NEON groups plus scalar tail; worker qualification, Mosqito due-entry, negative-zero/subnormal checks use the same shared driver |
| R11 | worker_environment_decides_each_batch_unit | RED; batch_checked/env_tests.rs:116–120, levels counter after NL has also executed |
| R12 | flushing_worker_takes_every_batch_fast_path_bit_exactly | RED; same :116–120 in first checked-count assertion, after NL execution |
| R13 | stream_simd_specific_loudness_matches_scalar_end_to_end | GREEN prediction; sharpness_tests.rs:1170–1173 now gets recorded NEON fast blocks, arithmetic mapping supports unchanged tolerance behavior; numerical ARM confirmation remains pending |

Thus **5 turn green, 18 remain red; 7 failing lib tests per feature configuration, 11 failing integration tests**. R10/R13's early transition is explicitly allowed by addendum §5.

### All 26 fast_path_backends call sites

`logs/fast-path-call-sites.txt` has 26 calls plus the helper definition. Index numbers below match r3. S=scalar; N=NEON. Results describe the `true` iteration on ARM; `false` remains scalar.

| # | Source location | Test | Backend and predicted result |
|---|---|---|---|
| 1 | batch_checked/env_tests.rs:186 | worker_environment_decides_each_batch_unit | levels S, NL N; RED R11 after execution |
| 2 | batch_checked/env_tests.rs:224 | flushing_worker_takes_every_batch_fast_path_bit_exactly | levels S, NL N; RED R12 after execution |
| 3 | batch_checked/tests.rs:284 | order1_batch_tol_dispatch_counters_and_precedence | levels S; RED R8; no NL call before failure |
| 4 | batch_checked/tests.rs:470 | order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | levels S; RED R9; no NL call before failure |
| 5 | batch_checked/tests.rs:647 | order5_batch_hooks_snapshots_due_cd_and_ie_case1 | all S on ARM: NL explicit AVX2 branch cfg-excluded; GREEN, unchanged |
| 6 | batch_checked/tests.rs:1095 | order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | NL N plus S tail; GREEN R10 |
| 7 | stream/env_tests.rs:168 | directed_rounding_at_call_or_creation_falls_back | TOL/NL N; GREEN, checked fallback and restored environment |
| 8 | stream/env_tests.rs:203 | enabled_trap_falls_back | TOL/NL N; GREEN on macOS; Linux excludes this test |
| 9 | stream/env_tests.rs:242 | cold_replay_starts_from_the_block_entry_flags | TOL/NL N; GREEN, restore precedes checked replay |
| 10 | stream/env_tests.rs:288 | cold_replay_in_a_later_block_starts_from_that_block_entry_flags | TOL/NL N; GREEN, preserve accepted block flags, discard speculation |
| 11 | stream/sharpness_tests.rs:336 | t6_qualified_and_checked_environments_write_the_same_bits | TOL/NL N; GREEN, same-backend fast/checked |
| 12 | stream/sharpness_tests.rs:370 | t6_cold_replay_keeps_loudness_and_the_sharpness_rules | TOL/NL N; GREEN, replay/reset and unchanged output rules |
| 13 | stream/sharpness_tests.rs:401 | t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin | TOL/NL N; GREEN, sample sanitization precedes kernel |
| 14 | stream/sharpness_tests.rs:491 | t6_push_checks_run_first_in_order_and_change_nothing | TOL/NL N; GREEN, usage checks precede state changes |
| 15 | stream/sharpness_tests.rs:641 | t6_flush_checks_run_first_in_order_and_change_nothing | TOL/NL N; GREEN, same precondition order |
| 16 | stream/sharpness_tests.rs:807 | t7_sharpness_calls_leave_loudness_unchanged_through_faults | TOL/NL N; GREEN, same-backend scheduled faults |
| 17 | stream/sharpness_tests.rs:865 | t7b_only_sharpness_calls_compute_specific_loudness | TOL/NL N; GREEN, unchanged observation hooks |
| 18 | stream/sharpness_tests.rs:951 | t9_extreme_inputs_and_the_premises_of_the_overflow_bound | TOL/NL N; GREEN, selected-state checks and containment unchanged |
| 19 | stream/tests.rs:124 | order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | TOL/NL N; GREEN R3 |
| 20 | stream/tests.rs:245 | order4_downstream_restart_flush_and_due_ab | TOL/NL N; GREEN, new Simd hook branch preserves lane 0 |
| 21 | stream/tests.rs:536 | ac2_d1_catches_post_last_emission_tol_fault | TOL/NL N; GREEN, D1 validates all stored fields |
| 22 | stream/tests.rs:578 | ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame | TOL/NL N; GREEN, shared rollback/replay ordering |
| 23 | stream/tests.rs:622 | order5_stream_hooks_and_due_rule_c | TOL/NL N; GREEN, field/lane hooks preserved; invalid coordinates still panic before kernel work |
| 24 | stream/tests.rs:799 | order6_stream_d0_dispatch_due_flush_and_levels_dedup | TOL/NL N; GREEN, unchanged downstream D0/checked routing |
| 25 | stream/env_tests.rs:88 | flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | TOL/NL N; GREEN prediction, both twins use N under FZ |
| 26 | stream/env_tests.rs:131 | default_nan_caller_falls_back_with_unchanged_bits | TOL/NL N; GREEN prediction, finite signal uses same N operations with DN on/off |

The ten E1.13 tests also reach NEON for the first time. All use the hardware capability guard, not `neon_available()`, so disabled automatic dispatch does not skip them. Their bodies are unchanged; only the shared alias/cfg and module description changed. Each prediction below is supported by the reviewed NEON code and remains subject to ARM execution.

| Module | Exact test name | Why the ARM green prediction is credible |
|---|---|---|
| third_octave_levels::simd_kernel_tests | c5_cold_boundary_routes_fault_vector | Infinity in lane 0 fails the integer finite predicate; the cold lane scan returns `(0, NonFinite)`. |
| same | c5_cold_boundary_routes_nonnegative_flag | `-1` fails the sign-and-nonzero predicate; the forwarded nonnegative flag makes the scalar classifier return `(0, Negative)`. |
| same | c5_cold_boundary_preserves_vector_flag_and_complete_mxcsr | The wrapper and reference perform the same integer-first predicate and same ordered scalar scan, including signed NaNs and subnormals. The successful fast path has no floating arithmetic. Four rounding modes × four FZ/DN settings × 64 sticky combinations therefore have matching FPCR/FPSR predictions; actual status bits still require ARM. |
| same | c4_negative_smoother_is_checked_before_daz_overwrite | Entry validation reads the raw negative-subnormal bits of smoother 2 before any FZ arithmetic can overwrite them. It preserves the injected state and reason bit 2, while unchecked advance can erase the fault, matching the negative control. |
| same | c4_field_first_selection_is_not_lane_precedence | Shared `merge_fault` chooses lane 0 in a later smoother over lane 3 in z0; on a lane-0 tie it retains the earlier z0 NonFinite. `numeric_reason_mask` scans all fields and retains both reason bits. |
| same | lowest_lane_wins_across_all_persistent_fields | Validation scans z0/z1/smoothers and merges by lane, yielding lane 0 infinity or lane 1 negative despite an earlier lane 3 NaN. Reset clears every state vector. |
| same | normal_vector_updates_keep_all_lane_bits | Checked and unchecked paths use the identical eight mapped arithmetic sites, coefficients and lane order; checks do not rewrite valid state. Seven groups × 200 normal samples compare same-backend bits. |
| nonlinear_decay::simd_kernel_tests | c4_field_and_lane_ties_preserve_all_reasons | uo/u2 field mapping is unchanged; shared merge selects the lowest lane and retains uo on ties. The independent reason mask ORs both NonFinite and Negative. |
| same | lowest_lane_in_either_persistent_field_is_reported | u2 lane 0 Negative takes precedence over uo lane 3 NaN through the same merge helper. |
| same | vector_subnormal_interpolation_and_updates_preserve_bits | Checked/unchecked interpolation, six FMA sites and state writes match, including the 13-min-subnormal-to-zero case and four normal transitions. Entry/intermediate guards accept the valid sequence without state rewriting. |

Reverse review found no additional expected failures. All explicit true paths are accounted for by these sites, R7 and R13, the direct E1.13 kernels, or internals tests behind the still-failing NEON guard. The first two stream tests select `[false,use_avx2()||use_neon()]`, hence scalar twice on ARM; scalar counter tests explicitly pass false. There is no C-stage test comparing explicitly selected NEON stream TOL bitwise against scalar batch levels. Source search and call-flow review agree; auto-dispatched integration comparisons (`nl_zero_init`, `stream_contract`, `stream_sharpness`) remain scalar or fail their existing guard. Coordinate panics, slice lengths and the NL scalar tail were checked; no new reachable panic was found. This is a prediction requiring the later ARM workflow, not a claim of measured green tests.

## V6: AVX2/shared-helper diff classification

| File/hunk | Classification and assessment |
|---|---|
| third_octave_levels/avx2 imports | required imports for shared helper/shell |
| private merge_fault removal | (a), exact body equality independently asserted in `static-summary.json`; only visibility changed |
| added store4 | addendum §3, local `[f64;4]` plus the original unaligned store; no extra slice-length guard |
| third_octave_levels_avx2 shell | (c), same ceil decimation, allocation, zero-input early return, seven chunks of `4*n_time`, same group kernel; arithmetic body unchanged |
| nonlinear_decay/avx2 imports/rustdoc | necessary removal of moved dependencies; link now `super::nl_coeffs` |
| nl_loudness_avx2 and removed nl_group_avx2 | (c), shared `nl_groups_shell`; same length assertion before empty return, same coefficients, five full groups and one scalar tail, same per-group checks and process4 |
| added load4/write4 | addendum §3; original raw intrinsic wrapped with `[..4]` bound check. All stream callers use valid offsets in 21-lane arrays; output behavior preserved |
| batch_checked/avx2.rs | zero diff |
| simd_common.rs | (a) merge_fault and (c) TOL shell |
| nonlinear_decay/scalar.rs | (c) NL shell added; pre-existing scalar functions unchanged |

No category (b) extraction was used or required. No unclassified arithmetic/control-flow change was found in the three AVX2 files. PC-1 is authorized by addendum §3; PC-2 performance remains unmeasured and deferred to D. Hashes and differences establish observed x86 outputs, not unchanged machine code.

## V7: counters and safety annotation accounting

Only `stream/test_stream_hooks::record_simd_fast_block` broadens its architecture cfg. Its sole writer remains in the single SIMD block function. Batch TOL writers remain x86-only; batch NL calls the existing `NlHooks::on_unit/on_fast_frame/on_entry_fallback` via the shared `run_unit`, with `simd=true` for five groups and false for the tail. No lib test calls `set_force_scalar`; the only source definition is unchanged and comments/other test mentions do not execute it.

The mutation removes that one call and its attached `cfg(test)` in `tmp/mutation` only. See `mutation.diff`, `mutation-result.json` and `logs/mutation-lib.txt` for actual outcome, exit code and exact failing test names. The expected dead-code warning belongs only to the deliberately disconnected writer.

`safety-counts.json` covers all 22 changed files. Totals: unsafe blocks 101→129 (+28); SAFETY comments 43→87 (+44); unsafe functions 41→64 (+23); Safety docs 19→47 (+28); undocumented-unsafe expectations 7→5. Counts alone are not a pairing proof; source annotations were reviewed with their contracts.

| New/replaced NEON file | unsafe blocks / SAFETY | unsafe fn / Safety docs |
|---|---|---|
| third_octave_levels/neon.rs | 9 / 9 | 11 / 11 |
| nonlinear_decay/neon.rs | 7 / 7 | 13 / 13 |
| batch_checked/neon.rs | 9 / 9 | 1 / 1 |

Old-debt cleanup is separate: `stream/tol_stage.rs` blocks/comments 15/7→14/14 and functions/docs 4/0→4/4; `stream/nl_stage.rs` 8/0→9/9 and 1/0→1/1. Both file-header expectations were removed. Other changes: TOL AVX2 adds store4 (one documented block); NL AVX2 deletes nl_group_avx2 and adds two documented load/write blocks; batch nonlinear adds the documented adapter function/call. There are zero added lint `allow`/`expect` lines. The cross-target Clippy logs test the resulting configurations.

## Documentation corrections

- C1: IMPLEMENTATION-REPORT-C §5.2's TOL FMA explanation mixes source call sites and loop executions. Use 4+4=8 source call sites; each section body has three FMA sites, and the smoother loop one.
- C2: The same section's unqualified “AVX2 … NaN … no flag” should say **quiet NaN**. Signaling NaN can raise invalid. The brief itself makes the quiet-NaN distinction correctly; this wording does not alter the reviewed integer entry guard or prediction.

Both are report corrections, not blocking source defects. Inputs are intentionally unchanged.
