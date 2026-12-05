# WP3 sharpness independent acceptance, round 2 — 2026-12-05

**Overall PASS.** R1, R2 and R4 are established; R3 and R5 introduce no new blocker. B1 is closed and C4's wording is verified. Blocking findings: 0. Non-blocking wording clarification C1: 1. Prior parking items remain open. V1-V4 are carried forward from round 1 (R2 established), not numerically rejudged. U remains user-only and is not independently verified.

| Item | Result | Evidence |
|---|---|---|
| R1 | PASS | B1 closed; five properties across five documents |
| R2 | PASS | 2 commits, 3 documentation files, +16/-2; product inputs unchanged |
| R3 | PASS, no new blocker; C1 clarification | C4 matches input-taint and computed-frame/fallback distinction |
| R4 | PASS | 17/17 CI jobs success; 159 references; local documentation gates exit 0 |
| R5 | PASS, no new blocker | Equivalent bilingual wording; no new measured number or DIN conformity claim |
| V1-V4 | Carried forward from round 1 (R2 established) / 沿用第一輪（R2 成立） | No new numerical judgment |
| U | User only, not independently verified / 待使用者本人 | No restricted test/material processing |


## Frozen scope and evidence boundary

Candidate / 受驗：`e52e65872d7ee93dcbfa50942d52ad2bd3291ed1`；previous / 前輪：`79f414e43084f429e5e583e90081b706feaf6ee3`；baseline / 基準：`9c0a43b63a7ff17a088010cd8872dea207ec6949`。BRIEF-r2 SHA-256：`309e1d10e2f29e81a1e1fad1ce69eea967204d4d11fc5b055c0e207cfb892493`。Prereg SHA-256：`1002c80751e02262fcbb801fff72e7ec8c3ca91c263841dae5dae5075a45fbfe`。

HEAD matched; initial status and remotes were empty. The fixed five outcomes were R1 document closure, R2 carry-forward justification, R3 count wording, R4 current CI/document gates and R5 new-text review. The range contains only commits 204de6700992bd9480f6d7876ed514550d11d530 and e52e65872d7ee93dcbfa50942d52ad2bd3291ed1: CHANGELOG.md and the English/Chinese BEHAVIOUR-CONTRACTS, +16/-2. All comparisons and line numbers use LF Git blobs. No product changes, remote actions, cargo command, bench, wheel build, pytest, T13, mutants or ISO-material checker ran in this round. Existing venv-py Python was used for allowed documentation/audit scripts; two public MoSQITo source files were read without execution. No old build or wheel was reused.

## R1 and R5: B1 closure

Line numbers at the candidate, with exact sentences in source-review/property-matrix.json:

| Property / 性質 | README EN | README ZH | CONTRACTS EN | CONTRACTS ZH | CHANGELOG Unreleased |
|---|---|---|---|---|---|
| Onset peaks / 起音尖峰 | 240 | 240 | 91 | 91 | 35, 36, 37 |
| N < 0.1 -> S = 0 / 低響度正零 | 239 | 239 | 77, 90 | 77, 90 | 31, 32 |
| MoSQITo stationary difference / 穩態差異 | 239 | 239 | 90 | 90 | 33, 34 |
| DIN implementation and MoSQITo agreement / 對外說法 | 236 | 236 | 71, 97 | 71, 97 | 13, 14, 15 |
| Unsupported target / 平台限制 | 253 | 253 | 98 | 98 | 38, 39 |


CONTRACTS EN/ZH refer to docs/BEHAVIOUR-CONTRACTS.md and docs/BEHAVIOUR-CONTRACTS.zh-TW.md. In the compatibility row their DIN section heading at 71 and agreement sentence at 97 are read together; neither claims validated DIN conformity. English-only CHANGELOG is allowed by DOCUMENTATION-LANGUAGE-POLICY.md:36.

Both contract versions place the new model properties after the section 7 table (88-91) and the platform rule in section 8 (98). CHANGELOG Unreleased adds the missing platform rule at 38-39. B1's missing text is now present in every named document.

The low-loudness rule matches core/sharpness.rs:26-35: n<0.1 returns positive zero before division. Public MoSQITo sharpness_din_st.py:115-121 calls its formula; sharpness_din_from_loudness.py:140-146 divides first and does not zero low-N results when S.size==1. Thus valid stationary 0<N<0.1 follows the formula; valid stationary zero loudness yields NaN from 0/0. This is a read-only source conclusion, not a rerun. The onset explanation agrees with README:240 and the stream's specific-loudness-before-temporal-weighting construction.

For platforms, numeric_guard.rs:303-316 returns None outside x86_64/aarch64, 126-131 maps this to Unknown, and stream/mod.rs:384-399 returns UnsupportedEnvironment. Sharpness push/flush call that shared check at 362/556, as quality push does at 251. Earlier invalid-argument checks retain their documented precedence. No unsupported-target execution is claimed.

The changed English and Chinese sentences have equivalent meaning. New numeric text denotes the existing 0.1-sone model threshold, architecture names and reference version, not new timings or measured results. No new validated-DIN claim or contradictory behavior was found. R1 and R5 pass; no new blocker. The separate R3 wording clarification C1 is recorded below.

## R2: carry forward V1-V4

The exact prescribed protected-path diff exits 0 for the three crates, tests, tools, workflows, Cargo manifests/lock, README pair and ROADMAP pair. Per-commit file lists confirm the first commit touches three documents and the second only the contract pair. The include_str/include_bytes search finds only an unrelated owned fixture; no changed document is embedded in a crate. Document-name references are the PR checklist and the contract checker. Cargo/pyproject declarations introduce no changed-document numeric or wheel input. Documentation gates intentionally read/check these documents and are covered by R4.

Therefore V1-V4 are **carried forward from round 1 (R2 established)**, including their original evidence boundaries and limitations. The prior folder `2026-12-05-wp3-sharpness-din-79f414e` was not modified; its 878-file manifest set and all hashes were checked read-only. Prior MANIFEST SHA-256: `f575395a90a4c987966f4662c77552fa30af33de2a4b1ce66f2db5aabfe0c284`. This round does not produce a new performance result, T13 result, hash freeze or wheel identity. The first round's browser/user-activity limitation remains attached to that evidence.

## R3: C4 count statement

The changed contract row is line 82 in both languages. emitter.rs:400-421 requests specific loudness only for sharpness output ticks and computes it once in the requested slopes call. emit_d0:467-473 and emit:547-562 bypass calculation for already-tainted inputs and write n=0; frame_sharpness then returns S=0.

FAULT_FALLBACK is distinct: at 492-505 and 585-601, a computed output tick can still have visible n forced to 0 because its decimation interval contains a fault. Its specific loudness may have been computed once, while S becomes 0. The new wording counts that as a computed frame and does not say every fallback frame skips calculation. A failure in advance_checked/validate_core (518-522) precedes slopes and produces no total loudness for that frame, so it is outside the set of frames whose loudness is computed. The error path marks it tainted and writes n=S=0. If slopes has completed but the later TW/phon check fails, total and specific loudness have already been computed once; this is a post-calculation failure, distinct from entry-tainted bypass. The tainted-input clause must be read as the entry branch, not as an inference from a final fallback/taint flag or n==0.

The existing T7b at sharpness_tests.rs:861-885 uses a clean tone and asserts zero counts for legacy/quality and exactly the written-frame count for sharpness, on both paths. It remains compatible. No test was added or rerun. R3 has no new blocker. Detailed branch reasoning: source-review/review.md.

## R4: current CI and local documentation gates

Raw sources are inputs2/ci/run-47482796209-e52e658.log and its .jobs.txt; their hashes and original line numbers are recorded. All **17/17 jobs succeed**, and each job log contains the candidate checkout SHA. No conclusion is borrowed from claude-check-r2.md.

| Raw CI evidence | Result | Original log lines |
|---|---|---|
| contracts | matched 159/159 references | 13964 |
| tools | 234 tests + 10 tests | 5827, 5918 |
| arch | cycles/layers/unruled/unsupported/crap/size/forbid PASS | 13630-13636 |
| semver | 229 pass, 31 skip; no semver update required | 4955-4956 |
| py macOS / Windows / ARM Linux / x86 Linux | 84 passed each | 9621 / 10883 / 11594 / 12307 |
| test ubuntu-latest, arch | old scalar+AVX2 x Zero/MosqitoTail asserted; sharpness scalar+AVX2 asserted | 4147, 4152 / 13418-13419 |
| test ubuntu-24.04-arm, coverage-aarch64 | old scalar x Zero/MosqitoTail asserted; sharpness scalar asserted | 1779, 1781 / 867, 869 |


The exact asserted lists in the cited log lines are:

```text
x86 old: hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
x86 new: sharpness hash gate: asserted ["scalar", "avx2"]
ARM old: hash gate: asserted ["scalar", "scalar mosqito_tail"]
ARM new: sharpness hash gate: asserted ["scalar"]
```


The 31 skipped semver checks are not counted as passes. Four-platform Python totals are supplied CI evidence only; no Python test was run locally this round.

Importing only contract_tests.references() on old/new English/Chinese Git blobs yields four identical sets of **159** references. Local doc_pairs --check: exit 0, `ok`; redact_paths --check --strict docs: exit 0, `clean`. The scoped section-reference grep returns only the correct opening section 8/9 references. Scoped git diff --check: exit 0. Exact commands, exits and tails are in commands/. Existing repo/docs/verification files were not opened; the explicitly authorized docs scan was read only for exit and summary.

## Corrections, parking, limitations and user-only work

Blocking findings: 0. Non-blocking clarification C1: line 82 says whose loudness is computed; this must mean that slopes produced the total, not merely that calculate was entered. The sentence does not name the failure stage and may be misread. This report states the interpretation and branch evidence explicitly rather than using at most once to replace the once-each claim. This is a readability ambiguity, without a product-output, existing-test or performance-contract change; no document was repaired. The user decides whether to clarify it later. Prior parking remains: 18-vs-17 job wording, seven distinct signals/nine paths versus “eight”, and T13 signed-zero/empty-category wording. They were not repaired or added to this round's scope. No decision probe, product implementation or new matrix was needed.

This targeted review relies on the frozen source, the preserved first-round evidence and the supplied current CI log. It does not newly validate numerical behavior or run unsupported architectures. The implementer's narrative includes a second-hand statement that the user ran licensed tests; that is not independent evidence here. U is left to the user, with explicit cwd/manifest instructions below. No ISO standard text, official program, Annex signal/workbook, derived Annex golden or restricted test was read or executed.

```powershell
# USER ONLY: replace <licensed-checkout> with the user's own licensed-data checkout.
# Rust command may run from any cwd because the manifest path is explicit.
cargo test --manifest-path "<licensed-checkout>/soneflow/Cargo.toml" --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# Python commands: cwd must be the licensed checkout root; use its own Python environment.
Set-Location -LiteralPath "<licensed-checkout>"
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```


Delivery redaction and integrity results are recorded in redaction.md. The final manifest covers every file except itself after text processing. Original input/source/prior-manifest hashes retain their original meanings. SUMMARY.md is outside the manifest and is separately hashed. The previous round's delivery remains immutable.

Final delivery checks: modifying redaction and --check --strict exited 0; skipped/warnings/non-UTF-8/binary: 0. Every changed-file diff matched the official transformation; bilingual tables and final source identity agreed.
