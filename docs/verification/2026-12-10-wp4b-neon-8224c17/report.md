# WP4b final independent acceptance

**Overall FAIL.** One blocker (E1.12 B1), zero environment blockers. E3.6 all four PASS; E2.4 PASS. Tested content was not repaired; no commit/push.

Assignment date: 2026-12-10 Asia/Taipei. Verifier: gpt-6-astra. C*: `8224c17b44b46a5b9ecbc0cea357babcb7d369ef`; baseline: `943c6f5fc21cf756eb212692c26515f090a1fcee`.

Brief SHA256 `9c360301c2ae790ff7911b494c07b30d0df8b5bfe06513ea710a0239c66eeca8`. Inputs manifest `583e3868069c1087842709e362282968517cd7d1b02537ef86b3cd9191a1a318`:1061/1061 match. Original source hashes: [source-hashes.json](source-hashes.json); delivery hashes: SHA256SUMS.json after redaction.

## Blocker B1

`soneflow/src/zwtv/batch_checked/neon.rs:223`, `levels_cold_replay_reconstruct`: **0.0% coverage**, CC1, CRAP2. It is a cfg(test) helper, but E1.12/brief §4 requires every function in the three neon.rs files to have nonzero coverage, with no helper exception. This is an acceptance-gate failure, not an observed numerical product defect. All86 named functions match the inventory;85 are nonzero and all have CRAP<=30.


|file|functions|max CC|min coverage %|max CRAP|
|---|---|---|---|---|
|soneflow/src/zwtv/batch_checked/neon.rs|23|17.0|0.0|17.5824662487243|
|soneflow/src/zwtv/nonlinear_decay/neon.rs|22|7.0|88.88888888888889|7.011962890625|
|soneflow/src/zwtv/third_octave_levels/neon.rs|41|6.0|92.85714285714286|6.0|

[逐函式表 / All functions](coverage/functions.md). ARM lcov is nonempty, byte-identical to standalone artifact, and ARM-only functions have measured coverage.

- `inputs/ci/g-ci-48550249333/artifacts/crap-report/crap.json` SHA256 `086e0a18f1626685667be9fc651cf893d88d711ddadacef70d9fae438cdf73d3`
- `inputs/ci/g-ci-48550249333/artifacts/crap-report/lcov.info` SHA256 `991df08da820254fb6acb99bffbc3d0dbde2c5f8bf90e6ddbd55654e42759b73`
- `inputs/ci/g-ci-48550249333/artifacts/crap-report/lcov-aarch64/lcov.info` SHA256 `7ec4a99dfe101a850d7d8e3ed4f91549b04fb2ff7af70a796bc93f6c5917311c`

## Gate matrix

Final CI run48550249333. [Current evidence](gate-current-evidence.json) supplies job/source/line/test ok; [CI job audit](ci-job-audit.json) supplies original log SHA256. [Historical B–F reports](historical-reports.json) are supporting evidence and do not substitute for current ARM runtime evidence.

|Gate|Result|Finding / 判讀|Evidence / 證據|
|---|---|---|---|
|E1.1|PASS|Filter-bank tolerance and Linux AVX2/NEON frozen hash pass.|gate-current-evidence.json; simd_parity filter_bank_neon_matches_scalar / filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64; historical B–D|
|E1.2|PASS|Nonlinear parity passes 1e-12 relative / 1e-14 absolute.|gate-current-evidence.json; nl_loudness_neon_matches_scalar; historical C/D|
|E1.3|PASS|Both ARM runners pass total/specific loudness, batch/stream and bursts/onset; maximum tolerance fraction 0.07208.|e13-provenance.json; e13-job-proof.json; e13-metrics.json; final CI same three tests ok|
|E1.4|PASS|ARM dispatch detects NEON; forced scalar disables SIMD; x86 tests retain dispatch behavior.|gate-current-evidence.json; neon_dispatch_follows_detection_and_force_scalar; automatic_dispatch_is_the_detected_simd_backend|
|E1.5|PASS|Batch and stream automatic counters >0; forced scalar counters =0.|gate-current-evidence.json; automatic_* / scalar_* counter tests on both ARM runners|
|E1.6|PASS|REQUIRE_NEON=1 in both ARM test jobs and coverage; new tests collected and pass.|gate-current-evidence.json; tests-lists/set-comparisons.json; ci-evidence.json tools env guards|
|E1.7|PASS|Negative subnormal rejected with FZ; integer predicate preserves environment; temporal prestate tested.|gate-current-evidence.json; c4_negative_subnormal_with_daz_is_rejected_in_each_lane / c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr / c4_tw_prestate_fault_cannot_be_hidden_by_overwrite|
|E1.8|PASS|Four-lane isolation retains old checks and adds two SIMD execution assertions.|tests-lists/renamed-test-bodies.json; order5_batch_simd_lane_isolation_tol_and_nl|
|E1.9|PASS|Fast/checked replay and FPCR/FPSR restoration pass; ARM alignment 16, x86 32.|gate-current-evidence.json; flushing_worker / flush_to_zero_caller / order3 / push_and_flush_restore_fpcr_and_fpsr; historical C/D|
|E1.10|PASS|Sharpness same-backend and stream/batch bitwise checks pass on both ARM runners.|gate-current-evidence.json; sharpness_from_signal_equals_sharpness_from_loudness_bitwise / stream_sharpness_equals_batch_sharpness_bitwise|
|E1.11|PASS|92 outcomes and 26 reruns independently recounted; two equivalent survivors; 69 lib-only accepted by user.|mutants/summary.json; outcomes-and-predictions.json; probe-tree.json; catching-tests-final-ci.json; plan §13|
|E1.12|FAIL|B1: levels_cold_replay_reconstruct has 0% coverage. All 86 named functions present and CRAP <=30.|coverage/functions.json; inventory.json; gate-failures.json; crap.json run 48550249333|
|E1.13|PASS|All ten common checked-kernel tests run and pass on four test runners, arch and ARM coverage.|gate-current-evidence.json; tests-lists/renamed-test-bodies.json|
|E1.14|PASS|ARM FFI bitwise tests pass; Python/Rust automatic NEON values agree.|gate-current-evidence.json; hash-constants.json; ffi and py ARM jobs|
|E2.1|PASS|Prereg SHA matches e10452cf prefix and 2026-12-07 22:16 record predates formal rounds.|source-hashes.json; inputs/prereg.md; plan §14|
|E2.2|PASS|623844d ancestor; trial two rounds alternate order and print paired/order summary; same executable.|commands/e22-ancestor.txt; inputs/e22/e22-trial-47840603993/{workflow.log,bench-ab-macos-15-47840603993/summary.md}|
|E2.3|PASS|ARM names are neon; x86 names remain scalar/avx2.|performance/aarch64/raw-validation.json; performance/x86/batch-1; historical step E; loudness.rs/core.rs|
|E2.4|PASS|30 paired raw estimates: upper -110.176052 ms <0; mean speedup 2.906870x.|performance/aarch64/summary.json; raw-validation.json; run 48550255698 job 149165048089|
|E3.1|PASS|Step A rename/API diffs and all 19 historical CI jobs checked; frozen hashes unchanged. Quicklook is descriptive only.|commands/step-a-rename.txt; step-a-api.txt; step-a-ci.json; inputs/e31; plan §14|
|E3.2|PASS|Local release hash_gate exit 0 and required asserted line; Linux test/arch assert too.|commands/010-hash-gate.{json,log}; gate-current-evidence.json; user-local-report.md|
|E3.3|PASS|Linux ARM forced scalar Rust frozen hashes preserved.|gate-current-evidence.json; hash_gate scalar asserted in test/coverage; historical E|
|E3.4|PASS|Rust scalar constants equal old Python constants; Rust NEON equals new Python and asserted CI output.|hash-constants.json; gate-current-evidence.json; py_contract_hashes_scalar_and_neon_on_linux_aarch64|
|E3.5|PASS|Final CI 19/19; baseline lib sets preserved after 11 authorized renames; user reports data tests passed.|ci-recorded-conclusion.json; ci-job-audit.json; tests-lists/set-comparisons.json; inputs/user-local-report.md|
|E3.6|PASS|All four local x86 paired upper bounds <=1% old mean; one valid batch, no retry or exclusions.|performance/x86/method.md; batch-1/analysis/summary.json; all 240 raw estimates|
|E4.1|PASS|Exactly two new public API lines; local doc/API checks exit 0 (299 lines).|commands/api-diff.txt; 015-doc/016-public-api; final four test jobs|
|E4.2|PASS|Semver patch compatibility CI check passes; release versioning remains future work.|gate-current-evidence.json; job 149165033675 semver|
|E4.3|PASS|FFI/error source diff empty; no added extern C or public error variants; regenerated headers clean.|commands/ffi-diff.txt; gate-current-evidence.json ffi ubuntu-latest|
|E4.4|PASS|Linux ARM NEON loudness/sharpness frozen and asserted; macOS remains dump-only.|hash-constants.json; gate-current-evidence.json; historical E|
|E4.5|PASS|Contracts runs after successful test/ffi/py; bilingual pairs and dates checked.|gate-current-evidence.json; contracts 149167001051; tools doc_pairs|
|E4.6|PASS|Product metrics within CC15/ploc80; specified functions 14/38,10/72,11/58. Test hooks CC18 equals AVX2.|function-metrics.json; commands/017-fnmetrics-check/018-ci-test-lists/019-fnmetrics-out; arch job|
|E4.7|PASS|Final recorded 19 jobs successful, corroborated by full logs; only bench-ab.yml and ci.yml remain.|ci-job-audit.json; ci-recorded-conclusion.json; commands/workflows.txt|
|E4.8|PASS|Step F reviewed docs/comments unchanged through C*; final doc_pairs and strict path check pass.|commands/f-doc-diff.txt; historical-reports.json; gate-current-evidence.json; delivery checks|
|E4.9|PASS|No new product exemptions; each new unsafe block has SAFETY. Six local clippy configurations and CI checks.|unsafe-added-lines.json; unsafe-new-files.json; commands/020–025-clippy|
|E5.1|FAIL|Independent acceptance cannot be PASS while E1.12 B1 remains.|This report / 本報告|


## E3.6 x86

[Method](performance/x86/method.md). Units ms; all30 rounds.

|bench|old mean ms|new mean ms|dbar ms|sd(d) ms|SE ms|upper ms|limit ms|old-first d ms|new-first d ms|result|
|---|---|---|---|---|---|---|---|---|---|---|
|zwtv_10s_t1/scalar/480000|181.885347370|181.550600659|-0.334746712|2.210354285|0.403553634|0.350890913|1.818853474|-1.067471168|0.397977745|PASS|
|zwtv_10s_t1/avx2/480000|89.241376070|89.241373948|-0.000002122|0.836411376|0.152707126|0.259447285|0.892413761|0.152489918|-0.152494162|PASS|
|stream_push_10s_480chunk/scalar|173.658433583|173.432205524|-0.226228059|1.427865300|0.260691345|0.216686536|1.736584336|-0.010520271|-0.441935847|PASS|
|stream_push_10s_480chunk/avx2|73.691571796|73.789829521|0.098257726|0.739790862|0.135066714|0.327736073|0.736915718|-0.012998821|0.209514272|PASS|


|bench|side|mean ms|SD ms|median ms|min ms|max ms|
|---|---|---|---|---|---|---|
|zwtv_10s_t1/scalar/480000|old|181.885347370|3.176139580|181.783325952|175.899791667|188.068287500|
|zwtv_10s_t1/scalar/480000|new|181.550600659|3.261363233|182.306478125|175.869733333|189.611925000|
|zwtv_10s_t1/avx2/480000|old|89.241376070|2.683340941|89.817697902|84.994492857|94.797285714|
|zwtv_10s_t1/avx2/480000|new|89.241373948|2.320645119|89.873633214|84.800627381|93.353780556|
|stream_push_10s_480chunk/scalar|old|173.658433583|1.292698384|173.314306548|171.630401111|177.449665000|
|stream_push_10s_480chunk/scalar|new|173.432205524|1.547966601|173.289024405|171.313829861|179.604190000|
|stream_push_10s_480chunk/avx2|old|73.691571796|0.474691754|73.519911230|73.043133333|75.069140556|
|stream_push_10s_480chunk/avx2|new|73.789829521|0.610696532|73.677014583|73.084896429|76.468900000|


## E2.4 ARM

scalar mean=172.739411348ms; NEON mean=59.424546186ms; dbar=-113.314865162ms; SD=10.118887730ms; SE=1.847447689ms; upper=-110.176051538ms <0. Old-first=-115.697757711ms; new-first=-110.931972612ms. Speedup=2.906869676x; P1=1.42x is reference only (filter-bank-only prototype, different protocol).

Run48550255698/job149165048089; macos-15 Apple M1 virtual, rustc1.100.1, RAYON1, same C* executable and default CODEGEN_UNITS. Exactly one required bench per arm,60 raw estimates agree with original CSV,30 alternating pairs. No capacity cancellation in this batch. [Recalculation](performance/aarch64/summary.json), [raw checks](performance/aarch64/raw-validation.json).

## E1.3 ARM / AVX2 metrics

Probe0c95d94 parent=C*, only added workflow; bundle object verification and workflow byte equality recorded. Both ARM REQUIRE_NEON=1; Linux x86 REQUIRE_AVX2=1; all three tests ok. Linux ARM numbers equal Linux x86 on every row; macOS within the same gate. The worst0.07208 uses7.208% of tolerance, consistent with the prior x86 reference (~7.2%).

|platform|mode|output|signal|max absolute|max relative|diff/tolerance|
|---|---|---|---|---|---|---|
|ubuntu-24.04-arm|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-24.04-arm|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-24.04-arm|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-24.04-arm|batch|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|ubuntu-24.04-arm|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-24.04-arm|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-24.04-arm|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-24.04-arm|stream|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|macos-15|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|macos-15|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|macos-15|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|macos-15|batch|n_specific|onset|4.974e-14|1.448e-12|0.006125|
|macos-15|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|macos-15|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|macos-15|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|macos-15|stream|n_specific|onset|4.974e-14|1.448e-12|0.006125|
|ubuntu-latest|batch|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-latest|batch|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-latest|batch|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-latest|batch|n_specific|onset|4.53e-14|9.414e-13|0.006271|
|ubuntu-latest|stream|n|bursts|3.082e-13|5.251e-14|0.000524|
|ubuntu-latest|stream|n|onset|1.812e-13|7.892e-15|7.888e-05|
|ubuntu-latest|stream|n_specific|bursts|3.512e-13|7.742e-11|0.07208|
|ubuntu-latest|stream|n_specific|onset|4.53e-14|9.414e-13|0.006271|


## Test sets and renames

|comparison|old|new|unexplained missing|PASS|
|---|---|---|---|---|
|ubuntu-latest CI default|186|200|0|True|
|windows-latest CI default|186|200|0|True|
|ubuntu-24.04-arm CI default|173|201|0|True|
|macos-15 CI default|173|201|0|True|
|macos-15 raw default|173|201|0|True|
|macos-15 raw internals|173|201|0|True|
|ubuntu-24.04-arm CI internals lib|173|201|0|True|
|ubuntu-latest CI internals lib|186|200|0|True|
|Windows local default|186|200|0|True|
|Windows local internals|186|200|0|True|


[11-source-body comparisons](tests-lists/renames.md). All original assertions retained; C5 environment loops preserved. macOS eight raw files use exact full SHAs and strict :test parsing; four ignored files empty. macOS log149161954281:arm64,rustc1.100.1. Internals-only modules contain no tests; other exclusive sites reexport/wrap, while cfg(any(test,internals)) already compiles in --lib. Coverage/arch lib ignored0; integration ignored names `dump_py_bitwise_contract_hashes` and `silence_throughput_within_20pct_of_sine` equal baseline.

## Mutants and metrics

[Mutation audit](mutants/audit.md), individual92+26 prediction/outcome rows,69 lib-only recounts and42 catching-test proofs included. No cargo-mutants rerun.

|file|function|CC|ploc|test|
|---|---|---|---|---|
|soneflow/src/zwtv/batch_checked/avx2.rs|levels_fast_with_hooks|18.0|128.0|True|
|soneflow/src/zwtv/batch_checked/levels.rs|levels_with_backend|11.0|58.0|False|
|soneflow/src/zwtv/batch_checked/neon.rs|levels_fast_with_hooks|18.0|112.0|True|
|soneflow/src/zwtv/batch_checked/nonlinear.rs|nonlinear_with_backend|10.0|72.0|False|
|soneflow/src/zwtv/stream/tol_stage.rs|advance_sample_checked|14.0|38.0|False|


[New unsafe counts](unsafe-new-files.json): batch NEON24/24, nonlinear7/7, third-octave9/9, common nonlinear tests3/3, common filter tests9/9 (unsafe/SAFETY). No new product allow/expect. Only new allow is preapproved test helper dead_code at tests/common/mod.rs:152.

## Evidence boundaries, corrections and parking

Locally executed: E3.6, hash_gate, four lib lists, doc/API, fnmetrics, ci_test_lists and six clippy configurations. ARM runtime, MSRV, FFI/Python are current CI evidence; cross-clippy is not ARM runtime. No maturin, pytest, cargo+1.88, cargo-mutants, ISO material or data processing.

Corrections / 更正：prereg says10 renames; actual11 authorized by E1.8. fnmetrics hooks CC18 (both architectures) versus CRAP analyzer CC17, different metrics; cfg(test) excluded from product CC gate only, not E1.12 coverage. jobs.tsv contains names/IDs, not conclusions: recorded G5 19/19 is corroborated with all full job logs. Audit helper040b wording was corrected by040c; initial test parser omitted should-panic and used wrong old module name, corrected by043c to complete counts. Earlier failed attempts remain in commands, superseded explicitly; these are verifier corrections, not product failures.

Parking / 停車場：PG1 accepted69 lib-only mutants lack an integration second defense; PG2 hooks/product NL parity remains x86-only. Main plan G1 release docs/version wording; G2 UNQUALIFIED naming,debug T7 duration,contracts local lists; G3 bench labels/C4 ARM coverage now handled by E2.3/E1.7, untouched environment-comment cleanup stays parked; G4 FEAT_AFP/read/restore-env portability; G5 tools/CI warning and collection gaps; G6 kernel/hooks/FFI/SAFETY/ASan/Miri/proptest; G7 future generic kernel and codegen investigation. Historical PC1–9,PD1–7,P1–6,PF1–7 and corrections remain owner-disposition items; no new acceptance matrix opened. None supplies an exception for B1.

## Delivery and owner-only work

E5.2: commands contain exact command, timestamps, exit and output tails/full logs; performance raw estimates retained. Redaction mutate + strict delivery + strict docs checks recorded in commands. All text formats/UTF8 and CRLF inventory inspected; `.gitattributes * -text` preserves bytes. SHA256SUMS.json excludes itself and hashes post-redaction bytes; source hashes continue to describe original inputs. No staged/committed-blob claim is made.

E5.3 remains owner-only, not an environment blocker: from the owner’s project root run `python private/tools/iso_material_check.py --check`, report exit code/final line. Claude must separately inspect unsupported formats without opening ISO materials, then verify staged blobs against manifest before any later authorized commit. This acceptance FAIL does not authorize publication.

User-reported tests already passed at C* (not rerun or their logs read): from `soneflow/`, `cargo test --test annexb --test annexb_validator`; `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`; owner .venv `maturin develop --release -m soneflow-py/Cargo.toml`, then from `soneflow-py/`, `python -m pytest tests/test_parity_mosqito.py`. No additional owner environment command remains if all local logs exit0.

Format audit: all 2169 inspected files decode as UTF-8 (BOM allowed); 232 contain CRLF. The exact per-file list is format-inventory.json. No binary/ZIP or unsupported format occurs in delivery. Official-material scanner is deliberately not run; owner-only E5.3 remains pending.

Final sealing: commands053–058 exit0, strict delivery/docs clean with no skipped files; final inputs1061 match and tracked/index diff empty. See delivery-audit.json and final format-inventory.json; the earlier format count records the pre-seal inventory.
