# WP4b step E independent acceptance

Overall verdict: **FAIL** for candidate `16425cc266e31c6804b55827d0357fda22ca85d7`, baseline `b71c7cc`. No product or scope blocker was found. **3 required MSRV cells remain environment-blocked**; passing other gates cannot waive them. ASTRA-BRIEF-E section 3 explicitly makes unresolved environment blockers an overall FAIL. This is not acceptance of the complete WP4b package, ARM runtime, performance, ISO conformity or a release.

Brief date: 2026-12-09 Asia/Taipei; actual command timestamps are recorded individually. All five input SHA-256 prefixes matched; full hashes are in [input-hashes.json](input-hashes.json). Host: Windows x86_64, stable rustc 1.99.1, MSRV 1.88. No push, CI trigger or commit occurred. Source/input hashes describe originals; delivery integrity hashes describe redacted bytes.

## V1–V9

| Gate | Result | Evidence and limits |
|---|---|---|
| V1 scope and individual commits | PASS | Exactly three commits and six allowed files. Product, workflow, existing docs/tools/API and lockfile diff is empty. Each c1/c2 passes six all-targets clippy cells; c1 hash and c2 normal/dump/py_compile pass. See commits/scope/forbidden-paths and c1-/c2- logs. |
| V2 frozen values | PASS | [Comparison](frozen-values.md): three Rust NEON tuples and Python N/S exactly match supplied CI excerpts. Old/new Python tuples remain in the Rust assertion test. Other Rust constants/Python keys are unchanged. Independent NEON literals, correct field order and disjoint cfg partitions. |
| V3 hash_gate flow | PASS, static | Linux ARM asserts scalar first, then guarded NEON loudness/sharpness. macOS exits dump-only. Keeping unfrozen unchanged is correct: Linux scalar sharpness is frozen, NEON has its own branch; other ARM OSes return early. REQUIRE_NEON still panics when unavailable. |
| V4 py_contract_dump | PASS, local/static | Mutex is the first executable statement in both switching tests and stays held until exit; preceding const declarations do not execute. Drop restores false on normal/unwind paths. New nonignored test is Linux-aarch64-only, guard follows lock, dump-only returns, both backend states/time/time_tail/500 frames/N/S are asserted. Windows normal:1 passed/1 ignored; dump:1 passed/1 filtered. [Actual six lines](windows-py-dump.md). ARM assertion was not executed here. |
| V5 Python | PASS, syntax/diff | py_compile exits0. [Full diff](logs/python-diff.log) changes only the two Linux ARM tuples and allowed comments including the dump-prefix exception. Logic/assertions/dump-only behavior unchanged; pytest not executed. |
| V6 bench labels | PASS, static/compile | Both functions select avx2, else neon, else auto_scalar_fallback. x86 names/labels unchanged. All-targets cross-clippy covers compilation; actual ARM list remains E2.4 work. No bench ran. |
| V7 local/cross gates | FAIL | Stable clippy12/12, fmt, rustdoc, permitted tests and tools pass. MSRV environment cells below remain unresolved. riscv all-targets expected101 diagnostics equal baseline; both lib configurations pass. [Lists](test-list-comparison.md), [diagnostics](riscv-comparison.md), [hash](x86-hash-comparison.json). |
| V8 post-push predictions | PASS, code prediction | 308 actual inventory rows,130/164 references matched,34 missing=28 Python+6 ARM-only; expected exit1,zero ambiguous/ignored references. [Every missing reference](contract-reference-classification.md). No candidate CI run is claimed. |
| V9 parking assessment | PASS, blocker assessment | P1–P5 are not E blockers. Supplied debug/release+llvm-cov excerpt resolves the specific P6 source-value uncertainty, not execution of the new candidate assertions. |

## Six proof items: current evidence versus completion

PASS below means only the designated local/static part. **None of the six complete platform proof items is claimed complete.** No pending requirement is relabeled not applicable.

| Item | Local/static result | Still required |
|---|---|---|
| E2.3 | PASS: labels, x86 invariance, cross-compilation | Actual aarch64 bench list/neon filter during E2.4. |
| E3.3 | PASS: unchanged Linux ARM scalar literals, product code and assertion flow | Post-push ARM forced-scalar hash_gate execution. |
| E3.4 | PASS: literals, cfg, locking/drop guard, assertions; same-run Windows dual dump | Same-CI-run Linux ARM old/new dual dump and new assertions; release/instrumented coverage execution. |
| E4.4 | PASS: frozen source values, cfg/flow, local x86 regression | Actual Linux ARM Rust/Python assertions and macOS dump-only CI. |
| E4.5 | PASS:164 bilingual references,130 mechanical local matches plus34 static classifications, no ambiguous/ignored | Real contracts job must download all inventories and exit0; local expected exit1 is not a passing contracts job. |
| E1.14 Python | PASS: Rust auto constants equal Python new ARM literals and old supplied CI output; syntax/diff | Candidate ARM wheel/pytest and same-run Rust comparison; other py runners. No local Python runtime evidence. |

## Local results and environment blockers

| Test group | Passed | Failed | Ignored |
|---|---:|---:|---:|
| lib-default | 191 | 0 | 0 |
| lib-internals | 191 | 0 | 0 |
| doc-default | 29 | 0 | 0 |
| doc-internals | 29 | 0 | 0 |
| cli | 6 | 0 | 0 |
| integration | 37 | 0 | 1 |
| internals | 48 | 0 | 1 |
| ffi-tests | 29 | 0 | 0 |
| py-normal | 1 | 0 | 1 |
| py-dump | 1 | 0 | 0 |

Both rustdoc warning-denial runs pass. public_api remains299 lines; tools unittest334 pass. arch_check explicitly skips CRAP under --skip-crap; coverage/CRAP remain CI evidence. Existing ignored manual dump/throughput helpers are not contract references. Doctest over-60-seconds messages were progress notices; all completed successfully. Each riscv configuration contains the same14 full diagnostics:13 E0433 fp_environment errors and one lib-test env_tests frames dead_code. Comparison includes child messages, spans, source text, line numbers and rendered diagnostics after only snapshot-root normalization.

| MSRV cell | Exit | Assessment | Evidence |
|---|---:|---|---|
| msrv-native-default | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/msrv-native-default.log) |
| msrv-native-internals | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/msrv-native-internals.log) |
| msrv-linux-arm-default | 0 | PASS | [log](logs/msrv-linux-arm-default.log) |
| msrv-linux-arm-internals | 0 | PASS | [log](logs/msrv-linux-arm-internals.log) |
| msrv-mac-arm-default | 0 | PASS | [log](logs/msrv-mac-arm-default.log) |
| msrv-mac-arm-internals | 0 | PASS | [log](logs/msrv-mac-arm-internals.log) |
| ffi-msrv-native | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/ffi-msrv-native.log) |
| ffi-msrv-linux-arm | 0 | PASS | [log](logs/ffi-msrv-linux-arm.log) |

Native default first failed before rustc -vV could execute (os error5). Approved escalation reached dependency compilation but could not execute the crossbeam-utils build script. One approved Git Bash retry of the same cargo command still failed to link/copy the build executable, exit101. See [escalated log](logs/msrv-native-default-escalated.log) and [Bash log](logs/msrv-native-default-bash.log). Automatic approval review did not reject an action. These are environment failures, not diagnosed product errors. The earlier cargo processes had already exited101 before a Stop-Process attempt; both PIDs were absent, so no process was actually terminated. Remaining cells were attempted with their required commands; no code or gate was weakened.

## Post-push predictions

- test/ubuntu-24.04-arm and coverage-aarch64: green predicted; loudness asserted labels scalar,scalar mosqito_tail,neon,neon mosqito_tail and sharpness scalar,neon. New Linux ARM assertion runs in both; real debug/release+llvm-cov output remains pending.
- test/ubuntu-latest: unchanged AVX2 asserted lines; auto Python-contract dump equals Linux x86 frozen N/S. Scalar is printed only because no Linux x86 scalar Python-contract freeze exists. time hashes remain0xf076bcb342595537,frames500. Linux runtime pending.
- test/windows-latest and macos-15: green predicted, hash dump-only, new Linux ARM test excluded. CI runtime pending.
- py/ubuntu-24.04-arm: the three prior failures use the NEON values observed in the supplied excerpt, so green predicted. Other py runners retain their frozen/dump-only behavior. Actual wheel/pytest jobs pending.
- contracts/ubuntu-latest: after test/ffi/py succeed,164/164 matches and exit0 predicted. Real downloaded inventories pending.
- msrv/two Linux runners: ARM check compiles the new test without executing it; no static new failure identified. Local MSRV blocking does not establish a CI failure, but does fail this acceptance round.
- ffi/four runners and arch/semver/tools/ubuntu-latest: unchanged product/API/workflow/tool inputs support unchanged green predictions. C smoke/header regeneration, semver, coverage, dependency checks and remote execution were not rerun here.

The implementation report's substantive predictions agree with code:0 new red jobs predicted, not0 empirically observed candidate CI failures. The six existing missing Rust references require aarch64 (including macOS); the new assertion requires Linux aarch64. Expanded ignore/cfg_attr search returns four existing helpers, none referenced. Two duplicate-name references are separated by mutually exclusive architecture cfgs, at most one identity per platform/step.

## Corrections, parking and procedure

- C1: implementation section3.1 locates the preserved scalar-sharpness provenance at104–112; actual candidate lines are107–114. Text is unchanged; nonblocking.
- C2: P6's lack of direct source evidence is resolved by supplied CI excerpt section4. This proves old D-final debug and release+llvm-cov hashes agree, not that new E tests have run.
- C4, execution configuration: the original public_api.py command exited1 because build_docs honored the isolated CARGO_TARGET_DIR but collect assumed repo/target/doc. Its existing --doc-dir option pointed the check to this round's newly rebuilt default-feature rustdoc: exit0,299 unchanged lines. Original and corrected logs are public-api.log and public-api-doc-dir.log. No tool or product source was changed.
- C3, audit procedure: first tools unittest used default system Temp for temporary fixtures and passed334 tests. TEMP/TMP was then set to this round's tmp/runtime and the full334 rerun passed; first log retained. No other acceptance workspace or ISO materials were operated on. Early already-running Cargo batches inherited their original environment; subsequent batches use the fixed local temp. tmp/astra-e-run.log was not actively written/overwritten; no opening hash exists and byte invariance is not claimed.
- P1/P2 stale scalar-only comments belong to F/E4.8; P3 may clarify auto selection when refreezing; P4 currently unreachable unfrozen-per-backend branches and P5 old ignore wording are harmless observations. User decides future action; no source edits.
- PowerShell launched Python subprocesses. REQUIRE_AVX2,HASH_GATE_DUMP_ONLY,RUSTDOCFLAGS were scoped to each child environment and removed before constructing the next command environment. Git Bash was used for the one MSRV retry. All four snapshots have distinct CARGO_TARGET_DIRs; only same-snapshot caches are shared, never prior-round binaries. Initial inherited CARGO_NET_OFFLINE=true and MSYSTEM=MINGW64 are recorded.

## User actions and exclusions

[user-actions.md](user-actions.md) lists exact commands for blocked cells and user-only checks. This round remains FAIL until the environment-blocked requirements succeed outside the sandbox. No ISO/data, annexb_validator (including skip/list), golden, MoSQITo parity or private ISO checker was executed. No bench,maturin,pytest,venv,push,CI trigger or commit. These explicitly excluded tasks are not local environment blockers.

Delivery contains [commands.jsonl](commands.jsonl), [commands and exit codes](commands.md), complete logs, comparisons, actual inventories, per-reference classification and audit scripts. SHA256SUMS.json excludes itself and describes final redacted bytes. Finalization records redaction plus strict checks, whole-docs strict check, format/UTF-8 and integrity checks. Inputs and tracked content remain unchanged; only this delivery folder is untracked. No commit/blob-equivalence claim is made.
