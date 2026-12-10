# WP4b final independent acceptance, round 2

**Overall PASS. Zero blockers; zero environment blockers.**

Verifier: gpt-6-astra. Assignment date: 2026-12-11, Asia/Taipei. C** `3a20b3e5a20635f5921b255048e21157a7330b49`; parent `8224c17b44b46a5b9ecbc0cea357babcb7d369ef`. CI `48582400415`.

ASTRA-BRIEF-G2.md r2 is the sole acceptance authority. Candidate content, inputs and brief were not changed; no commit/push. No performance measurement this round. PowerShell invokes Python subprocess recorders; child environment variables do not persist in the parent shell. Candidate and each redlight variant use separate CARGO_TARGET_DIR directories.

Brief SHA-256 `8584c173f2ea97ebd2fa15105e1fb89ccf15c238b6d7c4dd77046102c1f82f12`; manifest SHA-256 `289ad51008555557f7607334b6cf427d5a93834c85e3285265e3ac8826bc5cb1`. The manifest itself and its 2347 entries were verified first, then all 2347 files matched; the final repeat also found zero mismatches. [Evidence](input-verification.json).

## P3 and reuse prerequisites

|P3|Result|Evidence|
|---|---|---|
|0|PASS — HEAD=C**; preflight status empty; final tracked diff empty.|commands/001,002,050–052 (or named JSON)|
|1|PASS — Parent equals the full 8224c17 SHA.|commands/003 (or named JSON)|
|2|PASS — Only tests.rs changed, +65/-0.|commands/004,005 (or named JSON)|
|3|PASS — batch_checked/mod.rs:37–38 declares #[cfg(test)] mod tests; this is its module declaration.|commands/006,007 (or named JSON)|
|4|PASS — No #[path]/include! reference to that tests.rs in the three crates.|commands/008 (or named JSON)|
|5|PASS — Diff adds one #[test] function and comments; no pub/cfg/ignore or added unsafe/allow/expect attributes.|commands/009 (or named JSON)|
|6|PASS — All 19 checkout SHAs equal C**.|p3-ci-comparison.json|

User authorization is the last row of plan §13 (2026-12-11). All P3 checks pass, allowing exactly 28 reused gates. E3.5 data tests and pytest reuse the first-round user-local-report.md. E2.4 and E3.6 retain historical PASS; performance was neither rerun nor recomputed.

After removing timestamps per job, all 64 raw lines containing 0x plus 16 hexadecimal digits match in order. Each Python job repeats one zero-hash line; per-job deduplication gives the stated 60 lines. All 8 hash gate: asserted lines, including sharpness, also match. Duplicate and ordering information was retained. [Comparison](p3-ci-comparison.json).

## All 36 gates

|Gate|Result|Finding|Evidence|
|---|---|---|---|
|E1.1|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:32, row E1.1; P3|
|E1.2|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:33, row E1.2; P3|
|E1.3|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:34, row E1.3; P3|
|E1.4|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:35, row E1.4; P3|
|E1.5|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:36, row E1.5; P3|
|E1.6|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:37, row E1.6; P3|
|E1.7|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:38, row E1.7; P3|
|E1.8|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:39, row E1.8; P3|
|E1.9|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:40, row E1.9; P3|
|E1.10|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:41, row E1.10; P3|
|E1.11|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:42, row E1.11; P3|
|E1.12|PASS (reverified)|86/86 aligned, coverage >0 and CRAP <=30; three reconstruct functions 100%; original green and both mutations red.|coverage/functions.md; coverage/reconstruct.json; redlight/; ci-evidence.json|
|E1.13|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:44, row E1.13; P3|
|E1.14|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:45, row E1.14; P3|
|E2.1|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:46, row E2.1; P3|
|E2.2|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:47, row E2.2; P3|
|E2.3|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:48, row E2.3; P3|
|E2.4|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:49, row E2.4; P3|
|E3.1|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:50, row E3.1; P3|
|E3.2|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:51, row E3.2; P3|
|E3.3|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:52, row E3.3; P3|
|E3.4|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:53, row E3.4; P3|
|E3.5|PASS (reverified)|19/19 successful; all platform/feature sets old subset new with exactly one addition; ignored unchanged.|tests-lists/comparisons.md; tests-lists/mac-provenance.json; ci-evidence.json|
|E3.6|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:55, row E3.6; P3|
|E4.1|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:56, row E4.1; P3|
|E4.2|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:57, row E4.2; P3|
|E4.3|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:58, row E4.3; P3|
|E4.4|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:59, row E4.4; P3|
|E4.5|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:60, row E4.5; P3|
|E4.6|PASS (reverified)|Local tools pass; three metrics equal round 1; CI architecture/CRAP and list gates pass.|metrics-comparison.json; commands/015–017; ci-required-step-outputs.json|
|E4.7|PASS (reverified)|19/19 successful; only bench-ab.yml and ci.yml.|p3-ci-comparison.json; commands/018-workflows.log|
|E4.8|PASS (reused)|Reused first-round PASS; all P3 prerequisites pass.|inputs/round1/2026-12-10-wp4b-neon-8224c17/report.md:63, row E4.8; P3|
|E4.9|PASS (reverified)|No new unsafe/exemptions; all six local clippy checks exit 0 and four test jobs pass both clippy configurations.|commands/009-diff.log; commands/020–025; ci-required-step-outputs.json|
|E5.1|PASS (reverified)|Overall PASS; zero blockers and zero environment blockers.|report.md; report.zh-TW.md|
|E5.2|PASS (reverified)|Bilingual report and evidence delivered, redaction and strict docs checks pass; post-redaction hashes verified.|delivery-validation.json; commands/060–064; SHA256SUMS.json|
|E5.3|User/Claude handoff|Handed to user and Claude; not counted as a blocker.|User/Claude handoff below / 下方人工交付|

## E1.12 coverage and redlight

|File|Functions|max CC|min coverage %|max CRAP|
|---|---:|---:|---:|---:|
|soneflow/src/zwtv/batch_checked/neon.rs|23|17.0|66.666666667|17.245727949|
|soneflow/src/zwtv/nonlinear_decay/neon.rs|22|7.0|88.888888889|7.011962891|
|soneflow/src/zwtv/third_octave_levels/neon.rs|41|6.0|92.857142857|6.000000000|

All 86 named functions align with round 1 by name and start line; none is null/zero, and all CRAP values are <=30. [Per-function table](coverage/functions.md).

`levels.rs:171 levels_scalar_cold_replay_reconstruct`, `avx2.rs:231 levels_cold_replay_reconstruct`, `neon.rs:223 levels_cold_replay_reconstruct`: **100% / 100% / 100%**. ARM lcov is nonempty and hashes identically to the standalone artifact; NEON reconstruct has FNDA=1.

- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/crap.json` SHA-256 `38f2e8948f98877264ca309156361762f77832a361bae35adca014a4a3531800`
- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/lcov.info` SHA-256 `dfb513498e3e722d79a2860fbf6e135ffc96215c769c9d0b8c50efb4a2f9f0fa`
- `inputs/ci-fix/g-ci-48582400415/artifacts/crap-report/lcov-aarch64/lcov.info` SHA-256 `4b2bd14c88a85534f72473ec795b8bb9c362d36a3bcd663e42c2525dc11300d0`
- `inputs/ci-fix/g-ci-48582400415/artifacts/lcov-aarch64/lcov.info` SHA-256 `4b2bd14c88a85534f72473ec795b8bb9c362d36a3bcd663e42c2525dc11300d0`

Original REQUIRE_AVX2=1 exact test: exit 0, 1 passed. Replacing levels.rs:181 with Ok(fresh): exit 101, hooked vs unhooked simd=false, left band Some(1), right Some(0). After restoring scalar, replacing avx2.rs:242 with Ok(fresh): exit 101, simd=true, left band Some(4), right Some(0). Both report index=100 and Filter/NonFinite, matching the implementer. Only the stated line changed per experiment; original archive bytes were restored. Archived source has CRLF and matches the Git blob after LF normalization. [Changes and assertions](redlight/changes.json).

Local execution is x86_64; no local NEON mutation was run. NEON execution is established by the new test ... ok in coverage-aarch64 and the ARM Linux/macOS test jobs plus coverage. Ubuntu x86, Windows and arch each also contain the required ... ok line. [Job/source/line evidence](ci-evidence.json).

## E3.5 and E4.6–E4.9

All rows: old subset of new; exactly one addition; no removal. Addition: `zwtv::batch_checked::tests::order5_batch_hooks_unhooked_first_block_fault_replays_from_start`.

|Source|Old|New|Result|
|---|---:|---:|---|
|local x86_64 default|200|201|PASS|
|local x86_64 internals|200|201|PASS|
|ubuntu-latest default CI|200|201|PASS|
|windows-latest default CI|200|201|PASS|
|ubuntu-24.04-arm default CI|201|202|PASS|
|macos-15 default CI|201|202|PASS|
|x86_64 internals CI|200|201|PASS|
|ubuntu-24.04-arm internals CI|201|202|PASS|
|macos-15 default real lib lists|201|202|PASS|
|macos-15 internals real lib lists|201|202|PASS|

Local default sets cross-match Ubuntu/Windows CI; internals cross-match arch. ARM internals uses the complete lib execution set from coverage-aarch64. Both macOS feature sets use actual-run lists, strictly parsed so every nonempty line ends in : test; all four ignored files are empty. The four 8224c17 files match round-1 bytes. All lib ignored counts are zero; integration ignored names and source paths match round 1 (the existing py_contract dump and stream throughput ignores). No prohibited integration test or its --list was executed.

maclist run 48585680811/job 149291311132 succeeds. The bundle probe b42a5ef has parent C** and adds only .github/lib-list-commits.txt and .github/workflows/maclist-wp4b.yml. Workflow bytes match the supplied file; the commit list is exactly P and C**. Job log establishes both commits, arm64 and the rustc version. [Provenance](tests-lists/mac-provenance.json).

Local fnmetrics --check and ci_test_lists --check exit 0. The three CC/ploc metrics equal round 1: tol_stage.rs:393 advance_sample_checked=14/38, nonlinear.rs:165 nonlinear_with_backend=10/72, levels.rs:304 levels_with_backend=11/58. CI arch fnmetrics/arch_check --crap and tools ci_test_lists pass. arch reports 16 allowed-unmatched test-only modules under its existing rules; E1.12 independently checks every one of the 86 NEON functions without that exemption. [Metrics](metrics-comparison.json), [CI command outputs](ci-required-step-outputs.json).

All six local clippy configurations (host, aarch64-unknown-linux-gnu, aarch64-apple-darwin times default/internals) exit 0 without warnings. Cross-compilation does not claim local ARM runtime; ARM runtime evidence comes from CI. Both clippy configurations pass in all four test jobs. CI is 19/19 success with no ##[error] in the logs; only bench-ab.yml and ci.yml remain.

## Delivery and manual handoff

Delivery: repo/docs/verification/2026-12-11-wp4b-neon-3a20b3e/. All delivered text is UTF-8/LF; zero CRLF files, so no -text .gitattributes patch is needed. SHA256SUMS.json excludes itself and hashes post-redaction bytes; source-hashes.json/input-verification.json retain original-input meanings. Folder strict and docs strict checks exit 0 with zero skipped. Every format was separately checked for UTF-8 decoding, NUL/binary content and residual absolute paths. Generic system-tool installation and CI-runner paths are retained after manual review as non-identifying.

E5.3: **handed to the user and Claude, not a blocker**. In the user main workspace containing the private tool, the user runs the following command and returns exit code plus final output line. This acceptance clone lacks the tool; the AI did not execute it. Claude separately reviews formats outside the tool (rewritten code, relabeled numeric tables, binaries, ZIP) without opening ISO materials. Authorized data/pytest reuse requires no new logs or rerun.

```powershell
python private/tools/iso_material_check.py --check
```

## Corrections and parking lot

64 raw hash lines versus 60 per-job unique lines is a counting clarification. A stale maclist workflow comment says baseline 943c6f5; actual SHA lines, worktree commands and artifacts use 8224c17/C**, a documentation correction. Verifier parser/initial-status procedure corrections are recorded in commands/procedural-corrections.md; no candidate or threshold was changed. Git clone error 5 was resolved by approved escalation, leaving no environment blocker.

PG-3: x86 files may contain other test-helper-only branches without a coverage gate. Scope is not expanded this round; after mainline completion, the user decides whether to add a whole-file coverage >0 gate for cfg(test) functions.
