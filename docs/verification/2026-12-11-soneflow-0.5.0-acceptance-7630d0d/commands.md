# Command ledger / 指令紀錄

All acceptance commands below ran inside this workspace. `argv` is a JSON argument array (not shell text); this preserves spaces, literal backticks and quoting exactly. Paths may be replaced by the repository redaction tool in the delivered copy. Full outputs are in the linked evidence files; tails are retained below. The original-source hashes retain their original meaning after redaction.

All build/test/check/clippy/doc commands use offline operation. The common runner environment sets TEMP/TMP under the workspace, CARGO_NET_OFFLINE=true and PYO3_PYTHON to venv-py; VIRTUAL_ENV and HASH_GATE_DUMP_ONLY are unset. The semver command uses CARGO_NET_OFFLINE because its CLI has no --offline switch. Ordinary CARGO_TARGET_DIR=tc; dedicated overrides are recorded per call. No forbidden integration target, parity pytest, data-reading program, material checker, performance measurement or mutation test was executed.

## Entry points and file operations

Working directory for these entry points is the acceptance workspace; repository commands use repo unless noted. These scripts are delivered in evidence and contain the exact input-file reads and subprocess argument construction. Reading source/input files for audit is distinct from executing a benchmark or material checker.

| Invocation / operation | Exit / result |
|---|---|
| Read ACCEPTANCE-BRIEF.md with Get-Content -LiteralPath ... -Raw; read bounded missing ranges after tool display truncation | 0; full brief read |
| Initial Python SHA-256 audit: hash INPUTS-MANIFEST.sha256 first; parse its relative paths; hash all 3830 input files; compare unlisted paths; hash brief | 0; initial-integrity.json |
| venv-py/Scripts/python.exe -B tmp/static_checks.py | 0; repeated after audit-script refinements, final invocation separately logged |
| venv-py/Scripts/python.exe -u tmp/build_checks.py | 0; all subprocess results below; two initial MSRV errors retried separately |
| MSRV authorized retry runner: same workspace/internals argv and environment as initial calls | 0 for both; escalation outputs retained |
| venv-py/Scripts/python.exe -B tmp/metrics_checks.py | 0; final invocation separately logged |
| venv-py/Scripts/python.exe -B tmp/ci_checks.py | 0; CI source-line index and original hashes |
| venv-py/Scripts/python.exe -B tmp/documentation_checks.py | 0; final invocation separately logged |
| venv-py/Scripts/python.exe -B tmp/changelog_audit.py | First draft 1 (f-string backslash syntax); corrected and final 0; no tested file changed |
| venv-py/Scripts/python.exe -B tmp/number_audit.py | 0; final invocation separately logged |
| Inline extra-check draft using python -c | 1 (shell quoting); replaced with explicit script file |
| venv-py/Scripts/python.exe -B tmp/extra_checks.py | 0 |
| venv-py/Scripts/python.exe -B -u tmp/refresh_audits.py | 0; runs five final audit scripts, subprocess entries below |
| venv-py/Scripts/python.exe -B tmp/location_grep.py | 0; 48 before/after git grep calls below |
| venv-py/Scripts/python.exe -B tmp/post_checks.py | 0; collection/pow/integrity assertions and required exit checks |
| venv-py/Scripts/python.exe -B tmp/write_reports.py | 0; bilingual reports, source index and script copies |
| venv-py/Scripts/python.exe -B tmp/write_commands.py | 0; this ledger and JSONL copy |
| ast.parse on post_checks.py and write_reports.py | 0; parse OK; adjacent optional Get-Process query returned shell 1 when a requested process name was absent |
| apply_patch / PowerShell here-string Set-Content / Python write_text used to create or refine tmp/*.py and current-round delivery text | Successful; no source/input/brief mutation |

Helper subprocesses without their own runner row: `git show 7630d0d:CHANGELOG.md`, `git show 6791b5d:CHANGELOG.md` (changelog_audit); `git show 7630d0d:README.md`, `git show 7630d0d:README.zh-TW.md` (number_audit); `git diff --name-only --diff-filter=A v0.4.0 7630d0d` and `git show 7630d0d:<path>` for the ten non-verification added files listed in extra-results.json (extra_checks); `git ls-tree -r --name-only 7630d0d` (static build-config inventory). All run in repo with exit 0; script check_output would fail otherwise. Their exact arguments and path lists are retained in those scripts/results.

## Read-only inspection and monitoring

PowerShell reads and rg/git searches supplement the reproducible scripts; no output from a progress query is used as an acceptance result. Repeated bounded views use the same unchanged source identified by hashes.

| Commands / bounded scope | Exit / use |
|---|---|
| Get-Content -LiteralPath ACCEPTANCE-BRIEF.md -Raw and bounded ranges 130–223, 136–270, 271–318 | 0; full instructions including portions truncated by tool display |
| Get-Content on inputs/plan-excerpt.md (full; re-read completion conditions including lines 45–120), prereg.md, parking-lot-r2-excerpt.md, claude-execution-log.md, e27_check.py and named review inputs | 0; specifications and supplied-script audit; source references identify originals |
| rg -n on named source files and docs; git show/grep/diff with explicit path scopes excluding other docs/verification contents | 0 except no-match searches 1; exact material comparisons are reproduced in scripts and below |
| Get-Content tmp/*.py, initial-integrity.json, selected evidence/*results.json, documentation-audit.md, changelog-sentence-audit.md and command-ledger.jsonl (bounded or raw small files) | 0; audit implementation and evidence QA |
| Get-Content inputs/ci/c2-48700122204/job-149697311931.log lines 450–468 | 0; cbindgen generation at 456–457 and git diff --exit-code at 458, next step at 467 |
| Get-Content inputs/claude-execution-log.md bounded lines 1–34 | 0; review lineage and incorporated corrections |
| Get-ChildItem -LiteralPath workspace/tmp/current evidence/selected artifact directories -File or -Name; Measure-Object Length -Sum | 0; names/sizes only |
| Get-ChildItem tdoc, tdoc/doc, tdoc/debug/build -Force / -Directory | 0; build progress only |
| Get-Process -Name cargo,rustc,python and filtered process names for permitted test executables/build-script-build/rustdoc/cbindgen/llvm-objdump; Select-Object or Format-Table/Format-List Id,CPU,StartTime,Path | 0, or shell 1 for an absent optional name; progress only |
| Get-CimInstance diagnostic process query | 1, access denied; unnecessary monitoring only, no acceptance item depends on it |
| Select-String named list-tests-unittest.txt for Ran/OK; rg -n relevant redaction symbols in repo/tools/redact_paths.py and bounded lines 46–98,118–180 | 0; counts and manual format coverage |
| Root-agent reads: brief Raw and missing ranges; root Get-ChildItem; manifest Get-FileHash; plan heading rg; tmp/evidence listing; ledger Tail 2 and last 10/15 rows; tmp/build_checks.py Raw; manifest first two lines | 0; scope/progress supervision, not separate acceptance execution |
| Root created tmp/root_delivery_check.py; verifier read its first 28 lines | Successful / 0; final independent read-only delivery check runs only after freeze |

## Exact runner calls

### 001. tool-rustc

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:48.805482+00:00 to 2026-12-11T03:11:48.845551+00:00
- output: `evidence/tool-rustc.txt`

```json
["rustc", "-Vv"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
rustc 1.99.1 (58cf8f9c3 2026-10-13)
binary: rustc
commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67
commit-date: 2026-10-13
host: x86_64-pc-windows-msvc
release: 1.99.1
LLVM version: 23.1.1
```

### 002. tool-cargo

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:48.846553+00:00 to 2026-12-11T03:11:48.902551+00:00
- output: `evidence/tool-cargo.txt`

```json
["cargo", "-V"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
cargo 1.99.1 (5f94df478 2026-08-27)
```

### 003. tool-python

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:48.904550+00:00 to 2026-12-11T03:11:48.938551+00:00
- output: `evidence/tool-python.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "--version"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Python 3.11.9
```

### 004. tool-freeze

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:48.940549+00:00 to 2026-12-11T03:11:50.608799+00:00
- output: `evidence/tool-freeze.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "pip", "freeze"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
colorama==0.4.6
iniconfig==2.3.1
maturin==1.14.1
numpy==2.4.6
packaging==26.4
pluggy==1.7.0
Pygments==2.21.0
pytest==9.2.0
PyYAML==6.0.4
scipy==1.17.1
```

### 005. initial-pip-soneflow

- cwd: `<WORK_DIR>\repo\soneflow-py`
- exit: **1**
- UTC: 2026-12-11T03:11:50.610799+00:00 to 2026-12-11T03:11:51.120585+00:00
- output: `evidence/initial-pip-soneflow.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "pip", "show", "soneflow"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
WARNING: Package(s) not found: soneflow
```

### 006. initial-head

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.122585+00:00 to 2026-12-11T03:11:51.140586+00:00
- output: `evidence/initial-head.txt`

```json
["git", "rev-parse", "HEAD"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d701446c6da8072a751f61ab2b94890299
```

### 007. initial-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.142586+00:00 to 2026-12-11T03:11:51.234587+00:00
- output: `evidence/initial-status.txt`

```json
["git", "status", "--porcelain=v1"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
?? docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d/
```

### 008. initial-remotes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.236587+00:00 to 2026-12-11T03:11:51.253587+00:00
- output: `evidence/initial-remotes.txt`

```json
["git", "remote", "-v"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 009. initial-source-index

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.255587+00:00 to 2026-12-11T03:11:51.294200+00:00
- output: `evidence/initial-source-index.txt`

```json
["git", "ls-files", "-s"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
100644 24f4c7bd001781c76ad362477333f82f8374957c 0	tools/test_arch_check.py
100644 fa6551a37c2fc0801e94b5c85c57a8333e8ed063 0	tools/test_ci_test_lists.py
100644 5674612d1edd63c531f0bed164684f5f1fd8eae1 0	tools/test_compare_sharpness_mosqito.py
100644 89f28537bc3d009ea6b90d45a0d615d7a24aef7d 0	tools/test_contract_tests.py
100644 ae260855e5ea8f56dc492525b510b7711027e392 0	tools/test_env_guards.py
100644 ff16b9c99074025a421c0608855985b0d2a0962c 0	tools/test_fnmetrics.py
100644 112f95bfecaa234967db2391908d730c274d8c2e 0	tools/test_gen_sharpness_weights.py
100644 4e3dde66927e82c53b16f30f0db2911244843924 0	tools/test_gen_tables.py
100644 de91ac4b66155163342012e05769f7db6e864100 0	tools/test_list_tests.py
100644 2fcec073168b28398f85f7cb5dd18fee6881da4a 0	tools/test_module_graph.py
100644 7b4f85938c337349eb7f396bd22cd64d2f800f3a 0	tools/test_public_api.py
100644 9db569b2e4e8f2a19247759255773247c96c9451 0	tools/test_redact_paths.py
```

### 010. cargo-tree-serde

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.300649+00:00 to 2026-12-11T03:11:51.467260+00:00
- output: `evidence/cargo-tree-serde.txt`

```json
["cargo", "tree", "-i", "serde_json", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
serde_json v1.0.157
├── criterion v0.5.1
│   [dev-dependencies]
│   └── soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
│       └── soneflow-ffi v0.5.0 (<WORK_DIR>\repo\soneflow-ffi)
└── tinytemplate v1.2.1
    └── criterion v0.5.1 (*)
```

### 011. tool-semver

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:51.469944+00:00 to 2026-12-11T03:11:52.408955+00:00
- output: `evidence/tool-semver.txt`

```json
["cargo", "semver-checks", "--version"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
cargo-semver-checks 0.51.0
```

### 012. diff-release-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.867552+00:00 to 2026-12-11T03:12:48.887552+00:00
- output: `evidence/diff-release-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	docs/ROADMAP.zh-TW.md
M	soneflow-ffi/Cargo.toml
M	soneflow-py/Cargo.toml
M	soneflow/Cargo.toml
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 013. diff-release-all

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.889552+00:00 to 2026-12-11T03:12:48.918836+00:00
- output: `evidence/diff-release-all.txt`

```json
["git", "diff", "--no-renames", "-U3", "6791b5d", "7630d0d", "--", ".", ":!docs/verification", ":!README.md", ":!README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
index 8b1b077..4a8a3bf 100644
--- a/soneflow/tests/py_contract_dump.rs
+++ b/soneflow/tests/py_contract_dump.rs
@@ -117,7 +117,7 @@ fn fnv1a_known_answer_matches_python_testkit() {
 }
 
 #[test]
-#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)"]
+#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)"]
 fn dump_py_bitwise_contract_hashes() {
     let _lock = lock();
     let auto = contract_hashes();
```

### 014. diff-v040-readme

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.921836+00:00 to 2026-12-11T03:12:48.941834+00:00
- output: `evidence/diff-v040-readme.txt`

```json
["git", "diff", "-U0", "v0.4.0", "7630d0d", "--", "README.md", "README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
+gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
+```
+
+`old` 與 `new` 是同一個 commit。串流那一列的兩個 filter 是 `stream_push_10s_480chunk/scalar` 與 `stream_push_10s_480chunk/neon`；另一欄把 `runner` 改成 `macos-15`。每個 run 會把原始輸出（每一輪的 Criterion 估計值與摘要，或三條比對指令的輸出）上傳成 artifact。
+
@@ -365,0 +396,5 @@ ISO 532-1 Annex B 的測試訊號與參考值隨標準授權，不在本 repo 
+也感謝 Zhenxian Li 維護的 **LISQM**（List of Implementations of Sound Quality Metrics）收錄 soneflow。LISQM 依標準版本整理開源心理聲學與音質指標的實作，並列出各實作公開的驗證，方便使用者比較。本專案與 LISQM 無隸屬關係。
+
+- [LISQM 上的 soneflow](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+- [LISQM repository](https://github.com/ZhenxianLi/LISQM)
+
```

### 015. diff-v040-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.944835+00:00 to 2026-12-11T03:12:48.963836+00:00
- output: `evidence/diff-v040-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
A	soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
M	soneflow/tests/common/mod.rs
M	soneflow/tests/fp_environment.rs
M	soneflow/tests/hash_gate.rs
M	soneflow/tests/py_contract_dump.rs
M	soneflow/tests/sharpness.rs
M	soneflow/tests/simd_dispatch.rs
M	soneflow/tests/simd_parity.rs
M	soneflow/tests/stream_scalar.rs
M	soneflow/tests/stream_sharpness.rs
A	tools/ci_test_lists.py
A	tools/test_ci_test_lists.py
```

### 016. diff-c1-c2-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.966833+00:00 to 2026-12-11T03:12:48.983834+00:00
- output: `evidence/diff-c1-c2-status.txt`

```json
["git", "diff", "--name-status", "bb35b66", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	CHANGELOG.md
M	README.md
M	README.zh-TW.md
```

### 017. diff-wp4b-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:48.986833+00:00 to 2026-12-11T03:12:49.004835+00:00
- output: `evidence/diff-wp4b-link.txt`

```json
["git", "diff", "--numstat", "8224c17", "7db3717", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/examples", "Cargo.toml", "soneflow/Cargo.toml", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "Cargo.lock"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
65	0	soneflow/src/zwtv/batch_checked/tests.rs
```

### 018. diff-v040-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.007836+00:00 to 2026-12-11T03:12:49.024835+00:00
- output: `evidence/diff-v040-link.txt`

```json
["git", "diff", "--stat", "v0.4.0", "943c6f5", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 019. diff-v040-api

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.027836+00:00 to 2026-12-11T03:12:49.046834+00:00
- output: `evidence/diff-v040-api.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/public-api.txt", "soneflow-ffi/include/soneflow.h", "soneflow-py/src", "soneflow-py/python", "soneflow-py/pyproject.toml", "soneflow-py/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+++ b/soneflow/public-api.txt
@@ -57,8 +57,10 @@ fn soneflow::loudness_zwtv
 fn soneflow::sharpness_din_st
 fn soneflow::sharpness_din_tv
 fn soneflow::simd::avx2_available
+fn soneflow::simd::neon_available
 fn soneflow::simd::set_force_scalar
 fn soneflow::simd::use_avx2
+fn soneflow::simd::use_neon
 fn soneflow::sone2phon
 fn soneflow::zwtv_out_frames
 impl soneflow::DiagnosticSnapshotV1: Clone
```

### 020. diff-v040-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.050835+00:00 to 2026-12-11T03:12:49.068834+00:00
- output: `evidence/diff-v040-hashes.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
     }
+    #[cfg(target_arch = "aarch64")]
+    if let Some((_, _, h)) = neon {
+        if EXPECTED_SHARPNESS_NEON == (0, 0, 0) {
+            eprintln!("sharpness hash gate: neon not frozen for this environment, printed only");
+        } else {
+            assert_eq!(h, EXPECTED_SHARPNESS_NEON, "neon sharpness hash drifted");
+            sharpness_asserted.push("neon");
+        }
+    }
     eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
 }
```

### 021. diff-wp4b-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.072835+00:00 to 2026-12-11T03:12:49.090835+00:00
- output: `evidence/diff-wp4b-hashes.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 022. diff-policy

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.094834+00:00 to 2026-12-11T03:12:49.111834+00:00
- output: `evidence/diff-policy.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "tools/arch_rules.toml", "deny.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 023. diff-workflows

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.115835+00:00 to 2026-12-11T03:12:49.132834+00:00
- output: `evidence/diff-workflows.txt`

```json
["git", "diff", "--name-status", "7db3717", "7630d0d", "--", ".github", "tools"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	.github/workflows/bench-ab.yml
M	.github/workflows/ci.yml
A	.github/workflows/compare-mosqito.yml
```

### 024. grep-v040

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.136834+00:00 to 2026-12-11T03:12:49.164834+00:00
- output: `evidence/grep-v040.txt`

```json
["git", "grep", "-n", "-F", "0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:README.md:344:The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). The three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0; `ubuntu-24.04-arm` gives the same numbers, and `macos-15` gives the same first two rows and 2.8e-15 in the last row.
7630d0d:README.zh-TW.md:296:2026-12-11 以 0.5.0 的產品程式碼（tag `v0.5.0`）量測。x86-64 的表來自同一台機器：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。aarch64 的表來自兩個 GitHub 代管的 CI runner，環境寫在那張表前面。換一台機器時間會不同；重現指令列在表格下方。在 round-to-nearest 下，0.5.0 在 x86-64 的響度與尖銳度計算結果與同一台機器上建置的 0.4.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：2026-12-10 在這台機器上輪流量單執行緒 AVX2 批次那一列各 30 次，0.4.0 的產品程式碼與後來成為 0.5.0 的程式碼平均都是 89.2 ms（`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`），這張表是 87.3 ms，0.4.0 的表是 91.5 ms；沒有改動的 MoSQITo 這次是 6.77 s，2026-12-05 是 6.69 s。
7630d0d:README.zh-TW.md:336:比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同。兩列 fixture 只在 x86-64 量；第三列另外在 `ubuntu-24.04-arm` 與 `macos-15` 量過，兩邊的兩個數字都相同。
7630d0d:README.zh-TW.md:344:尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同；`ubuntu-24.04-arm` 量到相同的數字，`macos-15` 前兩列相同、最後一列是 2.8e-15。
7630d0d:docs/ROADMAP.md:4:Current state (0.5.0): the `soneflow` crate (ISO 532-1:2017 Zwicker loudness, Rust + AVX2/NEON) with batch and streaming APIs, phon conversion, a C ABI v1 and a Python binding. 0.2.0 narrowed the public Rust API to the crate root and `soneflow::simd` and restructured the internals without changing any output. 0.2.1 is maintenance and caches the input-independent factor of `main_loudness`; under round-to-nearest the output does not change. 0.3.0 makes aarch64 (Linux and Apple Silicon) compute on the checked scalar path and adds it to CI; the Python binding moves to PyO3 0.30. 0.4.0 adds DIN 45692 sharpness (batch and streaming, Rust/C/Python); on aarch64, in a qualified floating-point environment, batch and stream take the same scalar fast path as x86-64, and the output does not change, bit for bit. 0.5.0 adds the NEON backend for aarch64 (time-varying filter bank and nonlinear decay, batch and streaming; detected at run time and dispatched automatically).
7630d0d:docs/ROADMAP.md:15:    `-- sharpness (DIN 45692, acum)   computed from the specific loudness N'; batch and streaming, released in 0.4.0
7630d0d:docs/ROADMAP.md:85:**Added after that (0.4.0):**
7630d0d:docs/ROADMAP.md:100:1. Done in 0.1.0: batch ZWST/ZWTV with AVX2, C ABI v1 + Python binding, streaming API + phon conversion; 0.2.0: narrower public API, maintainability refactor, behaviour contracts; 0.2.1: maintenance, cached input-independent factor of the main loudness stage; 0.3.0: aarch64 (checked scalar) computes and is in CI; 0.4.0: sharpness (DIN 45692, batch and streaming, Rust/C/Python); aarch64 takes the scalar fast path in a qualified environment; 0.5.0: NEON kernel for aarch64
7630d0d:docs/ROADMAP.zh-TW.md:4:目前狀態（0.5.0）：`soneflow` crate（ISO 532-1:2017 Zwicker 響度，Rust + AVX2／NEON），含批次與串流 API、phon 轉換、C ABI v1 與 Python binding。0.2.0 把公開 Rust API 收窄到 crate 根層與 `soneflow::simd`，並重整內部結構，所有輸出都不變。0.2.1 是維護版，並把 `main_loudness` 裡與輸入無關的因子改成快取；在 round-to-nearest 下輸出不變。0.3.0 讓 aarch64（Linux 與 Apple Silicon）以 checked scalar 路徑運算並進 CI，Python binding 改用 PyO3 0.30。0.4.0 新增 DIN 45692 尖銳度（批次與串流，Rust／C／Python）；aarch64 的批次與串流在合格浮點環境走與 x86-64 相同的 scalar 快路徑，輸出逐位元不變。0.5.0 新增 aarch64 的 NEON 後端（時變濾波器組與非線性衰減，批次與串流；執行期偵測，自動分派）。
7630d0d:docs/ROADMAP.zh-TW.md:15:    `-- 尖銳度（DIN 45692，acum）   由比響度 N' 算出；批次與串流，0.4.0 已發布
7630d0d:docs/ROADMAP.zh-TW.md:85:**之後補上的（0.4.0）：**
7630d0d:docs/ROADMAP.zh-TW.md:100:1. 0.1.0 已完成：批次 ZWST／ZWTV（AVX2）、C ABI v1 + Python binding、串流 API + phon 轉換；0.2.0：公開 API 收窄、可維護性重構、行為契約；0.2.1：維護項目、快取 main loudness 階段裡與輸入無關的因子；0.3.0：aarch64（checked scalar）可運算並進 CI；0.4.0：尖銳度（DIN 45692，批次與串流，Rust／C／Python）；aarch64 合格環境走 scalar 快路徑；0.5.0：aarch64 的 NEON kernel
```

### 025. lint-7db3717

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.168834+00:00 to 2026-12-11T03:12:49.192835+00:00
- output: `evidence/lint-7db3717.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7db3717", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7db3717:soneflow/src/zwtv/stream/tests.rs:1
7db3717:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7db3717:soneflow/tests/common/annexb_check.rs:4
7db3717:soneflow/tests/common/mod.rs:12
7db3717:soneflow/tests/determinism.rs:1
7db3717:soneflow/tests/fp_environment.rs:1
7db3717:soneflow/tests/hash_gate.rs:1
7db3717:soneflow/tests/low_freq_correction.rs:1
7db3717:soneflow/tests/py_contract_dump.rs:1
7db3717:soneflow/tests/simd_parity.rs:1
7db3717:soneflow/tests/stream_contract.rs:4
7db3717:soneflow/tests/stream_golden.rs:1
```

### 026. lint-7630d0d

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.196834+00:00 to 2026-12-11T03:12:49.223836+00:00
- output: `evidence/lint-7630d0d.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7630d0d", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/stream/tests.rs:1
7630d0d:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7630d0d:soneflow/tests/common/annexb_check.rs:4
7630d0d:soneflow/tests/common/mod.rs:12
7630d0d:soneflow/tests/determinism.rs:1
7630d0d:soneflow/tests/fp_environment.rs:1
7630d0d:soneflow/tests/hash_gate.rs:1
7630d0d:soneflow/tests/low_freq_correction.rs:1
7630d0d:soneflow/tests/py_contract_dump.rs:1
7630d0d:soneflow/tests/simd_parity.rs:1
7630d0d:soneflow/tests/stream_contract.rs:4
7630d0d:soneflow/tests/stream_golden.rs:1
```

### 027. e27-supplied

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:49.228836+00:00 to 2026-12-11T03:12:50.638510+00:00
- output: `evidence/e27-supplied.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "<WORK_DIR>\\inputs\\e27_check.py", ".", "6791b5d", "7630d0d"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   M	soneflow-ffi/Cargo.toml
   M	soneflow-py/Cargo.toml
   M	soneflow/Cargo.toml
   M	soneflow/src/core/sharpness.rs
   M	soneflow/src/numeric_guard.rs
   M	soneflow/src/zwtv/batch_checked/nl_unit.rs
   M	soneflow/src/zwtv/batch_checked/shared.rs
   M	soneflow/src/zwtv/batch_checked/tests.rs
   M	soneflow/src/zwtv/stream/denormal.rs
   M	soneflow/src/zwtv/third_octave_levels/neon.rs
   M	soneflow/tests/py_contract_dump.rs
RESULT: PASS
```

### 028. independent-rust-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:50.669510+00:00 to 2026-12-11T03:12:50.688509+00:00
- output: `evidence/independent-rust-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", "*.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 029. changed-files-for-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:51.261695+00:00 to 2026-12-11T03:12:51.281695+00:00
- output: `evidence/changed-files-for-redaction.txt`

```json
["git", "diff", "--name-only", "--diff-filter=AM", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
soneflow/tests/common/mod.rs
soneflow/tests/fp_environment.rs
soneflow/tests/hash_gate.rs
soneflow/tests/py_contract_dump.rs
soneflow/tests/sharpness.rs
soneflow/tests/simd_dispatch.rs
soneflow/tests/simd_parity.rs
soneflow/tests/stream_scalar.rs
soneflow/tests/stream_sharpness.rs
tools/ci_test_lists.py
tools/test_ci_test_lists.py
```

### 030. changed-files-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:12:51.286696+00:00 to 2026-12-11T03:12:52.003849+00:00
- output: `evidence/changed-files-redaction.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/redact_paths.py", "--check", "--strict", ".github/workflows/bench-ab.yml", ".github/workflows/ci.yml", ".github/workflows/compare-mosqito.yml", "CHANGELOG.md", "CITATION.cff", "CONTRIBUTING.md", "Cargo.lock", "README.md", "README.zh-TW.md", "deny.toml", "docs/BEHAVIOUR-CONTRACTS.md", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md", "docs/RELEASE-CHECKLIST.md", "docs/RELEASE-CHECKLIST.zh-TW.md", "docs/ROADMAP.md", "docs/ROADMAP.zh-TW.md", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "soneflow-py/tests/test_sharpness.py", "soneflow-py/tests/test_smoke.py", "soneflow/Cargo.toml", "soneflow/README.md", "soneflow/benches/core.rs", "soneflow/benches/loudness.rs", "soneflow/public-api.txt", "soneflow/src/core/sharpness.rs", "soneflow/src/internals.rs", "soneflow/src/lib.rs", "soneflow/src/numeric_guard.rs", "soneflow/src/numeric_guard/c4_tests.rs", "soneflow/src/numeric_guard/test_env.rs", "soneflow/src/simd/mod.rs", "soneflow/src/zwtv/batch_checked/avx2.rs", "soneflow/src/zwtv/batch_checked/env_tests.rs", "soneflow/src/zwtv/batch_checked/lane_path_tests.rs", "soneflow/src/zwtv/batch_checked/levels.rs", "soneflow/src/zwtv/batch_checked/mod.rs", "soneflow/src/zwtv/batch_checked/neon.rs", "soneflow/src/zwtv/batch_checked/nl_unit.rs", "soneflow/src/zwtv/batch_checked/nonlinear.rs", "soneflow/src/zwtv/batch_checked/shared.rs", "soneflow/src/zwtv/batch_checked/test_counters.rs", "soneflow/src/zwtv/batch_checked/tests.rs", "soneflow/src/zwtv/mod.rs", "soneflow/src/zwtv/nonlinear_decay/avx2.rs", "soneflow/src/zwtv/nonlinear_decay/mod.rs", "soneflow/src/zwtv/nonlinear_decay/neon.rs", "soneflow/src/zwtv/nonlinear_decay/scalar.rs", "soneflow/src/zwtv/nonlinear_decay/simd_kernel_tests.rs", "soneflow/src/zwtv/simd_common.rs", "soneflow/src/zwtv/stream/containment_tests.rs", "soneflow/src/zwtv/stream/denormal.rs", "soneflow/src/zwtv/stream/emitter.rs", "soneflow/src/zwtv/stream/env_tests.rs", "soneflow/src/zwtv/stream/mod.rs", "soneflow/src/zwtv/stream/nl_stage.rs", "soneflow/src/zwtv/stream/reference.rs", "soneflow/src/zwtv/stream/sharpness_tests.rs", "soneflow/src/zwtv/stream/test_stream_hooks.rs", "soneflow/src/zwtv/stream/tests.rs", "soneflow/src/zwtv/stream/tol_stage.rs", "soneflow/src/zwtv/third_octave_levels/avx2.rs", "soneflow/src/zwtv/third_octave_levels/mod.rs", "soneflow/src/zwtv/third_octave_levels/neon.rs", "soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs", "soneflow/tests/common/mod.rs", "soneflow/tests/fp_environment.rs", "soneflow/tests/hash_gate.rs", "soneflow/tests/py_contract_dump.rs", "soneflow/tests/sharpness.rs", "soneflow/tests/simd_dispatch.rs", "soneflow/tests/simd_parity.rs", "soneflow/tests/stream_scalar.rs", "soneflow/tests/stream_sharpness.rs", "tools/ci_test_lists.py", "tools/test_ci_test_lists.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
clean
```

### 031. semver-local

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:11:52.410958+00:00 to 2026-12-11T03:13:40.003495+00:00
- output: `evidence/semver-local.txt`

```json
["cargo", "semver-checks", "-p", "soneflow", "--default-features", "--release-type", "patch", "--baseline-rev", "v0.4.0"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
    Building soneflow v0.5.0 (current)
       Built [  99.372s] (current)
     Parsing soneflow v0.5.0 (current)
      Parsed [   0.027s] (current)
    Building soneflow v0.4.0 (baseline)
       Built [   0.454s] (baseline)
     Parsing soneflow v0.4.0 (baseline)
      Parsed [   0.027s] (baseline)
    Checking soneflow v0.4.0 -> v0.5.0 (assume patch change)
     Checked [   0.025s] 229 checks: 229 pass, 31 skip
     Summary no semver update required
    Finished [ 100.422s] soneflow
```

### 032. msrv-workspace

- cwd: `<WORK_DIR>\repo`
- exit: **101**
- UTC: 2026-12-11T03:13:40.003495+00:00 to 2026-12-11T03:13:40.470113+00:00
- output: `evidence/msrv-workspace.txt`

```json
["cargo", "+1.88.0", "check", "--workspace", "--all-targets", "--locked", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
error: could not execute process `<USER_HOME>\.rustup\toolchains\1.88.0-x86_64-pc-windows-msvc\bin\rustc.exe -vV` (never executed)

Caused by:
  存取被拒。 (os error 5)
```

### 033. msrv-internals

- cwd: `<WORK_DIR>\repo`
- exit: **101**
- UTC: 2026-12-11T03:13:40.476115+00:00 to 2026-12-11T03:13:40.525115+00:00
- output: `evidence/msrv-internals.txt`

```json
["cargo", "+1.88.0", "check", "-p", "soneflow", "--all-targets", "--features", "internals", "--locked", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
error: could not execute process `<USER_HOME>\.rustup\toolchains\1.88.0-x86_64-pc-windows-msvc\bin\rustc.exe -vV` (never executed)

Caused by:
  存取被拒。 (os error 5)
```

### 034. hash-debug

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:13:40.532114+00:00 to 2026-12-11T03:16:41.804457+00:00
- output: `evidence/hash-debug.txt`

```json
["cargo", "test", "--test", "hash_gate", "--offline", "--", "--nocapture"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.93s

```

### 035. msrv-workspace-escalated

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:14:25.007204+00:00 to 2026-12-11T03:17:09.785354+00:00
- output: `evidence/msrv-workspace-escalated.txt`

```json
["cargo", "+1.88.0", "check", "--workspace", "--all-targets", "--locked", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling zerocopy-derive v0.8.52
   Compiling serde_derive v1.0.228
    Checking soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Checking soneflow-ffi v0.5.0 (<WORK_DIR>\repo\soneflow-ffi)
    Checking tinytemplate v1.2.1
   Compiling pyo3-macros v0.30.1
    Checking half v2.7.1
    Checking ciborium-ll v0.2.2
    Checking ciborium v0.2.2
    Checking criterion v0.5.1
    Checking soneflow-py v0.5.0 (<WORK_DIR>\repo\soneflow-py)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2m 44s
```

### 036. msrv-internals-escalated

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:17:09.793906+00:00 to 2026-12-11T03:17:17.489677+00:00
- output: `evidence/msrv-internals-escalated.txt`

```json
["cargo", "+1.88.0", "check", "-p", "soneflow", "--all-targets", "--features", "internals", "--locked", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling num-traits v0.2.19
    Checking soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Checking plotters v0.3.7
    Checking criterion v0.5.1
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 7.63s
```

### 037. hash-release

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:16:41.805457+00:00 to 2026-12-11T03:17:28.234885+00:00
- output: `evidence/hash-release.txt`

```json
["cargo", "test", "--test", "hash_gate", "--release", "--offline", "--", "--nocapture"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s

```

### 038. diff-release-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:47.894954+00:00 to 2026-12-11T03:18:47.914953+00:00
- output: `evidence/diff-release-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	docs/ROADMAP.zh-TW.md
M	soneflow-ffi/Cargo.toml
M	soneflow-py/Cargo.toml
M	soneflow/Cargo.toml
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 039. diff-release-all

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:47.914953+00:00 to 2026-12-11T03:18:47.945579+00:00
- output: `evidence/diff-release-all.txt`

```json
["git", "diff", "--no-renames", "-U3", "6791b5d", "7630d0d", "--", ".", ":!docs/verification", ":!README.md", ":!README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
index 8b1b077..4a8a3bf 100644
--- a/soneflow/tests/py_contract_dump.rs
+++ b/soneflow/tests/py_contract_dump.rs
@@ -117,7 +117,7 @@ fn fnv1a_known_answer_matches_python_testkit() {
 }
 
 #[test]
-#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)"]
+#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)"]
 fn dump_py_bitwise_contract_hashes() {
     let _lock = lock();
     let auto = contract_hashes();
```

### 040. diff-v040-readme

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:47.954190+00:00 to 2026-12-11T03:18:47.974951+00:00
- output: `evidence/diff-v040-readme.txt`

```json
["git", "diff", "-U0", "v0.4.0", "7630d0d", "--", "README.md", "README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
+gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
+```
+
+`old` 與 `new` 是同一個 commit。串流那一列的兩個 filter 是 `stream_push_10s_480chunk/scalar` 與 `stream_push_10s_480chunk/neon`；另一欄把 `runner` 改成 `macos-15`。每個 run 會把原始輸出（每一輪的 Criterion 估計值與摘要，或三條比對指令的輸出）上傳成 artifact。
+
@@ -365,0 +396,5 @@ ISO 532-1 Annex B 的測試訊號與參考值隨標準授權，不在本 repo 
+也感謝 Zhenxian Li 維護的 **LISQM**（List of Implementations of Sound Quality Metrics）收錄 soneflow。LISQM 依標準版本整理開源心理聲學與音質指標的實作，並列出各實作公開的驗證，方便使用者比較。本專案與 LISQM 無隸屬關係。
+
+- [LISQM 上的 soneflow](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+- [LISQM repository](https://github.com/ZhenxianLi/LISQM)
+
```

### 041. diff-v040-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:47.983523+00:00 to 2026-12-11T03:18:48.003203+00:00
- output: `evidence/diff-v040-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
A	soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
M	soneflow/tests/common/mod.rs
M	soneflow/tests/fp_environment.rs
M	soneflow/tests/hash_gate.rs
M	soneflow/tests/py_contract_dump.rs
M	soneflow/tests/sharpness.rs
M	soneflow/tests/simd_dispatch.rs
M	soneflow/tests/simd_parity.rs
M	soneflow/tests/stream_scalar.rs
M	soneflow/tests/stream_sharpness.rs
A	tools/ci_test_lists.py
A	tools/test_ci_test_lists.py
```

### 042. diff-c1-c2-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.011202+00:00 to 2026-12-11T03:18:48.028202+00:00
- output: `evidence/diff-c1-c2-status.txt`

```json
["git", "diff", "--name-status", "bb35b66", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	CHANGELOG.md
M	README.md
M	README.zh-TW.md
```

### 043. diff-wp4b-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.036206+00:00 to 2026-12-11T03:18:48.054415+00:00
- output: `evidence/diff-wp4b-link.txt`

```json
["git", "diff", "--numstat", "8224c17", "7db3717", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/examples", "Cargo.toml", "soneflow/Cargo.toml", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "Cargo.lock"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
65	0	soneflow/src/zwtv/batch_checked/tests.rs
```

### 044. diff-v040-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.062414+00:00 to 2026-12-11T03:18:48.079414+00:00
- output: `evidence/diff-v040-link.txt`

```json
["git", "diff", "--stat", "v0.4.0", "943c6f5", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 045. diff-v040-api

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.087415+00:00 to 2026-12-11T03:18:48.106418+00:00
- output: `evidence/diff-v040-api.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/public-api.txt", "soneflow-ffi/include/soneflow.h", "soneflow-py/src", "soneflow-py/python", "soneflow-py/pyproject.toml", "soneflow-py/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+++ b/soneflow/public-api.txt
@@ -57,8 +57,10 @@ fn soneflow::loudness_zwtv
 fn soneflow::sharpness_din_st
 fn soneflow::sharpness_din_tv
 fn soneflow::simd::avx2_available
+fn soneflow::simd::neon_available
 fn soneflow::simd::set_force_scalar
 fn soneflow::simd::use_avx2
+fn soneflow::simd::use_neon
 fn soneflow::sone2phon
 fn soneflow::zwtv_out_frames
 impl soneflow::DiagnosticSnapshotV1: Clone
```

### 046. diff-v040-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.114413+00:00 to 2026-12-11T03:18:48.133414+00:00
- output: `evidence/diff-v040-hashes.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
     }
+    #[cfg(target_arch = "aarch64")]
+    if let Some((_, _, h)) = neon {
+        if EXPECTED_SHARPNESS_NEON == (0, 0, 0) {
+            eprintln!("sharpness hash gate: neon not frozen for this environment, printed only");
+        } else {
+            assert_eq!(h, EXPECTED_SHARPNESS_NEON, "neon sharpness hash drifted");
+            sharpness_asserted.push("neon");
+        }
+    }
     eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
 }
```

### 047. diff-wp4b-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.142414+00:00 to 2026-12-11T03:18:48.159416+00:00
- output: `evidence/diff-wp4b-hashes.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 048. diff-policy

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.168414+00:00 to 2026-12-11T03:18:48.185415+00:00
- output: `evidence/diff-policy.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "tools/arch_rules.toml", "deny.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 049. diff-workflows

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.194415+00:00 to 2026-12-11T03:18:48.212414+00:00
- output: `evidence/diff-workflows.txt`

```json
["git", "diff", "--name-status", "7db3717", "7630d0d", "--", ".github", "tools"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	.github/workflows/bench-ab.yml
M	.github/workflows/ci.yml
A	.github/workflows/compare-mosqito.yml
```

### 050. grep-v040

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.221414+00:00 to 2026-12-11T03:18:48.248963+00:00
- output: `evidence/grep-v040.txt`

```json
["git", "grep", "-n", "-F", "0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:README.md:344:The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). The three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0; `ubuntu-24.04-arm` gives the same numbers, and `macos-15` gives the same first two rows and 2.8e-15 in the last row.
7630d0d:README.zh-TW.md:296:2026-12-11 以 0.5.0 的產品程式碼（tag `v0.5.0`）量測。x86-64 的表來自同一台機器：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。aarch64 的表來自兩個 GitHub 代管的 CI runner，環境寫在那張表前面。換一台機器時間會不同；重現指令列在表格下方。在 round-to-nearest 下，0.5.0 在 x86-64 的響度與尖銳度計算結果與同一台機器上建置的 0.4.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：2026-12-10 在這台機器上輪流量單執行緒 AVX2 批次那一列各 30 次，0.4.0 的產品程式碼與後來成為 0.5.0 的程式碼平均都是 89.2 ms（`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`），這張表是 87.3 ms，0.4.0 的表是 91.5 ms；沒有改動的 MoSQITo 這次是 6.77 s，2026-12-05 是 6.69 s。
7630d0d:README.zh-TW.md:336:比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同。兩列 fixture 只在 x86-64 量；第三列另外在 `ubuntu-24.04-arm` 與 `macos-15` 量過，兩邊的兩個數字都相同。
7630d0d:README.zh-TW.md:344:尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同；`ubuntu-24.04-arm` 量到相同的數字，`macos-15` 前兩列相同、最後一列是 2.8e-15。
7630d0d:docs/ROADMAP.md:4:Current state (0.5.0): the `soneflow` crate (ISO 532-1:2017 Zwicker loudness, Rust + AVX2/NEON) with batch and streaming APIs, phon conversion, a C ABI v1 and a Python binding. 0.2.0 narrowed the public Rust API to the crate root and `soneflow::simd` and restructured the internals without changing any output. 0.2.1 is maintenance and caches the input-independent factor of `main_loudness`; under round-to-nearest the output does not change. 0.3.0 makes aarch64 (Linux and Apple Silicon) compute on the checked scalar path and adds it to CI; the Python binding moves to PyO3 0.30. 0.4.0 adds DIN 45692 sharpness (batch and streaming, Rust/C/Python); on aarch64, in a qualified floating-point environment, batch and stream take the same scalar fast path as x86-64, and the output does not change, bit for bit. 0.5.0 adds the NEON backend for aarch64 (time-varying filter bank and nonlinear decay, batch and streaming; detected at run time and dispatched automatically).
7630d0d:docs/ROADMAP.md:15:    `-- sharpness (DIN 45692, acum)   computed from the specific loudness N'; batch and streaming, released in 0.4.0
7630d0d:docs/ROADMAP.md:85:**Added after that (0.4.0):**
7630d0d:docs/ROADMAP.md:100:1. Done in 0.1.0: batch ZWST/ZWTV with AVX2, C ABI v1 + Python binding, streaming API + phon conversion; 0.2.0: narrower public API, maintainability refactor, behaviour contracts; 0.2.1: maintenance, cached input-independent factor of the main loudness stage; 0.3.0: aarch64 (checked scalar) computes and is in CI; 0.4.0: sharpness (DIN 45692, batch and streaming, Rust/C/Python); aarch64 takes the scalar fast path in a qualified environment; 0.5.0: NEON kernel for aarch64
7630d0d:docs/ROADMAP.zh-TW.md:4:目前狀態（0.5.0）：`soneflow` crate（ISO 532-1:2017 Zwicker 響度，Rust + AVX2／NEON），含批次與串流 API、phon 轉換、C ABI v1 與 Python binding。0.2.0 把公開 Rust API 收窄到 crate 根層與 `soneflow::simd`，並重整內部結構，所有輸出都不變。0.2.1 是維護版，並把 `main_loudness` 裡與輸入無關的因子改成快取；在 round-to-nearest 下輸出不變。0.3.0 讓 aarch64（Linux 與 Apple Silicon）以 checked scalar 路徑運算並進 CI，Python binding 改用 PyO3 0.30。0.4.0 新增 DIN 45692 尖銳度（批次與串流，Rust／C／Python）；aarch64 的批次與串流在合格浮點環境走與 x86-64 相同的 scalar 快路徑，輸出逐位元不變。0.5.0 新增 aarch64 的 NEON 後端（時變濾波器組與非線性衰減，批次與串流；執行期偵測，自動分派）。
7630d0d:docs/ROADMAP.zh-TW.md:15:    `-- 尖銳度（DIN 45692，acum）   由比響度 N' 算出；批次與串流，0.4.0 已發布
7630d0d:docs/ROADMAP.zh-TW.md:85:**之後補上的（0.4.0）：**
7630d0d:docs/ROADMAP.zh-TW.md:100:1. 0.1.0 已完成：批次 ZWST／ZWTV（AVX2）、C ABI v1 + Python binding、串流 API + phon 轉換；0.2.0：公開 API 收窄、可維護性重構、行為契約；0.2.1：維護項目、快取 main loudness 階段裡與輸入無關的因子；0.3.0：aarch64（checked scalar）可運算並進 CI；0.4.0：尖銳度（DIN 45692，批次與串流，Rust／C／Python）；aarch64 合格環境走 scalar 快路徑；0.5.0：aarch64 的 NEON kernel
```

### 051. lint-7db3717

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.257962+00:00 to 2026-12-11T03:18:48.281960+00:00
- output: `evidence/lint-7db3717.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7db3717", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7db3717:soneflow/src/zwtv/stream/tests.rs:1
7db3717:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7db3717:soneflow/tests/common/annexb_check.rs:4
7db3717:soneflow/tests/common/mod.rs:12
7db3717:soneflow/tests/determinism.rs:1
7db3717:soneflow/tests/fp_environment.rs:1
7db3717:soneflow/tests/hash_gate.rs:1
7db3717:soneflow/tests/low_freq_correction.rs:1
7db3717:soneflow/tests/py_contract_dump.rs:1
7db3717:soneflow/tests/simd_parity.rs:1
7db3717:soneflow/tests/stream_contract.rs:4
7db3717:soneflow/tests/stream_golden.rs:1
```

### 052. lint-7630d0d

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.289960+00:00 to 2026-12-11T03:18:48.314609+00:00
- output: `evidence/lint-7630d0d.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7630d0d", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/stream/tests.rs:1
7630d0d:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7630d0d:soneflow/tests/common/annexb_check.rs:4
7630d0d:soneflow/tests/common/mod.rs:12
7630d0d:soneflow/tests/determinism.rs:1
7630d0d:soneflow/tests/fp_environment.rs:1
7630d0d:soneflow/tests/hash_gate.rs:1
7630d0d:soneflow/tests/low_freq_correction.rs:1
7630d0d:soneflow/tests/py_contract_dump.rs:1
7630d0d:soneflow/tests/simd_parity.rs:1
7630d0d:soneflow/tests/stream_contract.rs:4
7630d0d:soneflow/tests/stream_golden.rs:1
```

### 053. e27-supplied

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:48.322610+00:00 to 2026-12-11T03:18:49.710019+00:00
- output: `evidence/e27-supplied.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "<WORK_DIR>\\inputs\\e27_check.py", ".", "6791b5d", "7630d0d"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   M	soneflow-ffi/Cargo.toml
   M	soneflow-py/Cargo.toml
   M	soneflow/Cargo.toml
   M	soneflow/src/core/sharpness.rs
   M	soneflow/src/numeric_guard.rs
   M	soneflow/src/zwtv/batch_checked/nl_unit.rs
   M	soneflow/src/zwtv/batch_checked/shared.rs
   M	soneflow/src/zwtv/batch_checked/tests.rs
   M	soneflow/src/zwtv/stream/denormal.rs
   M	soneflow/src/zwtv/third_octave_levels/neon.rs
   M	soneflow/tests/py_contract_dump.rs
RESULT: PASS
```

### 054. independent-rust-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:49.736020+00:00 to 2026-12-11T03:18:49.755020+00:00
- output: `evidence/independent-rust-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", "*.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 055. read-blob-7db3717-soneflow/src/core/sharpness.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/core/sharpness.rs"]
```

```text
Read git blob; SHA256=f651dc3d1ad124308258e776e52d9d463c0d21e78468d9a07e972437ad94da99
```

### 056. read-blob-7630d0d-soneflow/src/core/sharpness.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/core/sharpness.rs"]
```

```text
Read git blob; SHA256=f7bbc8a3f94010fb32a8299d2b66e00b98063f385244702b1ea6f278f93a184d
```

### 057. read-blob-7db3717-soneflow/src/numeric_guard.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/numeric_guard.rs"]
```

```text
Read git blob; SHA256=a76243f18d4e0856d62d7babf269d0a82580e1be82813c5cdc318ae13bd129bc
```

### 058. read-blob-7630d0d-soneflow/src/numeric_guard.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/numeric_guard.rs"]
```

```text
Read git blob; SHA256=30d9cb0b35cdc595df178e3c5f0419a62139b20916dd93c5b6ec118dd2c72554
```

### 059. read-blob-7db3717-soneflow/src/zwtv/batch_checked/nl_unit.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
Read git blob; SHA256=477aab6841118481444a29c7160d76657650778adcd63d986323c03a78d7b512
```

### 060. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/nl_unit.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
Read git blob; SHA256=3bebea92ec393c3cbd39c9cbaf54d96ade36b7189093e71879fe48b7eff798e1
```

### 061. read-blob-7db3717-soneflow/src/zwtv/batch_checked/shared.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
Read git blob; SHA256=76e3bb22dd08982dbd5673e0729371af4cbdc594814f235e28cfeb57765ba186
```

### 062. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/shared.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
Read git blob; SHA256=0cd2ef113c2e2307cc7c643e5c1a584307b10dcaae3e3b149bd7d8d413334dfc
```

### 063. read-blob-7db3717-soneflow/src/zwtv/batch_checked/tests.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
Read git blob; SHA256=dcad7aef2906d61cf1a0579f10e335196649ae3efb976800e56ba7456064f385
```

### 064. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/tests.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
Read git blob; SHA256=a1a9f188d14ff67ce10b119a2f645600c8064f012f746967dfa62df6c50bbde1
```

### 065. read-blob-7db3717-soneflow/src/zwtv/stream/denormal.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
Read git blob; SHA256=31bf7f91bd0edca683dd3b1221406dca9d6c90afedb09c9f9fbf3ecff0d29e01
```

### 066. read-blob-7630d0d-soneflow/src/zwtv/stream/denormal.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
Read git blob; SHA256=0ebfd391baae309bf17759e5fb2edc764716b3b98e1530a4ff6fc7b97b533a41
```

### 067. read-blob-7db3717-soneflow/src/zwtv/third_octave_levels/neon.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
Read git blob; SHA256=b081979cc3c95a4011b43d81d59fdbee884136961545b87d524b9d316b45f2a5
```

### 068. read-blob-7630d0d-soneflow/src/zwtv/third_octave_levels/neon.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
Read git blob; SHA256=9261237637d5619ce05fa6c12833ec1f81a28a219b102d529c6d1f17e661919c
```

### 069. read-blob-7db3717-soneflow/tests/py_contract_dump.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/tests/py_contract_dump.rs"]
```

```text
Read git blob; SHA256=e5c6834a17df19d06503bbb7e12fd133832a448714b54332852d85c03bb430d6
```

### 070. read-blob-7630d0d-soneflow/tests/py_contract_dump.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/tests/py_contract_dump.rs"]
```

```text
Read git blob; SHA256=2ab4fac615ca48540d1ce0d7657e026ffed937ee67794ba19098074c83f22608
```

### 071. read-blob-7db3717-.github/workflows/ci.yml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:.github/workflows/ci.yml"]
```

```text
Read git blob; SHA256=25c57e7fe3d82590f9940d80de26afec66f1868cc0d50315ee6c5ac258d02d65
```

### 072. read-blob-7630d0d-.github/workflows/ci.yml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:.github/workflows/ci.yml"]
```

```text
Read git blob; SHA256=cbe471f9e2f52b4ff8d612200d6d76eb7a35ed556348883b6ee4ea33e7bc759f
```

### 073. read-blob-7630d0d-soneflow/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/Cargo.toml"]
```

```text
Read git blob; SHA256=904deff7242c9d45a69a395355025b0ab6f442a998fc9e3610e28958c3069aa8
```

### 074. read-blob-7630d0d-soneflow-ffi/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-ffi/Cargo.toml"]
```

```text
Read git blob; SHA256=cc87afc28e3d3022d174a45b317d8b3578c00b88c38201c65f5fb29e733c35bd
```

### 075. read-blob-7630d0d-soneflow-py/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-py/Cargo.toml"]
```

```text
Read git blob; SHA256=106676a70361d9908c65f1c45dcd95372b0d315b3193b5b86c469ecb69060327
```

### 076. read-blob-6791b5d-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:Cargo.lock"]
```

```text
Read git blob; SHA256=079e1509852bdd7a1209ef28b796abff24f260383bffd0171ff757ef6a0c4174
```

### 077. read-blob-7630d0d-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:Cargo.lock"]
```

```text
Read git blob; SHA256=5907a4a9f70e7249284ef99704cd4bb0b7d74a7d4c3a22a2ce28549b738c26dc
```

### 078. changed-files-for-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:50.521301+00:00 to 2026-12-11T03:18:50.540302+00:00
- output: `evidence/changed-files-for-redaction.txt`

```json
["git", "diff", "--name-only", "--diff-filter=AM", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
soneflow/tests/common/mod.rs
soneflow/tests/fp_environment.rs
soneflow/tests/hash_gate.rs
soneflow/tests/py_contract_dump.rs
soneflow/tests/sharpness.rs
soneflow/tests/simd_dispatch.rs
soneflow/tests/simd_parity.rs
soneflow/tests/stream_scalar.rs
soneflow/tests/stream_sharpness.rs
tools/ci_test_lists.py
tools/test_ci_test_lists.py
```

### 079. changed-files-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:18:50.548299+00:00 to 2026-12-11T03:18:51.227510+00:00
- output: `evidence/changed-files-redaction.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/redact_paths.py", "--check", "--strict", ".github/workflows/bench-ab.yml", ".github/workflows/ci.yml", ".github/workflows/compare-mosqito.yml", "CHANGELOG.md", "CITATION.cff", "CONTRIBUTING.md", "Cargo.lock", "README.md", "README.zh-TW.md", "deny.toml", "docs/BEHAVIOUR-CONTRACTS.md", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md", "docs/RELEASE-CHECKLIST.md", "docs/RELEASE-CHECKLIST.zh-TW.md", "docs/ROADMAP.md", "docs/ROADMAP.zh-TW.md", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "soneflow-py/tests/test_sharpness.py", "soneflow-py/tests/test_smoke.py", "soneflow/Cargo.toml", "soneflow/README.md", "soneflow/benches/core.rs", "soneflow/benches/loudness.rs", "soneflow/public-api.txt", "soneflow/src/core/sharpness.rs", "soneflow/src/internals.rs", "soneflow/src/lib.rs", "soneflow/src/numeric_guard.rs", "soneflow/src/numeric_guard/c4_tests.rs", "soneflow/src/numeric_guard/test_env.rs", "soneflow/src/simd/mod.rs", "soneflow/src/zwtv/batch_checked/avx2.rs", "soneflow/src/zwtv/batch_checked/env_tests.rs", "soneflow/src/zwtv/batch_checked/lane_path_tests.rs", "soneflow/src/zwtv/batch_checked/levels.rs", "soneflow/src/zwtv/batch_checked/mod.rs", "soneflow/src/zwtv/batch_checked/neon.rs", "soneflow/src/zwtv/batch_checked/nl_unit.rs", "soneflow/src/zwtv/batch_checked/nonlinear.rs", "soneflow/src/zwtv/batch_checked/shared.rs", "soneflow/src/zwtv/batch_checked/test_counters.rs", "soneflow/src/zwtv/batch_checked/tests.rs", "soneflow/src/zwtv/mod.rs", "soneflow/src/zwtv/nonlinear_decay/avx2.rs", "soneflow/src/zwtv/nonlinear_decay/mod.rs", "soneflow/src/zwtv/nonlinear_decay/neon.rs", "soneflow/src/zwtv/nonlinear_decay/scalar.rs", "soneflow/src/zwtv/nonlinear_decay/simd_kernel_tests.rs", "soneflow/src/zwtv/simd_common.rs", "soneflow/src/zwtv/stream/containment_tests.rs", "soneflow/src/zwtv/stream/denormal.rs", "soneflow/src/zwtv/stream/emitter.rs", "soneflow/src/zwtv/stream/env_tests.rs", "soneflow/src/zwtv/stream/mod.rs", "soneflow/src/zwtv/stream/nl_stage.rs", "soneflow/src/zwtv/stream/reference.rs", "soneflow/src/zwtv/stream/sharpness_tests.rs", "soneflow/src/zwtv/stream/test_stream_hooks.rs", "soneflow/src/zwtv/stream/tests.rs", "soneflow/src/zwtv/stream/tol_stage.rs", "soneflow/src/zwtv/third_octave_levels/avx2.rs", "soneflow/src/zwtv/third_octave_levels/mod.rs", "soneflow/src/zwtv/third_octave_levels/neon.rs", "soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs", "soneflow/tests/common/mod.rs", "soneflow/tests/fp_environment.rs", "soneflow/tests/hash_gate.rs", "soneflow/tests/py_contract_dump.rs", "soneflow/tests/sharpness.rs", "soneflow/tests/simd_dispatch.rs", "soneflow/tests/simd_parity.rs", "soneflow/tests/stream_scalar.rs", "soneflow/tests/stream_sharpness.rs", "tools/ci_test_lists.py", "tools/test_ci_test_lists.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
clean
```

### 080. read-blob-6791b5d-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:README.md"]
```

```text
Read git blob; SHA256=c2dd87c9c665cb663e56cf006c91ef2323e261b094a6ab24c81df2ff6bf5e0ba
```

### 081. read-blob-6791b5d-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:README.zh-TW.md"]
```

```text
Read git blob; SHA256=89bbb697d15d0e2b6c389a35d885951b647b72eec1e4116f2616a01c600fe95e
```

### 082. read-blob-7630d0d-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.md"]
```

```text
Read git blob; SHA256=2610d9e09fac8218b505f08feda90a4b8673b0d1448a254dc589767280ac0eab
```

### 083. read-blob-7630d0d-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.zh-TW.md"]
```

```text
Read git blob; SHA256=18064f4d5f45651f1858c1de999530b517b1ce5c387be7839bc7846931a571d4
```

### 084. read-blob-v0.4.0-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "v0.4.0:README.md"]
```

```text
Read git blob; SHA256=81549a770f4e3141a33988ef29b20f59bb42822635b069a465bf90c1c06543bb
```

### 085. read-blob-v0.4.0-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "v0.4.0:README.zh-TW.md"]
```

```text
Read git blob; SHA256=5d774a619c219e474b526cfcc57773f671774c2c361fe3f50230617de1aa7568
```

### 086. wheel-build

- cwd: `<WORK_DIR>\repo\soneflow-py`
- exit: **0**
- UTC: 2026-12-11T03:17:28.242884+00:00 to 2026-12-11T03:19:13.816201+00:00
- output: `evidence/wheel-build.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\maturin.exe", "build", "--release", "--locked", "--offline", "-i", "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "--out", "<WORK_DIR>\\tmp\\dist"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling num-integer v0.1.46
   Compiling num-complex v0.4.6
   Compiling thiserror v1.0.69
   Compiling pyo3-ffi v0.30.1
   Compiling pyo3 v0.30.1
   Compiling numpy v0.30.0
   Compiling ndarray v0.16.1
   Compiling pyo3-macros v0.30.1
   Compiling soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
   Compiling soneflow-py v0.5.0 (<WORK_DIR>\repo\soneflow-py)
    Finished `release` profile [optimized] target(s) in 1m 44s
📦 Built wheel for abi3 Python ≥ 3.9 to <WORK_DIR>\tmp\dist\soneflow-0.5.0-cp39-abi3-win_amd64.whl
```

### 087. wheel-install

- cwd: `<WORK_DIR>\repo\soneflow-py`
- exit: **0**
- UTC: 2026-12-11T03:19:13.825203+00:00 to 2026-12-11T03:19:14.815919+00:00
- output: `evidence/wheel-install.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "pip", "install", "--no-deps", "--no-index", "<WORK_DIR>\\tmp\\dist\\soneflow-0.5.0-cp39-abi3-win_amd64.whl"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Processing <WORK_DIR>\tmp\dist\soneflow-0.5.0-cp39-abi3-win_amd64.whl
Installing collected packages: soneflow
Successfully installed soneflow-0.5.0
```

### 088. python-hashes

- cwd: `<WORK_DIR>\repo\soneflow-py`
- exit: **0**
- UTC: 2026-12-11T03:19:14.823440+00:00 to 2026-12-11T03:19:29.956180+00:00
- output: `evidence/python-hashes.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "pytest", "tests/test_smoke.py", "tests/test_stream.py", "tests/test_quality_v1.py", "tests/test_sharpness.py", "-v", "-rP"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
=================================== PASSES ====================================
____________________ test_bitwise_contract_n_and_time_axis ____________________
---------------------------- Captured stdout call -----------------------------
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
___________________ test_bitwise_contract_mosqito_tail_init ___________________
---------------------------- Captured stdout call -----------------------------
py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
____________________ test_cross_language_sharpness_hashes _____________________
---------------------------- Captured stdout call -----------------------------
py-contract sharpness: st=0x53172cb2126f1a2a tv=0xd0585e0a285103ce tv_tail=0x33e0cf164b92acb9 (asserted on ('win32', 'x86_64'))
============================= 84 passed in 14.26s =============================
```

### 089. wheel-loaded

- cwd: `<WORK_DIR>\repo\soneflow-py`
- exit: **0**
- UTC: 2026-12-11T03:19:29.964182+00:00 to 2026-12-11T03:19:30.099272+00:00
- output: `evidence/wheel-loaded.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-c", "import soneflow,importlib.metadata; print(importlib.metadata.version(\"soneflow\")); print(soneflow.__file__)"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
0.5.0
<WORK_DIR>\venv-py\Lib\site-packages\soneflow\__init__.py
```

### 090. fmt

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:19:30.107274+00:00 to 2026-12-11T03:19:30.633070+00:00
- output: `evidence/fmt.txt`

```json
["cargo", "fmt", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 091. clippy-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:19:30.641067+00:00 to 2026-12-11T03:19:39.531428+00:00
- output: `evidence/clippy-default.txt`

```json
["cargo", "clippy", "--all-targets", "--offline", "--", "-D", "warnings"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
    Checking walkdir v2.5.0
    Checking clap v4.6.1
    Checking serde v1.0.228
    Checking serde_json v1.0.157
    Checking regex v1.12.4
    Checking tinytemplate v1.2.1
    Checking soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Checking half v2.7.1
    Checking ciborium-ll v0.2.2
    Checking ciborium v0.2.2
    Checking criterion v0.5.1
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 8.79s
```

### 092. lib-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:19:39.539424+00:00 to 2026-12-11T03:20:31.587943+00:00
- output: `evidence/lib-default.txt`

```json
["cargo", "test", "--lib", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
test zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab ... ok
test zwtv::stream::tests::reset_matches_a_new_stream_on_every_backend ... ok
test zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore ... ok
test zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end ... ok
test zwtv::stream::sharpness_tests::t7b_only_sharpness_calls_compute_specific_loudness ... ok
test zwtv::stream::sharpness_tests::t9_extreme_inputs_and_the_premises_of_the_overflow_bound ... ok
test zwtv::stream::containment_tests::fault_trace_is_chunk_invariant_and_recovers_without_ack ... ok
test zwtv::stream::containment_tests::pending_fault_placeholder_covers_all_sample_phases_and_both_apis ... ok
test zwtv::stream::sharpness_tests::t7_sharpness_calls_leave_loudness_unchanged_through_faults ... ok

test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.37s

```

### 093. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/core/sharpness.rs"]
```

```text
SHA256=f651dc3d1ad124308258e776e52d9d463c0d21e78468d9a07e972437ad94da99
```

### 094. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/core/sharpness.rs"]
```

```text
SHA256=f7bbc8a3f94010fb32a8299d2b66e00b98063f385244702b1ea6f278f93a184d
```

### 095. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
SHA256=477aab6841118481444a29c7160d76657650778adcd63d986323c03a78d7b512
```

### 096. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
SHA256=3bebea92ec393c3cbd39c9cbaf54d96ade36b7189093e71879fe48b7eff798e1
```

### 097. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
SHA256=76e3bb22dd08982dbd5673e0729371af4cbdc594814f235e28cfeb57765ba186
```

### 098. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
SHA256=0cd2ef113c2e2307cc7c643e5c1a584307b10dcaae3e3b149bd7d8d413334dfc
```

### 099. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
SHA256=31bf7f91bd0edca683dd3b1221406dca9d6c90afedb09c9f9fbf3ecff0d29e01
```

### 100. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
SHA256=0ebfd391baae309bf17759e5fb2edc764716b3b98e1530a4ff6fc7b97b533a41
```

### 101. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/ROADMAP.md"]
```

```text
SHA256=81e18839f2e8b06d973adf528616b49dafcdf266bdf4304d888b5565108c89bb
```

### 102. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/ROADMAP.md"]
```

```text
SHA256=d931d86467c741de257d411a1beb6802176a5b14887fec6980b66296d3a49ebb
```

### 103. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/ROADMAP.zh-TW.md"]
```

```text
SHA256=34c3e57e19cddc9e4f27d78b89b7fdfcaab186628c508371f59b24e2b888455e
```

### 104. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/ROADMAP.zh-TW.md"]
```

```text
SHA256=4f4af65f70289f249955e15be178bde1f838bee3677b2104026d059e9b9491f3
```

### 105. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/BEHAVIOUR-CONTRACTS.md"]
```

```text
SHA256=3220c078565f3dbfc2a278663356f1ebb34143f672f159abc90556fd83670157
```

### 106. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/BEHAVIOUR-CONTRACTS.md"]
```

```text
SHA256=6bf271bb75ae3daba6006d2214da02ff6d486ff2cf80d5c260f144f49d55bba9
```

### 107. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```text
SHA256=ba715db58eac05036a91922b9b9162ac0ff3e45929e35653d0ae90595a6a5b03
```

### 108. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```text
SHA256=2251e4d0b5364a37f1116590ca8109c5b4a03d6360c4d55604828736864f07c8
```

### 109. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/numeric_guard.rs"]
```

```text
SHA256=a76243f18d4e0856d62d7babf269d0a82580e1be82813c5cdc318ae13bd129bc
```

### 110. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/numeric_guard.rs"]
```

```text
SHA256=30d9cb0b35cdc595df178e3c5f0419a62139b20916dd93c5b6ec118dd2c72554
```

### 111. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/RELEASE-CHECKLIST.md"]
```

```text
SHA256=152826ba77ada666f92a87ee8acf5489c485a8e755f6bacd2bf473ff59da3ae5
```

### 112. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/RELEASE-CHECKLIST.md"]
```

```text
SHA256=44e55a9b258697811b8847748a3e138578d290f33861087bee2833e60c4c6b1c
```

### 113. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```text
SHA256=dda3a31e2d96d212e20e3a4baeaa711a482e9c4367bb7a45618693e1d371219a
```

### 114. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```text
SHA256=655b69975eca0e3bfb48d65dbe702cdbfd4e48e29186b8e1a76375af20349c42
```

### 115. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:.github/workflows/ci.yml"]
```

```text
SHA256=25c57e7fe3d82590f9940d80de26afec66f1868cc0d50315ee6c5ac258d02d65
```

### 116. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:.github/workflows/ci.yml"]
```

```text
SHA256=cbe471f9e2f52b4ff8d612200d6d76eb7a35ed556348883b6ee4ea33e7bc759f
```

### 117. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/tests/py_contract_dump.rs"]
```

```text
SHA256=e5c6834a17df19d06503bbb7e12fd133832a448714b54332852d85c03bb430d6
```

### 118. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/tests/py_contract_dump.rs"]
```

```text
SHA256=2ab4fac615ca48540d1ce0d7657e026ffed937ee67794ba19098074c83f22608
```

### 119. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
SHA256=dcad7aef2906d61cf1a0579f10e335196649ae3efb976800e56ba7456064f385
```

### 120. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
SHA256=a1a9f188d14ff67ce10b119a2f645600c8064f012f746967dfa62df6c50bbde1
```

### 121. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
SHA256=b081979cc3c95a4011b43d81d59fdbee884136961545b87d524b9d316b45f2a5
```

### 122. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
SHA256=9261237637d5619ce05fa6c12833ec1f81a28a219b102d529c6d1f17e661919c
```

### 123. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.md"]
```

```text
SHA256=2610d9e09fac8218b505f08feda90a4b8673b0d1448a254dc589767280ac0eab
```

### 124. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.zh-TW.md"]
```

```text
SHA256=18064f4d5f45651f1858c1de999530b517b1ce5c387be7839bc7846931a571d4
```

### 125. diff-static-community

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.661584+00:00 to 2026-12-11T03:21:25.679191+00:00
- output: `evidence/diff-static-community.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "THIRD_PARTY_NOTICES.md", "CITATION.cff", "SECURITY.md", ".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+++ b/CITATION.cff
@@ -4,8 +4,8 @@ title: "soneflow: an ISO 532-1 Zwicker loudness and DIN 45692 sharpness engine i
 type: software
 authors:
   - name: "cclin99"
-version: 0.4.0
-date-released: 2026-12-06
+version: 0.5.0
+date-released: 2026-12-12
 url: "https://github.com/cclin99/soneflow-rs"
 repository-code: "https://github.com/cclin99/soneflow-rs"
 license: Apache-2.0
```

### 126. diff-cbindgen-unchanged

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.688192+00:00 to 2026-12-11T03:21:25.705308+00:00
- output: `evidence/diff-cbindgen-unchanged.txt`

```json
["git", "diff", "6791b5d", "7630d0d", "--", "soneflow-ffi/cbindgen.toml", "soneflow-ffi/include/soneflow.h"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 127. release-history

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.713304+00:00 to 2026-12-11T03:21:25.733305+00:00
- output: `evidence/release-history.txt`

```json
["git", "log", "--oneline", "v0.4.0..7630d0d", "--", ".github/workflows/ci.yml", "Cargo.lock"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
bb35b66 release: 0.5.0
3ac2859 docs: comment and contract corrections for the NEON backend
fa0c316 ci: require NEON on the aarch64 runners and name the NEON contracts
43080a1 deps: serde_json 1.0.157 for RUSTSEC-2026-0650
3454ee1 tools: allow only counted commands in counted CI test steps
b11b3ae ci: check dependency licenses with cargo-deny
c59b547 ci: check the workspace on the minimum supported Rust version 1.88
f8afd6e tools: check the hand-written CI test lists
9dac783 ci: run download-artifact on Node.js 24 (v7)
```

### 128. source-capability-grep

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.741865+00:00 to 2026-12-11T03:21:25.762419+00:00
- output: `evidence/source-capability-grep.txt`

```json
["git", "grep", "-n", "-E", "neon_available|use_neon|UnsupportedRounding|UnsupportedEnvironment|rounding_bits|lanes_valid\\(", "7630d0d", "--", "soneflow/src/simd", "soneflow/src/numeric_guard.rs", "soneflow/src/batch_guard.rs", "soneflow/src/zwtv/nonlinear_decay", "soneflow/src/zwtv/third_octave_levels", "soneflow/src/zwtv/stream/mod.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/nonlinear_decay/neon.rs:184:    pub(crate) unsafe fn core_lanes_valid(v: F64x4) -> bool {
7630d0d:soneflow/src/zwtv/nonlinear_decay/neon.rs:185:        v.lanes_valid(true, crate::numeric_guard::CORE_MAX)
7630d0d:soneflow/src/zwtv/stream/mod.rs:300:    ///   [`UnsupportedRoundingMode`](StreamUsageError::UnsupportedRoundingMode)
7630d0d:soneflow/src/zwtv/stream/mod.rs:302:    ///   [`UnsupportedEnvironment`](StreamUsageError::UnsupportedEnvironment)
7630d0d:soneflow/src/zwtv/stream/mod.rs:392:                    return Err(StreamUsageError::UnsupportedRoundingMode { creation })
7630d0d:soneflow/src/zwtv/stream/mod.rs:395:                    return Err(StreamUsageError::UnsupportedEnvironment { creation })
7630d0d:soneflow/src/zwtv/stream/mod.rs:507:    /// `push_with_sharpness_din` (`UnsupportedRoundingMode`, and
7630d0d:soneflow/src/zwtv/stream/mod.rs:508:    /// `UnsupportedEnvironment` on targets other than x86_64 and aarch64).
7630d0d:soneflow/src/zwtv/third_octave_levels/avx2.rs:37:    if unsafe { crate::numeric_guard::lanes_valid(value, nonnegative, f64::MAX) } {
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:162:    pub(crate) fn lanes_valid(self, nonnegative: bool, upper: f64) -> bool {
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:165:        unsafe { crate::numeric_guard::lanes_valid(self.0, self.1, nonnegative, upper) }
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:228:    if value.lanes_valid(nonnegative, f64::MAX) {
```

### 129. new-file-names-all

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.770988+00:00 to 2026-12-11T03:21:25.800975+00:00
- output: `evidence/new-file-names-all.txt`

```json
["git", "diff", "--name-status", "--diff-filter=A", "v0.4.0", "7630d0d"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/ignored-windows-latest.json
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/mac-provenance.json
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/sets.json
A	soneflow/src/zwtv/batch_checked/lane_path_tests.rs
A	soneflow/src/zwtv/batch_checked/neon.rs
A	soneflow/src/zwtv/nonlinear_decay/neon.rs
A	soneflow/src/zwtv/nonlinear_decay/simd_kernel_tests.rs
A	soneflow/src/zwtv/simd_common.rs
A	soneflow/src/zwtv/third_octave_levels/neon.rs
A	soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
A	tools/ci_test_lists.py
A	tools/test_ci_test_lists.py
```

### 130. sop-paths-only

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.811130+00:00 to 2026-12-11T03:21:25.828140+00:00
- output: `evidence/sop-paths-only.txt`

```json
["git", "ls-tree", "-r", "--name-only", "7630d0d", "--", "tools/setup_env.sh", "tools/gen_golden.py", "tools/golden_manifest.py", "tools/golden.sha256", "tools/requirements.lock", "soneflow/tests/golden_core.rs", "soneflow/tests/golden_dsp.rs", "soneflow/tests/golden_zwst.rs", "soneflow/tests/golden_zwtv.rs", "soneflow/tests/stream_golden.rs", "soneflow/tests/annexb.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow/tests/annexb.rs
soneflow/tests/golden_core.rs
soneflow/tests/golden_dsp.rs
soneflow/tests/golden_zwst.rs
soneflow/tests/golden_zwtv.rs
soneflow/tests/stream_golden.rs
tools/gen_golden.py
tools/golden.sha256
tools/golden_manifest.py
tools/requirements.lock
tools/setup_env.sh
```

### 131. third-arch-history-fp_environment

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.836141+00:00 to 2026-12-11T03:21:25.855143+00:00
- output: `evidence/third-arch-history-fp_environment.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/tests/fp_environment.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
             assert_eq!(
                 after_push, before,
-                "push must restore FPCR and FPSR (fz={fz:#x}, fpsr={status:#x})"
+                "push must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
             );
             assert_eq!(
                 after_flush, before,
-                "flush must restore FPCR and FPSR (fz={fz:#x}, fpsr={status:#x})"
+                "flush must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
             );
         }
     }
```

### 132. third-arch-history-env_tests

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:21:25.863140+00:00 to 2026-12-11T03:21:25.882140+00:00
- output: `evidence/third-arch-history-env_tests.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/src/zwtv/stream/env_tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
             FpEnv::FLUSH,
         ] {
-            let label = format!("entry {entry:#x}, avx2={avx2}");
+            let label = format!("entry {entry:#x}, simd={simd}");
             assert!(!entry.inexact_flag(), "premise ({label})");
             assert!(!entry.overflow_flag(), "premise ({label})");
             FpEnv::DEFAULT.set();
-            let mut stream = ZwtvStream::with_backend(FieldType::Free, avx2);
+            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
             test_stream_hooks::reset();
             let _ = test_stream_hooks::take_replay_envs();
             entry.set();
```

### 133. doc-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:20:31.588942+00:00 to 2026-12-11T03:24:22.044664+00:00
- output: `evidence/doc-default.txt`

```json
["cargo", "test", "--doc", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) has been running for over 60 seconds
test soneflow\src\error.rs - error::SoneflowError (line 85) ... ok
test soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514) ... ok

test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 230.12s

```

### 134. doc-list-c2-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:24:22.044664+00:00 to 2026-12-11T03:24:22.395277+00:00
- output: `evidence/doc-list-c2-default.txt`

```json
["cargo", "test", "--doc", "--offline", "--", "--list"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow\src\sharpness\mod.rs - sharpness::sharpness_din_tv (line 181): test
soneflow\src\sone2phon.rs - sone2phon::sone2phon (line 7): test
soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55): test
soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29): test
soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24): test
soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310): test

29 tests, 0 benchmarks
```

### 135. clippy-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:24:22.404278+00:00 to 2026-12-11T03:24:25.413630+00:00
- output: `evidence/clippy-internals.txt`

```json
["cargo", "clippy", "--all-targets", "--offline", "--features", "internals", "--", "-D", "warnings"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
    Checking soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.89s
```

### 136. lib-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:24:25.421630+00:00 to 2026-12-11T03:25:17.902432+00:00
- output: `evidence/lib-internals.txt`

```json
["cargo", "test", "--lib", "--offline", "--features", "internals"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
test zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab ... ok
test zwtv::stream::tests::reset_matches_a_new_stream_on_every_backend ... ok
test zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore ... ok
test zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end ... ok
test zwtv::stream::sharpness_tests::t7b_only_sharpness_calls_compute_specific_loudness ... ok
test zwtv::stream::sharpness_tests::t9_extreme_inputs_and_the_premises_of_the_overflow_bound ... ok
test zwtv::stream::containment_tests::fault_trace_is_chunk_invariant_and_recovers_without_ack ... ok
test zwtv::stream::containment_tests::pending_fault_placeholder_covers_all_sample_phases_and_both_apis ... ok
test zwtv::stream::sharpness_tests::t7_sharpness_calls_leave_loudness_unchanged_through_faults ... ok

test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.41s

```

### 137. hash-env-confirmation

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:26.694462+00:00 to 2026-12-11T03:26:26.745460+00:00
- output: `evidence/hash-env-confirmation.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-c", "import os; print(\"HASH_GATE_DUMP_ONLY=\"+repr(os.environ.get(\"HASH_GATE_DUMP_ONLY\"))); print(\"VIRTUAL_ENV=\"+repr(os.environ.get(\"VIRTUAL_ENV\")))"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
HASH_GATE_DUMP_ONLY=None
VIRTUAL_ENV=None
```

### 138. test-only-linkage

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:26.745460+00:00 to 2026-12-11T03:26:26.768461+00:00
- output: `evidence/test-only-linkage.txt`

```json
["git", "grep", "-n", "-B", "1", "mod tests;", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/mod.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/mod.rs-37-#[cfg(test)]
7630d0d:soneflow/src/zwtv/batch_checked/mod.rs:38:mod tests;
```

### 139. workflow-c1-source

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:26.776457+00:00 to 2026-12-11T03:26:26.793463+00:00
- output: `evidence/workflow-c1-source.txt`

```json
["git", "show", "bb35b66:.github/workflows/compare-mosqito.yml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
                cat "cm/out/$name.txt"
                echo '```'
              fi
            done
          } >> "$GITHUB_STEP_SUMMARY"

      - uses: actions/upload-artifact@v6
        if: always()
        with:
          name: compare-mosqito-${{ inputs.runner }}-${{ github.run_id }}
          path: cm/out
          if-no-files-found: error
```

### 140. workflow-source-invariance

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:26.802458+00:00 to 2026-12-11T03:26:26.819481+00:00
- output: `evidence/workflow-source-invariance.txt`

```json
["git", "diff", "6791b5d", "bb35b66", "--", ".github/workflows/bench-ab.yml", ".github/workflows/compare-mosqito.yml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 141. third-party-version-scan

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:26.828479+00:00 to 2026-12-11T03:26:26.846481+00:00
- output: `evidence/third-party-version-scan.txt`

```json
["git", "grep", "-n", "-E", "version|0\\.[0-9]\\.0|release|20[0-9][0-9]", "7630d0d", "--", "THIRD_PARTY_NOTICES.md", "SECURITY.md", ".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:.github/ISSUE_TEMPLATE/bug_report.yml:24:    id: version
7630d0d:.github/ISSUE_TEMPLATE/bug_report.yml:27:      placeholder: v0.1.0 or full commit SHA
7630d0d:.github/ISSUE_TEMPLATE/bug_report.yml:34:      description: OS, CPU, Rust/Python versions, SIMD availability, and Rayon thread count if relevant.
7630d0d:SECURITY.md:3:## Supported versions
7630d0d:SECURITY.md:6:release. C ABI v1 is the frozen API/ABI reference; no long-term support window
7630d0d:SECURITY.md:26:  malformed audio, or build/release integrity; and
7630d0d:THIRD_PARTY_NOTICES.md:26:The electronic insert of ISO 532-1:2017 (the Annex A program and the Annex B
```

### 142. unused-targets-before-build

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:26:48.639357+00:00 to 2026-12-11T03:26:48.716432+00:00
- output: `evidence/unused-targets-before-build.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-c", "import pathlib; r=pathlib.Path.cwd().parent; print({n:(r/n).exists() for n in [\"tdoc\",\"tb\",\"tpow-default\",\"tpow-internals\"]})"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
{'tdoc': False, 'tb': False, 'tpow-default': False, 'tpow-internals': False}
```

### 143. doc-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:25:17.910953+00:00 to 2026-12-11T03:29:21.722126+00:00
- output: `evidence/doc-internals.txt`

```json
["cargo", "test", "--doc", "--offline", "--features", "internals"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) has been running for over 60 seconds
test soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) ... ok
test soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514) ... ok

test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 241.68s

```

### 144. doc-list-c2-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:29:21.723126+00:00 to 2026-12-11T03:29:22.078260+00:00
- output: `evidence/doc-list-c2-internals.txt`

```json
["cargo", "test", "--doc", "--offline", "--features", "internals", "--", "--list"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow\src\sharpness\mod.rs - sharpness::sharpness_din_tv (line 181): test
soneflow\src\sone2phon.rs - sone2phon::sone2phon (line 7): test
soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55): test
soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29): test
soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24): test
soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310): test

29 tests, 0 benchmarks
```

### 145. example-cli

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:29:22.087259+00:00 to 2026-12-11T03:29:34.707809+00:00
- output: `evidence/example-cli.txt`

```json
["cargo", "test", "--example", "cli", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
     Running unittests examples\cli.rs (<WORK_DIR>\tc\debug\examples\cli-eb1bc74a6597f375.exe)

running 6 tests
test tests::calib_without_value_is_rejected ... ok
test tests::calib_must_parse_and_be_finite ... ok
test tests::calib_value_is_parsed_and_last_one_wins ... ok
test tests::missing_path_prints_usage ... ok
test tests::path_alone_uses_unit_calibration ... ok
test tests::unknown_argument_is_rejected ... ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

### 146. diff-release-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.171227+00:00 to 2026-12-11T03:30:09.195335+00:00
- output: `evidence/diff-release-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	docs/ROADMAP.zh-TW.md
M	soneflow-ffi/Cargo.toml
M	soneflow-py/Cargo.toml
M	soneflow/Cargo.toml
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 147. diff-release-all

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.204344+00:00 to 2026-12-11T03:30:09.233343+00:00
- output: `evidence/diff-release-all.txt`

```json
["git", "diff", "--no-renames", "-U3", "6791b5d", "7630d0d", "--", ".", ":!docs/verification", ":!README.md", ":!README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
index 8b1b077..4a8a3bf 100644
--- a/soneflow/tests/py_contract_dump.rs
+++ b/soneflow/tests/py_contract_dump.rs
@@ -117,7 +117,7 @@ fn fnv1a_known_answer_matches_python_testkit() {
 }
 
 #[test]
-#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)"]
+#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)"]
 fn dump_py_bitwise_contract_hashes() {
     let _lock = lock();
     let auto = contract_hashes();
```

### 148. diff-v040-readme

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.242345+00:00 to 2026-12-11T03:30:09.262345+00:00
- output: `evidence/diff-v040-readme.txt`

```json
["git", "diff", "-U0", "v0.4.0", "7630d0d", "--", "README.md", "README.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
+gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
+```
+
+`old` 與 `new` 是同一個 commit。串流那一列的兩個 filter 是 `stream_push_10s_480chunk/scalar` 與 `stream_push_10s_480chunk/neon`；另一欄把 `runner` 改成 `macos-15`。每個 run 會把原始輸出（每一輪的 Criterion 估計值與摘要，或三條比對指令的輸出）上傳成 artifact。
+
@@ -365,0 +396,5 @@ ISO 532-1 Annex B 的測試訊號與參考值隨標準授權，不在本 repo 
+也感謝 Zhenxian Li 維護的 **LISQM**（List of Implementations of Sound Quality Metrics）收錄 soneflow。LISQM 依標準版本整理開源心理聲學與音質指標的實作，並列出各實作公開的驗證，方便使用者比較。本專案與 LISQM 無隸屬關係。
+
+- [LISQM 上的 soneflow](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+- [LISQM repository](https://github.com/ZhenxianLi/LISQM)
+
```

### 149. diff-v040-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.271346+00:00 to 2026-12-11T03:30:09.290345+00:00
- output: `evidence/diff-v040-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
A	soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
M	soneflow/tests/common/mod.rs
M	soneflow/tests/fp_environment.rs
M	soneflow/tests/hash_gate.rs
M	soneflow/tests/py_contract_dump.rs
M	soneflow/tests/sharpness.rs
M	soneflow/tests/simd_dispatch.rs
M	soneflow/tests/simd_parity.rs
M	soneflow/tests/stream_scalar.rs
M	soneflow/tests/stream_sharpness.rs
A	tools/ci_test_lists.py
A	tools/test_ci_test_lists.py
```

### 150. diff-c1-c2-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.299343+00:00 to 2026-12-11T03:30:09.317346+00:00
- output: `evidence/diff-c1-c2-status.txt`

```json
["git", "diff", "--name-status", "bb35b66", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	CHANGELOG.md
M	README.md
M	README.zh-TW.md
```

### 151. diff-wp4b-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.326346+00:00 to 2026-12-11T03:30:09.345344+00:00
- output: `evidence/diff-wp4b-link.txt`

```json
["git", "diff", "--numstat", "8224c17", "7db3717", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/examples", "Cargo.toml", "soneflow/Cargo.toml", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "Cargo.lock"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
65	0	soneflow/src/zwtv/batch_checked/tests.rs
```

### 152. diff-v040-link

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.354345+00:00 to 2026-12-11T03:30:09.372343+00:00
- output: `evidence/diff-v040-link.txt`

```json
["git", "diff", "--stat", "v0.4.0", "943c6f5", "--", "soneflow/src", "soneflow-ffi/src", "soneflow-py/src", "soneflow/benches", "soneflow/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 153. diff-v040-api

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.381345+00:00 to 2026-12-11T03:30:09.400467+00:00
- output: `evidence/diff-v040-api.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/public-api.txt", "soneflow-ffi/include/soneflow.h", "soneflow-py/src", "soneflow-py/python", "soneflow-py/pyproject.toml", "soneflow-py/Cargo.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+++ b/soneflow/public-api.txt
@@ -57,8 +57,10 @@ fn soneflow::loudness_zwtv
 fn soneflow::sharpness_din_st
 fn soneflow::sharpness_din_tv
 fn soneflow::simd::avx2_available
+fn soneflow::simd::neon_available
 fn soneflow::simd::set_force_scalar
 fn soneflow::simd::use_avx2
+fn soneflow::simd::use_neon
 fn soneflow::sone2phon
 fn soneflow::zwtv_out_frames
 impl soneflow::DiagnosticSnapshotV1: Clone
```

### 154. diff-v040-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.409466+00:00 to 2026-12-11T03:30:09.428467+00:00
- output: `evidence/diff-v040-hashes.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
     }
+    #[cfg(target_arch = "aarch64")]
+    if let Some((_, _, h)) = neon {
+        if EXPECTED_SHARPNESS_NEON == (0, 0, 0) {
+            eprintln!("sharpness hash gate: neon not frozen for this environment, printed only");
+        } else {
+            assert_eq!(h, EXPECTED_SHARPNESS_NEON, "neon sharpness hash drifted");
+            sharpness_asserted.push("neon");
+        }
+    }
     eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
 }
```

### 155. diff-wp4b-hashes

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.438466+00:00 to 2026-12-11T03:30:09.455468+00:00
- output: `evidence/diff-wp4b-hashes.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "soneflow/tests/hash_gate.rs", "soneflow-py/tests/test_smoke.py", "soneflow-py/tests/test_sharpness.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 156. diff-policy

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.464463+00:00 to 2026-12-11T03:30:09.482468+00:00
- output: `evidence/diff-policy.txt`

```json
["git", "diff", "7db3717", "7630d0d", "--", "tools/arch_rules.toml", "deny.toml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 157. diff-workflows

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.491467+00:00 to 2026-12-11T03:30:09.509464+00:00
- output: `evidence/diff-workflows.txt`

```json
["git", "diff", "--name-status", "7db3717", "7630d0d", "--", ".github", "tools"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	.github/workflows/bench-ab.yml
M	.github/workflows/ci.yml
A	.github/workflows/compare-mosqito.yml
```

### 158. grep-v040

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.518464+00:00 to 2026-12-11T03:30:09.547463+00:00
- output: `evidence/grep-v040.txt`

```json
["git", "grep", "-n", "-F", "0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:README.md:344:The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). The three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0; `ubuntu-24.04-arm` gives the same numbers, and `macos-15` gives the same first two rows and 2.8e-15 in the last row.
7630d0d:README.zh-TW.md:296:2026-12-11 以 0.5.0 的產品程式碼（tag `v0.5.0`）量測。x86-64 的表來自同一台機器：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。aarch64 的表來自兩個 GitHub 代管的 CI runner，環境寫在那張表前面。換一台機器時間會不同；重現指令列在表格下方。在 round-to-nearest 下，0.5.0 在 x86-64 的響度與尖銳度計算結果與同一台機器上建置的 0.4.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：2026-12-10 在這台機器上輪流量單執行緒 AVX2 批次那一列各 30 次，0.4.0 的產品程式碼與後來成為 0.5.0 的程式碼平均都是 89.2 ms（`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`），這張表是 87.3 ms，0.4.0 的表是 91.5 ms；沒有改動的 MoSQITo 這次是 6.77 s，2026-12-05 是 6.69 s。
7630d0d:README.zh-TW.md:336:比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同。兩列 fixture 只在 x86-64 量；第三列另外在 `ubuntu-24.04-arm` 與 `macos-15` 量過，兩邊的兩個數字都相同。
7630d0d:README.zh-TW.md:344:尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同；`ubuntu-24.04-arm` 量到相同的數字，`macos-15` 前兩列相同、最後一列是 2.8e-15。
7630d0d:docs/ROADMAP.md:4:Current state (0.5.0): the `soneflow` crate (ISO 532-1:2017 Zwicker loudness, Rust + AVX2/NEON) with batch and streaming APIs, phon conversion, a C ABI v1 and a Python binding. 0.2.0 narrowed the public Rust API to the crate root and `soneflow::simd` and restructured the internals without changing any output. 0.2.1 is maintenance and caches the input-independent factor of `main_loudness`; under round-to-nearest the output does not change. 0.3.0 makes aarch64 (Linux and Apple Silicon) compute on the checked scalar path and adds it to CI; the Python binding moves to PyO3 0.30. 0.4.0 adds DIN 45692 sharpness (batch and streaming, Rust/C/Python); on aarch64, in a qualified floating-point environment, batch and stream take the same scalar fast path as x86-64, and the output does not change, bit for bit. 0.5.0 adds the NEON backend for aarch64 (time-varying filter bank and nonlinear decay, batch and streaming; detected at run time and dispatched automatically).
7630d0d:docs/ROADMAP.md:15:    `-- sharpness (DIN 45692, acum)   computed from the specific loudness N'; batch and streaming, released in 0.4.0
7630d0d:docs/ROADMAP.md:85:**Added after that (0.4.0):**
7630d0d:docs/ROADMAP.md:100:1. Done in 0.1.0: batch ZWST/ZWTV with AVX2, C ABI v1 + Python binding, streaming API + phon conversion; 0.2.0: narrower public API, maintainability refactor, behaviour contracts; 0.2.1: maintenance, cached input-independent factor of the main loudness stage; 0.3.0: aarch64 (checked scalar) computes and is in CI; 0.4.0: sharpness (DIN 45692, batch and streaming, Rust/C/Python); aarch64 takes the scalar fast path in a qualified environment; 0.5.0: NEON kernel for aarch64
7630d0d:docs/ROADMAP.zh-TW.md:4:目前狀態（0.5.0）：`soneflow` crate（ISO 532-1:2017 Zwicker 響度，Rust + AVX2／NEON），含批次與串流 API、phon 轉換、C ABI v1 與 Python binding。0.2.0 把公開 Rust API 收窄到 crate 根層與 `soneflow::simd`，並重整內部結構，所有輸出都不變。0.2.1 是維護版，並把 `main_loudness` 裡與輸入無關的因子改成快取；在 round-to-nearest 下輸出不變。0.3.0 讓 aarch64（Linux 與 Apple Silicon）以 checked scalar 路徑運算並進 CI，Python binding 改用 PyO3 0.30。0.4.0 新增 DIN 45692 尖銳度（批次與串流，Rust／C／Python）；aarch64 的批次與串流在合格浮點環境走與 x86-64 相同的 scalar 快路徑，輸出逐位元不變。0.5.0 新增 aarch64 的 NEON 後端（時變濾波器組與非線性衰減，批次與串流；執行期偵測，自動分派）。
7630d0d:docs/ROADMAP.zh-TW.md:15:    `-- 尖銳度（DIN 45692，acum）   由比響度 N' 算出；批次與串流，0.4.0 已發布
7630d0d:docs/ROADMAP.zh-TW.md:85:**之後補上的（0.4.0）：**
7630d0d:docs/ROADMAP.zh-TW.md:100:1. 0.1.0 已完成：批次 ZWST／ZWTV（AVX2）、C ABI v1 + Python binding、串流 API + phon 轉換；0.2.0：公開 API 收窄、可維護性重構、行為契約；0.2.1：維護項目、快取 main loudness 階段裡與輸入無關的因子；0.3.0：aarch64（checked scalar）可運算並進 CI；0.4.0：尖銳度（DIN 45692，批次與串流，Rust／C／Python）；aarch64 合格環境走 scalar 快路徑；0.5.0：aarch64 的 NEON kernel
```

### 159. lint-7db3717

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.556460+00:00 to 2026-12-11T03:30:09.581461+00:00
- output: `evidence/lint-7db3717.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7db3717", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7db3717:soneflow/src/zwtv/stream/tests.rs:1
7db3717:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7db3717:soneflow/tests/common/annexb_check.rs:4
7db3717:soneflow/tests/common/mod.rs:12
7db3717:soneflow/tests/determinism.rs:1
7db3717:soneflow/tests/fp_environment.rs:1
7db3717:soneflow/tests/hash_gate.rs:1
7db3717:soneflow/tests/low_freq_correction.rs:1
7db3717:soneflow/tests/py_contract_dump.rs:1
7db3717:soneflow/tests/simd_parity.rs:1
7db3717:soneflow/tests/stream_contract.rs:4
7db3717:soneflow/tests/stream_golden.rs:1
```

### 160. lint-7630d0d

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.590464+00:00 to 2026-12-11T03:30:09.616834+00:00
- output: `evidence/lint-7630d0d.txt`

```json
["git", "grep", "-c", "-E", "#!?\\[(allow|expect)\\(", "7630d0d", "--", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/stream/tests.rs:1
7630d0d:soneflow/src/zwtv/third_octave_levels/avx2.rs:2
7630d0d:soneflow/tests/common/annexb_check.rs:4
7630d0d:soneflow/tests/common/mod.rs:12
7630d0d:soneflow/tests/determinism.rs:1
7630d0d:soneflow/tests/fp_environment.rs:1
7630d0d:soneflow/tests/hash_gate.rs:1
7630d0d:soneflow/tests/low_freq_correction.rs:1
7630d0d:soneflow/tests/py_contract_dump.rs:1
7630d0d:soneflow/tests/simd_parity.rs:1
7630d0d:soneflow/tests/stream_contract.rs:4
7630d0d:soneflow/tests/stream_golden.rs:1
```

### 161. e27-supplied

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:09.625838+00:00 to 2026-12-11T03:30:11.023871+00:00
- output: `evidence/e27-supplied.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "<WORK_DIR>\\inputs\\e27_check.py", ".", "6791b5d", "7630d0d"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   M	soneflow-ffi/Cargo.toml
   M	soneflow-py/Cargo.toml
   M	soneflow/Cargo.toml
   M	soneflow/src/core/sharpness.rs
   M	soneflow/src/numeric_guard.rs
   M	soneflow/src/zwtv/batch_checked/nl_unit.rs
   M	soneflow/src/zwtv/batch_checked/shared.rs
   M	soneflow/src/zwtv/batch_checked/tests.rs
   M	soneflow/src/zwtv/stream/denormal.rs
   M	soneflow/src/zwtv/third_octave_levels/neon.rs
   M	soneflow/tests/py_contract_dump.rs
RESULT: PASS
```

### 162. independent-rust-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:11.048896+00:00 to 2026-12-11T03:30:11.066623+00:00
- output: `evidence/independent-rust-status.txt`

```json
["git", "diff", "--no-renames", "--name-status", "7db3717", "7630d0d", "--", "*.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
M	soneflow/src/core/sharpness.rs
M	soneflow/src/numeric_guard.rs
M	soneflow/src/zwtv/batch_checked/nl_unit.rs
M	soneflow/src/zwtv/batch_checked/shared.rs
M	soneflow/src/zwtv/batch_checked/tests.rs
M	soneflow/src/zwtv/stream/denormal.rs
M	soneflow/src/zwtv/third_octave_levels/neon.rs
M	soneflow/tests/py_contract_dump.rs
```

### 163. read-blob-7db3717-soneflow/src/core/sharpness.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/core/sharpness.rs"]
```

```text
Read git blob; SHA256=f651dc3d1ad124308258e776e52d9d463c0d21e78468d9a07e972437ad94da99
```

### 164. read-blob-7630d0d-soneflow/src/core/sharpness.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/core/sharpness.rs"]
```

```text
Read git blob; SHA256=f7bbc8a3f94010fb32a8299d2b66e00b98063f385244702b1ea6f278f93a184d
```

### 165. read-blob-7db3717-soneflow/src/numeric_guard.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/numeric_guard.rs"]
```

```text
Read git blob; SHA256=a76243f18d4e0856d62d7babf269d0a82580e1be82813c5cdc318ae13bd129bc
```

### 166. read-blob-7630d0d-soneflow/src/numeric_guard.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/numeric_guard.rs"]
```

```text
Read git blob; SHA256=30d9cb0b35cdc595df178e3c5f0419a62139b20916dd93c5b6ec118dd2c72554
```

### 167. read-blob-7db3717-soneflow/src/zwtv/batch_checked/nl_unit.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
Read git blob; SHA256=477aab6841118481444a29c7160d76657650778adcd63d986323c03a78d7b512
```

### 168. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/nl_unit.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
Read git blob; SHA256=3bebea92ec393c3cbd39c9cbaf54d96ade36b7189093e71879fe48b7eff798e1
```

### 169. read-blob-7db3717-soneflow/src/zwtv/batch_checked/shared.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
Read git blob; SHA256=76e3bb22dd08982dbd5673e0729371af4cbdc594814f235e28cfeb57765ba186
```

### 170. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/shared.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
Read git blob; SHA256=0cd2ef113c2e2307cc7c643e5c1a584307b10dcaae3e3b149bd7d8d413334dfc
```

### 171. read-blob-7db3717-soneflow/src/zwtv/batch_checked/tests.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
Read git blob; SHA256=dcad7aef2906d61cf1a0579f10e335196649ae3efb976800e56ba7456064f385
```

### 172. read-blob-7630d0d-soneflow/src/zwtv/batch_checked/tests.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
Read git blob; SHA256=a1a9f188d14ff67ce10b119a2f645600c8064f012f746967dfa62df6c50bbde1
```

### 173. read-blob-7db3717-soneflow/src/zwtv/stream/denormal.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
Read git blob; SHA256=31bf7f91bd0edca683dd3b1221406dca9d6c90afedb09c9f9fbf3ecff0d29e01
```

### 174. read-blob-7630d0d-soneflow/src/zwtv/stream/denormal.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
Read git blob; SHA256=0ebfd391baae309bf17759e5fb2edc764716b3b98e1530a4ff6fc7b97b533a41
```

### 175. read-blob-7db3717-soneflow/src/zwtv/third_octave_levels/neon.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
Read git blob; SHA256=b081979cc3c95a4011b43d81d59fdbee884136961545b87d524b9d316b45f2a5
```

### 176. read-blob-7630d0d-soneflow/src/zwtv/third_octave_levels/neon.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
Read git blob; SHA256=9261237637d5619ce05fa6c12833ec1f81a28a219b102d529c6d1f17e661919c
```

### 177. read-blob-7db3717-soneflow/tests/py_contract_dump.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/tests/py_contract_dump.rs"]
```

```text
Read git blob; SHA256=e5c6834a17df19d06503bbb7e12fd133832a448714b54332852d85c03bb430d6
```

### 178. read-blob-7630d0d-soneflow/tests/py_contract_dump.rs

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/tests/py_contract_dump.rs"]
```

```text
Read git blob; SHA256=2ab4fac615ca48540d1ce0d7657e026ffed937ee67794ba19098074c83f22608
```

### 179. read-blob-7db3717-.github/workflows/ci.yml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:.github/workflows/ci.yml"]
```

```text
Read git blob; SHA256=25c57e7fe3d82590f9940d80de26afec66f1868cc0d50315ee6c5ac258d02d65
```

### 180. read-blob-7630d0d-.github/workflows/ci.yml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:.github/workflows/ci.yml"]
```

```text
Read git blob; SHA256=cbe471f9e2f52b4ff8d612200d6d76eb7a35ed556348883b6ee4ea33e7bc759f
```

### 181. read-blob-7630d0d-soneflow/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/Cargo.toml"]
```

```text
Read git blob; SHA256=904deff7242c9d45a69a395355025b0ab6f442a998fc9e3610e28958c3069aa8
```

### 182. read-blob-7630d0d-soneflow-ffi/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-ffi/Cargo.toml"]
```

```text
Read git blob; SHA256=cc87afc28e3d3022d174a45b317d8b3578c00b88c38201c65f5fb29e733c35bd
```

### 183. read-blob-7630d0d-soneflow-py/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-py/Cargo.toml"]
```

```text
Read git blob; SHA256=106676a70361d9908c65f1c45dcd95372b0d315b3193b5b86c469ecb69060327
```

### 184. read-blob-7db3717-soneflow/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow/Cargo.toml"]
```

```text
Read git blob; SHA256=0935f332ee2bda9fe85f6f5541f8e6c86ca718d785184a883baa9d8daa57f27c
```

### 185. read-blob-7630d0d-soneflow/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/Cargo.toml"]
```

```text
Read git blob; SHA256=904deff7242c9d45a69a395355025b0ab6f442a998fc9e3610e28958c3069aa8
```

### 186. read-blob-7db3717-soneflow-ffi/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow-ffi/Cargo.toml"]
```

```text
Read git blob; SHA256=6a79d0fd7257cdb1a84f787cd29a4f36d2bee7641551e559ae7971089baf7d51
```

### 187. read-blob-7630d0d-soneflow-ffi/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-ffi/Cargo.toml"]
```

```text
Read git blob; SHA256=cc87afc28e3d3022d174a45b317d8b3578c00b88c38201c65f5fb29e733c35bd
```

### 188. read-blob-7db3717-soneflow-py/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:soneflow-py/Cargo.toml"]
```

```text
Read git blob; SHA256=e7c9d986bbe4429f1e132a7e0d4fc1499125bd81ae15ff90f1b9486d5cc60fc6
```

### 189. read-blob-7630d0d-soneflow-py/Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow-py/Cargo.toml"]
```

```text
Read git blob; SHA256=106676a70361d9908c65f1c45dcd95372b0d315b3193b5b86c469ecb69060327
```

### 190. read-blob-7db3717-Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:Cargo.toml"]
```

```text
Read git blob; SHA256=ca80ed2a02cc9232f39f3366fb38b9226068dbbb57d28595e06794f55355796b
```

### 191. read-blob-7630d0d-Cargo.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:Cargo.toml"]
```

```text
Read git blob; SHA256=ca80ed2a02cc9232f39f3366fb38b9226068dbbb57d28595e06794f55355796b
```

### 192. read-blob-7db3717-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7db3717:Cargo.lock"]
```

```text
Read git blob; SHA256=079e1509852bdd7a1209ef28b796abff24f260383bffd0171ff757ef6a0c4174
```

### 193. read-blob-7630d0d-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:Cargo.lock"]
```

```text
Read git blob; SHA256=5907a4a9f70e7249284ef99704cd4bb0b7d74a7d4c3a22a2ce28549b738c26dc
```

### 194. read-blob-6791b5d-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:Cargo.lock"]
```

```text
Read git blob; SHA256=079e1509852bdd7a1209ef28b796abff24f260383bffd0171ff757ef6a0c4174
```

### 195. read-blob-7630d0d-Cargo.lock

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:Cargo.lock"]
```

```text
Read git blob; SHA256=5907a4a9f70e7249284ef99704cd4bb0b7d74a7d4c3a22a2ce28549b738c26dc
```

### 196. changed-files-for-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:12.165550+00:00 to 2026-12-11T03:30:12.185554+00:00
- output: `evidence/changed-files-for-redaction.txt`

```json
["git", "diff", "--name-only", "--diff-filter=AM", "v0.4.0", "7630d0d", "--", ".", ":!docs/verification"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
soneflow/tests/common/mod.rs
soneflow/tests/fp_environment.rs
soneflow/tests/hash_gate.rs
soneflow/tests/py_contract_dump.rs
soneflow/tests/sharpness.rs
soneflow/tests/simd_dispatch.rs
soneflow/tests/simd_parity.rs
soneflow/tests/stream_scalar.rs
soneflow/tests/stream_sharpness.rs
tools/ci_test_lists.py
tools/test_ci_test_lists.py
```

### 197. changed-files-redaction

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:12.194553+00:00 to 2026-12-11T03:30:12.879148+00:00
- output: `evidence/changed-files-redaction.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/redact_paths.py", "--check", "--strict", ".github/workflows/bench-ab.yml", ".github/workflows/ci.yml", ".github/workflows/compare-mosqito.yml", "CHANGELOG.md", "CITATION.cff", "CONTRIBUTING.md", "Cargo.lock", "README.md", "README.zh-TW.md", "deny.toml", "docs/BEHAVIOUR-CONTRACTS.md", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md", "docs/RELEASE-CHECKLIST.md", "docs/RELEASE-CHECKLIST.zh-TW.md", "docs/ROADMAP.md", "docs/ROADMAP.zh-TW.md", "soneflow-ffi/Cargo.toml", "soneflow-py/Cargo.toml", "soneflow-py/tests/test_sharpness.py", "soneflow-py/tests/test_smoke.py", "soneflow/Cargo.toml", "soneflow/README.md", "soneflow/benches/core.rs", "soneflow/benches/loudness.rs", "soneflow/public-api.txt", "soneflow/src/core/sharpness.rs", "soneflow/src/internals.rs", "soneflow/src/lib.rs", "soneflow/src/numeric_guard.rs", "soneflow/src/numeric_guard/c4_tests.rs", "soneflow/src/numeric_guard/test_env.rs", "soneflow/src/simd/mod.rs", "soneflow/src/zwtv/batch_checked/avx2.rs", "soneflow/src/zwtv/batch_checked/env_tests.rs", "soneflow/src/zwtv/batch_checked/lane_path_tests.rs", "soneflow/src/zwtv/batch_checked/levels.rs", "soneflow/src/zwtv/batch_checked/mod.rs", "soneflow/src/zwtv/batch_checked/neon.rs", "soneflow/src/zwtv/batch_checked/nl_unit.rs", "soneflow/src/zwtv/batch_checked/nonlinear.rs", "soneflow/src/zwtv/batch_checked/shared.rs", "soneflow/src/zwtv/batch_checked/test_counters.rs", "soneflow/src/zwtv/batch_checked/tests.rs", "soneflow/src/zwtv/mod.rs", "soneflow/src/zwtv/nonlinear_decay/avx2.rs", "soneflow/src/zwtv/nonlinear_decay/mod.rs", "soneflow/src/zwtv/nonlinear_decay/neon.rs", "soneflow/src/zwtv/nonlinear_decay/scalar.rs", "soneflow/src/zwtv/nonlinear_decay/simd_kernel_tests.rs", "soneflow/src/zwtv/simd_common.rs", "soneflow/src/zwtv/stream/containment_tests.rs", "soneflow/src/zwtv/stream/denormal.rs", "soneflow/src/zwtv/stream/emitter.rs", "soneflow/src/zwtv/stream/env_tests.rs", "soneflow/src/zwtv/stream/mod.rs", "soneflow/src/zwtv/stream/nl_stage.rs", "soneflow/src/zwtv/stream/reference.rs", "soneflow/src/zwtv/stream/sharpness_tests.rs", "soneflow/src/zwtv/stream/test_stream_hooks.rs", "soneflow/src/zwtv/stream/tests.rs", "soneflow/src/zwtv/stream/tol_stage.rs", "soneflow/src/zwtv/third_octave_levels/avx2.rs", "soneflow/src/zwtv/third_octave_levels/mod.rs", "soneflow/src/zwtv/third_octave_levels/neon.rs", "soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs", "soneflow/tests/common/mod.rs", "soneflow/tests/fp_environment.rs", "soneflow/tests/hash_gate.rs", "soneflow/tests/py_contract_dump.rs", "soneflow/tests/sharpness.rs", "soneflow/tests/simd_dispatch.rs", "soneflow/tests/simd_parity.rs", "soneflow/tests/stream_scalar.rs", "soneflow/tests/stream_sharpness.rs", "tools/ci_test_lists.py", "tools/test_ci_test_lists.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
clean
```

### 198. read-blob-6791b5d-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:README.md"]
```

```text
Read git blob; SHA256=c2dd87c9c665cb663e56cf006c91ef2323e261b094a6ab24c81df2ff6bf5e0ba
```

### 199. read-blob-6791b5d-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:README.zh-TW.md"]
```

```text
Read git blob; SHA256=89bbb697d15d0e2b6c389a35d885951b647b72eec1e4116f2616a01c600fe95e
```

### 200. read-blob-7630d0d-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.md"]
```

```text
Read git blob; SHA256=2610d9e09fac8218b505f08feda90a4b8673b0d1448a254dc589767280ac0eab
```

### 201. read-blob-7630d0d-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.zh-TW.md"]
```

```text
Read git blob; SHA256=18064f4d5f45651f1858c1de999530b517b1ce5c387be7839bc7846931a571d4
```

### 202. read-blob-v0.4.0-README.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "v0.4.0:README.md"]
```

```text
Read git blob; SHA256=81549a770f4e3141a33988ef29b20f59bb42822635b069a465bf90c1c06543bb
```

### 203. read-blob-v0.4.0-README.zh-TW.md

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "v0.4.0:README.zh-TW.md"]
```

```text
Read git blob; SHA256=5d774a619c219e474b526cfcc57773f671774c2c361fe3f50230617de1aa7568
```

### 204. static_checks-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:30:09.053697+00:00 to 2026-12-11T03:30:13.068542+00:00
- output: `evidence/static_checks-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\static_checks.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
changed-files-for-redaction exit= 0 
soneflow/tests/py_contract_dump.rs
soneflow/tests/sharpness.rs
soneflow/tests/simd_dispatch.rs
soneflow/tests/simd_parity.rs
soneflow/tests/stream_scalar.rs
soneflow/tests/stream_sharpness.rs
tools/ci_test_lists.py
tools/test_ci_test_lists.py
changed-files-redaction exit= 0 
clean
STATIC RESULTS 8 Rust files, 3 literal changes; CI YAML identical= True
```

### 205. metrics_checks-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:30:13.078541+00:00 to 2026-12-11T03:30:13.262052+00:00
- output: `evidence/metrics_checks-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\metrics_checks.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
a1-48696841796 {'old_ms': '203.6', 'new_ms': '116.0', 'ratio': '1.75', 'se_ms': '0.074'} upper_ms -87.4460016680876 all_stats_equal True
a2-48696859428 {'old_ms': '205.5', 'new_ms': '94.8', 'ratio': '2.17', 'se_ms': '0.013'} upper_ms -110.72441281689116 all_stats_equal True
a3-48696877466 {'old_ms': '235.3', 'new_ms': '87.1', 'ratio': '2.70', 'se_ms': '2.1'} upper_ms -144.68446036658545 all_stats_equal True
a4-48696896196 {'old_ms': '206.5', 'new_ms': '72.5', 'ratio': '2.85', 'se_ms': '4.9'} upper_ms -125.75975901642114 all_stats_equal True
a5-48696915450 {'old_ms': '69.4', 'new_ms': '49.2', 'ratio': '1.41', 'se_ms': '0.078'} upper_ms -20.101022232596343 all_stats_equal True
a6-48696934029 {'old_ms': '102.0', 'new_ms': '50.4', 'ratio': '2.02', 'se_ms': '3'} upper_ms -46.48026926402498 all_stats_equal True
x86 tripwire [('zwtv_10s_t1/scalar/480000', -2.528838507625264), ('zwtv_10s_t1/avx2/480000', -4.551627200971464), ('stream_push_10s_480chunk/scalar', 1.2650873292085585), ('stream_push_10s_480chunk/avx2', 0.9155929919137273)]
Python middle run {'run': 2, 'soneflow': {'mean': 0.007763, 'sample_sd': 0.000508, 'min': 0.006716, 'max': 0.008713, 'real_time': 386.4411}, 'mosqito': {'mean': 6.765113, 'sample_sd': 0.045109, 'min': 6.706594, 'max': 6.895779, 'real_time': 0.4435}, 'speed': 871.44, 'N_abs': 0.005806071, 'Ns_abs': 0.03245252}
sharpness {'stationary_abs': 0.0005244657804821529, 'stationary_rel': 8.146904925861459e-05, 'tv_abs': 0.005808081624216754, 'tv_rel': 0.0006817898956110787, 'formula': 2.616065224087066e-15, 'zero_whole_abs': 3.7194754979726774, 'zero_trim_abs': 0.005808081624216754, 'verdict': 'PASS', 'violations': 0, 'versions': {'soneflow': '0.5.0', 'source': 'bb35b66', 'mosqito': '1.2.1', 'numpy': '2.4.6', 'scipy': '1.17.1', 'python': '3.11.9'}}
MSTAT {'old_count': 10, 'new_count': 10, 'identical': True, 'rows': ['MSTAT|zwst|sine_1k_60|N=4.090252|abs_N=2.518e-4|rel_N=6.156e-5|max_spec=6.204e-5', 'MSTAT|zwst|sine_250_80|N=14.900698|abs_N=3.015e-4|rel_N=2.023e-5|max_spec=1.501e-4', 'MSTAT|zwst|sine_4k_60|N=6.158729|abs_N=2.710e-4|rel_N=4.401e-5|max_spec=8.205e-5', 'MSTAT|zwst|white_60|N=10.201474|abs_N=4.738e-4|rel_N=4.645e-5|max_spec=4.202e-5', 'MSTAT|zwtv|sine_1k_60|MosqitoTail|frames=500|max_N=1.528e-4|max_spec=3.582e-3', 'MSTAT|zwtv|sine_1k_60|Zero|frames=500|max_N=1.174e-2|max_spec=5.090e-2', 'MSTAT|zwtv|pulse_1k_70|MosqitoTail|frames=500|max_N=1.748e-4|max_spec=1.287e-2', 'MSTAT|zwtv|pulse_1k_70|Zero|frames=500|max_N=1.748e-4|max_spec=1.287e-2', 'MSTAT|zwtv|step_60_80|MosqitoTail|frames=500|max_N=3.941e-3|max_spec=2.209e-2', 'MSTAT|zwtv|step_60_80|Zero|frames=500|max_N=5.575e-2|max_spec=1.677e-1']}
Q4 [('m1-48696952399', {'stationary_abs': True, 'stationary_rel': True, 'tv_abs': True, 'tv_rel': True, 'formula': True, 'N_abs': True, 'Ns_abs': True}), ('m2-48696969788', {'stationary_abs': True, 'stationary_rel': True, 'tv_abs': True, 'tv_rel': True, 'formula': False, 'N_abs': True, 'Ns_abs': True})]
```

### 206. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/core/sharpness.rs"]
```

```text
SHA256=f651dc3d1ad124308258e776e52d9d463c0d21e78468d9a07e972437ad94da99
```

### 207. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/core/sharpness.rs"]
```

```text
SHA256=f7bbc8a3f94010fb32a8299d2b66e00b98063f385244702b1ea6f278f93a184d
```

### 208. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
SHA256=477aab6841118481444a29c7160d76657650778adcd63d986323c03a78d7b512
```

### 209. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```text
SHA256=3bebea92ec393c3cbd39c9cbaf54d96ade36b7189093e71879fe48b7eff798e1
```

### 210. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
SHA256=76e3bb22dd08982dbd5673e0729371af4cbdc594814f235e28cfeb57765ba186
```

### 211. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/shared.rs"]
```

```text
SHA256=0cd2ef113c2e2307cc7c643e5c1a584307b10dcaae3e3b149bd7d8d413334dfc
```

### 212. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
SHA256=31bf7f91bd0edca683dd3b1221406dca9d6c90afedb09c9f9fbf3ecff0d29e01
```

### 213. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/stream/denormal.rs"]
```

```text
SHA256=0ebfd391baae309bf17759e5fb2edc764716b3b98e1530a4ff6fc7b97b533a41
```

### 214. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/ROADMAP.md"]
```

```text
SHA256=81e18839f2e8b06d973adf528616b49dafcdf266bdf4304d888b5565108c89bb
```

### 215. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/ROADMAP.md"]
```

```text
SHA256=d931d86467c741de257d411a1beb6802176a5b14887fec6980b66296d3a49ebb
```

### 216. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/ROADMAP.zh-TW.md"]
```

```text
SHA256=34c3e57e19cddc9e4f27d78b89b7fdfcaab186628c508371f59b24e2b888455e
```

### 217. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/ROADMAP.zh-TW.md"]
```

```text
SHA256=4f4af65f70289f249955e15be178bde1f838bee3677b2104026d059e9b9491f3
```

### 218. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/BEHAVIOUR-CONTRACTS.md"]
```

```text
SHA256=3220c078565f3dbfc2a278663356f1ebb34143f672f159abc90556fd83670157
```

### 219. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/BEHAVIOUR-CONTRACTS.md"]
```

```text
SHA256=6bf271bb75ae3daba6006d2214da02ff6d486ff2cf80d5c260f144f49d55bba9
```

### 220. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```text
SHA256=ba715db58eac05036a91922b9b9162ac0ff3e45929e35653d0ae90595a6a5b03
```

### 221. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```text
SHA256=2251e4d0b5364a37f1116590ca8109c5b4a03d6360c4d55604828736864f07c8
```

### 222. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/numeric_guard.rs"]
```

```text
SHA256=a76243f18d4e0856d62d7babf269d0a82580e1be82813c5cdc318ae13bd129bc
```

### 223. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/numeric_guard.rs"]
```

```text
SHA256=30d9cb0b35cdc595df178e3c5f0419a62139b20916dd93c5b6ec118dd2c72554
```

### 224. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/RELEASE-CHECKLIST.md"]
```

```text
SHA256=152826ba77ada666f92a87ee8acf5489c485a8e755f6bacd2bf473ff59da3ae5
```

### 225. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/RELEASE-CHECKLIST.md"]
```

```text
SHA256=44e55a9b258697811b8847748a3e138578d290f33861087bee2833e60c4c6b1c
```

### 226. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```text
SHA256=dda3a31e2d96d212e20e3a4baeaa711a482e9c4367bb7a45618693e1d371219a
```

### 227. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```text
SHA256=655b69975eca0e3bfb48d65dbe702cdbfd4e48e29186b8e1a76375af20349c42
```

### 228. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:.github/workflows/ci.yml"]
```

```text
SHA256=25c57e7fe3d82590f9940d80de26afec66f1868cc0d50315ee6c5ac258d02d65
```

### 229. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:.github/workflows/ci.yml"]
```

```text
SHA256=cbe471f9e2f52b4ff8d612200d6d76eb7a35ed556348883b6ee4ea33e7bc759f
```

### 230. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/tests/py_contract_dump.rs"]
```

```text
SHA256=e5c6834a17df19d06503bbb7e12fd133832a448714b54332852d85c03bb430d6
```

### 231. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/tests/py_contract_dump.rs"]
```

```text
SHA256=2ab4fac615ca48540d1ce0d7657e026ffed937ee67794ba19098074c83f22608
```

### 232. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
SHA256=dcad7aef2906d61cf1a0579f10e335196649ae3efb976800e56ba7456064f385
```

### 233. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/batch_checked/tests.rs"]
```

```text
SHA256=a1a9f188d14ff67ce10b119a2f645600c8064f012f746967dfa62df6c50bbde1
```

### 234. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "6791b5d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
SHA256=b081979cc3c95a4011b43d81d59fdbee884136961545b87d524b9d316b45f2a5
```

### 235. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```text
SHA256=9261237637d5619ce05fa6c12833ec1f81a28a219b102d529c6d1f17e661919c
```

### 236. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.md"]
```

```text
SHA256=2610d9e09fac8218b505f08feda90a4b8673b0d1448a254dc589767280ac0eab
```

### 237. documentation-blob

- cwd: `<WORK_DIR>\repo`
- exit: **0**

```json
["git", "show", "7630d0d:README.zh-TW.md"]
```

```text
SHA256=18064f4d5f45651f1858c1de999530b517b1ce5c387be7839bc7846931a571d4
```

### 238. diff-static-community

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.234361+00:00 to 2026-12-11T03:30:14.253361+00:00
- output: `evidence/diff-static-community.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "THIRD_PARTY_NOTICES.md", "CITATION.cff", "SECURITY.md", ".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
+++ b/CITATION.cff
@@ -4,8 +4,8 @@ title: "soneflow: an ISO 532-1 Zwicker loudness and DIN 45692 sharpness engine i
 type: software
 authors:
   - name: "cclin99"
-version: 0.4.0
-date-released: 2026-12-06
+version: 0.5.0
+date-released: 2026-12-12
 url: "https://github.com/cclin99/soneflow-rs"
 repository-code: "https://github.com/cclin99/soneflow-rs"
 license: Apache-2.0
```

### 239. diff-cbindgen-unchanged

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.263360+00:00 to 2026-12-11T03:30:14.281360+00:00
- output: `evidence/diff-cbindgen-unchanged.txt`

```json
["git", "diff", "6791b5d", "7630d0d", "--", "soneflow-ffi/cbindgen.toml", "soneflow-ffi/include/soneflow.h"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 240. release-history

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.290358+00:00 to 2026-12-11T03:30:14.311359+00:00
- output: `evidence/release-history.txt`

```json
["git", "log", "--oneline", "v0.4.0..7630d0d", "--", ".github/workflows/ci.yml", "Cargo.lock"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
bb35b66 release: 0.5.0
3ac2859 docs: comment and contract corrections for the NEON backend
fa0c316 ci: require NEON on the aarch64 runners and name the NEON contracts
43080a1 deps: serde_json 1.0.157 for RUSTSEC-2026-0650
3454ee1 tools: allow only counted commands in counted CI test steps
b11b3ae ci: check dependency licenses with cargo-deny
c59b547 ci: check the workspace on the minimum supported Rust version 1.88
f8afd6e tools: check the hand-written CI test lists
9dac783 ci: run download-artifact on Node.js 24 (v7)
```

### 241. source-capability-grep

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.320360+00:00 to 2026-12-11T03:30:14.341361+00:00
- output: `evidence/source-capability-grep.txt`

```json
["git", "grep", "-n", "-E", "neon_available|use_neon|UnsupportedRounding|UnsupportedEnvironment|rounding_bits|lanes_valid\\(", "7630d0d", "--", "soneflow/src/simd", "soneflow/src/numeric_guard.rs", "soneflow/src/batch_guard.rs", "soneflow/src/zwtv/nonlinear_decay", "soneflow/src/zwtv/third_octave_levels", "soneflow/src/zwtv/stream/mod.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/nonlinear_decay/neon.rs:184:    pub(crate) unsafe fn core_lanes_valid(v: F64x4) -> bool {
7630d0d:soneflow/src/zwtv/nonlinear_decay/neon.rs:185:        v.lanes_valid(true, crate::numeric_guard::CORE_MAX)
7630d0d:soneflow/src/zwtv/stream/mod.rs:300:    ///   [`UnsupportedRoundingMode`](StreamUsageError::UnsupportedRoundingMode)
7630d0d:soneflow/src/zwtv/stream/mod.rs:302:    ///   [`UnsupportedEnvironment`](StreamUsageError::UnsupportedEnvironment)
7630d0d:soneflow/src/zwtv/stream/mod.rs:392:                    return Err(StreamUsageError::UnsupportedRoundingMode { creation })
7630d0d:soneflow/src/zwtv/stream/mod.rs:395:                    return Err(StreamUsageError::UnsupportedEnvironment { creation })
7630d0d:soneflow/src/zwtv/stream/mod.rs:507:    /// `push_with_sharpness_din` (`UnsupportedRoundingMode`, and
7630d0d:soneflow/src/zwtv/stream/mod.rs:508:    /// `UnsupportedEnvironment` on targets other than x86_64 and aarch64).
7630d0d:soneflow/src/zwtv/third_octave_levels/avx2.rs:37:    if unsafe { crate::numeric_guard::lanes_valid(value, nonnegative, f64::MAX) } {
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:162:    pub(crate) fn lanes_valid(self, nonnegative: bool, upper: f64) -> bool {
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:165:        unsafe { crate::numeric_guard::lanes_valid(self.0, self.1, nonnegative, upper) }
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:228:    if value.lanes_valid(nonnegative, f64::MAX) {
```

### 242. new-file-names-all

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.350360+00:00 to 2026-12-11T03:30:14.382362+00:00
- output: `evidence/new-file-names-all.txt`

```json
["git", "diff", "--name-status", "--diff-filter=A", "v0.4.0", "7630d0d"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/ignored-windows-latest.json
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/mac-provenance.json
A	docs/verification/2026-12-11-wp4b-neon-3a20b3e/tests-lists/sets.json
A	soneflow/src/zwtv/batch_checked/lane_path_tests.rs
A	soneflow/src/zwtv/batch_checked/neon.rs
A	soneflow/src/zwtv/nonlinear_decay/neon.rs
A	soneflow/src/zwtv/nonlinear_decay/simd_kernel_tests.rs
A	soneflow/src/zwtv/simd_common.rs
A	soneflow/src/zwtv/third_octave_levels/neon.rs
A	soneflow/src/zwtv/third_octave_levels/simd_kernel_tests.rs
A	tools/ci_test_lists.py
A	tools/test_ci_test_lists.py
```

### 243. sop-paths-only

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.393360+00:00 to 2026-12-11T03:30:14.410594+00:00
- output: `evidence/sop-paths-only.txt`

```json
["git", "ls-tree", "-r", "--name-only", "7630d0d", "--", "tools/setup_env.sh", "tools/gen_golden.py", "tools/golden_manifest.py", "tools/golden.sha256", "tools/requirements.lock", "soneflow/tests/golden_core.rs", "soneflow/tests/golden_dsp.rs", "soneflow/tests/golden_zwst.rs", "soneflow/tests/golden_zwtv.rs", "soneflow/tests/stream_golden.rs", "soneflow/tests/annexb.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow/tests/annexb.rs
soneflow/tests/golden_core.rs
soneflow/tests/golden_dsp.rs
soneflow/tests/golden_zwst.rs
soneflow/tests/golden_zwtv.rs
soneflow/tests/stream_golden.rs
tools/gen_golden.py
tools/golden.sha256
tools/golden_manifest.py
tools/requirements.lock
tools/setup_env.sh
```

### 244. third-arch-history-fp_environment

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.420603+00:00 to 2026-12-11T03:30:14.439604+00:00
- output: `evidence/third-arch-history-fp_environment.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/tests/fp_environment.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
             assert_eq!(
                 after_push, before,
-                "push must restore FPCR and FPSR (fz={fz:#x}, fpsr={status:#x})"
+                "push must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
             );
             assert_eq!(
                 after_flush, before,
-                "flush must restore FPCR and FPSR (fz={fz:#x}, fpsr={status:#x})"
+                "flush must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
             );
         }
     }
```

### 245. third-arch-history-env_tests

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:14.449606+00:00 to 2026-12-11T03:30:14.468604+00:00
- output: `evidence/third-arch-history-env_tests.txt`

```json
["git", "diff", "v0.4.0", "7630d0d", "--", "soneflow/src/zwtv/stream/env_tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
             FpEnv::FLUSH,
         ] {
-            let label = format!("entry {entry:#x}, avx2={avx2}");
+            let label = format!("entry {entry:#x}, simd={simd}");
             assert!(!entry.inexact_flag(), "premise ({label})");
             assert!(!entry.overflow_flag(), "premise ({label})");
             FpEnv::DEFAULT.set();
-            let mut stream = ZwtvStream::with_backend(FieldType::Free, avx2);
+            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
             test_stream_hooks::reset();
             let _ = test_stream_hooks::take_replay_envs();
             entry.set();
```

### 246. documentation_checks-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:30:13.272184+00:00 to 2026-12-11T03:30:14.490607+00:00
- output: `evidence/documentation_checks-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\documentation_checks.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
third-arch-history-env_tests exit= 0 
             assert!(!entry.inexact_flag(), "premise ({label})");
             assert!(!entry.overflow_flag(), "premise ({label})");
             FpEnv::DEFAULT.set();
-            let mut stream = ZwtvStream::with_backend(FieldType::Free, avx2);
+            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
             test_stream_hooks::reset();
             let _ = test_stream_hooks::take_replay_envs();
             entry.set();
ROADMAP15 {'docs/ROADMAP.md': True, 'docs/ROADMAP.zh-TW.md': True}
Bilingual numeric mismatches [(304, {'10': 1, '1': 2, '179.0': 1, '87.3': 1}, {'10': 1, '1': 1, '179.0': 1, '87.3': 1}), (317, {'10': 1, '1': 1, '203.6': 1, '116.0': 1, '1.75': 1, '235.3': 1, '87.1': 1, '2.70': 1}, {'10': 1, '203.6': 1, '116.0': 1, '1.75': 1, '235.3': 1, '87.1': 1, '2.70': 1})]
Location table rows 24
```

### 247. changelog_audit-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:30:14.500604+00:00 to 2026-12-11T03:30:14.636036+00:00
- output: `evidence/changelog_audit-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\changelog_audit.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Sentence rows 54
```

### 248. number_audit-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:30:14.645167+00:00 to 2026-12-11T03:30:14.801284+00:00
- output: `evidence/number_audit-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\number_audit.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Number checks 62 unmatched []
```

### 249. location-grep-0

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.750440+00:00 to 2026-12-11T03:30:54.770434+00:00
- output: `evidence/location-grep-0.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// on every backend (scalar, AVX2) and platform.", "6791b5d", "--", "soneflow/src/core/sharpness.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/core/sharpness.rs:16:/// on every backend (scalar, AVX2) and platform.
```

### 250. location-grep-1

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.770434+00:00 to 2026-12-11T03:30:54.789434+00:00
- output: `evidence/location-grep-1.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// on every backend (scalar, AVX2, NEON) and platform.", "7630d0d", "--", "soneflow/src/core/sharpness.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/core/sharpness.rs:16:/// on every backend (scalar, AVX2, NEON) and platform.
```

### 251. location-grep-2

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.798434+00:00 to 2026-12-11T03:30:54.818451+00:00
- output: `evidence/location-grep-2.txt`

```json
["git", "grep", "-n", "-F", "-e", "//! (`nonlinear`) and an AVX2 group of four bands (`avx2`), and its hooks.", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:2://! (`nonlinear`) and an AVX2 group of four bands (`avx2`), and its hooks.
```

### 252. location-grep-3

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.827446+00:00 to 2026-12-11T03:30:54.848450+00:00
- output: `evidence/location-grep-3.txt`

```json
["git", "grep", "-n", "-F", "-e", "//! (`nonlinear`) and a SIMD group of four bands (`avx2` on x86_64, `neon` on", "-e", "//! aarch64), and its hooks.", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:2://! (`nonlinear`) and a SIMD group of four bands (`avx2` on x86_64, `neon` on
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:3://! aarch64), and its hooks.
```

### 253. location-grep-4

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.858446+00:00 to 2026-12-11T03:30:54.879447+00:00
- output: `evidence/location-grep-4.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// One unit of NL work: a scalar band, or an AVX2 group of four bands.", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:14:/// One unit of NL work: a scalar band, or an AVX2 group of four bands.
```

### 254. location-grep-5

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.889739+00:00 to 2026-12-11T03:30:54.910860+00:00
- output: `evidence/location-grep-5.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// One unit of NL work: a scalar band, or a SIMD group of four bands (AVX2 on", "-e", "/// x86_64, NEON on aarch64).", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:15:/// One unit of NL work: a scalar band, or a SIMD group of four bands (AVX2 on
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:16:/// x86_64, NEON on aarch64).
```

### 255. location-grep-6

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.920315+00:00 to 2026-12-11T03:30:54.959237+00:00
- output: `evidence/location-grep-6.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// Hooks for bands `band..band + lanes` (`lanes` is 1 for scalar, 4 for AVX2).", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:171:    /// Hooks for bands `band..band + lanes` (`lanes` is 1 for scalar, 4 for AVX2).
```

### 256. location-grep-7

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.969237+00:00 to 2026-12-11T03:30:54.989236+00:00
- output: `evidence/location-grep-7.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// Hooks for bands `band..band + lanes` (`lanes` is 1 for scalar, 4 for AVX2 and NEON).", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:173:    /// Hooks for bands `band..band + lanes` (`lanes` is 1 for scalar, 4 for AVX2 and NEON).
```

### 257. location-grep-8

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:54.999236+00:00 to 2026-12-11T03:30:55.021236+00:00
- output: `evidence/location-grep-8.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// - `qualified`: the caller and worker MXCSR qualify; otherwise every frame", "-e", "///   goes through R.", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:83:/// - `qualified`: the caller and worker MXCSR qualify; otherwise every frame
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:84:///   goes through R.
```

### 258. location-grep-9

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.031238+00:00 to 2026-12-11T03:30:55.052238+00:00
- output: `evidence/location-grep-9.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// - `qualified`: the caller and worker floating-point environments qualify", "-e", "///   (MXCSR on x86_64, FPCR on aarch64); otherwise every frame goes through R.", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:85:/// - `qualified`: the caller and worker floating-point environments qualify
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:86:///   (MXCSR on x86_64, FPCR on aarch64); otherwise every frame goes through R.
```

### 259. location-grep-10

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.062823+00:00 to 2026-12-11T03:30:55.083290+00:00
- output: `evidence/location-grep-10.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Every frame through R (unqualified MXCSR).", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/nl_unit.rs:124:/// Every frame through R (unqualified MXCSR).
```

### 260. location-grep-11

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.093536+00:00 to 2026-12-11T03:30:55.112785+00:00
- output: `evidence/location-grep-11.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Every frame through R (unqualified floating-point environment).", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/nl_unit.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/nl_unit.rs:126:/// Every frame through R (unqualified floating-point environment).
```

### 261. location-grep-12

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.124640+00:00 to 2026-12-11T03:30:55.143687+00:00
- output: `evidence/location-grep-12.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// The caller's MXCSR qualified when the stage started.", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/shared.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/shared.rs:11:    /// The caller's MXCSR qualified when the stage started.
```

### 262. location-grep-13

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.153739+00:00 to 2026-12-11T03:30:55.173260+00:00
- output: `evidence/location-grep-13.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// The caller's floating-point environment (MXCSR on x86_64, FPCR on", "-e", "    /// aarch64) qualified when the stage started.", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/shared.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/shared.rs:11:    /// The caller's floating-point environment (MXCSR on x86_64, FPCR on
7630d0d:soneflow/src/zwtv/batch_checked/shared.rs:12:    /// aarch64) qualified when the stage started.
```

### 263. location-grep-14

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.183261+00:00 to 2026-12-11T03:30:55.203262+00:00
- output: `evidence/location-grep-14.txt`

```json
["git", "grep", "-n", "-F", "-e", "//! thread. The previous MXCSR is restored on drop.", "6791b5d", "--", "soneflow/src/zwtv/stream/denormal.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/stream/denormal.rs:3://! thread. The previous MXCSR is restored on drop.
```

### 264. location-grep-15

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.213263+00:00 to 2026-12-11T03:30:55.232262+00:00
- output: `evidence/location-grep-15.txt`

```json
["git", "grep", "-n", "-F", "-e", "//! thread. The previous environment is restored on drop: MXCSR on x86_64,", "-e", "//! FPCR and FPSR on aarch64.", "7630d0d", "--", "soneflow/src/zwtv/stream/denormal.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/stream/denormal.rs:3://! thread. The previous environment is restored on drop: MXCSR on x86_64,
7630d0d:soneflow/src/zwtv/stream/denormal.rs:4://! FPCR and FPSR on aarch64.
```

### 265. location-grep-16

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.243261+00:00 to 2026-12-11T03:30:55.262264+00:00
- output: `evidence/location-grep-16.txt`

```json
["git", "grep", "-n", "-F", "-e", "- The AVX2 kernel and its dispatch call sites are all inside `#[cfg(target_arch = \"x86_64\")]`; `avx2_available()` returns `false` at compile time on non-x86_64. On aarch64 (Apple M) the whole AVX module is excluded from compilation; the NEON kernel is compiled under `#[cfg(target_arch = \"aarch64\")]` and dispatched automatically once NEON is detected at run time (`neon_available()`).", "6791b5d", "--", "docs/ROADMAP.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/ROADMAP.md:65:- The AVX2 kernel and its dispatch call sites are all inside `#[cfg(target_arch = "x86_64")]`; `avx2_available()` returns `false` at compile time on non-x86_64. On aarch64 (Apple M) the whole AVX module is excluded from compilation; the NEON kernel is compiled under `#[cfg(target_arch = "aarch64")]` and dispatched automatically once NEON is detected at run time (`neon_available()`).
```

### 266. location-grep-17

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.272260+00:00 to 2026-12-11T03:30:55.293261+00:00
- output: `evidence/location-grep-17.txt`

```json
["git", "grep", "-n", "-F", "-e", "- The AVX2 kernel is compiled only under `#[cfg(target_arch = \"x86_64\")]`; the dispatch call sites are shared by x86_64 and aarch64: the automatic choice is `use_simd()` in `soneflow/src/simd/mod.rs` (`use_avx2()` on x86_64, `use_neon()` on aarch64, `false` on other architectures), and each stage calls, under `#[cfg(any(target_arch = \"x86_64\", target_arch = \"aarch64\"))]`, a kernel alias selected by `cfg`: the batch filter bank (`zwtv/batch_checked/levels.rs`) uses `simd_kernel`, the batch nonlinear decay (`zwtv/batch_checked/nonlinear.rs`) uses `simd_nonlinear` (on x86_64 a wrapper in that file around `avx2::nonlinear`, on aarch64 an alias of `neon::nonlinear`), and the single-stage entry points (`third_octave_levels/mod.rs`, `nonlinear_decay/mod.rs`) use `third_octave_levels_simd` and `nl_loudness_simd`; the stream reads `use_simd()` when it is created (`zwtv/stream/mod.rs`), and `stream/tol_stage.rs` and `stream/nl_stage.rs` then use the group types (`TolGroupState`, `NlGroupState`) that those two modules export from `simd_kernel`. `avx2_available()` returns `false` at compile time on non-x86_64. On aarch64 (Apple M) the whole AVX module is excluded from compilation; the NEON kernel is compiled under `#[cfg(target_arch = \"aarch64\")]` and dispatched automatically once NEON is detected at run time (`neon_available()`).", "7630d0d", "--", "docs/ROADMAP.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/ROADMAP.md:65:- The AVX2 kernel is compiled only under `#[cfg(target_arch = "x86_64")]`; the dispatch call sites are shared by x86_64 and aarch64: the automatic choice is `use_simd()` in `soneflow/src/simd/mod.rs` (`use_avx2()` on x86_64, `use_neon()` on aarch64, `false` on other architectures), and each stage calls, under `#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]`, a kernel alias selected by `cfg`: the batch filter bank (`zwtv/batch_checked/levels.rs`) uses `simd_kernel`, the batch nonlinear decay (`zwtv/batch_checked/nonlinear.rs`) uses `simd_nonlinear` (on x86_64 a wrapper in that file around `avx2::nonlinear`, on aarch64 an alias of `neon::nonlinear`), and the single-stage entry points (`third_octave_levels/mod.rs`, `nonlinear_decay/mod.rs`) use `third_octave_levels_simd` and `nl_loudness_simd`; the stream reads `use_simd()` when it is created (`zwtv/stream/mod.rs`), and `stream/tol_stage.rs` and `stream/nl_stage.rs` then use the group types (`TolGroupState`, `NlGroupState`) that those two modules export from `simd_kernel`. `avx2_available()` returns `false` at compile time on non-x86_64. On aarch64 (Apple M) the whole AVX module is excluded from compilation; the NEON kernel is compiled under `#[cfg(target_arch = "aarch64")]` and dispatched automatically once NEON is detected at run time (`neon_available()`).
```

### 267. location-grep-18

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.303261+00:00 to 2026-12-11T03:30:55.322262+00:00
- output: `evidence/location-grep-18.txt`

```json
["git", "grep", "-n", "-F", "-e", "- AVX2 kernel 與 dispatch 呼叫點都在 `#[cfg(target_arch = \"x86_64\")]` 之內；`avx2_available()` 在非 x86_64 編譯期回 `false`。aarch64（Apple M）上整個 AVX 模組不參與編譯；NEON kernel 在 `#[cfg(target_arch = \"aarch64\")]` 下編譯，執行期偵測到 NEON（`neon_available()`）後自動分派。", "6791b5d", "--", "docs/ROADMAP.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/ROADMAP.zh-TW.md:65:- AVX2 kernel 與 dispatch 呼叫點都在 `#[cfg(target_arch = "x86_64")]` 之內；`avx2_available()` 在非 x86_64 編譯期回 `false`。aarch64（Apple M）上整個 AVX 模組不參與編譯；NEON kernel 在 `#[cfg(target_arch = "aarch64")]` 下編譯，執行期偵測到 NEON（`neon_available()`）後自動分派。
```

### 268. location-grep-19

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.332261+00:00 to 2026-12-11T03:30:55.352817+00:00
- output: `evidence/location-grep-19.txt`

```json
["git", "grep", "-n", "-F", "-e", "- AVX2 kernel 只在 `#[cfg(target_arch = \"x86_64\")]` 下編譯；分派的呼叫點則是 x86_64 與 aarch64 共用：自動選擇由 `soneflow/src/simd/mod.rs` 的 `use_simd()` 決定（x86_64 上是 `use_avx2()`，aarch64 上是 `use_neon()`，其他架構是 `false`），各階段在 `#[cfg(any(target_arch = \"x86_64\", target_arch = \"aarch64\"))]` 下呼叫以 `cfg` 選定的 kernel 別名：批次的濾波器組（`zwtv/batch_checked/levels.rs`）用 `simd_kernel`，批次的非線性衰減（`zwtv/batch_checked/nonlinear.rs`）用 `simd_nonlinear`（x86_64 上是同檔包住 `avx2::nonlinear` 的函式，aarch64 上是 `neon::nonlinear` 的別名），單一階段的入口（`third_octave_levels/mod.rs`、`nonlinear_decay/mod.rs`）用 `third_octave_levels_simd`、`nl_loudness_simd`；串流在建立時讀 `use_simd()`（`zwtv/stream/mod.rs`），再由 `stream/tol_stage.rs`、`stream/nl_stage.rs` 使用這兩個模組經 `simd_kernel` 匯出的群組型別（`TolGroupState`、`NlGroupState`）。`avx2_available()` 在非 x86_64 編譯期回 `false`。aarch64（Apple M）上整個 AVX 模組不參與編譯；NEON kernel 在 `#[cfg(target_arch = \"aarch64\")]` 下編譯，執行期偵測到 NEON（`neon_available()`）後自動分派。", "7630d0d", "--", "docs/ROADMAP.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/ROADMAP.zh-TW.md:65:- AVX2 kernel 只在 `#[cfg(target_arch = "x86_64")]` 下編譯；分派的呼叫點則是 x86_64 與 aarch64 共用：自動選擇由 `soneflow/src/simd/mod.rs` 的 `use_simd()` 決定（x86_64 上是 `use_avx2()`，aarch64 上是 `use_neon()`，其他架構是 `false`），各階段在 `#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]` 下呼叫以 `cfg` 選定的 kernel 別名：批次的濾波器組（`zwtv/batch_checked/levels.rs`）用 `simd_kernel`，批次的非線性衰減（`zwtv/batch_checked/nonlinear.rs`）用 `simd_nonlinear`（x86_64 上是同檔包住 `avx2::nonlinear` 的函式，aarch64 上是 `neon::nonlinear` 的別名），單一階段的入口（`third_octave_levels/mod.rs`、`nonlinear_decay/mod.rs`）用 `third_octave_levels_simd`、`nl_loudness_simd`；串流在建立時讀 `use_simd()`（`zwtv/stream/mod.rs`），再由 `stream/tol_stage.rs`、`stream/nl_stage.rs` 使用這兩個模組經 `simd_kernel` 匯出的群組型別（`TolGroupState`、`NlGroupState`）。`avx2_available()` 在非 x86_64 編譯期回 `false`。aarch64（Apple M）上整個 AVX 模組不參與編譯；NEON kernel 在 `#[cfg(target_arch = "aarch64")]` 下編譯，執行期偵測到 NEON（`neon_available()`）後自動分派。
```

### 269. location-grep-20

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.361815+00:00 to 2026-12-11T03:30:55.381819+00:00
- output: `evidence/location-grep-20.txt`

```json
["git", "grep", "-n", "-F", "-e", "| AVX2, NEON and scalar kernels give the same result; `simd::set_force_scalar` overrides the runtime detection; the automatic dispatch is the CPU's SIMD backend: AVX2 on x86_64, NEON on aarch64. | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`, `soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`, `soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`, `soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |", "6791b5d", "--", "docs/BEHAVIOUR-CONTRACTS.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/BEHAVIOUR-CONTRACTS.md:46:| AVX2, NEON and scalar kernels give the same result; `simd::set_force_scalar` overrides the runtime detection; the automatic dispatch is the CPU's SIMD backend: AVX2 on x86_64, NEON on aarch64. | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`, `soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`, `soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`, `soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |
```

### 270. location-grep-21

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.391819+00:00 to 2026-12-11T03:30:55.411815+00:00
- output: `evidence/location-grep-21.txt`

```json
["git", "grep", "-n", "-F", "-e", "| AVX2, NEON and scalar kernels give the same result within the tolerances asserted by the listed tests, verified on the signals of those tests; `simd::set_force_scalar` overrides the runtime detection; the automatic dispatch is the CPU's SIMD backend: AVX2 on x86_64, NEON on aarch64. | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`, `soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`, `soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`, `soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |", "7630d0d", "--", "docs/BEHAVIOUR-CONTRACTS.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/BEHAVIOUR-CONTRACTS.md:46:| AVX2, NEON and scalar kernels give the same result within the tolerances asserted by the listed tests, verified on the signals of those tests; `simd::set_force_scalar` overrides the runtime detection; the automatic dispatch is the CPU's SIMD backend: AVX2 on x86_64, NEON on aarch64. | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`, `soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`, `soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`, `soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`, `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`, `soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`, `soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |
```

### 271. location-grep-22

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.422814+00:00 to 2026-12-11T03:30:55.442814+00:00
- output: `evidence/location-grep-22.txt`

```json
["git", "grep", "-n", "-F", "-e", "| AVX2、NEON 和純量核心結果相同；`simd::set_force_scalar` 優先於執行期偵測；自動分派到 CPU 的 SIMD 後端：x86_64 上是 AVX2，aarch64 上是 NEON。 | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`、`soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`、`soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`、`soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |", "6791b5d", "--", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md:46:| AVX2、NEON 和純量核心結果相同；`simd::set_force_scalar` 優先於執行期偵測；自動分派到 CPU 的 SIMD 後端：x86_64 上是 AVX2，aarch64 上是 NEON。 | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`、`soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`、`soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`、`soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |
```

### 272. location-grep-23

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.452814+00:00 to 2026-12-11T03:30:55.473816+00:00
- output: `evidence/location-grep-23.txt`

```json
["git", "grep", "-n", "-F", "-e", "| AVX2、NEON 和純量核心的結果在所列測試斷言的容差內相同，驗證範圍是那些測試的訊號；`simd::set_force_scalar` 優先於執行期偵測；自動分派到 CPU 的 SIMD 後端：x86_64 上是 AVX2，aarch64 上是 NEON。 | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`、`soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`、`soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`、`soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |", "7630d0d", "--", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md:46:| AVX2、NEON 和純量核心的結果在所列測試斷言的容差內相同，驗證範圍是那些測試的訊號；`simd::set_force_scalar` 優先於執行期偵測；自動分派到 CPU 的 SIMD 後端：x86_64 上是 AVX2，aarch64 上是 NEON。 | `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_detected_simd_backend`、`soneflow/tests/simd_parity.rs::filter_bank_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_avx2_matches_scalar`、`soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar`、`soneflow/tests/simd_parity.rs::stream_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_parity.rs::batch_simd_matches_scalar_end_to_end`、`soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection`、`soneflow/tests/simd_dispatch.rs::neon_dispatch_follows_detection_and_force_scalar`、`soneflow/tests/stream_scalar.rs::forced_scalar_stream_matches_scalar_zerostate_reference` |
```

### 273. location-grep-24

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.483817+00:00 to 2026-12-11T03:30:55.503818+00:00
- output: `evidence/location-grep-24.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Uses integer operations only (zero FP comparisons, zero MXCSR flag effects).", "6791b5d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/numeric_guard.rs:348:/// Uses integer operations only (zero FP comparisons, zero MXCSR flag effects).
```

### 274. location-grep-25

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.513817+00:00 to 2026-12-11T03:30:55.532818+00:00
- output: `evidence/location-grep-25.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Uses integer operations only (zero FP comparisons, no effect on the", "-e", "/// floating-point status flags: MXCSR on x86_64, FPSR on aarch64).", "7630d0d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/numeric_guard.rs:353:/// Uses integer operations only (zero FP comparisons, no effect on the
7630d0d:soneflow/src/numeric_guard.rs:354:/// floating-point status flags: MXCSR on x86_64, FPSR on aarch64).
```

### 275. location-grep-26

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.542815+00:00 to 2026-12-11T03:30:55.562630+00:00
- output: `evidence/location-grep-26.txt`

```json
["git", "grep", "-n", "-F", "-e", "| `push` and `flush` leave the caller's MXCSR as they found it. | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |", "6791b5d", "--", "docs/BEHAVIOUR-CONTRACTS.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/BEHAVIOUR-CONTRACTS.md:38:| `push` and `flush` leave the caller's MXCSR as they found it. | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |
```

### 276. location-grep-27

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.572629+00:00 to 2026-12-11T03:30:55.591634+00:00
- output: `evidence/location-grep-27.txt`

```json
["git", "grep", "-n", "-F", "-e", "| On x86-64, `push` and `flush` leave the caller's MXCSR as they found it. | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |", "7630d0d", "--", "docs/BEHAVIOUR-CONTRACTS.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/BEHAVIOUR-CONTRACTS.md:38:| On x86-64, `push` and `flush` leave the caller's MXCSR as they found it. | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |
```

### 277. location-grep-28

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.601634+00:00 to 2026-12-11T03:30:55.620632+00:00
- output: `evidence/location-grep-28.txt`

```json
["git", "grep", "-n", "-F", "-e", "| `push` 和 `flush` 結束時，呼叫端的 MXCSR 維持原樣。 | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |", "6791b5d", "--", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md:38:| `push` 和 `flush` 結束時，呼叫端的 MXCSR 維持原樣。 | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |
```

### 278. location-grep-29

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.630634+00:00 to 2026-12-11T03:30:55.649630+00:00
- output: `evidence/location-grep-29.txt`

```json
["git", "grep", "-n", "-F", "-e", "| 在 x86-64 上，`push` 和 `flush` 結束時，呼叫端的 MXCSR 維持原樣。 | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |", "7630d0d", "--", "docs/BEHAVIOUR-CONTRACTS.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/BEHAVIOUR-CONTRACTS.zh-TW.md:38:| 在 x86-64 上，`push` 和 `flush` 結束時，呼叫端的 MXCSR 維持原樣。 | `soneflow/tests/stream_contract.rs::push_and_flush_restore_mxcsr` |
```

### 279. location-grep-30

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.659629+00:00 to 2026-12-11T03:30:55.679630+00:00
- output: `evidence/location-grep-30.txt`

```json
["git", "grep", "-n", "-F", "-e", "- [ ] Remember that macOS has no frozen hash values (its system libm differs from glibc): there `hash_gate` and the Python N-hash checks print and assert nothing, so a green macOS job is not a bit-for-bit gate. The Python N hashes for Linux aarch64 are frozen only from a dump on that runner (`cargo test --test py_contract_dump -- --ignored --nocapture`), never typed in.", "6791b5d", "--", "docs/RELEASE-CHECKLIST.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/RELEASE-CHECKLIST.md:16:- [ ] Remember that macOS has no frozen hash values (its system libm differs from glibc): there `hash_gate` and the Python N-hash checks print and assert nothing, so a green macOS job is not a bit-for-bit gate. The Python N hashes for Linux aarch64 are frozen only from a dump on that runner (`cargo test --test py_contract_dump -- --ignored --nocapture`), never typed in.
```

### 280. location-grep-31

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.689629+00:00 to 2026-12-11T03:30:55.709630+00:00
- output: `evidence/location-grep-31.txt`

```json
["git", "grep", "-n", "-F", "-e", "- [ ] Remember that macOS has no frozen hash values (its system libm differs from glibc): there `hash_gate` and the Python N-hash checks print and assert nothing, so a green macOS job is not a bit-for-bit gate. The Python N hashes for Linux aarch64 are frozen only from a dump on that runner (`cargo test --test py_contract_dump -- --ignored --nocapture`), never typed in. That dump prints two sets in one run, `[auto]` (the backend the automatic dispatch picks, which is the one Python runs) and `[scalar]` (the scalar backend forced); when refreezing the Python constants, take the `[auto]` set.", "7630d0d", "--", "docs/RELEASE-CHECKLIST.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/RELEASE-CHECKLIST.md:16:- [ ] Remember that macOS has no frozen hash values (its system libm differs from glibc): there `hash_gate` and the Python N-hash checks print and assert nothing, so a green macOS job is not a bit-for-bit gate. The Python N hashes for Linux aarch64 are frozen only from a dump on that runner (`cargo test --test py_contract_dump -- --ignored --nocapture`), never typed in. That dump prints two sets in one run, `[auto]` (the backend the automatic dispatch picks, which is the one Python runs) and `[scalar]` (the scalar backend forced); when refreezing the Python constants, take the `[auto]` set.
```

### 281. location-grep-32

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.719632+00:00 to 2026-12-11T03:30:55.740631+00:00
- output: `evidence/location-grep-32.txt`

```json
["git", "grep", "-n", "-F", "-e", "- [ ] 記得 macOS 沒有凍結的雜湊值（系統的 libm 與 glibc 不同）：`hash_gate` 與 Python 的 N 雜湊檢查在那裡只印出、不斷言，所以 macOS 的 job 是綠的不代表有逐位元的閘門。Linux aarch64 的 Python N 雜湊只從那個 runner 上的實際 dump 凍結（`cargo test --test py_contract_dump -- --ignored --nocapture`），不手填。", "6791b5d", "--", "docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:docs/RELEASE-CHECKLIST.zh-TW.md:16:- [ ] 記得 macOS 沒有凍結的雜湊值（系統的 libm 與 glibc 不同）：`hash_gate` 與 Python 的 N 雜湊檢查在那裡只印出、不斷言，所以 macOS 的 job 是綠的不代表有逐位元的閘門。Linux aarch64 的 Python N 雜湊只從那個 runner 上的實際 dump 凍結（`cargo test --test py_contract_dump -- --ignored --nocapture`），不手填。
```

### 282. location-grep-33

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.750631+00:00 to 2026-12-11T03:30:55.769631+00:00
- output: `evidence/location-grep-33.txt`

```json
["git", "grep", "-n", "-F", "-e", "- [ ] 記得 macOS 沒有凍結的雜湊值（系統的 libm 與 glibc 不同）：`hash_gate` 與 Python 的 N 雜湊檢查在那裡只印出、不斷言，所以 macOS 的 job 是綠的不代表有逐位元的閘門。Linux aarch64 的 Python N 雜湊只從那個 runner 上的實際 dump 凍結（`cargo test --test py_contract_dump -- --ignored --nocapture`），不手填。那個 dump 一次印出兩組：`[auto]`（自動分派選到的後端，也就是 Python 實際跑的那一個）與 `[scalar]`（強制 scalar）；重新凍結 Python 的常數時取 `[auto]` 那一組。", "7630d0d", "--", "docs/RELEASE-CHECKLIST.zh-TW.md"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:docs/RELEASE-CHECKLIST.zh-TW.md:16:- [ ] 記得 macOS 沒有凍結的雜湊值（系統的 libm 與 glibc 不同）：`hash_gate` 與 Python 的 N 雜湊檢查在那裡只印出、不斷言，所以 macOS 的 job 是綠的不代表有逐位元的閘門。Linux aarch64 的 Python N 雜湊只從那個 runner 上的實際 dump 凍結（`cargo test --test py_contract_dump -- --ignored --nocapture`），不手填。那個 dump 一次印出兩組：`[auto]`（自動分派選到的後端，也就是 Python 實際跑的那一個）與 `[scalar]`（強制 scalar）；重新凍結 Python 的常數時取 `[auto]` 那一組。
```

### 283. location-grep-34

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.780187+00:00 to 2026-12-11T03:30:55.801189+00:00
- output: `evidence/location-grep-34.txt`

```json
["git", "grep", "-n", "-F", "-e", "      # The Python contract hashes for linux on x86_64 and aarch64", "-e", "      # (soneflow-py/tests/test_smoke.py, test_sharpness.py) are frozen from a", "-e", "      # dump on these runners: print them here, from the Rust side, so a", "-e", "      # refreeze starts from an actual dump.", "6791b5d", "--", ".github/workflows/ci.yml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:.github/workflows/ci.yml:117:      # The Python contract hashes for linux on x86_64 and aarch64
6791b5d:.github/workflows/ci.yml:118:      # (soneflow-py/tests/test_smoke.py, test_sharpness.py) are frozen from a
6791b5d:.github/workflows/ci.yml:119:      # dump on these runners: print them here, from the Rust side, so a
6791b5d:.github/workflows/ci.yml:120:      # refreeze starts from an actual dump.
```

### 284. location-grep-35

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.811226+00:00 to 2026-12-11T03:30:55.830750+00:00
- output: `evidence/location-grep-35.txt`

```json
["git", "grep", "-n", "-F", "-e", "      # The Python contract hashes for linux on x86_64 and aarch64", "-e", "      # (soneflow-py/tests/test_smoke.py, test_sharpness.py) are frozen from a", "-e", "      # dump on these runners: print them here, from the Rust side, so a", "-e", "      # refreeze starts from an actual dump. The dump prints an [auto] and a", "-e", "      # [scalar] set; the Python constants are frozen from the [auto] set.", "7630d0d", "--", ".github/workflows/ci.yml"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:.github/workflows/ci.yml:117:      # The Python contract hashes for linux on x86_64 and aarch64
7630d0d:.github/workflows/ci.yml:118:      # (soneflow-py/tests/test_smoke.py, test_sharpness.py) are frozen from a
7630d0d:.github/workflows/ci.yml:119:      # dump on these runners: print them here, from the Rust side, so a
7630d0d:.github/workflows/ci.yml:120:      # refreeze starts from an actual dump. The dump prints an [auto] and a
7630d0d:.github/workflows/ci.yml:121:      # [scalar] set; the Python constants are frozen from the [auto] set.
```

### 285. location-grep-36

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.840745+00:00 to 2026-12-11T03:30:55.859745+00:00
- output: `evidence/location-grep-36.txt`

```json
["git", "grep", "-n", "-F", "-e", "#[ignore = \"manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)\"]", "6791b5d", "--", "soneflow/tests/py_contract_dump.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/tests/py_contract_dump.rs:120:#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)"]
```

### 286. location-grep-37

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.869745+00:00 to 2026-12-11T03:30:55.888746+00:00
- output: `evidence/location-grep-37.txt`

```json
["git", "grep", "-n", "-F", "-e", "#[ignore = \"manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)\"]", "7630d0d", "--", "soneflow/tests/py_contract_dump.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/tests/py_contract_dump.rs:120:#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)"]
```

### 287. location-grep-38

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.898747+00:00 to 2026-12-11T03:30:55.918747+00:00
- output: `evidence/location-grep-38.txt`

```json
["git", "grep", "-n", "-F", "-e", "                assert_eq!(c.nl_simd_qualified, 5, \"avx2 NL 5 groups\");", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/tests.rs:1200:                assert_eq!(c.nl_simd_qualified, 5, "avx2 NL 5 groups");
```

### 288. location-grep-39

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.928746+00:00 to 2026-12-11T03:30:55.948747+00:00
- output: `evidence/location-grep-39.txt`

```json
["git", "grep", "-n", "-F", "-e", "                assert_eq!(c.nl_simd_qualified, 5, \"simd NL 5 groups\");", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/tests.rs:1200:                assert_eq!(c.nl_simd_qualified, 5, "simd NL 5 groups");
```

### 289. location-grep-40

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.958764+00:00 to 2026-12-11T03:30:55.978345+00:00
- output: `evidence/location-grep-40.txt`

```json
["git", "grep", "-n", "-F", "-e", "                assert_eq!(c.nl_scalar_qualified, 1, \"avx2 NL scalar tail band 20\");", "6791b5d", "--", "soneflow/src/zwtv/batch_checked/tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/batch_checked/tests.rs:1203:                assert_eq!(c.nl_scalar_qualified, 1, "avx2 NL scalar tail band 20");
```

### 290. location-grep-41

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:55.988343+00:00 to 2026-12-11T03:30:56.008891+00:00
- output: `evidence/location-grep-41.txt`

```json
["git", "grep", "-n", "-F", "-e", "                assert_eq!(c.nl_scalar_qualified, 1, \"simd NL scalar tail band 20\");", "7630d0d", "--", "soneflow/src/zwtv/batch_checked/tests.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/batch_checked/tests.rs:1203:                assert_eq!(c.nl_scalar_qualified, 1, "simd NL scalar tail band 20");
```

### 291. location-grep-42

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.018894+00:00 to 2026-12-11T03:30:56.038892+00:00
- output: `evidence/location-grep-42.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Exact all-lane success test; failures still use the caller's detailed scan.", "-e", "/// `upper` is one of the fixed positive finite product bounds (never -0).", "-e", "/// Integer operations preserve negative subnormals under DAZ and MXCSR flags.", "6791b5d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/numeric_guard.rs:38:/// Exact all-lane success test; failures still use the caller's detailed scan.
6791b5d:soneflow/src/numeric_guard.rs:39:/// `upper` is one of the fixed positive finite product bounds (never -0).
6791b5d:soneflow/src/numeric_guard.rs:40:/// Integer operations preserve negative subnormals under DAZ and MXCSR flags.
```

### 292. location-grep-43

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.048890+00:00 to 2026-12-11T03:30:56.069495+00:00
- output: `evidence/location-grep-43.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// Exact all-lane success test; failures still use the caller's detailed scan.", "-e", "/// `upper` is one of the fixed positive finite product bounds (never -0); the", "-e", "/// function does not assert this.", "-e", "/// Integer operations preserve negative subnormals under DAZ and MXCSR flags.", "7630d0d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/numeric_guard.rs:38:/// Exact all-lane success test; failures still use the caller's detailed scan.
7630d0d:soneflow/src/numeric_guard.rs:39:/// `upper` is one of the fixed positive finite product bounds (never -0); the
7630d0d:soneflow/src/numeric_guard.rs:40:/// function does not assert this.
7630d0d:soneflow/src/numeric_guard.rs:41:/// Integer operations preserve negative subnormals under DAZ and MXCSR flags.
```

### 293. location-grep-44

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.079495+00:00 to 2026-12-11T03:30:56.102495+00:00
- output: `evidence/location-grep-44.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// aarch64 form of [`lanes_valid`]: lanes 0 and 1 in `lo`, lanes 2 and 3 in", "-e", "/// `hi`; the same exact all-lane success test. It reads the raw bits with", "-e", "/// integer operations only (no floating-point compare), so FPSR is neither", "-e", "/// read nor written and FZ cannot hide a negative subnormal.", "-e", "///", "-e", "/// # Safety", "6791b5d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/numeric_guard.rs:333:/// Must NOT declare `preserves_flags`: Rust treats MXCSR exception flags as flags.
6791b5d:soneflow/src/numeric_guard.rs:347:/// Branchless D2 non-finiteness accumulator word: bit 63 is set iff `value` is NaN or ±Inf.
6791b5d:soneflow/src/numeric_guard.rs:348:/// Uses integer operations only (zero FP comparisons, zero MXCSR flag effects).
6791b5d:soneflow/src/numeric_guard.rs:370:/// The aarch64 floating-point control register (rounding mode, FZ, traps).
6791b5d:soneflow/src/numeric_guard.rs:383:/// Write FPCR. Callers write back a value read on this thread, or that value
6791b5d:soneflow/src/numeric_guard.rs:384:/// with FZ set.
6791b5d:soneflow/src/numeric_guard.rs:395:/// The aarch64 floating-point status register (cumulative exception flags).
6791b5d:soneflow/src/numeric_guard.rs:408:/// Restore FPSR to a value read on this thread. Must NOT declare
6791b5d:soneflow/src/numeric_guard.rs:409:/// `preserves_flags`: Rust counts FPSR among the flags on aarch64.
6791b5d:soneflow/src/numeric_guard.rs:582:    /// FPCR RMode (bits 22-23) is read, never written: 0 is round-to-nearest.
6791b5d:soneflow/src/numeric_guard.rs:624:    /// T1: the aarch64 qualification predicate. Qualified iff no bit of
6791b5d:soneflow/src/numeric_guard.rs:625:    /// `0x02C0_9F07` is set; FZ never disqualifies.
```

### 294. location-grep-45

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.116496+00:00 to 2026-12-11T03:30:56.141494+00:00
- output: `evidence/location-grep-45.txt`

```json
["git", "grep", "-n", "-F", "-e", "/// aarch64 form of [`lanes_valid`]: lanes 0 and 1 in `lo`, lanes 2 and 3 in", "-e", "/// `hi`; the same exact all-lane success test. It reads the raw bits with", "-e", "/// integer operations only (no floating-point compare), so FPSR is neither", "-e", "/// read nor written and FZ cannot hide a negative subnormal.", "-e", "///", "-e", "/// `upper` must be positive and finite. Every caller in the product code", "-e", "/// passes one of the fixed positive finite product bounds, which meets this;", "-e", "/// the function does not assert it.", "-e", "///", "-e", "/// # Safety", "7630d0d", "--", "soneflow/src/numeric_guard.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/numeric_guard.rs:352:/// Branchless D2 non-finiteness accumulator word: bit 63 is set iff `value` is NaN or ±Inf.
7630d0d:soneflow/src/numeric_guard.rs:353:/// Uses integer operations only (zero FP comparisons, no effect on the
7630d0d:soneflow/src/numeric_guard.rs:354:/// floating-point status flags: MXCSR on x86_64, FPSR on aarch64).
7630d0d:soneflow/src/numeric_guard.rs:376:/// The aarch64 floating-point control register (rounding mode, FZ, traps).
7630d0d:soneflow/src/numeric_guard.rs:389:/// Write FPCR. Callers write back a value read on this thread, or that value
7630d0d:soneflow/src/numeric_guard.rs:390:/// with FZ set.
7630d0d:soneflow/src/numeric_guard.rs:401:/// The aarch64 floating-point status register (cumulative exception flags).
7630d0d:soneflow/src/numeric_guard.rs:414:/// Restore FPSR to a value read on this thread. Must NOT declare
7630d0d:soneflow/src/numeric_guard.rs:415:/// `preserves_flags`: Rust counts FPSR among the flags on aarch64.
7630d0d:soneflow/src/numeric_guard.rs:588:    /// FPCR RMode (bits 22-23) is read, never written: 0 is round-to-nearest.
7630d0d:soneflow/src/numeric_guard.rs:630:    /// T1: the aarch64 qualification predicate. Qualified iff no bit of
7630d0d:soneflow/src/numeric_guard.rs:631:    /// `0x02C0_9F07` is set; FZ never disqualifies.
```

### 295. location-grep-46

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.156499+00:00 to 2026-12-11T03:30:56.175499+00:00
- output: `evidence/location-grep-46.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// `numeric_guard::lanes_valid` on the four lanes: the exact all-lane", "-e", "    /// success test on the raw bits, integer operations only.", "6791b5d", "--", "soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
6791b5d:soneflow/src/zwtv/third_octave_levels/neon.rs:155:    /// `numeric_guard::lanes_valid` on the four lanes: the exact all-lane
6791b5d:soneflow/src/zwtv/third_octave_levels/neon.rs:156:    /// success test on the raw bits, integer operations only.
```

### 296. location-grep-47

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:30:56.189496+00:00 to 2026-12-11T03:30:56.209497+00:00
- output: `evidence/location-grep-47.txt`

```json
["git", "grep", "-n", "-F", "-e", "    /// `numeric_guard::lanes_valid` on the four lanes: the exact all-lane", "-e", "    /// success test on the raw bits, integer operations only. `upper` must be", "-e", "    /// positive and finite; every caller in the product code passes one of", "-e", "    /// the fixed positive finite product bounds, and the function does not", "-e", "    /// assert this.", "7630d0d", "--", "soneflow/src/zwtv/third_octave_levels/neon.rs"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:155:    /// `numeric_guard::lanes_valid` on the four lanes: the exact all-lane
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:156:    /// success test on the raw bits, integer operations only. `upper` must be
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:157:    /// positive and finite; every caller in the product code passes one of
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:158:    /// the fixed positive finite product bounds, and the function does not
7630d0d:soneflow/src/zwtv/third_octave_levels/neon.rs:159:    /// assert this.
```

### 297. integration-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:29:34.707809+00:00 to 2026-12-11T03:33:05.796717+00:00
- output: `evidence/integration-default.txt`

```json
["cargo", "test", "--offline", "--test", "api_errors", "--test", "fp_environment", "--test", "l4_batch_fault", "--test", "nl_zero_init", "--test", "output_grid", "--test", "py_contract_dump", "--test", "sharpness", "--test", "simd_dispatch", "--test", "stream_alloc", "--test", "stream_fault_rt", "--test", "stream_no_rayon", "--test", "stream_sharpness"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
running 1 test
test stream_does_not_initialize_rayon_pool ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.37s

     Running tests\stream_sharpness.rs (<WORK_DIR>\tc\debug\deps\stream_sharpness-0b6c2c452647ec74.exe)

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.77s

```

### 298. integration-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:33:05.797717+00:00 to 2026-12-11T03:34:54.572288+00:00
- output: `evidence/integration-internals.txt`

```json
["cargo", "test", "--offline", "--features", "internals", "--test", "core_characterization", "--test", "determinism", "--test", "low_freq_correction", "--test", "main_loudness_rounding", "--test", "simd_parity", "--test", "stream_contract", "--test", "stream_scalar", "--test", "zup_eps"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.38s

     Running tests\zup_eps.rs (<WORK_DIR>\tc\debug\deps\zup_eps-0e5731c95f97bc9c.exe)

running 3 tests
test flat_core_has_analytic_area_including_frozen_edge_extension ... ok
test independent_fraction_intervals_preserve_original_one_e_minus_twelve_gate ... ok
test complete_writes_repeatability_and_three_total_apis_remain_bitwise ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

```

### 299. ffi-test

- cwd: `<WORK_DIR>\repo\soneflow-ffi`
- exit: **0**
- UTC: 2026-12-11T03:34:54.573287+00:00 to 2026-12-11T03:36:07.289489+00:00
- output: `evidence/ffi-test.txt`

```json
["cargo", "test", "--features", "test-panic", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
test batch_errors_match_rust_codes_without_output_writes ... ok
test stream_matches_batch_tv_bitwise ... ok
test batch_matches_rust_bitwise_on_synthetic_signals ... ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.13s

   Doc-tests soneflow_ffi

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

### 300. tools-unittest

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:07.289489+00:00 to 2026-12-11T03:36:23.632045+00:00
- output: `evidence/tools-unittest.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "unittest", "-v", "tools/test_arch_check.py", "tools/test_redact_paths.py", "tools/test_env_guards.py", "tools/test_public_api.py", "tools/test_contract_tests.py", "tools/test_fnmetrics.py", "tools/test_module_graph.py", "tools/test_gen_tables.py", "tools/test_gen_sharpness_weights.py", "tools/test_compare_sharpness_mosqito.py", "tools/test_ci_test_lists.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Given a local-only test whose file is gone, then R5 fails. ... ok
test_r6_unlisted_tool_test_fails (tools.test_ci_test_lists.CiTestListGate.test_r6_unlisted_tool_test_fails)
Given a new tools/test_*.py in no unittest command, then R6 fails. ... ok
test_r7_unlisted_python_test_fails (tools.test_ci_test_lists.CiTestListGate.test_r7_unlisted_python_test_fails)
Given a new soneflow-py/tests/test_*.py not in pytest nor local-only, then R7 fails. ... ok
test_real_ci_yml_passes (tools.test_ci_test_lists.CiTestListGate.test_real_ci_yml_passes)
Given the repository's own ci.yml, when checked, then it passes. ... ok

----------------------------------------------------------------------
Ran 324 tests in 10.617s

OK
```

### 301. list-tests-unittest

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:23.647045+00:00 to 2026-12-11T03:36:23.913137+00:00
- output: `evidence/list-tests-unittest.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "unittest", "-v", "tools/test_list_tests.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text

----------------------------------------------------------------------
Ran 10 tests in 0.054s

OK
list <WORK_DIR>\tmp\tmp2r491tuf\list.jsonl: 1 tests
list <WORK_DIR>\tmp\tmp2r491tuf\list.jsonl: 1 tests
list <WORK_DIR>\tmp\tmp2r491tuf\list.jsonl: 1 tests
list_tests: 3 tests -> <WORK_DIR>\tmp\tmp1ft3wrvi\nested\list.jsonl
list <WORK_DIR>\tmp\tmp1ft3wrvi\nested\list.jsonl: 3 tests
list_tests: 6 tests -> <WORK_DIR>\tmp\tmpvogxdkda\lists\test.jsonl
list <WORK_DIR>\tmp\tmpvogxdkda\lists\test.jsonl: 6 tests
```

### 302. doc_pairs

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:23.927135+00:00 to 2026-12-11T03:36:24.010136+00:00
- output: `evidence/doc_pairs.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/doc_pairs.py", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
ok
```

### 303. ci_test_lists

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:24.024136+00:00 to 2026-12-11T03:36:24.165137+00:00
- output: `evidence/ci_test_lists.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/ci_test_lists.py", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
ci_test_lists: ok
  test/hash-gate: 1
  test/integration: 12
  test/internals: 8
  test/annexb_validator: 1
  coverage-aarch64 coverage: 22
  arch coverage: 22
  local-only rust: 6
  tools unittest: 12
  py pytest: 4, local-only: 1
```

### 304. gen_tables

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:24.184137+00:00 to 2026-12-11T03:36:25.402431+00:00
- output: `evidence/gen_tables.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/gen_tables.py", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
compared=601 unequal=0 max_relative_error=0 max_ulp_difference=0
table up to date: <WORK_DIR>\repo\soneflow\src\tables_noct.rs
```

### 305. gen_sharpness_weights

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:36:25.420431+00:00 to 2026-12-11T03:36:25.509447+00:00
- output: `evidence/gen_sharpness_weights.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/gen_sharpness_weights.py", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
compared=240 unequal=0 max_relative_error=0
table up to date: <WORK_DIR>\repo\soneflow\src\tables_sharpness.rs
```

### 306. public-api-doc

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:36:25.528449+00:00 to 2026-12-11T03:38:03.920350+00:00
- output: `evidence/public-api-doc.txt`

```json
["cargo", "doc", "--no-deps", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tdoc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling unicode-ident v1.0.24
   Compiling crossbeam-epoch v0.9.20
   Compiling crossbeam-deque v0.8.7
   Compiling rayon-core v1.13.0
   Compiling thiserror v1.0.69
    Checking either v1.16.0
   Compiling syn v2.0.119
    Checking rayon v1.12.0
   Compiling thiserror-impl v1.0.69
 Documenting soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1m 38s
   Generated <WORK_DIR>\tdoc\doc\soneflow\index.html
```

### 307. public-api-check

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:38:03.921350+00:00 to 2026-12-11T03:38:04.121882+00:00
- output: `evidence/public-api-check.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/public_api.py", "--doc-dir", "<WORK_DIR>\\tdoc\\doc\\soneflow", "--check"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
public_api: ok (299 lines)
```

### 308. tool-cbindgen

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:38:04.136431+00:00 to 2026-12-11T03:38:04.145439+00:00
- output: `evidence/tool-cbindgen.txt`

```json
["cbindgen", "--version"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
cbindgen 0.29.4
```

### 309. blob-cbindgen.toml

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- output: `tmp/cbindgen.toml`

```json
["git", "cat-file", "blob", "7630d0d:soneflow-ffi/cbindgen.toml"]
```

```text
Raw bytes redirected by subprocess; sha256=c3d7c2233a6456ba9f47e61aff2b1e545d5a50d3e9f1cebf56df6ad2c2f10cbb
```

### 310. blob-reference.h

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- output: `tmp/reference.h`

```json
["git", "cat-file", "blob", "7630d0d:soneflow-ffi/include/soneflow.h"]
```

```text
Raw bytes redirected by subprocess; sha256=6e3bcc01672e8afa6ddc188e5f1d194e91fc40e2b0d352d2466ad9b3154349d5
```

### 311. cbindgen-regenerate

- cwd: `<WORK_DIR>\repo\soneflow-ffi`
- exit: **0**
- UTC: 2026-12-11T03:38:04.236441+00:00 to 2026-12-11T03:38:04.454687+00:00
- output: `evidence/cbindgen-regenerate.txt`

```json
["cbindgen", "--config", "<WORK_DIR>\\tmp\\cbindgen.toml", "--crate", "soneflow-ffi", "--output", "<WORK_DIR>\\tmp\\regenerated.h"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
WARN: Skip soneflow-ffi::_ - (not `pub`).
```

### 312. cbindgen-compare

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:38:04.469446+00:00 to 2026-12-11T03:38:04.549002+00:00
- output: `evidence/cbindgen-compare.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-c", "import pathlib,hashlib; a=pathlib.Path(\"../tmp/reference.h\").read_bytes(); b=pathlib.Path(\"../tmp/regenerated.h\").read_bytes(); print(\"reference\",hashlib.sha256(a).hexdigest()); print(\"regenerated\",hashlib.sha256(b).hexdigest()); print(\"identical\",a==b); assert a==b"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
reference 6e3bcc01672e8afa6ddc188e5f1d194e91fc40e2b0d352d2466ad9b3154349d5
regenerated 6e3bcc01672e8afa6ddc188e5f1d194e91fc40e2b0d352d2466ad9b3154349d5
identical True
```

### 313. baseline-archive

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:38:04.568004+00:00 to 2026-12-11T03:38:04.634340+00:00
- output: `evidence/baseline-archive.txt`

```json
["git", "archive", "--format=tar", "-o", "<WORK_DIR>\\tmp\\base.tar", "6791b5d", "Cargo.toml", "Cargo.lock", "soneflow", "soneflow-ffi", "soneflow-py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 314. baseline-extract

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:38:04.654284+00:00 to 2026-12-11T03:38:04.752119+00:00
- output: `evidence/baseline-extract.txt`

```json
["C:\\Windows\\System32\\tar.exe", "-xf", "<WORK_DIR>\\tmp\\base.tar", "-C", "<WORK_DIR>\\base"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 315. doc-list-base-default

- cwd: `<WORK_DIR>\base\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:38:04.771137+00:00 to 2026-12-11T03:41:06.440106+00:00
- output: `evidence/doc-list-base-default.txt`

```json
["cargo", "test", "--doc", "--offline", "--", "--list"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tb", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow\src\sharpness\mod.rs - sharpness::sharpness_din_tv (line 181): test
soneflow\src\sone2phon.rs - sone2phon::sone2phon (line 7): test
soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55): test
soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29): test
soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24): test
soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310): test

29 tests, 0 benchmarks
```

### 316. doc-list-base-internals

- cwd: `<WORK_DIR>\base\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:41:06.440106+00:00 to 2026-12-11T03:41:08.600141+00:00
- output: `evidence/doc-list-base-internals.txt`

```json
["cargo", "test", "--doc", "--offline", "--features", "internals", "--", "--list"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tb", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
soneflow\src\sharpness\mod.rs - sharpness::sharpness_din_tv (line 181): test
soneflow\src\sone2phon.rs - sone2phon::sone2phon (line 7): test
soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55): test
soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29): test
soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24): test
soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514): test
soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310): test

29 tests, 0 benchmarks
```

### 317. pow-build-default

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:41:08.615144+00:00 to 2026-12-11T03:41:29.800797+00:00
- output: `evidence/pow-build-default.txt`

```json
["cargo", "build", "--release", "--offline"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tpow-default", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling quote v1.0.46
   Compiling unicode-ident v1.0.24
   Compiling crossbeam-epoch v0.9.20
   Compiling crossbeam-deque v0.8.7
   Compiling rayon-core v1.13.0
   Compiling thiserror v1.0.69
   Compiling either v1.16.0
   Compiling syn v2.0.119
   Compiling rayon v1.12.0
   Compiling thiserror-impl v1.0.69
   Compiling soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Finished `release` profile [optimized] target(s) in 21.14s
```

### 318. sysroot-default

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:41:29.816800+00:00 to 2026-12-11T03:41:29.853800+00:00
- output: `evidence/sysroot-default.txt`

```json
["rustc", "--print", "sysroot"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc
```

### 319. objdump-default-libsoneflow-3946f88eabbc8e9e

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:41:29.869800+00:00 to 2026-12-11T03:41:30.145370+00:00
- output: `evidence/objdump-default-libsoneflow-3946f88eabbc8e9e.txt`

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\lib\\rustlib\\x86_64-pc-windows-msvc\\bin\\llvm-objdump.exe", "-d", "-r", "<WORK_DIR>\\tpow-default\\release\\deps\\libsoneflow-3946f88eabbc8e9e.rlib"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tpow-default", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
     23c: 5f                           	popq	%rdi
     23d: 5e                           	popq	%rsi
     23e: 41 5c                        	popq	%r12
     240: 41 5d                        	popq	%r13
     242: 41 5e                        	popq	%r14
     244: 41 5f                        	popq	%r15
     246: c3                           	retq

Disassembly of section .text:

0000000000000000 <_RNvXsp_NtCsg1aDjJ6Ud3l_5alloc3vecINtB5_3VecjENtNtNtCs7uUmbfRqPp3_4core3ops4drop4Drop4dropCscJGTePPaD9C_8soneflow>:
       0: c3                           	retq
```

### 320. pow-build-internals

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:41:30.170370+00:00 to 2026-12-11T03:41:40.488698+00:00
- output: `evidence/pow-build-internals.txt`

```json
["cargo", "build", "--release", "--offline", "--features", "internals"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tpow-internals", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
   Compiling quote v1.0.46
   Compiling unicode-ident v1.0.24
   Compiling crossbeam-epoch v0.9.20
   Compiling crossbeam-deque v0.8.7
   Compiling rayon-core v1.13.0
   Compiling thiserror v1.0.69
   Compiling either v1.16.0
   Compiling syn v2.0.119
   Compiling rayon v1.12.0
   Compiling thiserror-impl v1.0.69
   Compiling soneflow v0.5.0 (<WORK_DIR>\repo\soneflow)
    Finished `release` profile [optimized] target(s) in 10.27s
```

### 321. sysroot-internals

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:41:40.499699+00:00 to 2026-12-11T03:41:40.534698+00:00
- output: `evidence/sysroot-internals.txt`

```json
["rustc", "--print", "sysroot"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc
```

### 322. objdump-internals-libsoneflow-387edcc17ced71c9

- cwd: `<WORK_DIR>\repo\soneflow`
- exit: **0**
- UTC: 2026-12-11T03:41:40.545699+00:00 to 2026-12-11T03:41:40.845237+00:00
- output: `evidence/objdump-internals-libsoneflow-387edcc17ced71c9.txt`

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\lib\\rustlib\\x86_64-pc-windows-msvc\\bin\\llvm-objdump.exe", "-d", "-r", "<WORK_DIR>\\tpow-internals\\release\\deps\\libsoneflow-387edcc17ced71c9.rlib"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tpow-internals", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
       d: 48 89 11                     	movq	%rdx, (%rcx)
      10: 4c 89 41 08                  	movq	%r8, 0x8(%rcx)
      14: 48 89 c8                     	movq	%rcx, %rax
      17: 48 83 c4 28                  	addq	$0x28, %rsp
      1b: c3                           	retq
      1c: 4c 8b 44 24 50               	movq	0x50(%rsp), %r8
      21: 48 8d 0d 00 00 00 00         	leaq	(%rip), %rcx            # 0x28 <_RNvYSdINtNtCscP010OFr8yD_5rayon5slice16ParallelSliceMutdE14par_chunks_mutCsi8Tvy3oTYn_8soneflow+0x28>
		0000000000000024:  IMAGE_REL_AMD64_REL32	anon.dc245543c5636eb13035ced4ed1d6cb8.22.llvm.283917107528821024
      28: ba 37 00 00 00               	movl	$0x37, %edx
      2d: e8 00 00 00 00               	callq	0x32 <_RNvYSdINtNtCscP010OFr8yD_5rayon5slice16ParallelSliceMutdE14par_chunks_mutCsi8Tvy3oTYn_8soneflow+0x32>
		000000000000002e:  IMAGE_REL_AMD64_REL32	_RNvNtCs7uUmbfRqPp3_4core9panicking9panic_fmt
      32: 0f 0b                        	ud2
```

### 323. final-head

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:42:03.526256+00:00 to 2026-12-11T03:42:03.545256+00:00
- output: `evidence/final-head.txt`

```json
["git", "rev-parse", "HEAD"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
7630d0d701446c6da8072a751f61ab2b94890299
```

### 324. final-source-index

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:42:03.546256+00:00 to 2026-12-11T03:42:03.580254+00:00
- output: `evidence/final-source-index.txt`

```json
["git", "ls-files", "-s"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
100644 24f4c7bd001781c76ad362477333f82f8374957c 0	tools/test_arch_check.py
100644 fa6551a37c2fc0801e94b5c85c57a8333e8ed063 0	tools/test_ci_test_lists.py
100644 5674612d1edd63c531f0bed164684f5f1fd8eae1 0	tools/test_compare_sharpness_mosqito.py
100644 89f28537bc3d009ea6b90d45a0d615d7a24aef7d 0	tools/test_contract_tests.py
100644 ae260855e5ea8f56dc492525b510b7711027e392 0	tools/test_env_guards.py
100644 ff16b9c99074025a421c0608855985b0d2a0962c 0	tools/test_fnmetrics.py
100644 112f95bfecaa234967db2391908d730c274d8c2e 0	tools/test_gen_sharpness_weights.py
100644 4e3dde66927e82c53b16f30f0db2911244843924 0	tools/test_gen_tables.py
100644 de91ac4b66155163342012e05769f7db6e864100 0	tools/test_list_tests.py
100644 2fcec073168b28398f85f7cb5dd18fee6881da4a 0	tools/test_module_graph.py
100644 7b4f85938c337349eb7f396bd22cd64d2f800f3a 0	tools/test_public_api.py
100644 9db569b2e4e8f2a19247759255773247c96c9451 0	tools/test_redact_paths.py
```

### 325. final-tracked-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:42:03.594254+00:00 to 2026-12-11T03:42:03.656256+00:00
- output: `evidence/final-tracked-status.txt`

```json
["git", "status", "--porcelain=v1", "--untracked-files=no"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 326. final-tracked-diff

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:42:03.667256+00:00 to 2026-12-11T03:42:03.728254+00:00
- output: `evidence/final-tracked-diff.txt`

```json
["git", "diff", "--exit-code", "HEAD", "--", "."]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

### 327. final-status

- cwd: `<WORK_DIR>\repo`
- exit: **0**
- UTC: 2026-12-11T03:42:03.740256+00:00 to 2026-12-11T03:42:03.837092+00:00
- output: `evidence/final-status.txt`

```json
["git", "status", "--porcelain=v1"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
?? docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d/
```

### 328. post-checks

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:41:57.527912+00:00 to 2026-12-11T03:42:03.902092+00:00
- output: `evidence/post-checks.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\post_checks.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
      "test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s"
    ],
    "tools-unittest": [
      "Ran 324 tests in 10.617s",
      "OK"
    ],
    "list-tests-unittest": [
      "Ran 10 tests in 0.054s",
      "OK"
    ]
  }
}
```

### 329. write-reports

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:42:15.559878+00:00 to 2026-12-11T03:42:15.723043+00:00
- output: `evidence/write-reports.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\write_reports.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Bilingual reports: 34 rows, 30 PASS, 4 out of round. Source references: 181
```

### 330. write-reports-final

- cwd: `<WORK_DIR>`
- exit: **0**
- UTC: 2026-12-11T03:43:04.783973+00:00 to 2026-12-11T03:43:04.922264+00:00
- output: `evidence/write-reports-final.txt`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-B", "<WORK_DIR>\\tmp\\write_reports.py"]
```

```json
{"TEMP": "<WORK_DIR>\\tmp", "TMP": "<WORK_DIR>\\tmp", "CARGO_TARGET_DIR": "<WORK_DIR>\\tc", "CARGO_NET_OFFLINE": "true", "PYO3_PYTHON": "<WORK_DIR>\\venv-py\\Scripts\\python.exe", "VIRTUAL_ENV": "<unset>", "HASH_GATE_DUMP_ONLY": "<unset>"}
```

```text
Bilingual reports: 34 rows, 30 PASS, 4 out of round. Source references: 181
```

## Finalization sequence

Working directory: repo. Interpreter: the specified venv-py/Scripts/python.exe. Delivery argument is always the relative path `docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d`. The final receipt is workspace `delivery/ASTRA-DONE.md`.

1. Finish reports, this command ledger, evidence and `.gitattributes`.
2. `python tools/redact_paths.py docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d` — first result appended below before the second pass.
3. `python tools/redact_paths.py docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d` — second pass; output/exit in ASTRA-DONE.md, so no hashed file changes after this pass.
4. `python -B tmp/finalize_delivery.py` (cwd: workspace) implements this sequence and writes MANIFEST.sha256 from all delivery files except MANIFEST.sha256, using normalized forward slashes. Its full source is in evidence/finalize_delivery.py; completion/exit is recorded in ASTRA-DONE.md.
5. `python tools/redact_paths.py --check --strict docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d` — output/exit only in ASTRA-DONE.md.
6. Read every delivery file as UTF-8, verify all manifest hashes and inspect file extensions/identifying paths. Results are in ASTRA-DONE.md. No command modifies a hashed delivery file after strict verification.
7. After freeze, root runs `<WORK_DIR>\venv-py\Scripts\python.exe <WORK_DIR>\tmp\root_delivery_check.py` from the workspace. Its command, output and exit are appended only to delivery/ASTRA-DONE.md, outside the manifest.

## First delivery redaction result

cwd: repo

```text
python tools/redact_paths.py docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\commands.md: 1204 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\cargo-tree-serde.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\clippy-default.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\clippy-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\command-ledger.jsonl: 1202 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\doc-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\doc-list-base-default.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\doc-list-base-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\example-cli.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\ffi-test.txt: 6 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\finalize_delivery.py: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\gen_sharpness_weights.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\gen_tables.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\hash-debug.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\hash-release.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\integration-default.txt: 13 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\integration-internals.txt: 9 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\lib-default.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\lib-internals.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\list-tests-unittest.txt: 7 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\msrv-internals-escalated.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\msrv-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\msrv-workspace-escalated.txt: 3 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\msrv-workspace.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\objdump-default-libsoneflow-3946f88eabbc8e9e.txt: 18 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\objdump-internals-libsoneflow-387edcc17ced71c9.txt: 18 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\pow-build-default.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\pow-build-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\public-api-doc.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\python-hashes.txt: 2 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\sysroot-default.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\sysroot-internals.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\wheel-build.txt: 3 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\wheel-install.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\wheel-loaded.txt: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\write_commands.py: 2 replaced

36 file(s) changed
```

Exit: 0. Second pass and final strict/manifest verification are recorded only in delivery/ASTRA-DONE.md.

## Delivery cleanup retry

First `python -B tmp/finalize_delivery.py` (cwd: workspace) exited 1: after strict output `clean`, an additional manual scan identified a standard macOS CI workspace spelling in two generated JSON indexes. The generated copies are normalized to `<CI_MAC_WORKSPACE>` without changing input bytes or their original-source hashes. The finalizer reruns both redaction passes, manifest generation and strict verification; final exit and output are in delivery/ASTRA-DONE.md.

## First delivery redaction result

cwd: repo

```text
python tools/redact_paths.py docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\finalize_delivery.py: 1 replaced

docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\write_commands.py: 2 replaced

2 file(s) changed
```

Exit: 0. Second pass and final strict/manifest verification are recorded only in delivery/ASTRA-DONE.md.

## Root completeness review and E2.7 report supplement

First frozen-delivery root QA: `<WORK_DIR>\venv-py\Scripts\python.exe <WORK_DIR>\tmp\root_delivery_check.py`, cwd acceptance workspace, exit 0. Verified the first 192-file manifest, bilingual 34-row matrices, all 3830 inputs, brief, HEAD and tracked working tree. Root read-only follow-ups, all exit 0: Get-Content report.md and delivery/ASTRA-DONE.md -Raw; Get-Content report.en.md and evidence/documentation-audit.md -Raw; rg -n for script/comment/doc in static-results.json; Get-Content report.en.md followed by Select-Object -Skip 155 and rg of static_checks.py for script/doctest/block_doc/changed_doc/indent. Root found the supplied-script limitations had been evaluated but not explicitly explained in report prose.

Verifier reread inputs/e27_check.py with Get-Content -Raw and searched the existing static_checks.py comment/doc/literal logic with rg; exit 0. `venv-py/Scripts/python.exe -B tmp/supplement_script_review.py` (cwd workspace), exit 0, added equivalent E2.7 coverage/limitations/closure paragraphs to both reports, based entirely on existing evidence. Output: `Added equivalent E2.7 supplied-script coverage/limitations and existing closure evidence to both reports; no tested command rerun.` Script and output are in evidence. The two reports still have the same 34 decisions; no tested build/test was rerun, and no product/input/brief changed. The report-generation script was updated to preserve the paragraph on reproduction.

The additional command-ledger entry is appended to evidence/command-ledger.jsonl. `python -B tmp/finalize_delivery.py` is rerun from the workspace after this supplement, using the same ordered two redactions, manifest generation, strict check and manual format/path checks. Its final result is recorded in delivery/ASTRA-DONE.md. Root then repeats only the final read-only integrity QA and appends its result to that receipt.

## First delivery redaction result

cwd: repo

```text
python tools/redact_paths.py docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\commands.md: 2 replaced
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\command-ledger.jsonl: 7 replaced
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\finalize_delivery.py: 1 replaced
docs\verification\2026-12-11-soneflow-0.5.0-acceptance-7630d0d\evidence\write_commands.py: 2 replaced
4 file(s) changed
```

Exit: 0. Second pass and final strict/manifest verification are recorded only in delivery/ASTRA-DONE.md.
