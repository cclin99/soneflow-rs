# Supplementary inspection and orchestration exits

The formal gate argv, environment, cwd and exits are in commands.jsonl. This ledger records the supporting shell inspections and orchestration calls, which are not product gates. Tool write_stdin calls only retrieve output from already listed processes; apply_patch creates task scripts/notes, with no shell exit code. All cwd values are the audit workspace unless a gate record says otherwise.

| Shell command / operation | Observed process exit | Notes |
|---|---:|---|
| Get-Content inputs/ASTRA-BRIEF-D.md | 0 | Complete acceptance brief |
| Get-Content the iso532-rust-verification and efficient-file-reading SKILL.md files | 0 | Read-only skill instructions; acceptance brief takes precedence |
| Get-Content inputs/BRIEF-D.md and inputs/plan-excerpt-D.md | 0 | Combined output truncated; relevant remaining ranges read below and by delegated reviewers |
| Get-Content BRIEF-D skip125; C-ADDENDUM; repo/AGENTS.md; ci.yml skip65 first65 | 0 | Missing AGENTS produced nonterminating PowerShell error; applied verbatim brief rules |
| python tmp/verify_d.py preflight | 0 | All recorded child commands exit0 |
| Get-Content batch_checked/avx2.rs skip55 first22; initial-status/toolchain logs | 0 | Confirm mutation call location and setup |
| python tmp/verify_d.py native (initial concurrent attempt) | 1 | Intentionally terminated after environment OOM; unfinished child status not inferred |
| python tmp/verify_d.py intermediate d1 (initial concurrent attempt) | 1 | First child101 logged; then intentionally terminated |
| python tmp/verify_d.py intermediate dpre (initial concurrent attempt) | 1 | First child101 logged; then intentionally terminated |
| python tmp/verify_d.py base (initial concurrent attempt) | 1 | First child101 logged; then intentionally terminated |
| Get-Content initial D1/lib and candidate/clippy logs; repo/Cargo.toml | 0 | Diagnose OOM |
| Get-CimInstance Win32_Process filtered to task Python command lines | 1 | Access denied; no mutation |
| Python psutil inventory of exact verify_d.py orchestrators | 0 | Read-only process identification |
| Python psutil suspend/kill only exact task orchestrators and their descendants | 0 | Task-specific PIDs printed; no global process-name kill |
| python tmp/verify_d.py native (jobs1 retry) | 0 | Gate-level public_api path error is separately retained; orchestration itself completed |
| python tmp/verify_d.py tools | 0 | All child results recorded; initial strict redaction1 is preserved |
| Read C parity lines/B2 lines72–84 and first150 plan lines | 0 | Numeric/proof-index reference |
| Read C max-abs matches and arch log tail | 0 | Numeric reference and explicit skipped CRAP |
| Python psutil virtual memory and compiler-process inventory | 0 | Read-only environment recovery check |
| Read tools unittest/initial-redaction/arch log excerpts | 0 | Confirm334 tests and path-only redaction failure |
| Read static-kernel first130 lines plus psutil current compiler/test inventory | 0 | Static output inspection and live progress |
| Read static-kernel remaining lines; unittest summary matches | 0 | Complete appendix inspection |
| python tmp/queue_remaining.py | 0 | Completed all initial remaining child gates, including expected mutation101; child exits preserved |
| Read candidate-lib tail and full static-predictions report | 0 | Corrected earlier unverified191-versus363 verbal count; actual count191 |
| Read preflight log and final-commit diff | 0 | Three-commit scope check |
| Read redact_paths first175 lines and internals test/doc tails | 0 | Redaction behavior and actual counts |
| Python psutil inventories of current test/compiler PIDs and elapsed CPU times | 0 each | Multiple read-only progress checks; never terminate unrelated processes |
| Read default-CI result/ignored lines and static command-ledger tails | 0 | Confirm ignored dump and delegated command status |
| Read selected Cargo.toml restricted-test metadata and BRIEF-C lines60–138 | 0 | Only manifest metadata; no banned test source or data read |
| Read recent commands.jsonl records | 0 | Progress and exact environment check |
| Read public_api failure log and public_api.py first145 lines | 0 | Hard-coded target/doc mismatch identified |
| Python run('v2-api-explicit-doc', public_api --doc-dir ... --check) | 0 | Underlying gate exit0,299 lines |
| Read hash/parity/stream-specific/API logs | 0 | Actual strings confirmed |
| Read internals-CI and FFI test-result/ignored lines | 0 | Explicit ignored throughput test |
| Read execution_notes final lines before adding root/API notes | 0 | Delivery note inspection |
| python tmp/post_d.py | 1 | API/source/analysis stages0; report guard correctly refused unresolved MSRV rather than emitting PASS |

Every read-only psutil progress inventory returned0. The root supervisor's separate read-only commands and the two static reviewers' detailed command ledgers are disclosed in execution_notes.md and static-*-commands.jsonl. Initial interrupted child commands have an explicitly unavailable natural child exit, not a fabricated zero; their completed replacements are the acceptance evidence.

## Integration and recovery shell calls

| Command / operation | Exit | Notes |
|---|---:|---|
| Read verify_d.py/post_d.py/execution_notes tails | 0 | Resume current matrix state |
| Read full V2–V9 brief tail, finalize_d.py and inspection ledger | 0 | Delivery requirement review |
| Read build_delivery.py first210 and analyze_d.py tail130 | 0 | Check report and comparison implementation |
| Read brief first80, report-builder tail80 and redact_paths first125 | 0 | User-only checks and redaction behavior |
| Python ast.parse report-builder draft | 1 then 0 | Task-script indentation typo corrected; no product file changed |
| Python ast.parse four task scripts | 0 | Syntax review after ignored-result extraction correction |
| Read recent commands and static-predictions tail | 0 | Scope and actual cross-target progress |
| Read failed MSRV log/toolchains and Get-Command cargo/rustup | 0 | Confirm launch denial before rustc |
| Get-Item toolchain directories; rustup run 1.88.0 rustc -Vv | 0 | Compiler release confirmed |
| Python toolchain path metadata using unavailable is_junction | 1 | Python-version API mismatch; read-only |
| Python toolchain path metadata without is_junction | 0 | Both directories and rustc files present |
| Python ast.parse verify_d.py after MSRV retry addition | 0 | Task-script syntax checked |
| Inline Python toolchain-hash command | 1 | Shell quoting syntax error; no child check executed |
| python tmp/msrv_metadata.py; read its log | 0 | Proper script rerun; toolchain rustc/cargo hashes match |
| python tmp/early_diag.py; read comparison log | 0 | Both complete RISC-V diagnostic sets equal |
| Read mutation diff, API final tail, matrix coverage, static-report excerpts and MSRV failure tails | 0 each | Report integration and environment diagnosis |
| Python ast.parse complete_d/analyze_d/build_delivery task scripts | 0 | Task-script syntax |
| python tmp/verify_d.py msrv-original (require_escalated, auto-review approved) | 0 | Child ARM5 pass; native3 environmental101, all retained |
| Get-Item/Get-Acl generated crossbeam build-script and optional Rust env entries | 1 | File absent when inspected; no ACL/security change attempted |
| python tmp/verify_d.py msrv-clean (require_escalated, auto-review approved) | 1 | Fresh native default101; runner stops before duplicate checks |
| python tmp/stop_after_native.py | 0 | Runner already ended naturally; no process stopped |
| Read fresh-target native failure log | 0 | Same build-script access denied before product compilation |
| Python UTF-8 replacement-character audit of only this evidence folder | 0 | No replacement characters found |

Repeated session polls are read-only tool operations, not new shell commands. All task-specific process inventories in this integration stage returned 0.

## Delivery closure shell calls

| Command | Exit | Notes |
|---|---:|---|
| python tmp/prepare_reports.py | 0 | Final analysis and FAIL report generation both0 |
| python tmp/finalize_d.py delivery (first pass) | 0 | Redaction, folder strict and entire-docs strict0; initial166-file manifest verified |
| root complete read of report.zh-TW.md | 0 | Read-only final-scope review |
| python tmp/delivery_polish.py | 0 | Quote placeholder paths and record supervision; output-only change |
