from auditlib import *
import collections
entries=[json.loads(x) for x in (ROOT/'tmp/command-ledger.jsonl').read_text(encoding='utf-8').splitlines()]
rel=OUT.relative_to(REPO).as_posix()
lines=['# Command ledger / 指令紀錄','',
'All acceptance commands below ran inside this workspace. `argv` is a JSON argument array (not shell text); this preserves spaces, literal backticks and quoting exactly. Paths may be replaced by the repository redaction tool in the delivered copy. Full outputs are in the linked evidence files; tails are retained below. The original-source hashes retain their original meaning after redaction.','',
'All build/test/check/clippy/doc commands use offline operation. The common runner environment sets TEMP/TMP under the workspace, CARGO_NET_OFFLINE=true and PYO3_PYTHON to venv-py; VIRTUAL_ENV and HASH_GATE_DUMP_ONLY are unset. The semver command uses CARGO_NET_OFFLINE because its CLI has no --offline switch. Ordinary CARGO_TARGET_DIR=tc; dedicated overrides are recorded per call. No forbidden integration target, parity pytest, data-reading program, material checker, performance measurement or mutation test was executed.','',
'## Entry points and file operations','',
'Working directory for these entry points is the acceptance workspace; repository commands use repo unless noted. These scripts are delivered in evidence and contain the exact input-file reads and subprocess argument construction. Reading source/input files for audit is distinct from executing a benchmark or material checker.','',
'| Invocation / operation | Exit / result |','|---|---|',
'| Read ACCEPTANCE-BRIEF.md with Get-Content -LiteralPath ... -Raw; read bounded missing ranges after tool display truncation | 0; full brief read |',
'| Initial Python SHA-256 audit: hash INPUTS-MANIFEST.sha256 first; parse its relative paths; hash all 3830 input files; compare unlisted paths; hash brief | 0; initial-integrity.json |',
'| venv-py/Scripts/python.exe -B tmp/static_checks.py | 0; repeated after audit-script refinements, final invocation separately logged |',
'| venv-py/Scripts/python.exe -u tmp/build_checks.py | 0; all subprocess results below; two initial MSRV errors retried separately |',
'| MSRV authorized retry runner: same workspace/internals argv and environment as initial calls | 0 for both; escalation outputs retained |',
'| venv-py/Scripts/python.exe -B tmp/metrics_checks.py | 0; final invocation separately logged |',
'| venv-py/Scripts/python.exe -B tmp/ci_checks.py | 0; CI source-line index and original hashes |',
'| venv-py/Scripts/python.exe -B tmp/documentation_checks.py | 0; final invocation separately logged |',
'| venv-py/Scripts/python.exe -B tmp/changelog_audit.py | First draft 1 (f-string backslash syntax); corrected and final 0; no tested file changed |',
'| venv-py/Scripts/python.exe -B tmp/number_audit.py | 0; final invocation separately logged |',
'| Inline extra-check draft using python -c | 1 (shell quoting); replaced with explicit script file |',
'| venv-py/Scripts/python.exe -B tmp/extra_checks.py | 0 |',
'| venv-py/Scripts/python.exe -B -u tmp/refresh_audits.py | 0; runs five final audit scripts, subprocess entries below |',
'| venv-py/Scripts/python.exe -B tmp/location_grep.py | 0; 48 before/after git grep calls below |',
'| venv-py/Scripts/python.exe -B tmp/post_checks.py | 0; collection/pow/integrity assertions and required exit checks |',
'| venv-py/Scripts/python.exe -B tmp/write_reports.py | 0; bilingual reports, source index and script copies |',
'| venv-py/Scripts/python.exe -B tmp/write_commands.py | 0; this ledger and JSONL copy |',
'| ast.parse on post_checks.py and write_reports.py | 0; parse OK; adjacent optional Get-Process query returned shell 1 when a requested process name was absent |',
'| apply_patch / PowerShell here-string Set-Content / Python write_text used to create or refine tmp/*.py and current-round delivery text | Successful; no source/input/brief mutation |',
'',
'Helper subprocesses without their own runner row: `git show 7630d0d:CHANGELOG.md`, `git show 6791b5d:CHANGELOG.md` (changelog_audit); `git show 7630d0d:README.md`, `git show 7630d0d:README.zh-TW.md` (number_audit); `git diff --name-only --diff-filter=A v0.4.0 7630d0d` and `git show 7630d0d:<path>` for the ten non-verification added files listed in extra-results.json (extra_checks); `git ls-tree -r --name-only 7630d0d` (static build-config inventory). All run in repo with exit 0; script check_output would fail otherwise. Their exact arguments and path lists are retained in those scripts/results.','',
'## Read-only inspection and monitoring','',
'PowerShell reads and rg/git searches supplement the reproducible scripts; no output from a progress query is used as an acceptance result. Repeated bounded views use the same unchanged source identified by hashes.','',
'| Commands / bounded scope | Exit / use |','|---|---|',
'| Get-Content -LiteralPath ACCEPTANCE-BRIEF.md -Raw and bounded ranges 130–223, 136–270, 271–318 | 0; full instructions including portions truncated by tool display |',
'| Get-Content on inputs/plan-excerpt.md (full; re-read completion conditions including lines 45–120), prereg.md, parking-lot-r2-excerpt.md, claude-execution-log.md, e27_check.py and named review inputs | 0; specifications and supplied-script audit; source references identify originals |',
'| rg -n on named source files and docs; git show/grep/diff with explicit path scopes excluding other docs/verification contents | 0 except no-match searches 1; exact material comparisons are reproduced in scripts and below |',
'| Get-Content tmp/*.py, initial-integrity.json, selected evidence/*results.json, documentation-audit.md, changelog-sentence-audit.md and command-ledger.jsonl (bounded or raw small files) | 0; audit implementation and evidence QA |',
'| Get-Content inputs/ci/c2-48700122204/job-149697311931.log lines 450–468 | 0; cbindgen generation at 456–457 and git diff --exit-code at 458, next step at 467 |',
'| Get-Content inputs/claude-execution-log.md bounded lines 1–34 | 0; review lineage and incorporated corrections |',
'| Get-ChildItem -LiteralPath workspace/tmp/current evidence/selected artifact directories -File or -Name; Measure-Object Length -Sum | 0; names/sizes only |',
'| Get-ChildItem tdoc, tdoc/doc, tdoc/debug/build -Force / -Directory | 0; build progress only |',
'| Get-Process -Name cargo,rustc,python and filtered process names for permitted test executables/build-script-build/rustdoc/cbindgen/llvm-objdump; Select-Object or Format-Table/Format-List Id,CPU,StartTime,Path | 0, or shell 1 for an absent optional name; progress only |',
'| Get-CimInstance diagnostic process query | 1, access denied; unnecessary monitoring only, no acceptance item depends on it |',
'| Select-String named list-tests-unittest.txt for Ran/OK; rg -n relevant redaction symbols in repo/tools/redact_paths.py and bounded lines 46–98,118–180 | 0; counts and manual format coverage |',
'| Root-agent reads: brief Raw and missing ranges; root Get-ChildItem; manifest Get-FileHash; plan heading rg; tmp/evidence listing; ledger Tail 2 and last 10/15 rows; tmp/build_checks.py Raw; manifest first two lines | 0; scope/progress supervision, not separate acceptance execution |',
'| Root created tmp/root_delivery_check.py; verifier read its first 28 lines | Successful / 0; final independent read-only delivery check runs only after freeze |',
'',
'## Exact runner calls','']
for i,e in enumerate(entries,1):
    lines += [f'### {i:03d}. {e["id"]}','',f'- cwd: `{e["cwd"]}`',f'- exit: **{e["exit_code"]}**']
    if 'started_utc' in e:lines.append(f'- UTC: {e["started_utc"]} to {e.get("ended_utc", "") }')
    if 'output' in e:lines.append(f'- output: `{e["output"]}`')
    lines+=['','```json',json.dumps(e['argv'],ensure_ascii=False),'```']
    if 'environment' in e:lines+=['','```json',json.dumps(e['environment'],ensure_ascii=False),'```']
    if e.get('tail'):lines+=['','```text','\n'.join(e['tail']),'```']
    lines.append('')
lines += ['## Finalization sequence','',
f'Working directory: repo. Interpreter: the specified venv-py/Scripts/python.exe. Delivery argument is always the relative path `{rel}`. The final receipt is workspace `delivery/ASTRA-DONE.md`.','',
'1. Finish reports, this command ledger, evidence and `.gitattributes`.',
f'2. `python tools/redact_paths.py {rel}` — first result appended below before the second pass.',
f'3. `python tools/redact_paths.py {rel}` — second pass; output/exit in ASTRA-DONE.md, so no hashed file changes after this pass.',
'4. `python -B tmp/finalize_delivery.py` (cwd: workspace) implements this sequence and writes MANIFEST.sha256 from all delivery files except MANIFEST.sha256, using normalized forward slashes. Its full source is in evidence/finalize_delivery.py; completion/exit is recorded in ASTRA-DONE.md.',
f'5. `python tools/redact_paths.py --check --strict {rel}` — output/exit only in ASTRA-DONE.md.',
'6. After freeze, root runs `<WORK_DIR>\\venv-py\\Scripts\\python.exe <WORK_DIR>\\tmp\\root_delivery_check.py` from the workspace. Its command, output and exit are appended only to delivery/ASTRA-DONE.md, outside the manifest.',
'7. Read every delivery file as UTF-8, verify all manifest hashes and inspect file extensions/identifying paths. Results are in ASTRA-DONE.md. No command modifies a hashed delivery file after strict verification.','']
(OUT/'commands.md').write_text('\n'.join(lines),encoding='utf-8')
(EV/'command-ledger.jsonl').write_text('\n'.join(json.dumps(e,ensure_ascii=False) for e in entries)+'\n',encoding='utf-8')
print('Wrote commands:',len(entries),'runner entries plus inspection/entry-point inventory')
