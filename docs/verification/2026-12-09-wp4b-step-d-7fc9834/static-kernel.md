# V4 / V5 / V8 independent static review — 7fc9834

Reviewer: delegated Astra. Baseline `6b4ff5d`; candidate `7fc9834772d546db5857fb873a4d004b2d08ce08`. Date: 2026-12-09 (Asia/Taipei). Scope: V4, V5 static wiring, V8. No cargo commands, benchmarks, restricted tests, data files, official ISO source, or ISO checker were executed/read by this reviewer. Source inspection used explicit paths and git grep/diff. The parent verifier owns actual build/test/public-API results and final integrated verdict.

**Result: V4 PASS; V5 static portion PASS; V8 PASS. No blocking finding. One report correction (C-S1), one already specified parking item (P-S1).** This is not ARM execution, coverage, CRAP, performance, or machine-code evidence.

## Inputs and procedure

Read `inputs/ASTRA-BRIEF-D.md`, BRIEF-D, relevant C/addendum carried-forward rules, plan proof method/index, and IMPLEMENTATION-REPORT-D sections 3–5, 7–9. The eight listed supporting input SHA-256 prefixes match the brief: 9e30927c, e868bbd6, 905ed444, 764d3ca0, e99199ad, 74710a87, ad9cd101, ef3e80a9. `repo/AGENTS.md` is absent; the verbatim AGENTS rules appended to the acceptance brief were applied. The attempted read of the absent file exited 1 and is recorded, not counted as a gate failure.

Metrics were independently generated with unchanged `repo/tools/fnmetrics.py --check --out ...` against `repo` and `tmp/base`, both exit 0. Both use rust-code-analysis's `cyclomatic.sum`; closures contribute to the enclosing function and appear as additional rows. `arch_check.code_lines` removes test items and comments lexically; it is the prescribed size measure, not total physical file length. Scripts set `PYTHONDONTWRITEBYTECODE=1` to avoid writing cache files in reviewed source.

Evidence files: `static-kernel-commands.jsonl`, `static-kernel-final-fnmetrics.log`, `static-kernel-base-fnmetrics.log`, complete `static-kernel-final-metrics.json` and `static-kernel-base-metrics.json`, `static-kernel-metrics-comparison.json`, `static-kernel-metrics-comparison.log`, and reproducible `static-kernel-metrics.py` (all under `tmp/`).

## V4: levels control flow and arithmetic

In the table below N means `soneflow/src/zwtv/batch_checked/neon.rs`, A means the unchanged `.../avx2.rs`.

| Segment | AVX2 evidence | NEON evidence | Independent assessment |
|---|---|---|---|
| Grouping and output layout | shared caller dispatches chunks of `4*n` | `levels.rs:311–328`, N:373–385 | `28*n` output divided into `4*n` chunks gives exactly seven groups, each four lane-major rows. No tail band. `shared.rs:27–29` returns on empty output before zero-size chunks; nonempty groups have exactly `4*n` entries. |
| Checked initialization / every input sample | A:22–25 | N:24–29 | Same `TolGroupState::new(group)` and one `advance_checked(sample)` per sample, fault map `(i, group*4+lane, reason)`. |
| Decimation, conversion, fault coordinates | A:26–37 | N:30–38 | Same sample modulo DEC_FACTOR, lane order 0..4, intensity_to_db, finite check, NonFinite coordinate and `out[lane*n+i/DEC_FACTOR]`. Only vector-to-array implementation differs. |
| Product fast initialization | A:68–75 | N:69–77 | Counter before initialization; same state, zero accumulator and four output row slices. |
| Product fast chunk | A:76–103 | N:78–104 | Identical chunk/row zip, split_first guard, advance first sample, four dB conversions in lane order, bitwise OR of four nonfinite masks, store four rows, then advance every tail sample. No arithmetic reassociation introduced by D. |
| Fast exit / cold replay | A:105–108; 53–56 | N:106–110; 54–57 | Same short-circuit nonfinite-sign test OR state validation, then replay. Counter, environment restore, and out-of-line checked call are ordered identically. |
| Entry environment capture | A:394–398 | N:388–391 | AVX2 captures MXCSR and filters it; NEON capture_unit_env reads and qualifies FPCR/FPSR. Both capture before hook-range collection and arithmetic. NEON qualification is inside the helper rather than an inline closure. |
| Entry path and counters | A:399–417 | N:392–414 | Qualified path records true then chooses hooks/ordinary fast; unqualified path records false then chooses hooks/ordinary checked. Same ordering. |
| Checked hooks | A:130–155 | N:133–157 | Consume all matching hooks before advancing each sample; same lane offset, executed-write count, hook index, fault mapping and emission. |
| Checked snapshot replay | A:162–196 | N:164–199 | Same carried state/start/phase/emission values, sample offset, fault mapping, output index and phase reset. NEON receives one snapshot struct and destructures it instead of eight separate arguments. |
| Cold snapshot replay | A:210–224 | N:213–216 | Same counter and restore before checked replay; only argument packaging and target-feature call syntax differ. |
| Cold reconstruction | A:238–242 | N:230–240 | Same counter, restore before fresh state construction, then checked replay from zero sample/phase/emission. NEON packages fresh state and three zeros in the snapshot. |
| Hook-delimited fast blocks | A:257–381 | N:255–369 | Every branch and failure propagation is paired below; no additional NEON branch. |

### Floating-point environment timing

`numeric_guard.rs:215–307` establishes UnitEnv as u32 MXCSR on x86 and `{fpcr,fpsr}` on aarch64. `capture_unit_env` (242–257) reads FPCR/FPSR once then applies the integer qualification predicate; `read_unit_env` (266–282) re-reads without requalification; `restore_unit_env` (297–306) writes FPSR then FPCR on ARM. AVX2 counterparts are `read_unit_mxcsr` (189–191), `is_mxcsr_qualified` (315–317), `restore_mxcsr` (336 onward). Architecture-specific qualification predicates are deliberately different but serve the same fast/checked decision.

Capture occurs at group entry in both versions before state construction. Hook block recapture is after the last injected hook and post-hook state copy (A:285–286, N:285–286), before speculative block arithmetic. The original entry environment is the identical unwrap_or fallback. Ordinary cold replay restores before checked state creation; snapshot cold replay restores before resumed arithmetic; reconstruction restores before `new`. Entry-due failure intentionally uses checked-from-snapshot directly, without restoring, on both architectures: no speculative block has run since the snapshot. No success-path restore is newly added. Out-of-line checked/cold functions are retained to preserve the restore-before-arithmetic boundary.

### Hook fast function: branch-by-branch comparison

Both functions have rust-code-analysis CC 18; this includes one ordinary map_or closure row and Result propagation. The following also compares guard assertions inside macros even where the analyzer does not count their internal syntax as normal control flow.

| Decision / propagation | A lines | N lines | Comparison |
|---|---:|---:|---|
| outer `while pos < signal.len()` | 265 | 264 | Identical |
| hook-entry `if h_idx < hooks.len() && hooks[h_idx].sample == pos` | 267 | 266 | Identical two predicates and short-circuit |
| consume matching hooks `while ... && ...` | 268 | 267 | Identical |
| next-hook or end selection `map_or(..., \|h\| h.sample)` | 289 | 289 | Identical closure CC 1 |
| block guard `assert!(end > pos && end <= signal.len())` | 290 | 290 | Identical; neither weakened |
| due-state `if due_tol` | 293 | 293 | Identical |
| entry-state invalid `validate_numeric().is_err()` | 294 | 295 | Identical |
| entry-replay guard `is_none_or(\|h\| h.sample >= end)` | 295–300 | 296–301 | Same predicate; panic label AVX2→NEON only |
| entry snapshot presence `.expect(...)` | 301 | 302 | Identical invariant; this is Option::expect, not a lint exemption |
| checked snapshot replay `?` | 302–313 | 303 | Same result propagation, then same pos/phase/emission reset, due=true, continue |
| iterate every sample in block | 328 | 318 | Identical |
| emit when work_phase == 0 | 330 | 321 | Identical |
| reset work_phase == DEC_FACTOR | 350 | 338 | Identical |
| final nonfinite accumulator `<0 \|\| validate_numeric().is_err()` | 355 | 344 | Identical short-circuit and validation timing |
| cold-replay interval assertion | 356–361 | 345–350 | Same predicate; panic label only differs |
| snapshot `if let Some(snap)` / reconstruction else | 362–372 | 351–359 | Same choice |
| snapshot cold replay `?` | 363–365 | 352 | Identical result propagation |
| reconstruction guard pos==0 | 367–370 | 354–357 | Identical invariant; panic label only differs |
| reconstruction cold replay `?` | 371 | 358 | Identical result propagation |
| failure/success continuation | 373–380 | 360–367 | Cold replay recalculates phase/emission from end and sets due=true; success retains work_phase/work_emission. Same state transitions. |

Common non-branch operations also match: initialize pos/phase/emission/h_idx=0, due=false; inject hooks with relative lane index; increment executed-write count per event; record_due immediately after marking due; copy exact post-hook state and indices; fast-block counter only after successful entry validation; output writes in lane-major order; restore in cold helpers only.

### Every new cfg(test) function and closure

| Function | NEON line | NEON CC / ploc | AVX2 line | AVX2 CC / ploc | Result |
|---|---:|---:|---:|---:|---|
| levels_checked_with_hooks | 125 | 9 / 32 | 122 | 9 / 35 | Equal CC; same branches |
| nested map_err closure | 145 | 1 / 1 | 140 | 1 / 1 | Equal |
| levels_checked_from_snapshot | 164 | 8 / 35 | 162 | 8 / 35 | Equal CC; struct packaging only |
| nested map_err closure | 181 | 1 / 1 | 175 | 1 / 1 | Equal |
| levels_cold_replay_from_snapshot | 205 | 1 / 13 | 202 | 1 / 24 | Equal CC |
| levels_cold_replay_reconstruct | 223 | 1 / 18 | 231 | 1 / 13 | Equal CC; four-field struct adds lines, no branch |
| levels_fast_with_hooks | 246 | 18 / 112 | 248 | 18 / 128 | Equal CC; full branch comparison above |
| nested map_or closure | 289 | 1 / 1 | 289 | 1 / 1 | Equal |

The snapshot type is not a function. Existing NEON NL test functions below the inserted levels section are unchanged. No new cfg(test) function exceeds its AVX2 counterpart. The five named functions plus three closure rows explain the +8 test rows in the complete metrics output.

### Shared arithmetic with stream / reference

D does not create another filter recurrence: N imports `third_octave_levels::TolGroupState` (14), which is re-exported from the target `simd_kernel` in `third_octave_levels/mod.rs:27–39`. On aarch64 this is C's NEON state. `third_octave_levels/neon.rs` changes only five cfg attributes in D; the state implementation, F64x4 and recurrence are untouched.

The ordinary batch path calls `new` once per group and `advance` exactly once per input sample. The checked path calls the same `advance_checked`. Stream uses the same `new` (stream/tol_stage.rs:349–367), `advance` (132–169), and `advance_checked` (393–430). Both use `intensity_to_db` on the emitted value in the same per-lane order. Stream's `store4` on ARM delegates to `F64x4::to_array` (third_octave_levels/neon.rs:524–529), exactly the array conversion used by batch; to_array stores lanes 0–1 then 2–3 into a four-element array (54–65). Batch group-major and stream sample-major scheduling interleave independent groups differently, but preserve each group's sample sequence, initial state, per-sample recurrence and emission phase. The offline reference kernel also uses the same state advance and emits on `i % DEC_FACTOR == 0` (536–552).

The fresh state's initial values and coefficients are constructed in the same function (342–374). The checked and unchecked C recurrence is not rewritten in D. Therefore the static premise for stream/batch bit equality is satisfied; actual ARM bit equality remains a CI/runtime claim and is not asserted as measured here.

### Safety, file placement, comments, and allowed differences

N's newly inserted section contains 15 unsafe blocks at lines 25, 28, 72, 85, 101, 107, 134, 144, 180, 235, 256, 280, 295, 320, 344. Each has an immediately associated SAFETY comment; all call the existing TolGroupState methods under the enclosing `#[target_feature(enable="neon")]`. Those methods' safety contract is CPU feature availability, met by the enclosing function. The new unsafe entry function `levels` (381) has `# Safety` at 378–379 and is called only through the guarded SIMD dispatch. Other newly added functions are safe target-feature functions; no new raw memory intrinsic or pointer arithmetic appears in the driver, and no arithmetic intrinsic is wrapped in redundant unsafe. `to_array`'s pre-existing two stores have valid initialized four-f64 backing storage.

The dispatch-created out slice has exactly four rows of n elements; group indices are 0..7. Checked indices are bounded by ceil(signal.len()/DEC_FACTOR); hook snapshots carry the same phase/emission indices as AVX2. All driver indexing is ordinary checked indexing, not unchecked loads/stores. New safety commentary does not rely on an unverified pointer-size promise.

N contains non-inline product functions (`#[inline(never)]` levels_checked, levels_cold_replay, levels_fast at 16/45/60), and a product entry point. Thus it is not the rejected inline-only standalone helper-file arrangement. No new file or arch_rules change is involved. This is the structural basis for being represented by ARM coverage; final LCOV/CRAP matching still requires CI and is not measured locally.

`batch_checked/mod.rs:1–2` now describes both architectures for all stages. N:1–7 describes levels and nonlinear kernels and the UnitEnv interface, removing the stale scalar-only claim.

Differences beyond names are all justified: NEON target-feature signatures; safe target-feature helper calls instead of unsafe AVX2 helper calls; F64x4::to_array instead of _mm256_storeu_pd; UnitEnv capture/restore instead of MXCSR primitives; whole-snapshot parameter packing and its destructuring; SAFETY/documentation additions; NEON panic labels. Snapshot packing avoids copying the AVX2 `allow(clippy::too_many_arguments)`. No new algorithm, branch, weakened guard, counter displacement, arithmetic ordering change, or lint exemption was found.

## V5: dispatch wiring and x86 semantic preservation

### Complete baseline automatic-backend grep

`git grep -n 'use_avx2()' 6b4ff5d -- soneflow/src` yields the seven automatic-backend call sites below, plus the definition and test uses. Final grep confirms each of the seven now uses use_simd. No additional product automatic site was missed.

| Baseline site | Final site | Role / final result |
|---|---|---|
| batch_checked/levels.rs:361 | :366 | levels automatic entry → use_simd |
| batch_checked/nonlinear.rs:248 | :248 | nonlinear automatic entry → use_simd |
| batch_checked/nonlinear.rs:259 | :259 | validated-core automatic entry → use_simd |
| nonlinear_decay/mod.rs:49 | :44 | internals/test nl_loudness_with → use_simd and cfg function alias |
| stream/mod.rs:137 | :137 | ZwtvStream::new → use_simd |
| stream/reference.rs:17 | :17 | reference chooses same SIMD family → use_simd |
| third_octave_levels/mod.rs:69 | :66 | with_mode automatic entry → use_simd |

`simd/mod.rs:76–89` declares `pub(crate) fn use_simd()`, not public API. Exclusive cfg branches return use_avx2 on x86_64, use_neon on aarch64, and false elsewhere. `use_neon` remains `neon_available() && !FORCE_SCALAR.load(Relaxed)` at 68–69. Thus force-scalar behavior is preserved. D-final neon_available at 33–42 detects NEON on aarch64 and remains false elsewhere. The diff leaves avx2_available, use_avx2, set_force_scalar, atomic ordering and use_neon bodies unchanged.

### Single branches and alias reachability

`levels_with_backend` (levels.rs:304–363) has one SIMD branch guarded by any(x86_64,aarch64); module imports at 4–7 map simd_kernel to AVX2 or NEON. Unsupported architectures explicitly ignore use_simd and continue through scalar dispatch. The scalar branch is unchanged. CC/ploc stays 11/58.

`third_octave_levels/mod.rs:22–32` supplies private cfg aliases to the two whole-filter functions; the single branch at 55–59 uses that alias. `nonlinear_decay/mod.rs:23–30` supplies matching nl_loudness aliases; its single branch at 43–47 uses use_simd. Both have any(test,internals) consumers. The TOL public AVX2 re-export narrows from any(test,internals) to internals; default unit tests now use the private alias and require no unused public import. Internals export remains. NL's AVX2 public re-export retains any(test,internals) because the AVX2-specific unit test uses it.

The five TOL NEON and four nonlinear NEON cfg changes exactly supply the now-present test/internals callers. Shared `tol_levels_shell` and scalar `nl_groups_shell` adopt all(any(x86_64,aarch64),any(test,internals)); the x86 truth value is identical to its previous expression. `stream/reference.rs:15–35` reads use_simd once, passes it to the TOL reference and NlStage::new, retaining common backend selection across stages and stream/batch. No new warning exemption is present; actual warning-free configuration evidence belongs to the parent's clippy/check matrix.

### Test call sites and unchanged assertions

Six replacements in stream/containment_tests.rs change only the backend enumeration `[false,use_avx2()]` to `[false,use_simd()]`. On ARM this now exercises scalar plus NEON; on x86 it is the same pair as before.

| Line | Test purpose | Assertions retained by exact source diff |
|---:|---|---|
| 5 | pending_fault_placeholder_covers_all_sample_phases_and_both_apis | 96 fault positions; chunk and legacy/quality API agreement; zero fault placeholders; recovery conversion; both fault and recovery observed |
| 42 | same_transaction_all_observed_reasons_and_stages_are_unioned_once | incident=1, reason union 1|2|4, stage union, first coordinate, quality/summary agreement |
| 65 | poisoned_held_nl_and_dormant_tw_are_visible_on_flush | Same stage/band/field and invalid-value matrix; one frame, zero fallback, incident, first-stage and healthy state checks |
| 165 | finite_overflow_has_numeric_quality_without_input_sanitation_flag | Same finite-overflow input, incident/stage/sample coordinate, finite outputs, no input-sanitation flag, fallback and frame index assertions |
| 193 | fault_trace_is_chunk_invariant_and_recovers_without_ack | Exact trace equality across six chunk sizes, incident lower bound, recovery cleared, final healthy quality, history flag |
| 208 | sanitized_input_bits_match_explicit_zero_and_never_start_numeric_recovery | Same invalid-input positions and values, no incident/quality fault, bitwise comparison with explicitly zeroed input |

Two AVX2-specific uses remain correctly unchanged: batch_checked/tests.rs:72–84 directly compares avx2::nonlinear product/hooked outputs behind cfg(x86_64) plus use_avx2; nonlinear_decay/mod.rs:141–165 compares scalar with nl_loudness_avx2 behind the same architecture/feature guard. Neither should be generalized. stream/tests.rs:21,41 already uses use_avx2() || use_neon(), which is equivalent to use_simd across the supported/other architectures; unchanged. There is no assertion removal, tolerance change, extra skip, or new feature gate in this diff.

### Every changed shared file: x86 reasoning

| File | Diff segments and why x86 behavior is unchanged |
|---|---|
| batch_checked/levels.rs | Header only; AVX2 import renamed to simd_kernel; widened cfg remains true on x86 and its ignore branch remains false; alias still calls exact same AVX2 levels with same args; automatic wrapper use_simd resolves to unchanged use_avx2; SAFETY comment only otherwise. |
| batch_checked/nonlinear.rs | Exactly two calls swap use_avx2 for the x86-equivalent use_simd; no kernel, initialization, validation or dispatch changes. |
| batch_checked/mod.rs | Header comment only. |
| batch_checked/test_counters.rs | Three cfg expressions add aarch64; all remain true on x86; function bodies and thread-local counter writes unchanged. |
| simd/mod.rs | New private dispatcher returns old use_avx2 on x86. neon_available non-ARM branch is still false. AVX2 detection, force scalar and use_* bodies unchanged; documentation reflects added ARM capability. |
| third_octave_levels/mod.rs | Private alias points to same AVX2 function; one widened branch still calls it; automatic flag equivalent. Internals public export preserved; unit-test import is private to avoid unused import. Removed expect and added SAFETY do not change execution. |
| nonlinear_decay/mod.rs | Same AVX2 function via alias, same use_avx2 decision via use_simd; removal of an enclosing block changes no control flow. Public AVX2 test export retained. Test SAFETY comment and expect removal only. |
| nonlinear_decay/scalar.rs | Boolean cfg rewrite has same truth value on x86: any(test,internals). Function body unchanged. |
| simd_common.rs | Same cfg equivalence; body unchanged. |
| stream/mod.rs | Constructor calls with_backend with unchanged x86 boolean. |
| stream/reference.rs | Same x86 boolean passed to TOL and NL; arithmetic/control flow unchanged. |
| stream/containment_tests.rs | Six backend-list substitutions only; x86 lists and all assertions unchanged. |
| Three NEON files | Architecture gated out on x86; two underlying kernels only widen internal cfg, batch file adds ARM levels. No x86 source path enabled. |

The three AVX2 kernel files have no diff in this scope. The two removed undocumented-unsafe expects are old file-level exemptions. The three new comments cover existing unsafe calls: TOL branch guarded by supported simd, NL branch guarded by use_simd, and AVX2-specific test guarded by use_avx2. These annotations match the called functions' CPU-feature contracts. Static semantic preservation is established; the parent supplies numerical/test validation. No machine-code invariance claim is made.

## V8: independently measured metrics

Both full fnmetrics checks returned 0, with no product function above CC 15 or ploc 80. Complete repository: baseline 1429 rows / 707 product / 722 test; candidate 1443 / 713 / 730. Increase is 6 product rows (5 named functions plus 1 closure) and 8 test rows (5 named functions plus 3 closures).

| New product function | Candidate line | CC | ploc |
|---|---:|---:|---:|
| batch_checked/neon.rs::levels_checked | 18 | 7 | 23 |
| its map_err closure | 29 | 1 | 1 |
| batch_checked/neon.rs::levels_cold_replay | 47 | 1 | 12 |
| batch_checked/neon.rs::levels_fast | 62 | 6 | 46 |
| batch_checked/neon.rs::levels | 381 | 4 | 36 |
| simd/mod.rs::use_simd | 76 | 1 | 14 |

New product maximum **CC 7 / ploc 46**. AVX2 levels entry is CC5/ploc33 while NEON is CC4/ploc36: qualification closure is in capture_unit_env instead of being nested in the entry; the functional decision remains the same.

| Specified / affected function | Baseline CC / ploc | Candidate CC / ploc |
|---|---:|---:|
| levels_with_backend | 11 / 58 | 11 / 58 |
| nonlinear_with_backend | 10 / 72 | 10 / 72 |
| tol_stage::advance_sample_checked | 14 / 38 | 14 / 38 |
| third_octave_levels_with_mode_and_backend | 2 / 13 | 2 / 13 |
| nl_loudness_with | 2 / 9 | 2 / 7 |
| neon_available | 1 / 3 | 1 / 10 |

Every changed file's measured non-test code lines and product function rows exactly match IMPLEMENTATION-REPORT-D §9.7. No new file exists. Maximum changed-file code lines is 347, below 550.

| File under soneflow/src/ | Non-test lines before → after | Product function rows before → after |
|---|---:|---:|
| simd/mod.rs | 28 → 50 | 5 → 6 |
| zwtv/batch_checked/levels.rs | 98 → 100 | 10 → 10 |
| zwtv/batch_checked/mod.rs | 15 → 15 | 0 → 0 |
| zwtv/batch_checked/neon.rs | 149 → 249 | 15 → 20 |
| zwtv/batch_checked/nonlinear.rs | 213 → 213 | 21 → 21 |
| zwtv/batch_checked/test_counters.rs | 266 → 266 | 0 → 0 |
| zwtv/nonlinear_decay/mod.rs | 48 → 43 | 3 → 3 |
| zwtv/nonlinear_decay/neon.rs | 244 → 244 | 22 → 22 |
| zwtv/nonlinear_decay/scalar.rs | 197 → 197 | 18 → 18 |
| zwtv/simd_common.rs | 32 → 32 | 4 → 4 |
| zwtv/stream/containment_tests.rs | 24 → 24 | 0 → 0 |
| zwtv/stream/mod.rs | 289 → 289 | 23 → 23 |
| zwtv/stream/reference.rs | 36 → 36 | 4 → 4 |
| zwtv/third_octave_levels/mod.rs | 59 → 55 | 3 → 3 |
| zwtv/third_octave_levels/neon.rs | 347 → 347 | 35 → 35 |

The lexical code-lines helper is not a module-context classifier: e.g. test_counters and containment files can show residual code lines while fnmetrics correctly marks all their function rows as test. The requested method and the implementation report use the same definition; this is not a contradictory function-count finding.

## Findings and limits

- **C-S1 — report correction only:** IMPLEMENTATION-REPORT-D §3.1 says the new BatchTolNeonSnapshot has no AVX2 counterpart (AVX2 uses eight arguments). `batch_checked/avx2.rs:111–117` already defines BatchTolAvx2Snapshot with the same four fields. The real difference is that AVX2 expands the snapshot into eight arguments for levels_checked_from_snapshot while NEON passes/destructures it whole. Code behavior and acceptance outcome are unaffected. Suggested corrected cell: `BatchTolAvx2Snapshot (avx2.rs:111–117); checked replay currently expands its fields into eight arguments`.
- **P-S1 — pre-existing parking item from brief:** arch_rules.toml:139–144 claims cfg(test) functions in product files contribute to cc_max=17, but arch_check.py:292–293 skips TestClassifier.is_test before cc_max at 307–308. Both twins measure CC18 under fnmetrics; equality is the acceptance criterion, so this mismatch is not a D blocker. No tool/rule change or expanded matrix was made.
- No new V4/V5/V8 blocker found. No actual ARM run, merged coverage, CRAP values, or performance results are supplied by this static review. Existing documentation may not be used as runtime evidence.
