# Independent stage D scope

Candidate C: cfe0950dfc9fb7dabbadb78771ebb8b13791d56b
Baseline: 77729f1bc8ec444b5c2708e4950872c0eded6f1a
Reviewer: Astra, replacing Claude at the user's instruction.

Frozen completion conditions (plan r5 section 3):
1. Each stream frame returns 240 specific-loudness values, bitwise equal to the successful zero-state batch on the same platform/backend; cross-backend tolerance is atol 1e-12 + rtol 1e-10; fallback rows are positive zero.
2. Existing outputs and frozen hashes remain unchanged; new frames/quality/sharpness match the sharpness entry points; public Rust API only adds two methods; C/Python remain unchanged.
3. Every existing-path performance upper bound is at most 1%; specific versus quality upper ratio is at most 1.10, using the registered 30-pair formulas.
4. No allocation or Rayon after construction; old plain/quality calls compute no specific loudness; sharpness/specific calls calculate at most once per output tick.
5. Bilingual documentation, architecture gates, four-platform CI and independent acceptance meet the plan. User-only E5.5, post-commit evidence verification and final conclusion remain pending at D.

No product changes, pushes, release or ISO-material processing. No quick-look evidence is read or combined. Full git archives and separate target directories are used. Benchmark execution is direct Criterion executable --bench --noplot, with independent CRITERION_HOME for every phase/round/arm/backend. All 30 pairs are retained, with alternating order and exact full_id validation. Build settings: CARGO_PROFILE_BENCH_CODEGEN_UNITS=1; RAYON_NUM_THREADS=1. Formal measurements wait for successful candidate CI and the frozen preregistration SHA-256.

Decision record: isolation and execution method; plan section 6 and parent handoff; preparation only; use full independent archives and direct executable calls; no reversal.

Static observations (not dynamic hardware evidence):
- E1.6: stream/mod.rs 381-411 push checks AfterFlush then timeline then Outputs::checked then environment. sink.rs 18-44 checks out, quality, sharpness, specific in that order. mod.rs 632-642 flush checks timeline then the same capacities then environment; flushed short-circuit follows in flush_impl.
- Environment: mod.rs 425-440 checks stored creation before call environment. numeric_guard.rs 182-187 maps rounding_bits None to Unknown; 359-373 returns None on other architectures. Unknown maps UnsupportedEnvironment, with creation preserved. This is static evidence, not hardware execution of Unknown.
- E4.2: mod.rs push_into 463 dispatches to fast.rs push_speculative 17 or checked.rs push_checked 12. fast.rs push_block 62 uses checked.rs push_checked_range_on_kernel 80 for entry/cold replay, then emitter on_levels/on_levels_d0. flush_impl uses emitter.finish 347. Emitter's main_loudness_clamped calls main_loudness_unchecked (core/main_loudness/mod.rs 41-78), not the Rayon batch-only main_loudness_frames_into at 80-108. No Rayon reachable through the stream-specific output copy or slope calls.
- E4.3: emitter.rs 387 is the stream's sole calc_slopes_into call; the test-only trace appends before output copying. specific_tests.rs call helper derives expected events from entry mode, output grid and reached-stage flags, checks all emitted ticks, exact session/tick pairs, leftover events and total count. Non-output ticks cannot consume an event; unexpected events fail the leftover check.
- T3d: direct construction in t3d_failed_result_is_never_copied checks the output rule. No claim that a post-slopes fault was dynamically injected. calculate errors mark tainted, commit_tick records quality, write_frame takes final quality, sink::write_specific keys only on FAULT_FALLBACK.
- E2.4: public-api.txt adds exactly two methods; both signatures use mutable 240-element row slices and Result<usize, StreamUsageError>; existing declarations remain unchanged.
- E2.5/E2.1/E5.4: protected diff is empty for C/Python, hash_gate and arch_rules. Added attributes contain no allow/expect/cfg_attr exemption.
- T1 covers both backends, six signal types, five chunkings and reset, plus four tail lengths and both fields. T3a/b recovery rows compare to pre-copy calculation records; hit assertions prevent empty passes. T6 extends only the existing test in each allocation/Rayon executable, covers first call and real one-frame flush; fault RT includes MAX and recovery.
- E5.2/E5.3/E5.8: bilingual diffs include arrangement and batch indexing, Bark order, untimed versus time-weighted total, positive-zero fallback, recovery, low-level values, Rust-only scope, capacities and validation order, unchanged unwritten slots, no-output/tail/reset/mixed behavior. Numerical examples explicitly carry no bound. Contract sections 7 and 8 include new methods. ROADMAP no longer claims public third-octave levels or missing phon. CONTRIBUTING heading and crate README methods updated. Changelog adds only Unreleased/Added. Benchmark-specific buffer is allocated outside b.iter.

Parking lot: none identified to date. Status remains pending while execution proceeds.
