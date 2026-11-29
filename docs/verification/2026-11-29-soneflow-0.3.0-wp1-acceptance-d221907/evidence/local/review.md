# X5 independent diff review

Baseline 1d0cd5b; tested d221907. Reviewed git diffs, not implementer summaries.

| Changed file / area | Independent conclusion |
|---|---|
| soneflow/tests/hash_gate.rs | Existing Windows/Linux x86_64 constants unchanged. Existing scalar/AVX2 and both initial-state assertions retained. Architecture cfg restricts AVX2 to its supported x86_64 family; x86 runs remain included. Added ARM scalar snapshots and asserted/dump logging. No relaxation on x86_64. |
| soneflow/tests/main_loudness_rounding.rs | Renamed mxcsr adapter to control; added ARM adapter; existing bitwise assertions and mode-difference assertion retained. black_box forces RZ results to exist before restoring RN, strengthening sequencing. x86_64 cfg retained. |
| soneflow/tests/simd_parity.rs | Existing AVX2 tests now explicitly x86_64-only, still use original tolerances and REQUIRE_AVX2 handling. New non-x86 test compares automatic scalar dispatch bitwise. |
| soneflow/tests/fp_environment.rs | Entire new file; does not remove old assertions. |
| soneflow-ffi/tests/quality_v1.rs | Appends ARM module only; old x86 environment test unchanged. |
| soneflow-ffi/tests/smoke.c | Rename signal to sig_in at declaration and all six uses; no assertion changes. |
| soneflow-py/tests/test_smoke.py | Existing two frozen hash tuples unchanged; lookup now OS/architecture with AMD64/x64 normalized to x86_64. Existing bitwise checks remain active on Windows x86_64 with DUMP_ONLY=0. New ARM tuple and explicit assertion logging. |
| core/calc_slopes/checked_tests.rs | Appends ARM-only test; existing assertions untouched. |
| numeric_guard.rs test module | Adds ARM rounding test. Unsupported-target assertion is restricted to targets other than x86_64/aarch64 because ARM is now supported; no x86 exclusion. |
| zwtv/batch_checked/tests.rs | Import/constant/field cfg and unsafe-lint expectation scoped to x86_64; test logic and assertions retained. |
| zwtv/batch_checked/test_counters.rs | Test instrumentation cfg changes; x86 counters/recorders preserved. Three existing allow(dead_code) attributes unchanged (their x86 cfg removed), no new dead_code suppression. |
| zwtv/stream/mod.rs | Moves cfg(test) HookCursor impl into already cfg(test) stream_hooks module, qualifies parent names and scopes x86-only hook methods. All assertions preserved, x86 methods still compile. |
| zwtv/stream/denormal.rs | Adds ARM-only guard test. Existing x86 implementation unchanged. |
| zwtv/stream/tol_stage.rs and third_octave_levels/scalar.rs | Existing testing helpers narrowed to cfg(all(test,x86_64)); their x86 use retained. No assertions deleted. |

X5: PASS, based on code/diff review. Known unsupported targets still have a no-op rounding test, but this was pre-existing and does not exclude x86_64.

# D2 semantic mapping

New BEHAVIOUR-CONTRACTS row 39: integration push_and_flush_restore_fpcr_and_fpsr sets all four combinations FZ 0/1 x FPSR 0/0x9f, checks entry, after push, after flush. Unit guard_sets_fz_and_restores_fpcr_and_fpsr checks FZ is 1 while guard lives and a computed tiny result is flushed; black_box precedes drop. This matches the named promises, subject to the explicitly accepted lack of an integration-level FZ-in-call assertion.
Row 46: automatic_dispatch_is_the_scalar_backend checks both AVX2 availability and selection false, filterbank and nonlinear auto/scalar bit patterns, and both nonlinear initial states.
Row 48: batch test checks all three directed modes and RN success. Quality test checks creation=false/true, both wrong, rejection atomicity and subsequent RN success. Plain push/flush test checks modes 0..3 and both creation cases, output count and finite/nonzero output. main_loudness_rounding tests runtime bitwise results in RZ then RN and requires at least one differing result. Unit numeric/checked-slope tests additionally check read-only FPCR and error precedence.

Additional X5 hunk inventory: batch_checked/levels.rs restricts BatchTolScalarSnapshot and levels_scalar_checked_from_snapshot test helpers to x86_64 without changing their bodies; nonlinear_decay/mod.rs and third_octave_levels/mod.rs narrow unsafe lint expectations to x86_64 test/internals builds. third_octave_levels/scalar.rs also keeps advance under test or internals or x86_64; therefore existing unit-test availability is retained. No assertion is deleted in these hunks.
