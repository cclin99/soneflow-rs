# WP4a independent acceptance — FAIL

2026-12-03 (Asia/Taipei). Independent verifier: GPT-6 Astra. Candidate `6d80036dd8ae852b17406bb1c95a436f898abb81`; baseline `48782cd22088a92f9211130e4a7af35ec24a9fe4`. The fixed scope is BRIEF V1–V4/U. No thresholds, tests, or product code changed; no push or CI trigger.

| Condition | Decision | Reason |
|---|---|---|
| V1 ARM fast path and invariant output | FAIL | B1: default-environment stream lacks the specified same-test bitwise comparison plus fast-path counters. No numerical error observed. |
| V2 x86 unchanged | FAIL | B2: single-thread batch AVX2 paired upper bound 1.480570 ms exceeds 0.897453 ms; other three groups PASS. Correctness/API checks pass. |
| V3 ARM faster | PASS | Both groups on both runners have upper bounds below zero; T = 190.741057 ms. |
| V4 gates and documentation | PASS | Required local gates, seven CI architecture gates, contracts 111/111 pass; corrections below. |
| U | Pending user execution | Not a failure. Restricted materials were not processed or tested. |

## Blockers (2)

**B1 — Required acceptance-test evidence gap.** T2/order3 at `soneflow/src/zwtv/stream/tests.rs:73` asserts spec_blocks=3, swaps=3, cold_replays=0 and env_fallbacks=0 for normal input, plus internal coefficients/state. It does not compare output bits against a checked reference. T4 at `stream/env_tests.rs:117` compares default-reference and DN-fallback frames (including `to_bits`), but asserts counters only for the DN run, not that the reference ran fast. Combining the two supports the present implementation but does not meet BRIEF §3.1.3's explicit same-test requirement. Row 6 FZ=1 T3 is complete; its default FZ=0 case lacks that evidence, so V1 is not satisfied. This is not a claim of erroneous output. No test was patched.

**B2 — Fixed x86 performance gate failed.** For `zwtv_10s_t1/avx2/480000`, old/new means are 89.745305/90.547931 ms; dbar=0.802626 ms, s_d=2.185551 ms, SE=0.399025 ms, 1.699 SE=0.677944 ms, upper=1.480570 ms, limit=0.897453 ms. The upper exceeds the limit while the noise term does not; the preregistered decision order therefore yields FAIL, not undetermined. All 30 rounds remain. No exclusion, rerun, threshold change, cause investigation, or code change.

## Corrections, parking lot, and limits

- C1: all four FFI jobs succeeded, but header regeneration/diff ran only on ubuntu-latest; the other three header steps were conditionally skipped. Tracked headers are unchanged against baseline, supporting the V2 header contract. Do not claim four regeneration runs.
- C2: both READMEs still say ARM speed has not been measured, which is stale once this delivery exists; preserving the historical 0.3.0 table is correct. Shared `batch_checked/nonlinear.rs:121`, `temporal.rs:114`, and `numeric_guard`'s `is_nonnegative_bounded` documentation retain MXCSR-specific wording. These are wording corrections.
- C3: T5 (`stream/env_tests.rs:137`) asserts directed-rounding fallback and environment restoration, not output equality to default RN. BRIEF expressly exempts T10, so row 8 cannot be marked an unconditional complete bitwise pass. Directed rounding may legitimately change results; the T10 decision is reasonable. T5 supports V1's fallback-and-compute condition. This textual/evidence mismatch is a correction, not an invented product contract requiring non-RN=RN.
- Parking lot: real FEAT_AFP hardware, individual mask-bit and replay-callsite deletion mutants, and performance attribution. None expanded this round or caused product edits.
- ARM facts rely on supplied raw CI/artifacts. Local disassembly is a cross-built rlib, not the runner's executed binary. Artifact counts are complete and CSV declares alternation, consistent with workflow control flow; extraction reset mtimes and complete benchmark-run workflow logs were not supplied. Actual per-round execution order cannot independently be established from timing evidence.
- Before local measurement no cargo/rustc/rustdoc/clippy/bench work remained. Existing Claude/Codex processes remained present; short CPU samples were near idle and the parent agent confirmed it stopped local work. Continuous inactivity of every existing agent and user cannot be guaranteed. No rounds were cancelled or selectively discarded on that basis.
- Local Rust 1.99.1/LLVM 23.1.1 differs from ARM runner Rust 1.100.1/LLVM 23.1.5. Each comparison is old/new on the same machine/toolchain; hashes and speed are not compared across platforms.

## Source and qualification

The isolated clone has no remote, was clean before and after, and lacks data/private. Snapshots, build and temporary directories stayed within the acceptance root; Cargo ran offline. Original BRIEF/prereg/plan hashes are in `source-review/input-hashes.json`. The 30-file scope, bounded diffs and zero-diff commands are retained. Implementer reports were claims to check, not outcome evidence.

Independently summing bits {22,23,8,9,10,11,12,15,25,1,0,2} gives `0x02C09F07`; FZ24, FZ16 bit19 and AHP26 are excluded. ARM `unit_qualified` reads FPCR only; `capture_unit_env` reads FPCR+FPSR and returns Some only when qualified; `read_unit_env` reads both without requalification; `restore_unit_env` writes FPSR then FPCR. Writes do not use nomem/preserves_flags; replay is out of line. Unsafe restoration requires a previously usable thread environment; enabled traps remain the caller's responsibility. Reads do not modify the environment. T1 tests each bit as pure integers, not on real AFP hardware.

All product call sites are in `commands/call-sites.log`; manual review (paths below relative to soneflow/src):

| Call site | Operation and execution unit |
|---|---|
| `zwtv/stream/mod.rs:305` push_impl | Capture once within DenormalGuard if creation was RN; None runs checked, Some enters the shared speculative controller. |
| `zwtv/stream/fast.rs:45` push_speculative | Later blocks reread the environment for replay without requalification. |
| `zwtv/stream/fast.rs:207` push_cold_replay_with_env_restore | Restore before checked work; test recording lies between them. |
| `zwtv/batch_checked/levels.rs:328` scalar band closure | Capture once per worker band, select fast/checked. |
| `zwtv/batch_checked/levels.rs:41` levels_scalar_cold_replay | Restore then checked; other hits at 152/175/218 are cfg(test). |
| `zwtv/batch_checked/nonlinear.rs:122` nl_band | Qualify each worker band once; line152 qualifies caller before coefficients. |
| `zwtv/batch_checked/temporal.rs:115` temporal_with_backend | Qualify each temporal unit before coefficient/state arithmetic. |
| `zwtv/slopes.rs:38` fold closure | Qualify once per frame task. |
| `zwtv/batch_checked/avx2.rs:592` | x86-only, former MXCSR check renamed. |
| `batch_checked/shared.rs` | Re-export, not an additional runtime check. |

A's x86 refactor was reviewed through cfg branches, before/after moved-file diffs, UnitEnv aliases and actual control flow: names/cfg/movement only. Changing fast's unwrap_or(0) to unwrap_or(previous) cannot affect x86 because read always returns Some. C's product branches change only aarch64; the FPCR predicate is cfg(test) on x86. Both AVX2 kernels have zero diff; batch AVX2 has only the import and call rename, recorded in avx2-rules.diff.

Both x86 feature configurations preserve all 143 old lib names within 151 new names. Counts of assert macros did not decrease in 19 affected existing tests; manual comparison of expressions and expected values supplements counts, which alone could miss weakened expectations. FpEnv x86 constants DEFAULT=0x1f80, FLUSH=0x9fc0, unqualified=0x9f80/0x1fc0, RD/RU/RZ=0x3f80/0x5f80/0x7f80, trap=0x1b80 and invalid/underflow flags match the old values; the helper's own test passes.

## Tests, CI, and replay

Candidate CI 46989091493 has 17 successful jobs, 138/138 lib tests on each ARM runner and 151/151 on each x86 runner. The appendix identifies every T test's actual ok log line and actual integration counts. macOS T6 cannot early-return: trap_enabled must succeed; T10 also executes its trap branch. Linux T6 verifies ignored trap-enable writes and is not represented as actual enabled-trap execution.

Linux ARM test and coverage-aarch64 both report `hash gate: asserted ["scalar", "scalar mosqito_tail"]`. Linux x86 test/arch and this Windows host assert all four scalar/scalar mosqito_tail/avx2/avx2 mosqito_tail groups. Each Linux Python job has the two required PASSED tests plus stdout explicitly asserting on its Linux architecture; see python-assertions.json. These are not dumps. Frozen hash_gate.rs and test_smoke.py values have zero diff from baseline. Windows CI/macOS dumps are not frozen-hash evidence.

A run 46925639287 has 17 successful jobs, 118 ARM lib tests each and actual Linux hash assertions. B run 46979582409 has 125 passed/12 failed on each ARM: all names and source assertion locations match preregistered report B, not compilation failures. Expected-green ac2/ac3/batch order5/T4/T5/platform T6/environment-helper tests are green. T1 is also red on x86, consistent with the explicit four-platform-red table precedence; B x86 was not all green. Every B failure is listed below.

T3/T11 use a DN checked twin on finite input with the same FZ/rounding; DN changes only NaN handling and these inputs produce no NaN, making the reference isolation reasonable. T10 asserts default fast counts and DN/trap checked counts plus per-stage bits within one test, supplying default batch evidence. T2 lacks the stream counterpart (B1). T7 records after restore and before checked arithmetic, comparing known entry.status. T7b's later block preserves caller flags plus the preceding normal block's inexact, excludes the current speculative overflow, and asserts two speculative blocks/one replay; it catches read_unit_env=None.

All actually executed required local tests pass. py_contract_dump and stream_contract each retain one ignored test, not counted as passed. Full counts/exit codes/tails are below and in commands. REQUIRE_AVX2=1; HASH_GATE_DUMP_ONLY unset. Local contracts used only this round's allowed Rust inventory: 64/111, exit1, lacking FFI/pytest/ARM-only inventory. This is not a product failure or a reproduction of the implementer's broader 85/111. CI is 111/111. CI semver compares against the nearest prior v0.3.0 tag and reports no semver update required; it was not independently rerun against 48782cd.

## Preregistered 12 cells

| # | Decision / evidence type | Evidence |
|---|---|---|
| 1 | PASS, asserted | Local hash-gate exit0, four asserted groups. |
| 2 | PASS, asserted | A/candidate Linux x86 test and arch raw logs. |
| 3 | PASS, asserted | A/candidate ARM test and coverage, two asserted groups, frozen values unchanged. |
| 4 | Undetermined by design; not a failure | Windows CI/macOS dumps are not assertion evidence. |
| 5 | PASS, asserted | Both Linux Python named PASSED tests and asserted stdout. |
| 6 | FAIL, required assertions incomplete | FZ=1 T3 passes; default FZ=0 lacks same-test counters+bits (B1). |
| 7 | PASS, asserted | T9 counts/UFC; T10 default and T11 FZ=1 four-stage bits+counts. |
| 8 | Literal all-bits claim undetermined; fallback PASS | T4/T6 DN/trap bits; T5 lacks non-RN bits; T10 exception reasonable (C3). |
| 9 | PASS, asserted | stream_contract, fp_environment, T3/T7/T7b/T9 environment/UFC assertions. |
| 10 | PASS, asserted | Allowed CI test lists and actual ffi/py execution; prohibited data tests not used. |
| 11 | PASS, subset and assertion review | Both local feature sets 143 subset151 plus expected-value source review. |
| 12 | Pending user | U, neither executed nor evaluated. |

## Performance and instruction order

x86 ran one registered batch of 30 foreground rounds, odd old→new/even new→old, 60 successful processes and 240 original estimates. Start/end and method are in performance/x86/method.md. Formula is exactly preregistered: each round median.point_estimate, d=new-old, sample SD denominator29, SE=s_d/sqrt30, upper=dbar+1.699SE. Full distributions and limits follow; B2 fails.

ARM was recomputed directly from 120 new/estimates.json files in each of four artifacts across two batches, before consulting CSV/summary. Subsequent CSV values match exactly; published-summary floating differences are at most about 6e-8 ns. Candidate macOS M1 Virtual (3 CPUs, 7 GiB, 15.8.2) and Ubuntu Neoverse-N2 (4 CPUs) pass both groups. T=190.741057 ms, 119.258943 ms below310; the user decides whether WP3 precedes WP4b. The earlier candidate batch also passes but is excluded from this decision.

Workflow old/new use separate archives/one build each with identical default features/locked/RAYON=1; direct binaries run between rounds without rebuilding. Inputs pass through env and validation. Alternation reduces order bias but cannot remove runner load, thermal or virtualization effects; the fixed odd-old-first order is not randomized. Timing-evidence limits are stated above.

All four local release-rlib observations conform: both replay functions write FPSR then FPCR before checked work; push_impl reads before fast calls; normal guard restoration is followed only by epilogue loads/return; nonlinear/temporal/slopes read FPCR before environment-sensitive arithmetic. Full symbols, offsets and control-flow interpretation are in disassembly/review.md. Only excerpts, not the full dump, are delivered.

## Mutation and gates

Each platform's run1 has 9 caught/1 missed/2 unviable/0 timeout; run2 has 10 caught/0 missed/2 unviable/0 timeout. Every mutant is listed in mutants/results.json. All eight unviable diagnostics are E0277: UnitEnv lacks Default, a valid explanation. The initial read_unit_env=None miss exposed later-block replay sticky-flag test coverage. Current arithmetic does not read flags and the outer guard still restores public state, so output is unaffected; it is still not an equivalent mutant. E's T7b catches it in run2.

Constant-true/false predicates, &→|/^, ==→!= and restore→() are caught. Individual mask-bit deletions were not generated and must not be claimed. Emptying the whole restore tests the restoration mechanism, not independent deletion of every call site. Call-site review, T7/T7b, batch UFC and disassembly complement this scope; finer mutation coverage remains a limitation without expanding the main line.

Local fmt, four fresh-target clippy variants (x86/cross ARM × default/internals), two rustdoc -D warnings variants, API266 lines, arch --skip-crap, module_graph, fnmetrics, doc_pairs and docs path check all exit0. Cross clippy is not ARM execution. Maximum zwtv product code_lines=427≤550; push_block ploc75/CC7, levels_with_backend ploc58/CC11. arch_rules only renames a comment; no relaxed limits. Apparent added allow(too_many_arguments) is a moved pre-existing attribute, not a new exemption; an old expect is removed.

CI arch downloads lcov-aarch64 and merges it with x86; cycles/layers/unruled/unsupported/crap/size/forbid all PASS. All 13 allowed-unmatched files are test-only (ci-executed-tests architecture-detail lists every file); numeric_guard.rs, stream/fast.rs and batch_checked/levels.rs are not exempt. Highest CRAP:20.0 product_model,13.0 run_unit,12.0 TolKernel::advance_sample_checked,11.2 FrameEmitter::emit. All four platforms' fmt/clippy/doc steps succeed. Current bilingual README/ROADMAP fast-path statements were updated equivalently. Both README 0.3.0 sections and CHANGELOG from0.3.0 onward are byte-identical git blobs; hashes are in historical-doc-sections.json.

## Pending user execution (U)

Run only by the user in a complete candidate checkout with lawfully available materials. These commands were not executed and no data/output was inspected. First three run from the soneflow crate; last two from repository root.

```text
cargo test --locked --offline --test annexb
cargo test --locked --offline --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
cargo test --locked --offline --test annexb_validator -- csv_
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

## Delivery integrity

Delivery contains text, JSON, CSV, diffs, Python procedures and assembly excerpts; no binaries, ZIPs, complete Criterion directories or input copies. Original estimates remain byte-identical; original input/archive/binary hashes retain their original meaning. MANIFEST hashes post-redaction delivery files excluding itself. .gitattributes contains `* -text`. Both redaction passes and manual review are recorded in delivery-audit.md. Command environment and failed exploratory reads are documented in the command audit; local contracts exit1 is retained.

## Evidence tables / 證據表

All performance values below are ms; all means use 30 per-round Criterion medians. / 以下效能值均為 ms，平均值取自 30 輪各輪 Criterion 中位數。

### x86 — independent 30 rounds / 獨立 30 輪

| Group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 181.577073 | 1.757144 | 181.359246 | 177.639900 | 186.512763 | 181.582522 | 2.387349 | 181.281724 | 175.837322 | 187.924342 |
| zwtv_10s_t1/avx2/480000 | 89.745305 | 1.080269 | 89.881365 | 87.334262 | 93.028269 | 90.547931 | 2.102155 | 90.181689 | 85.860515 | 96.135817 |
| stream_push_10s_480chunk/scalar | 173.300366 | 2.582251 | 172.702131 | 171.499028 | 186.559781 | 173.590873 | 1.527113 | 173.154955 | 171.465685 | 177.806010 |
| stream_push_10s_480chunk/avx2 | 73.787016 | 0.469576 | 73.726482 | 73.229025 | 75.562915 | 74.044461 | 0.581583 | 73.843325 | 73.427150 | 76.142867 |

| Group | dbar | s_d | SE | 1.699 SE | upper | old mean 1% | Result |
|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 0.005450 | 2.564844 | 0.468274 | 0.795598 | 0.801048 | 1.815771 | PASS |
| zwtv_10s_t1/avx2/480000 | 0.802626 | 2.185551 | 0.399025 | 0.677944 | 1.480570 | 0.897453 | FAIL |
| stream_push_10s_480chunk/scalar | 0.290507 | 2.773298 | 0.506333 | 0.860259 | 1.150767 | 1.733004 | PASS |
| stream_push_10s_480chunk/avx2 | 0.257445 | 0.641637 | 0.117146 | 0.199032 | 0.456477 | 0.737870 | PASS |

### ARM — independent raw-estimate recomputation / 原始 estimates 獨立重算

### batch2-6d80036 — decision batch / 判定批次

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | 418.997822 | 49.001917 | 398.039651 | 363.921552 | 548.143198 | 190.741057 | 23.076311 | 181.915072 | 165.808967 | 243.527049 |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | 306.035135 | 35.308026 | 293.570226 | 272.595854 | 397.409875 | 213.180465 | 16.779659 | 209.859059 | 191.822779 | 257.221299 |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | 382.420147 | 1.263720 | 382.337841 | 380.423386 | 384.763587 | 205.449972 | 0.061782 | 205.445706 | 205.332072 | 205.576320 |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | 298.286417 | 1.820067 | 298.350352 | 295.121261 | 302.728422 | 203.603167 | 0.293659 | 203.635658 | 202.768310 | 204.062163 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | -228.256765 | 39.165234 | 7.150561 | -216.107962 | PASS |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | -92.854670 | 28.189222 | 5.146624 | -84.110555 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | -176.970175 | 1.288538 | 0.235254 | -176.570479 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | -94.683250 | 1.895746 | 0.346114 | -94.095202 | PASS |

### batch1-6ad23c9 — excluded from decision / 不進判定

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | 394.050899 | 50.596158 | 382.767922 | 344.563094 | 558.298698 | 185.330230 | 21.898332 | 178.167441 | 162.960110 | 235.425308 |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | 294.619874 | 38.874187 | 284.223156 | 259.518757 | 431.170687 | 206.981822 | 16.106946 | 203.673773 | 186.719047 | 242.485201 |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | 383.304703 | 1.740101 | 383.076848 | 380.387173 | 386.765745 | 205.497628 | 0.116739 | 205.472724 | 205.320122 | 205.880552 |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | 298.760001 | 1.959118 | 298.541061 | 296.222922 | 304.915237 | 203.907156 | 0.312975 | 203.969412 | 203.077142 | 204.563597 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | -208.720669 | 40.341183 | 7.365259 | -196.207094 | PASS |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | -87.638052 | 31.543400 | 5.759011 | -77.853493 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | -177.807074 | 1.736467 | 0.317034 | -177.268433 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | -94.852845 | 1.945693 | 0.355233 | -94.249304 | PASS |

### Candidate CI jobs / 候選 CI 工作

| Job | Result |
|---|---|
| tools | success |
| coverage-aarch64 | success |
| py (windows-latest) | success |
| test (windows-latest) | success |
| ffi (ubuntu-latest) | success |
| ffi (ubuntu-24.04-arm) | success |
| test (ubuntu-24.04-arm) | success |
| py (macos-15) | success |
| semver | success |
| test (ubuntu-latest) | success |
| py (ubuntu-latest) | success |
| ffi (macos-15) | success |
| test (macos-15) | success |
| ffi (windows-latest) | success |
| py (ubuntu-24.04-arm) | success |
| arch | success |
| contracts | success |

### T1–T11 and T7b: actual candidate execution / 實際執行

Raw log: `inputs/ci/run-46989091493.log`. Platform-specific T6 uses different tests; no zero-test result is accepted.

| ID | Full test name | Linux ARM log line (ok) | macOS log line (ok) |
|---|---|---|---|
| T1 | numeric_guard::tests::fpcr_qualification_predicate_truth_table | 5353 | 9937 |
| T2 | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | 5419 | 10002 |
| T3 | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | 5413 | 9997 |
| T4 | zwtv::stream::env_tests::default_nan_caller_falls_back_with_unchanged_bits | 5411 | 9994 |
| T5 | zwtv::stream::env_tests::directed_rounding_at_call_or_creation_falls_back | 5412 | 9995 |
| T6 | zwtv::stream::env_tests::enabled_trap_falls_back | not compiled on this platform | 9996 |
| T6 | zwtv::stream::env_tests::trap_enable_bit_is_not_writable | 5414 | not compiled on this platform |
| T7 | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | 5410 | 9993 |
| T8 | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | 5423 | 10003 |
| T8 | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | 5421 | 10004 |
| T8 | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | 5422 | 10005 |
| T8 | zwtv::stream::tests::ac2_d1_catches_post_last_emission_tol_fault | 5417 | 10000 |
| T8 | zwtv::stream::tests::ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame | 5418 | 10001 |
| T9 | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | 5382 | 9951 |
| T9 | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | 5390 | 9965 |
| T9 | zwtv::batch_checked::tests::order5_batch_hooks_snapshots_due_cd_and_ie_case1 | 5368 | 9964 |
| T9 | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | 5370 | 9952 |
| T10 | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | 5369 | 9950 |
| T11 | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | 5365 | 9945 |
| T7b | zwtv::stream::env_tests::cold_replay_in_a_later_block_starts_from_that_block_entry_flags | 5409 | 9992 |

### B red-stage failures / B 點預期紅燈逐項對照

Raw log: `inputs/ci/run-46979582409.log`; all 24 entries match the preregistered names and assertion locations in report B.

| Platform | Failed test | B source location | Raw log line |
|---|---|---|---|
| test (ubuntu-24.04-arm) | numeric_guard::tests::fpcr_qualification_predicate_truth_table | soneflow/src/numeric_guard.rs:537:9 | 9106 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | soneflow/src/zwtv/batch_checked/tests.rs:232:17 | 9111 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 9118 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | soneflow/src/zwtv/batch_checked/tests.rs:1048:17 | 9125 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | soneflow/src/zwtv/batch_checked/tests.rs:435:17 | 9132 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 9139 |
| test (ubuntu-24.04-arm) | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | soneflow/src/zwtv/stream/env_tests.rs:233:13 | 9146 |
| test (ubuntu-24.04-arm) | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | soneflow/src/zwtv/stream/env_tests.rs:102:5 | 9153 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | soneflow/src/zwtv/stream/tests.rs:109:9 | 9160 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | soneflow/src/zwtv/stream/tests.rs:325:17 | 9167 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | soneflow/src/zwtv/stream/tests.rs:593:9 | 9172 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | soneflow/src/zwtv/stream/tests.rs:754:9 | 9179 |
| test (macos-15) | numeric_guard::tests::fpcr_qualification_predicate_truth_table | soneflow/src/numeric_guard.rs:537:9 | 2266 |
| test (macos-15) | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 2271 |
| test (macos-15) | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | soneflow/src/zwtv/batch_checked/tests.rs:232:17 | 2278 |
| test (macos-15) | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | soneflow/src/zwtv/batch_checked/tests.rs:435:17 | 2285 |
| test (macos-15) | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | soneflow/src/zwtv/batch_checked/tests.rs:1048:17 | 2292 |
| test (macos-15) | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 2300 |
| test (macos-15) | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | soneflow/src/zwtv/stream/env_tests.rs:233:13 | 2307 |
| test (macos-15) | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | soneflow/src/zwtv/stream/env_tests.rs:102:5 | 2314 |
| test (macos-15) | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | soneflow/src/zwtv/stream/tests.rs:109:9 | 2321 |
| test (macos-15) | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | soneflow/src/zwtv/stream/tests.rs:325:17 | 2328 |
| test (macos-15) | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | soneflow/src/zwtv/stream/tests.rs:593:9 | 2333 |
| test (macos-15) | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | soneflow/src/zwtv/stream/tests.rs:754:9 | 2340 |

### Local commands / 本機測試

Each command JSON has its exit code and last 25 lines; matching .log retains the complete output.

| Command record | Results (passed/failed/ignored, filtered retained in logs) |
|---|---|
| environment |  |
| lib-default | ok. 151 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.49s |
| lib-internals | ok. 151 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.76s |
| doc-default | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 98.28s |
| doc-internals | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 33.53s |
| hash-gate | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.33s |
| integration-default | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.01s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.13s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s; ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.43s; ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 25.84s; ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.20s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.49s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.19s |
| integration-internals | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.84s; ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.50s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.28s; ok. 10 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 4.08s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.03s |
| example-cli | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.07s |
| new-list-default |  |
| new-list-internals |  |

### ARM data-free integrations / ARM 不讀資料整合測試

| Job | Binary | Actual result | Raw log line |
|---|---|---|---|
| test (ubuntu-24.04-arm) | tests/hash_gate.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s | 5573 |
| test (ubuntu-24.04-arm) | tests/api_errors.rs | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s | 5613 |
| test (ubuntu-24.04-arm) | tests/fp_environment.rs | ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.82s | 5623 |
| test (ubuntu-24.04-arm) | tests/l4_batch_fault.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.03s | 5632 |
| test (ubuntu-24.04-arm) | tests/nl_zero_init.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.03s | 5644 |
| test (ubuntu-24.04-arm) | tests/output_grid.rs | ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.30s | 5657 |
| test (ubuntu-24.04-arm) | tests/py_contract_dump.rs | ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5665 |
| test (ubuntu-24.04-arm) | tests/simd_dispatch.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5672 |
| test (ubuntu-24.04-arm) | tests/stream_alloc.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.27s | 5679 |
| test (ubuntu-24.04-arm) | tests/stream_fault_rt.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.50s | 5686 |
| test (ubuntu-24.04-arm) | tests/stream_no_rayon.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.26s | 5693 |
| test (ubuntu-24.04-arm) | tests/core_characterization.rs | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s | 5743 |
| test (ubuntu-24.04-arm) | tests/determinism.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 4.68s | 5750 |
| test (ubuntu-24.04-arm) | tests/low_freq_correction.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.68s | 5762 |
| test (ubuntu-24.04-arm) | tests/main_loudness_rounding.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5769 |
| test (ubuntu-24.04-arm) | tests/simd_parity.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.12s | 5776 |
| test (ubuntu-24.04-arm) | tests/stream_contract.rs | ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 3.65s | 5792 |
| test (ubuntu-24.04-arm) | tests/stream_scalar.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.55s | 5799 |
| test (ubuntu-24.04-arm) | tests/zup_eps.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s | 5808 |
| test (ubuntu-24.04-arm) | examples/cli.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5880 |
| test (macos-15) | tests/hash_gate.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.26s | 10155 |
| test (macos-15) | tests/api_errors.rs | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s | 10196 |
| test (macos-15) | tests/fp_environment.rs | ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.34s | 10205 |
| test (macos-15) | tests/l4_batch_fault.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s | 10214 |
| test (macos-15) | tests/nl_zero_init.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.18s | 10226 |
| test (macos-15) | tests/output_grid.rs | ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.06s | 10239 |
| test (macos-15) | tests/py_contract_dump.rs | ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10247 |
| test (macos-15) | tests/simd_dispatch.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10254 |
| test (macos-15) | tests/stream_alloc.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.19s | 10262 |
| test (macos-15) | tests/stream_fault_rt.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.32s | 10268 |
| test (macos-15) | tests/stream_no_rayon.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.15s | 10275 |
| test (macos-15) | tests/core_characterization.rs | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s | 10325 |
| test (macos-15) | tests/determinism.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.75s | 10332 |
| test (macos-15) | tests/low_freq_correction.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.66s | 10344 |
| test (macos-15) | tests/main_loudness_rounding.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10351 |
| test (macos-15) | tests/simd_parity.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s | 10359 |
| test (macos-15) | tests/stream_contract.rs | ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 2.53s | 10375 |
| test (macos-15) | tests/stream_scalar.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.32s | 10381 |
| test (macos-15) | tests/zup_eps.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s | 10390 |
| test (macos-15) | examples/cli.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10462 |

### Added x86 lib tests / x86 新增 lib 測試

- `numeric_guard::test_env::x86_words_match_the_former_hand_written_values`
- `numeric_guard::tests::fpcr_qualification_predicate_truth_table`
- `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly`
- `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit`
- `zwtv::stream::env_tests::cold_replay_in_a_later_block_starts_from_that_block_entry_flags`
- `zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags`
- `zwtv::stream::env_tests::directed_rounding_at_call_or_creation_falls_back`
- `zwtv::stream::env_tests::enabled_trap_falls_back`

### Changed-file scope / 變動檔案範圍

```text
 .github/workflows/bench-ab.yml                    | 362 ++++++++++++++++++
 CHANGELOG.md                                      |   6 +
 README.md                                         |   2 +-
 README.zh-TW.md                                   |   2 +-
 docs/ROADMAP.md                                   |  12 +-
 docs/ROADMAP.zh-TW.md                             |  12 +-
 soneflow/src/numeric_guard.rs                     | 173 ++++++++-
 soneflow/src/numeric_guard/test_env.rs            | 444 ++++++++++++++++++++++
 soneflow/src/zwtv/batch_checked/avx2.rs           |   4 +-
 soneflow/src/zwtv/batch_checked/env_tests.rs      | 244 ++++++++++++
 soneflow/src/zwtv/batch_checked/levels.rs         |  85 ++---
 soneflow/src/zwtv/batch_checked/mod.rs            |   2 +
 soneflow/src/zwtv/batch_checked/nonlinear.rs      |   6 +-
 soneflow/src/zwtv/batch_checked/shared.rs         |   7 +-
 soneflow/src/zwtv/batch_checked/temporal.rs       |   4 +-
 soneflow/src/zwtv/batch_checked/test_counters.rs  |  11 -
 soneflow/src/zwtv/batch_checked/tests.rs          | 186 ++++-----
 soneflow/src/zwtv/slopes.rs                       |   3 +-
 soneflow/src/zwtv/stream/emitter.rs               |  10 -
 soneflow/src/zwtv/stream/env_tests.rs             | 298 +++++++++++++++
 soneflow/src/zwtv/stream/{fast_x86.rs => fast.rs} |  42 +-
 soneflow/src/zwtv/stream/mod.rs                   |  47 +--
 soneflow/src/zwtv/stream/nl_stage.rs              |   3 +-
 soneflow/src/zwtv/stream/push_hooks.rs            |  18 -
 soneflow/src/zwtv/stream/stream_hooks.rs          |  15 -
 soneflow/src/zwtv/stream/test_stream_hooks.rs     |  30 +-
 soneflow/src/zwtv/stream/tests.rs                 | 128 +++----
 soneflow/src/zwtv/stream/tol_stage.rs             |  31 +-
 soneflow/src/zwtv/third_octave_levels/scalar.rs   |   8 +-
 tools/arch_rules.toml                             |   2 +-
 30 files changed, 1792 insertions(+), 405 deletions(-)
```
