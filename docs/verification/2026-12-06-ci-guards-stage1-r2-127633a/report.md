# CI guards stage 1: independent acceptance, round 2

**Overall: FAIL. The three original B1 cases are closed, and C1 is closed. Two new blockers remain: B2 shell command boundaries and B3 first-level YAML guard-key recognition.** No candidate code was changed, committed, or pushed.

Date: 2026-12-06 (Asia/Taipei). Reviewer: Astra. Candidate `127633a56e2144be3fbd30d4eaee931e2f181613`; first-round candidate `0608a70e1ba3449cf3f2a7c0a2e208717f41f020`; product baseline `615d65bd66900285a5e3196ae94608ba2532d203`. New supplied CI run `47656528270` independently matches the candidate head. BRIEF-r2 SHA-256: `b4372899159359c80e521df2945c17cd007d807802ea64297b8bc6768041e4fd`. execution-log-r2 was treated as claims.

The five frozen conditions remain MSRV, three-family test-list coverage, permissive dependency licenses, unchanged product/CI, and blocker-free acceptance. They were recorded before execution in `scope-and-decisions.md`. Only the prescribed fixes/regressions were examined; parking items did not expand the matrix.

## Results

| Item | Result | Evidence and limits |
|---|---|---|
| R2-V2 | **FAIL: B2 and B3** | All 22 unit tests and the real workflow pass. All three original echo patches now exit 2. Five of six predeclared related variants incorrectly pass. Ordinary regression samples reject correctly. |
| R2-V5 | **C1 CLOSED** | CONTRIBUTING 69–76 and CHANGELOG explicitly exclude tools tests from local-only whitelisting. Rust/binding exceptions remain documented. Actual enforcement of the execution/guard policy is still blocked by B2/B3; C1 is not relisted. |
| R2-V1 | **CI PASS; local BLOCKED** | Both new Linux MSRV jobs finish both checks. Each local 1.88 check, initially and once with a new target directory, exits 101 with Windows os error 5. CI success is not relabeled local success. |
| R2-V3 | PASS within regression scope | cargo-deny 0.20.2 reports all four checks ok, exit 0. deny.toml/Cargo.lock are unchanged. The BSD-2-Clause negative canary is retained first-round evidence, not rerun. |
| R2-V4 | PASS | Only the four expected files changed since round 1. All six protected paths have empty baseline diffs, exit 0. New CI is 19/19 success, workflow has no new changes/exemptions, and both annotations arrays are empty. |

B2/B3 violate condition 2's explicit prohibition on silent acceptance, so condition 5 fails. Local environment failures are not presented as product defects but remain incomplete prescribed checks.

## Original B1: all three existing cases closed

The exact three mutation diffs from the first delivery were applied with `git apply --ignore-space-change` to separate fresh `git archive 127633a` copies; every apply exits 0. The original empty test file was recreated where required, with other lists unchanged.

| Original case | New result |
|---|---|
| canary-r6-minimal-echo | exit 2, echoed unittest rejected |
| canary-echo-unittest | exit 2, echoed unittest rejected |
| canary-echo-pytest | exit 2, echoed pytest rejected |

`module_args:227–237` now requires the interpreter and -m prefix; `is_collect:240–249` similarly requires an interpreter prefix. The new echoed-collect and ordinary if/continue-on-error unit cases also pass within the 22-test suite. This closes the original three concrete cases, not every shell interpretation issue.

## B2: trailing shell commands are counted as test arguments

Locations in this candidate: `tools/ci_test_lists.py:158–161`, `165–195`, `227–235`, and consumers `344–361`. shlex tokens are not separated at shell control operators. After accepting the Python prefix, module_args takes all following non-option tokens as list entries.

Minimal reproduction: add empty `tools/test_zz_r2_unexecuted.py` and change only the existing single-line step to:

```yaml
- run: python -m unittest -v tools/test_list_tests.py ; echo tools/test_zz_r2_unexecuted.py
```

The new file is only an echo argument, not an unittest argument. The checker nevertheless exits **0** and reports `tools unittest: 15`, also counting the separator and echo tokens. See `d1-semicolon-tail.txt` and its mutation diff.

The same root cause reproduces in the existing literal `|` pytest block: append `&& echo tests/test_zz_r2_unexecuted.py` after the pytest command and add that empty file. The checker exits **0**, increasing pytest from four to five although the new file is not passed to pytest. See `d1-and-tail-pytest.*`. The reverse control, `false && python -m unittest <new file>`, correctly exits 2 (`d1-and-before.txt`). The fix rejects misleading prefixes but not a separate trailing shell command. Semicolon/&& and single-line/literal-block forms are explicitly within the new brief.

## B3: valid first-level YAML guard spellings are ignored

Locations: `tools/ci_test_lists.py:252–259`, called from `262–277`. Normal indentation limits guard scanning to the first key level, avoiding deeper env/run-block content. However, literal startswith matching does not decode quoted keys or whitespace preceding the mapping colon.

| Variant | Actual first-level meaning | Checker |
|---|---|---|
| New test step has `'if': false` | The new test step is skipped | **exit 0**, tools count 13 |
| tools job has `"continue-on-error": true` | Counted job may fail without failing the workflow | **exit 0** |
| tools job has `if : false` | Entire tools job is skipped | **exit 0** |

Minimal added step:

```yaml
- 'if': false
  run: python -m unittest tools/test_zz_r2_unexecuted.py
```

These are real first-level keys, not comments or nested env strings. To rule out invalid-YAML false positives, the same three existing mutations were independently parsed with PyYAML 6.0.3 installed only under tmp. The parsed objects explicitly contain step if=False, job continue-on-error=True, and job if=False; see `yaml-guard-semantics.json`. This establishes YAML structure, not remote GitHub Actions execution of the mutations. Product dependencies were not changed and the venv pip freeze remains numpy/scipy only.

This violates the expressly agreed rule that a counted command's step/job containing if or continue-on-error must be a parse error. Each variant has a `d2-*` mutation diff and output.

## Regression, documentation, and CI

Ordinary samples: new Rust R1 file, new tools R6 file, R3 collection missing api_errors, and duplicate collection api_errors each exit 1; semantic --step hash-gate rename exits 2. Baseline counts remain integration 12, internals 8, hash-gate 1, annexb_validator 1, both coverage lists 22, Rust local-only 6, tools 12, pytest 4 plus one local-only file. Only names/workflow text were inspected, not those test binaries.

New original CI logs show the tool's 22 cases within a successful 256-test batch, the standalone checker reporting ok, and the separate test_list_tests batch passing ten tests. See `ci-summary.json` and `ci-excerpts.txt`. The 19 successful candidate jobs are not evidence that the negative canaries pass; those were independently run in local archives.

C1's whitelist wording now matches LOCAL_ONLY_RUST, LOCAL_ONLY_PY, and the absence of a tools whitelist. The other three CHANGELOG Tools statements are supported by new MSRV CI evidence, fresh permissive-license checks, and retained round-1 fixed-action metadata for download-artifact v7/Node24 (workflow unchanged). The new execution/guard language clearly states the intended policy, but B2/B3 show incomplete enforcement; prose was not used as implementation evidence.

Local MSRV used PYO3_PYTHON pointing to the isolated venv. Initial target: tmp/astra-r2-msrv-target; sole retry target: tmp/astra-r2-msrv-retry-target. Both workspace attempts cannot execute the crossbeam-utils build script; both internals attempts cannot link/copy its executable. All four exit 101 with os error 5. No ACL/protection changes or third attempt occurred. Full outputs/timings: `msrv188-*.txt`, `commands.json`, `msrv-target-policy.json`.

The 1.87 red canary remains the first-round fixed run 47649908798, demonstrating declared-rust-version rejection. It was not rerun and no new remote branch was made. The first-round local ignore-rust-version E0658 result is not represented as a new result or Linux result. Product source, Cargo.lock, and the MSRV workflow are unchanged between rounds, preserving the original evidence limits.

## Findings and delivery preservation

Blockers: **B2, B3**. Closed: the three original B1 cases and C1. No new independent wording corrections. Round-1 parking P1–P3 was not expanded or separately reverified: required local deny naturally prints duplicate syn warnings; supplied CI naturally contains the yanked warning; all checks still report ok. No dependency changes or additional parking matrix was pursued. P2 exclusions are unchanged.

D1 and D2 each had three predeclared probes and did not exceed that budget; combined analysis/execution was below half a day. Outcomes support B2/B3, with no reversal or product edit. Original-case replay and ordinary regression were prescribed acceptance steps, not additional strategies.

All 72 first-round payload files, the manifest, and delivery/ASTRA-DONE.md are identical in read-only start/end checks; see `prior-integrity-start.json`, `prior-integrity-end.json`, and `prior-round-unchanged.json`. The first-round manifest SHA-256 remains `c4219d58a673bd9473831f91008fc1fa9ae03ba86e087efd04e6e347e07f230e`. No other existing verification directory was opened.

Not performed: cargo test, pytest, annexb/annexb_validator binaries including --list, ISO/data tools, or iso_material_check; no official materials/data/private were read; no product repair, commit/push, or remote CI rerun. The private checker is user-only, in a repository that contains it: `python private/tools/iso_material_check.py --check`. It is absent from this clone. No numerical, ISO-conformity, or runtime acceptance is claimed.

`commands.json` and each output's first line record command/cwd/exit code. Canary patches and original replay patch hashes are retained. New delivery files are UTF-8 text, with no binaries/ZIPs/workbooks; the auxiliary YAML parser's binary stays only in tmp. Redaction pass/check/strict, skipped/warning review and manual checks are in `delivery-audit.json`. `SHA256SUMS.json` hashes final redacted delivery bytes and excludes itself; input and fixed-checkout source hashes are separately labeled and are not confused with redacted-copy hashes.
