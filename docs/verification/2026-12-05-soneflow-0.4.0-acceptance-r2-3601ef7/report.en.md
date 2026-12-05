# soneflow 0.4.0 independent acceptance, round 2

**Verdict: PASS within the authorized scope; 0 blockers. Acceptance-command corrections C1 and C2 are retained. User-only items remain explicitly unverified.**

Tested commit `3601ef702b1ae71a548b075c9de0bc155ffc950e`; baseline `v0.3.0` (`ab4b6dfd1163f71d975bab0eb101ad9b64c0083d`); CI run `47524397813`; independent verifier Astra; 2026-12-05, Asia/Taipei.

The five fixed completion criteria are version/documentation/release readiness, unchanged outputs, compatible interfaces, review of existing performance records, and CI/acceptance. BRIEF-r2 §0 applies: documentation rounding/wording errors are corrections; all remaining acceptance work continues even if a blocker is found. The first-round FAIL is not inherited. No product, tests, frozen values or thresholds were changed. No performance measurement, push, tag, release or CI trigger was performed. ISO/data work remains user-only.

The new diff proves `03ee16c..3601ef7` changes exactly one line in each README; product, tests, tools, CI and other documentation/metadata are unchanged. Evidence reuse is limited to BRIEF-r2 §1.3. “First-round evidence” below means `../2026-12-05-soneflow-0.4.0-acceptance-03ee16c/evidence/`. Its original tested SHA remains explicit; reused tests are not described as newly executed.

## 1. Version, documentation and release readiness — PASS

New execution: scope-stat and unchanged-code-tests-tools exit 0, confirming the two README lines only. Both line 320 values are now `8.1e-5`, correctly rounded directly from T13 `8.146904925861459e-5`; first-round B1 is fixed. Every sharpness figure was checked again: stationary absolute `0.0005244657804821529 → 5.2e-4`, relative `8.146904925861459e-5 → 8.1e-5`; TV tail absolute `0.005808081624216754 → 5.8e-3`, relative `0.0006817898956110787 → 6.8e-4`; formula `2.616065224087066e-15 → 2.6e-15`; full zero-state `3.7194754979726774 → 3.7`. After trimming 100 frames its maximum difference equals the tail maximum. Five stationary/four TV signals, 250/1000/4000/8000 Hz, exclusion of N < 0.1 or MoSQITo S = 0, and the `1e-3*S+1e-4` bound agree with the synthetic tool and JSON. Evidence: `evidence/readme-numeric-audit.json`, `sharpness-synthetic-spec.log`.

Reused from round 1: 0.4.0 in the three crates/Cargo.lock/CITATION, sentence-level CHANGELOG review and unchanged Tools wording, ROADMAP/RELEASE-CHECKLIST/package descriptions, bilingual BEHAVIOUR-CONTRACTS and test references. Evidence: `static-audit.json`, `release-metadata-diff.log`, `doc-pairs.log` (exit 0). T13 exited 0 with `PASS formula_max_rel=2.616e-15 violations=0`; all fields except versions match the supplied result (`t13.json`, `t13-comparison.json`). The wheel was built from 03ee16c; product code is unchanged in this round. The observed TypeError was `n must be a number or a C-contiguous 1-D float64 ndarray`. No new wheel/T13 run was required. Tag/GitHub release are outside this round.

## 2. Unchanged outputs — PASS

Reused from round 1: local Rust debug/release hash_gate exit 0, both loudness and sharpness asserted; Python whitelist 84 passed with zero/tail/sharpness asserted on Windows; internals simd_parity 2 passed. Evidence: `hash-debug.log`, `hash-release.log`, `python-contract.log`, `rust-internals-tests.log`. Windows frozen values apply only to this machine.

The reused unchanged frozen values, zero product diff from cf4e0a7 to 03ee16c, identical supplied MSTAT rows, this round's zero product diff and new two-architecture CI assertions support the specified frozen-output contract, not a proof of equivalence for every input. No data-reading MSTAT program was executed.

New CI review: ubuntu-latest Rust loudness/sharpness log:6439–6440 and Python :8121–8128; ubuntu-24.04-arm Rust :10886–10887 and Python :9997–10004 are all asserted. macOS/Windows CI dump-only is the documented design and is not counted as an assertion pass. Evidence: `evidence/scope-ci-summary.json`.

## 3. Compatible interfaces — PASS

New MSRV execution, all natural exits: `cargo +1.88.0 check --workspace --all-targets --locked --offline` exit 0; `cargo +1.88.0 check -p soneflow --all-targets --features internals --locked --offline` exit 0; Rust 1.87 with `--ignore-rust-version` exits 101 as required, because `slice_as_chunks` at `soneflow/tests/common/mod.rs:78:31` is unstable (E0658). Separate t188/t187 targets were used. Check only compiles; it does not execute ISO tests. Evidence: `evidence/msrv*.log`.

New local `venv-py` execution of `python tools/public_api.py --check`: exit 0, `public_api: ok (297 lines)`. A separate tapi target and repo/target junction keep all artifacts under the acceptance root. Pip freeze confirmed SciPy 1.17.1, formally reinstalled by the assigner; venv-mosq was unchanged.

The new CI semver log:1923–1925 explicitly checks v0.3.0 → v0.4.0 in patch mode, 229 pass/31 skip, no semver update required. Reused round-1 evidence establishes Rust API +31/−0, C header +103/−1 (the only modification is line 1 em dash → `--`), identical cbindgen 0.29.4 regeneration, ASCII/LF, unchanged Python requires-python/abi3-py39, and allowed pytest 84 passed. Evidence: `api-diff.log`, `header-diff.log`, `cbindgen-comparison.json`, `python-all-allowed.log`.

## 4. Existing performance records — PASS

Reused first-round independent calculations in `static-audit.json` and `input-integrity.json`; no new measurement. Relative to the v0.3.0 README, batch scalar +1.32445%, batch AVX2 +2.02807%, stream scalar −0.51806%, stream AVX2 +0.78780% are all below 3%. The second t1 AVX2 round's +3.672% tripwire was retained.

For the 30 paired rounds, old/new means are 90.947377400/90.833046961 ms; mean difference −0.114330439 ms, sample SD 0.428092198 ms, SE 0.078158585 ms, upper bound mean+1.699·SE = 0.018460996 ms (+0.020298547%), below 3%. All 30 pairs and alternating order are present. No selection is evident in supplied records; missing per-round raw estimates/logs prevent proving that no unrecorded runs existed. Decision D-P adds no new release performance gate. README has no aarch64 timings.

## 5. CI and acceptance — PASS

New CI headSha is correct; 17/17 jobs succeeded. `scope-ci-summary.json` records the input hash and exact log locations. Reused first-round results: unchanged architecture rules, contracts 159/159, tools strict redact clean; local fmt, default/internals clippy, lib 186, docs 29+29, CLI 6, default integration 36+1 ignored, internals 44+1 ignored, tools unittest 244, doc_pairs, gen_tables 601 and weights 240 unchanged (all exit 0). The ignored manual freeze dump and silence throughput tests are not claimed as executed. Release rlibs for both required features have 20 pow relocations; the additional wheel default rlib also has 20. All three llvm-objdump commands exited 0. See first-round commands.md, individual logs and static-audit.json.

New execution: FFI `cargo test --offline --features test-panic` exit 0, 17+6+6 = 29 passed, with zero unit/doc tests; release build exit 0. The existing VS2022 BuildTools (MSVC 14.44.35207) initialized the compiler environment. Both Windows `/W3` C smoke compilations and executions exited 0. smoke printed `sharpness ok` and `smoke ok: frames=500`; quality_v1_smoke printed both native ABI/layout/sharpness PASS lines. `chcp` was 950. The only C4819 originated at `tests\smoke.c(1)`; `include\soneflow.h` emitted none. This is registered WP3 #7. Evidence: `evidence/ffi-test-panic.log`, `ffi-release-build.log`, `c-smoke-summary.json` and the four c-compile/c-run logs.

New mutation preparation is complete: mut2 was archived from 3601ef7, preserving old mut. The new --list contains the exact same 60 selected names. Unmutated `cargo test --offline --test hash_gate -- --nocapture` naturally exited 0 with both loudness and sharpness asserted (HASH_GATE_DUMP_ONLY unset). mut2 git status/diff are clean. The precise foreground command/environment are in `evidence/mutation-command.json`; the fixed whitelist is `--lib --test sharpness --test stream_sharpness --test hash_gate --test api_errors --no-fail-fast --offline`, one job. After the user's quiet-machine confirmation, all 60 candidates completed naturally: **59 caught, 1 unviable, 0 missed, 0 timeout**. Every fixed candidate has exactly one outcome, with no outcome-driven reruns or replacement candidates. Formal `--cargo-arg` restricts both build/test to the five targets/offline; test retains no-fail-fast. Every actual phase argv was audited. The full tool baseline passed 199 tests (lib 186, api_errors 10, and one in each other target); the default automatic test timeout was 520 seconds, unchanged.

The sole unviable candidate is numeric_fault → Default::default() at `soneflow/src/sharpness/mod.rs:255:5`: build exit 101/E0277 because SoneflowError does not implement Default. No test ran for it. It is not counted as caught or as coverage of the registered unreachable mapping branch. No missed mutants exist, so the equivalent/registered-unreachable/test-gap survivor categories are empty. No timeout or infinite-loop classification exists. The generator emitted no assignment-only sharpness-write-branch candidate; this limitation remains explicit. A finite candidate set is not a proof against all possible mutations. Final mut2 status/diff are clean.

Per-candidate outcomes, natural statuses, commands and output tails are in `evidence/mutation-audit.json`, `mutation-phase-commands.md`, `mutation-classification.json` and `mutants.out/`; the interrupted preliminary flow is separately retained in `interrupted-mutants.out/`.

## Findings

There are 0 blockers; all five completion criteria hold within the authorized scope. C1/C2 are acceptance-tool/command corrections, not product-output, existing-test or performance failures. First-round B1 is fixed and is not inherited.

Correction C1 (command reproducibility): the redacted first-round command-records exclusion regex contained `<UNC_SHARE>`. Reusing it produced 62 candidates in the initial listing (tool exit 0, selection assertion exit 1). The same two omitted names were reconstructed using `[.]`/`[(]`/`[)]` character classes to avoid UNC-like backslashes. The second listing exited 0 and all 60 names exactly match round 1. Omissions remain LoudnessStationary::sharpness_din returning Ok(-1.0) and FrameEmitter::frame_sharpness returning -1.0; their 0/1 alternatives and all numeric operators/boundaries remain included. Both the initial listing and the first-round delivery were preserved. No outcome-based selection occurred. Evidence: `evidence/mutation-selection.json`, `mut2-list.log`, `mut2-list-selected.log`, `mutation-command-redaction-check.json`.

Correction C2 (launch/command scope): initial `--in-place --jobs 1` exited 1 during argument parsing, before any cargo/mutant execution. Removing redundant jobs exposed a tool build command, `cargo test --no-run`, without selectors, contrary to the literal brief restriction. The flow was stopped immediately upon discovery. That build exited 0; only an allowed unmutated whitelist baseline test subsequently started and was interrupted without a natural exit. There were no mutant outcomes/diffs or restricted-test executions; mut2 was clean. Original interrupted logs are retained. Local --help and the assigner's confirmation supported formal `--cargo-arg` options applying the same five targets/offline to both build/test. The new --list still has the same 60 names, and both actual commands were checked immediately. This corrects command scope, not an unfavorable mutation outcome; the subsequent full baseline passed naturally. Evidence: `mutation-setup-corrections.json`, `mutations.log`, `interrupted-mutants.out/`, `mutants.out/`.

Environment/evidence handling: vswhere stdout was CP950; the initial UTF-8 parser error was corrected from the same bytes. MSVC interpreted C source under chcp 950 but redirected diagnostics as UTF-8; original bytes restored the Chinese message without recompilation. The VsDevCmd vswhere PATH warning was nonfatal, as demonstrated by compiler/smoke success. C4819 at tests/smoke.c(1) is existing WP3 #7, not a new product finding.

Parking lot: no new product item was added; existing registrations, including WP3 #7, remain unchanged and are not repaired in this round.

## User-only work

These U items do not count as failures. The user must execute them personally on the tested snapshot with lawfully held materials; the agent did not execute or process their output:

1. `cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`
2. `python -m pytest soneflow-py/tests/test_parity_mosqito.py -v`
3. `python private/tools/iso_material_check.py --check`
4. Build and scan release DLL/static library/wheel with antivirus enabled, recording product/version and artifact SHA-256.

## Unverified scope and delivery boundary

Linux/aarch64/macOS facts rely on supplied CI records. Remote settings, tag/release, official materials and antivirus were not verified. New delivery contains text/JSON only, no wheel/exe/obj/rlib, input copies or ISO materials. Original input/binary hashes retain their original meaning; the new MANIFEST hashes the redacted delivery. Formal delivery runs normal redaction and --check --strict, requiring clean/exit 0 and inspection of skips, warnings and formats before MANIFEST generation. Actual records are in commands.md and evidence/delivery-checks.json; regexes, whitelist and all 60 names are checked unchanged after redaction. Read-only verification of the first-round MANIFEST found 98 entries, zero missing/mismatch/unlisted files, and unchanged SHA-256 `8bd579fa820c4faf71958a14853ddbe816f03e7816de8fcb76e9486d9f20f034`. Every delivered file is checked as UTF-8, with no uncovered binaries, ZIP or non-UTF-8 files. MANIFEST hashes the final delivered text bytes.

Mutation natural completion time (Asia/Taipei): `2026-12-05T23:46:57.511359+08:00`. The directory date is this round’s acceptance start date, 2026-12-05.

Source closeout detail: the first git status after cargo-mutants naturally finished showed four M entries while diff exited 0. Each file's raw worktree bytes matched its HEAD blob and hash-object --path exactly. Normal refresh and one-shot autocrlf=false refresh still reported needs update. Only those four proven-identical blobs were re-recorded in the index stat cache (one-shot autocrlf=false add --renormalize), with no checkout/reset or source write. Raw SHA-256 values were unchanged; subsequent normal status was empty and diff exited 0. Evidence: mutation-restoration-bytes.json, snapshot-metadata-audit.json and the corresponding commands.

mut2 is an independent temporary Git commit created from the 3601ef7 archive; its commit ID is not presented as the tested SHA. Git objects for all three product directories (including all whitelist tests), CI, Cargo and both READMEs match the tested SHA. The sole tools-tree difference came from initial git add normalizing tools/architecture-controls.json from CRLF to LF (678 CR bytes). Its worktree raw bytes still exactly match the tested Git blob. This is not a formal-run before/after content change or a mutation build/test input. The initial whole-tools-tree comparison assertion failure (exit 1) is explicitly retained; no product change or test rerun followed. Original native-artifact hashes are in native-artifact-provenance.json.
