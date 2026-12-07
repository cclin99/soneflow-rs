# CI guards stage 1: fifth independent acceptance

**Overall: PASS. Zero blockers; R4-U1 CLOSED. Correction C5-1 concerns docstring precision and does not affect acceptance.** No candidate repair, commit, or push.

Date: 2026-12-07 (Asia/Taipei). Reviewer: Astra. Candidate `3454ee1c53f0d7e96b92dd6889b5f801cb67e660`; previous candidate `6beda5e`; product baseline `615d65b`. HEAD was independently checked. Detached HEAD is the isolated preparation method, not a wrong snapshot; no remote is configured.

BRIEF-r5 SHA-256: `5f3de450e419f33d2a18c14affcae2710e0ac29fc1d27c6f7982938dce2b0e81`. Its original CI placeholder was left unchanged. The coordinator supplied run **47716350589** raw REST metadata/jobs, normalized jobs, full logs, and annotations. Independent checks confirm candidate SHA, workflow_dispatch, completed/success, and raw total_count=raw jobs=normalized jobs=19. The initial missing-CI condition is resolved. execution-log-r5 was treated only as claims.

The unchanged five completion conditions and X/Y decision were recorded in `scope-and-decisions.md` before execution. Scope is silent omission caused by constructs in workflow top level, checked jobs, or counted steps. Non-counted-step environment changes, platform behavior, and forms that make CI red are not silent-bypass findings. This result is bounded acceptance, not an exhaustive proof over all YAML/shell programs.

## Results

| Item | Result | Evidence |
|---|---|---|
| R5-V2 | PASS; R4-U1 CLOSED | Local 88/88 unit tests and baseline checker exit 0. All 33 historical mutations, two U1 input files, and three new narrow probes are rejected: 38 checker runs, exits 1/2. New CI passes 322 main tests including these 88, ten separate tests, and the checker. |
| R5-V5 | PASS with C5-1 | Purification, structural rules, and the non-counted-step limitation are consistent. Only the selector-variable description is narrower than the legal literal-path alternative in code. All four CHANGELOG statements were checked. |
| R5-V1 | CI PASS; local user-reported pass | Both Linux jobs finish both locked MSRV checks. The msrv block is unchanged. The first-round 1.87 negative evidence is explicitly retained; no local cargo check was run. |
| R5-V3 | PASS | cargo-deny 0.20.2 passes all four checks locally and CI passes its license command. Unchanged deny.toml/Cargo.lock justify explicitly retained first-round BSD-2-Clause/numpy negative evidence. |
| R5-V4 | PASS | Six protected paths have empty baseline diffs; only four expected files changed. CI is 19/19 success, all 21 skipped steps match round 4, no new exemptions, and both annotations arrays are empty. Independent actual-command comparison finds no removal. |

## R4-U1 and structural changes

`tools/ci_test_lists.py:631–676` validates every command's category in counted cargo-test/collect steps; `679–699` does the same for counted coverage; `702–715` permits only literal-interpreter unittest commands in tools; `718–750` permits only the approved selector and the single pytest invocation in py. The arbitrary cargo/python-prefix allowance and ASSIGN_RE branch are gone.

Historical new-mixed-cargo-runner and the separately supplied input-astra-r4u1-cargo-runner both exit 2 explicitly because counted unittest steps may contain only unittest commands. input-claude-r4u1-python-c exits 2 for the same rule. Payloads were retained and parsed only as workflow text; no runner or python -c payload was executed. The two specified U1 cases and their broad allowance are closed.

The selector regex and parse_py_job at 728–745 enforce cond=path1, matching variable names, Python-shaped paths on both branches, and at most one selector before pytest. That exception accepts no command substitution or non-Python path and does not execute an auxiliary external program. C5-1 describes the remaining wording distinction.

Structural review: check_top_level 217–232 rejects leading tabs, duplicate top keys, and valued jobs; split_jobs 236–264 rejects quoted/irregular job keys and duplicate jobs; split_steps 271–300 rejects lone dashes and irregular indentation; step_commands 310–358 guards duplicate run keys and unsupported scalars/continuations; require_step_keys 490–518 and require_job/require_block 521–592 guard duplicate/unknown counted-step, job, env/defaults/strategy keys and bind working directories. require_collect_args 422–458 and module_args 389–405 constrain arguments, plain junitxml paths, and nonempty test-file lists. The 25 new rejection cases and one acceptance control are included in 88/88, not presented as exhaustive threat coverage.

## Replay and three new probes

Every historical case has an original diff, applied diff, checker output, and row in mutation-results.json. Empty files were recreated exactly from the old Added empty file notes, only in tmp archive copies.

Only these five explicitly allowed cases use identical single-line edits with split-step context adapted: replay-new-pytest-collect-only; replay-replay-r1-canary-echo-pytest; replay-replay-r1-canary-r4 (arch only); replay-replay-r2-d1-and-tail-pytest; replay-replay-r2-replay-canary-echo-pytest. Original and actual patches are both retained. Other patch-bearing cases use the original git apply, exit 0; file-only cases do not invent an apply result. The multidocument patch emitted one trailing-whitespace warning, retained in the log; application succeeded and the checker rejected it with exit 2.

There are **33 + 2 + 3 = 38 executions**. The supplied cargo-runner input repeats U1 already in the 33-case suite and is not claimed as a new root cause. The three independent narrow probes all exit 2:

| Probe | Meaning |
|---|---|
| python3 -c "pass" after counted unittest | Auxiliary non-counted command is rejected. |
| Standalone VP=sv/bin/python after the py selector | Generic assignment allowance is removed. |
| Quoted second run key after a counted run | The counted-step quoted/second-run form is rejected. |

D5 predeclared rejection as bounded defense evidence; any exit 0 would first require assessing whether CI could remain green while tests were skipped. Exactly three probes were used, within budget, without expanding the matrix. A rejected syntax probe is not itself proof that GitHub would otherwise silently accept it; red-CI forms were not labeled vulnerabilities. No new demonstrated silent bypass or unresolved mainline acceptance item remains.

## Actual commands and execution completeness after splitting

This comparison did not use the candidate checker's list output. An independent PyYAML parser read both fixed Git workflows and expanded every job's run commands with effective shell, working directory, env, and if/continue-on-error context; see workflow-command-comparison.json.

Eight jobs have identical command sequences: test, coverage-aarch64, arch, semver, msrv, tools, ffi, contracts. In py every old command remains in order; the only addition is the fixed VP selector repeated in the new smoke step. Existing venv creation and pip installation remain. Job-level settings and all condition/exemption-bearing steps are unchanged.

| Area | Preserved actual work |
|---|---|
| test | All 22 named targets, lib, both doc modes, CLI example, Linux ignored hash dump, and collectors. |
| coverage-aarch64 / arch | clean, main 20 targets plus lib, hash_gate, validator, complete FFI coverage, and lcov report: the same six commands in the same order, split into three steps. |
| tools | Same 12 unittest files; 26 new checker cases increase the main batch from 296 to 322, separate batch remains ten. |
| py | venv/install, the same four pytest files and flags, JUnit output and collection; one selector repeated across the new process boundary. |
| ffi / contracts / msrv / semver | Existing commands and effective execution conditions unchanged. |

New original CI evidence corroborates execution: all split coverage steps succeed; each architecture's 27 Rust result summaries are identical across rounds (23 counted-coverage summaries, four FFI/report summaries). Each Python platform reports **84 passed**, with install/smoke/collect successful. All 24 contract-list counts match the preceding run, and contracts finishes **159/159 references matched, ok (159 tests)**. See ci-runtime-completeness.json, ci-summary.json, and line-numbered ci-excerpts.txt. All 21 existing skipped steps match; no added skip or exemption explains the green result.

## Documentation and C5-1

CONTRIBUTING 69–82 clearly describes no tools local-only option, counted commands only, the py selector exception, unique plain keys, unsupported-form rejection, and the docstring's known limitation. Docstring 85–92 explicitly identifies venv/pip/clean/report and other non-counted steps as capable of changing workspace/environment. That limit matches the split structure and does not claim an expanded defense boundary.

All four Unreleased Tools statements are supported: new two-architecture MSRV CI; current list/whitelist unit and mutation evidence; local/CI permissive license checks; and download-artifact v7/Node24 using the exact action SHA resolved in new CI and the first-round official action.yml evidence for that same SHA (action-runtime-retained.json). CHANGELOG itself is unchanged.

**C5-1, correction only:** docstring line 65 says pytest uses the same variable set by the selector, while line 744 also accepts a literal PY_PATH_RE-compatible Python path even if a selector precedes it. More precise wording is “a literal valid Python path, or a variable set earlier in this step.” This is a static wording difference; no additional payload probe expanded the matrix. It permits no arbitrary non-Python program and is not a demonstrated green-CI omission, so it does not block acceptance or require a product change for PASS.

## Limits, warnings, and delivery preservation

Local MSRV is recorded only as **user-run and reported passed**; no local cargo check was run here. The first-round run 47649908798 still establishes declared-rust-version rejection at 1.87, not a new compiler-failure observation. The msrv block is textually unchanged. The first-round BSD-2-Clause/numpy 0.30.0 negative result is explicitly retained because deny.toml/Cargo.lock are unchanged; fresh four-category deny succeeds. Historical negatives are not represented as rerun results.

Existing duplicate syn warnings from local/CI deny are retained. The supplied new CI also logs the pre-existing pin-project-lite yanked warning, retained as logged, without reopening parked investigations. Redactor warnings/skips are separately documented in delivery-audit.json. Prior parking and the known non-counted-step environment limitation were not expanded.

All 490 prior payloads, four manifests, and four DONE files are unchanged in start/end read-only checks (prior-rounds-unchanged.json); no other old verification directory was opened. Original input hashes, fixed-checkout working-file hashes, and final redacted-delivery hashes are separately labeled; redacted copies are not claimed byte-identical to originals.

Not performed: local cargo check/test, pytest, annexb/validator binaries including --list, ISO/private/data tools, or mutation payloads; no official materials, ACL/protection changes, product repair, commit, push, or agent-triggered CI. The private checker remains user-only in a repository containing it: python private/tools/iso_material_check.py --check. This is CI-guard acceptance, not numerical, ISO-conformity, or product-runtime acceptance.

Commands record exit codes. Delivery is UTF-8 text only, without binary/ZIP/workbook files. delivery-audit.json records redaction pass/check/strict, unsupported/skipped review and diff inspection. SHA256SUMS.json hashes final redacted payloads and excludes itself to avoid circular hashing.
