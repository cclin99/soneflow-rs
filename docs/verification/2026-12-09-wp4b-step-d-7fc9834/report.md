# WP4b step D independent acceptance

**FAIL: required V3 native MSRV evidence is blocked by the Windows execution environment.** The two native core feature configurations and native FFI check remain unverified. All five ARM MSRV configurations passed. This is one acceptance blocker covering three commands, not a demonstrated product defect. V1/V2/V4–V9 pass within their stated local/static scope. This is not completion of all WP4b proof items or an ARM-runtime acceptance. Fixed candidate `7fc9834772d546db5857fb873a4d004b2d08ce08`; baseline `6b4ff5d`; date 2026-12-09 (Asia/Taipei). Astra performed the executable matrix and independent delegated Astra reviewers performed the static review. Implementation reports were treated as claims and checked against fresh commands/source.

## Results

| Item | Result | Evidence and boundary |
|---|---|---|
| V1 | PASS | Exactly three commits; protected paths unchanged; dispatch enabled only in final simd/mod.rs commit. D1 and D-pre each pass both x86 lib configurations and both ARM clippy scopes in both features. |
| V2 | PASS | x86 fmt, four clippy, two docs, two lib/doctests, CI 12+8 lists, CLI, FFI, API and tools; numeric strings unchanged; no test-list additions/deletions. |
| V3 | FAIL / native MSRV blocked | Both ARM clippy targets, four ARM core MSRV configurations, ARM FFI MSRV and FFI cross-check pass. Three native MSRV checks remain blocked by build-script access denied. RISC-V retains exact baseline diagnostics and expected exit 101; lib passes. |
| V4 | PASS (static) | NEON driver control flow/environment timing/counters and arithmetic match AVX2; every hook CC equal, maximum 18. |
| V5 | PASS | All seven product automatic sites wired through private use_simd; test intent preserved; shared x86 behavior unchanged; actual API/warning gates pass. |
| V6 | PASS (prediction review) | Frozen 23 and 26 call sites checked; D-pre 13 red / 10 green, D-final 23 green is credible. ARM execution remains pending. |
| V7 | PASS | Independent x86 mutation gives exactly four expected failures and exit 101; recording sites symmetric; E4.9 no new exemption. |
| V8 | PASS | New product maximum CC 7/ploc 46; specified functions 11/58,10/72,14/38; all 15 file metrics agree; highest changed-file non-test lines 347. |
| V9 | PASS (scope judgment) | PD1–PD7 assessed; no observed local D blocker. Coverage/CRAP and later work remain open. |

Complete bilingual static evidence: [V4/V5/V8](static-kernel.md), [V6/V7-static/V9](static-predictions.md). Full command/exit table: [command-exits.md](command-exits.md); argv/cwd/env/time: [commands.jsonl](commands.jsonl); machine-parsed summaries: [command-results-summary.json](command-results-summary.json). Input hashes: [input-hashes.json](input-hashes.json). Initial resource failures, interruptions and retry policy: [execution_notes.md](execution_notes.md).

## V1 snapshot and unchanged scope

The exact sequence is `0d63bc522a9209852800601f96ef93bb0b0e6cf6` (batch NEON), `ac3d7611517dc8fba1959e1659c35d49c38de40b` (D-pre automatic selection wiring), `7fc9834772d546db5857fb873a4d004b2d08ce08` (runtime detection). The final diff changes only detection plus directly related docs in simd/mod.rs; use_neon is unchanged. Earlier snapshots keep neon_available false. The protected diff is empty for docs/.github/tests/public API/Cargo.lock/FFI/Python/tools/benches and all three AVX2 files. All nine input hashes match their pinned values. Initial tracked state is clean and final source/input integrity is checked separately; only this delivery folder is added to the reviewed repo.

## V2 exact comparisons

Both candidate lib configurations execute 191 tests, 0 failures, 0 ignored. Tools unittest executes 334 tests, OK. All other counts and every ignored entry are retained directly from logs in command-results-summary.json; existing manual Python dump and stream throughput tests are ignored, not claimed as executed. No required AVX2 guard silently skipped.

| Test-list configuration | Baseline | Candidate | Removed | Added |
|---|---:|---:|---:|---:|
| lib-default | 191 | 191 | 0 | 0 |
| lib-internals | 191 | 191 | 0 | 0 |
| ci-default | 38 | 38 | 0 | 0 |
| ci-internals | 49 | 49 | 0 | 0 |

The list comparison keys each test by its binary and name, includes both lib feature sets and only the authorized 12 + 8 integration lists, and never lists annexb_validator. [Complete sets](v2-test-list-comparison.json).

Both asserted hash lines exactly match the required baseline statements. All six C E1.3 strings and both B2 stream-specific strings match word-for-word (markdown bold removed only when extracting C's table). [Exact comparison](v2-numeric-comparison.json):

```text
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
stream n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
```

## V3 diagnostics

Every snapshot has a separate target directory. MSRV uses --locked. Initial sandboxed +1.88 and +1.88.0 attempts both failed before rustc execution. The installations have byte-identical rustc.exe/cargo.exe and report release 1.88.0 (6b00bc388). Auto-review approved an elevated original +1.88 rerun: all four ARM core configurations and ARM FFI pass in tmp/target-final (retry2), but the three native checks fail to launch/remove/link the generated crossbeam-utils build script. A second approved run in entirely new tmp/target-msrv-clean also fails native default with access denied (os error 5, retry3), before product compilation. It stops there; equivalent-cause duplicate retries are not repeated. The exact Windows cause is not inferred. No global settings, ACL or security settings are changed. The two ARM platforms are clippy/check only, never executed. Native tests require AVX2 via environment.

Acceptance blocker B1 comprises `cargo +1.88 check --all-targets --locked` in soneflow, its `--features internals` variant, and the same default command in soneflow-ffi. Their required exit0 evidence is missing; earlier launch failures are retained, not waived. [Recovery details](execution_notes.md) and command logs distinguish these failures from the expected RISC-V/mutation exit 101.

| Features | Baseline diagnostic occurrences | Candidate occurrences | Complete set |
|---|---:|---:|---|
| default | 15 | 15 | identical / 相同 |
| internals | 15 | 15 | identical / 相同 |

The exact requested human-readable RISC-V commands are retained, plus supplemental JSON-format runs. Comparison includes target, error code, level, complete message, every primary/secondary file:line:column span and nested child diagnostics, not just totals. [Full comparison](v3-riscv-diagnostics-comparison.json). All-targets exit 101 is expected; no added or removed diagnosis. --lib exits 0 on both feature sets. Ordinary passing builds introduce no unused warnings.

## V7 mutation and safety

Only the product levels_fast counter call and its now-unattached cfg(test) attribute are removed in tmp/mutation. The hook recorder remains. [Exact diff](v7-mutation.diff). With a distinct target directory, REQUIRE_AVX2=1 cargo test --lib exits101 and fails exactly:

- `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly`
- `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit`
- `zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence`
- `zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore`

All four consume simd_fast_blocks; expected normal group/block counts become 0 while the hook recorder stays reachable. No additional failing test or dead_code warning appears. This proves x86 counter sensitivity; ARM placement is established statically. [Result](v7-mutation-results.json).

E4.9: 15 new unsafe blocks with 15 comments, one new unsafe fn with one Safety section; zero new allow/expect. Separately, three old unsafe blocks receive comments and two old module expects are removed. All15 changed files remain below 550 non-test lines. Full per-file/function tables are in the static appendix.

## Corrections and parking lot

No source repair was made. Six correction categories do not change the predicted red/green outcomes:

1. AVX2 already has BatchTolAvx2Snapshot; the NEON difference is whole-struct argument passing.
2. G1–G6 guard call lines are 260/348/367/392/411/443, each +1 from the report.
3. annexb_validator also runs in CI test, not only coverage/arch.
4. First-auto rationale must include api_errors valid-input backend paths and low_freq/nl_zero tolerant numeric pins.
5. TOL is 7 × 4 with no tail; NL is 5 × 4 plus one scalar tail.
6. CC 8 needs about 29.949% coverage for CRAP 30; 30.5% is sufficient but not the exact minimum.

PD1 reconstruct coverage remains a later E1.12 concern; PD2 ARM NL due instrumentation, PD3 stale documentation assigned F, PD4 equivalent test spelling, PD5 actual merged CRAP, PD6 restricted validator evidence, and PD7 Option::expect lexical distinction remain parked with the judgments in the appendix. The arch_rules comment versus arch_check test-classifier behavior is an additional already-identified parking item. None is silently waived; E1.12's every-function requirement is not claimed met.

## Scope limits

No ARM executable was run. Cross-check/clippy is compile evidence only. The 23 red/green outcomes, ARM parity and bitwise stream/batch equality, real Python values, nonzero per-function coverage and merged CRAP remain pending future ARM CI. `arch_check --skip-crap` explicitly skipped CRAP. Performance and later E/F work were not performed. Linux ARM Python is expected to fail only `test_bitwise_contract_n_and_time_axis` (test_smoke.py:89→59), `test_bitwise_contract_mosqito_tail_init` (97→59), and `test_cross_language_sharpness_hashes` (test_sharpness.py:367); `contracts` then skips. The authorized E4.5 and E1.14 Python deferral is preserved. Rust NEON frozen tuples remain `(0,0,0)`; this review does not claim a frozen NEON hash gate. The disposable workflow remains as required for D.

No ISO material was opened or processed. `annexb_validator` was excluded even from `--list`; its CI placement is test/coverage/arch. No restricted test, data-reading generator, setup script, ISO checker, bare soneflow/workspace cargo test, benchmark, commit or push was executed. The only unqualified test command was the expressly authorized FFI command in its own crate.


## Proof-index accounting

The proof map below states this round's evidence and preserves the plan's later gates; it does not redefine any completion criterion.

| Proof items | This round |
|---|---|
| E1.1–E1.5, E1.8–E1.10, E1.14 FFI | Local x86 regression and static ARM prediction reviewed; actual ARM results pending as explicitly out of scope. |
| E1.6, E1.7, E1.13 | Existing configuration/kernel tests retained; local safe tests run; no new claim of repeating prior ARM evidence. |
| E1.11–E1.12 | Later ARM mutation and per-function coverage/CRAP pending; local V7 is only its specified x86 counter experiment. |
| E2.1–E2.4 | Performance preregistration/tooling/labels/formal measurements are not this local D round; no benchmark run. |
| E3.1–E3.2 | Unchanged scope plus current x86 tests/hash checked; historical A evidence is not rerun/relabelled. |
| E3.3–E3.4 | ARM scalar/NEON hash evidence and E refreeze pending. |
| E3.5 | All authorized local safe tests checked; user-only/ARM CI remain separate. |
| E3.6 | x86 performance pending later phase, not measured. |
| E4.1–E4.3 | Public API check and unchanged API/FFI paths; no semver CI or cbindgen execution claimed. |
| E4.4 | E-phase freeze intentionally unchanged. |
| E4.5 | Authorized deferral to E; local bilingual/reference tools pass. |
| E4.6 | Local metrics/architecture subset passes; merged ARM coverage/CRAP pending. |
| E4.7–E4.8 | Global CI/workflow removal and F documentation are later work; protected paths unchanged here. |
| E4.9 | Current D diff safety/exemptions and cross-clippy checked; five ARM MSRV checks pass, three required native MSRV checks blocked (B1). |
| E5.1–E5.2 | This bilingual independent local acceptance and redacted evidence delivery. |
| E5.3 | ISO checker and restricted checks handed to user; never run by agents. |

## Blocked native MSRV follow-up / native MSRV 阻擋後續

After the Windows execution environment is resolved, rerun these three required checks. They were not rerun after the failed clean-target attempt. Replace `<workspace>` with this acceptance workspace root; the local ASTRA-DONE.md supplies the concrete path. This does not authorize changing ACL or security settings. Keep the frozen candidate and retain each exit code.

Windows 執行環境排除後，重跑以下三組必要檢查；本輪乾淨target仍失敗後未再重試。`<workspace>`替換成本輪工作目錄（本機ASTRA-DONE.md已填具體路徑）。不要求修改ACL或安全設定；保持固定候選與各命令exit紀錄。

```powershell
Set-Location '<workspace>'
$taskRoot = (Get-Location).Path
$env:CARGO_BUILD_JOBS = '1'
$env:REQUIRE_AVX2 = '1'
$env:HASH_GATE_DUMP_ONLY = '0'
$env:CARGO_TARGET_DIR = Join-Path $taskRoot 'tmp/target-msrv-user-rerun'
$env:TEMP = Join-Path $taskRoot 'tmp/process-temp'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
Set-Location (Join-Path $taskRoot 'repo/soneflow')
cargo +1.88 check --all-targets --locked
Write-Output "native-default exit=$LASTEXITCODE"
cargo +1.88 check --all-targets --locked --features internals
Write-Output "native-internals exit=$LASTEXITCODE"
Set-Location (Join-Path $taskRoot 'repo/soneflow-ffi')
cargo +1.88 check --all-targets --locked
Write-Output "native-ffi exit=$LASTEXITCODE"
```

## User-only ISO checks / ISO 交使用者執行

These were **not executed**. Run only in your licensed, material-complete checkout. The audit clone has no private ISO checker/materials. Paths below are relative to that checkout; `Set-Location` states the working directory. These checks are not silently counted as PASS in D's local verdict.

以下均**未執行**，交使用者本人在具授權材料的完整工作副本執行；本驗收 clone 沒有 private checker／材料。路徑相對該副本，先以 `Set-Location` 固定工作目錄；不把未執行結果算成本輪通過。

```powershell
Set-Location '<licensed-checkout>\soneflow'
cargo test --test annexb
cargo test --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
Set-Location '<licensed-checkout>\soneflow-py'
python -m pytest tests/test_parity_mosqito.py
Set-Location '<licensed-checkout>'
python private/tools/iso_material_check.py --check
```

The excluded CI-specific command, also user-only, is `cargo test --test annexb_validator -- --skip csv_` from `soneflow/`; this review did not run or list that binary. `tools/gen_golden.py`, `tools/golden_manifest.py` and `tools/setup_env.sh` were prohibited and not needed for this local review; no regeneration is requested. Official program/Annex B/text inspection and every other data reader remain outside the agent's permitted work. Future ARM CI collection and performance need their own authorized later phase; this delivery starts neither.

被排除的 CI 專用命令亦交使用者執行：在 `soneflow/` 跑 `cargo test --test annexb_validator -- --skip csv_`；本輪沒有執行或列出該二進位。`tools/gen_golden.py`、`tools/golden_manifest.py`、`tools/setup_env.sh` 都禁跑且本輪不需要，不要求重新生成資料。官方程式／Annex B／標準本文與其他資料讀取程式仍在代理權限外。ARM CI 取證及效能量測另屬後續授權階段，本交付不啟動。


## Execution deviations

Initial concurrent clean builds exhausted memory and were rerun serially with CARGO_BUILD_JOBS=1; the original failures and interrupted commands remain documented. The first public_api call used the tool's hard-coded doc path despite an isolated Cargo target; its original exit1 and both corrected checks are retained. The first tools-unittest invocation used Windows default temporary directories outside the workspace; the test contexts cleaned them up. It was rerun with workspace TEMP/TMP/TMPDIR and passed. This is a disclosed process-boundary deviation, not a claim of zero outside-workspace activity. See execution_notes.md for precise limits.

## Delivery verification

The mutating redaction pass, strict delivery-folder pass, and strict entire-docs pass all exit0. Their complete outputs are in logs/delivery-*.txt; no file is skipped and no encoding warning occurs. Every delivered file was independently UTF-8 decoded; no binary/archive is delivered. Manual review also replaces the standard MSVC installation prefix and commit author identity in preserved diagnostic/metadata logs; manual-path-audit.json lists the handling and contains no remaining absolute drive path. Input hashes retain original input meanings; SHA256SUMS.json hashes the final redacted delivered bytes and excludes itself. Source tracked/cached diffs are empty and all nine input hashes still match. No commit or push was made.
