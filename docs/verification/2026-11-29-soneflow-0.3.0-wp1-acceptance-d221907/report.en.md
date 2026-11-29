# soneflow WP1 independent acceptance

**Overall: FAIL.** Tested snapshot `d2219079c5167a3c8801c814280e2ce121446cd6`, baseline `1d0cd5b`, delivered 2026-11-29 (Asia/Taipei). D1 is the sole unmet criterion: the unqualified README performance comparison lacks sufficient evidence. C1–C6, X1–X5, F1–F5 and D2–D3 pass; F6 passes under the user's previously accepted unit-only limitation. Restricted-material checks remain user-only and are not counted as failures or claimed complete. Independent Astra reviewers performed the specialist acceptance; the primary agent assembled the delivery. No tested product, test or documentation was changed.

| Item | Verdict | Evidence type | Basis |
|---|---|---|---|
| C1 | PASS | Live CI metadata | Matching tested SHA; all 15 expected jobs succeeded. |
| C2 | PASS | Live CI logs | Every permitted ARM test file executes; FFI 17+6, Python 34+8+5, and C smoke pass; ignored cases are explained. |
| C3 | PASS | CI logs and source | Explicit Linux ARM assertions and macOS dumps; coverage/arch assertion mode is inferred, not printed evidence. |
| C4 | PASS | Source diff and two live runs | Existing constants unchanged; separate ARM scalar copies match; Python ARM values match two independent dumps. |
| C5 | PASS | Live release CI logs | The permitted release list passes per file; FFI 14+6 without test-panic. |
| C6 | PASS | Live artifact and local recomputation | Matching LCOV prefixes and positive ARM-specific hits; missing-line assumed coverage is explicitly distinguished. |
| X1 | PASS | Local execution | Debug/release Rust hashes, internals SIMD parity, and both Windows Python hashes assert successfully. |
| X2 | PASS | Local execution and source diff | Permitted tests, FFI, wheel, doctests, CLI and API checks pass; header/error contract is unchanged; raw-header EOL difference is documented. |
| X3 | PASS | Two-snapshot release expansion | All three default library expansions and core internals are byte-identical with no token removal. |
| X4 | PASS | Explicit X3 exemption | Product code is identical; performance was not measured. |
| X5 | PASS | Per-file test diff review | Existing x86 assertions are retained; ARM tests and ordering protection are added. |
| F1 | PASS | Local cross-compilation | Both ARM Clippy feature sets and FFI all-targets check exit 0. |
| F2 | PASS | Tested release rlib disassembly | Batch and quality calls read FPCR at runtime and mask bits 22–23. |
| F3 | PASS | Disassembly control flow and source | FZ set during guards; restoration and early returns checked; no FP arithmetic observed after restoration in the inspected build. |
| F4 | PASS | Source diff and local tools | No ARM fast path/NEON; versions, measured tables and limits unchanged; arch/fnmetrics pass. |
| F5 | PASS | Test semantics and both ARM CI jobs | Every WP1 clause maps to executed passing tests on both platforms; WP4a is excluded. |
| F6 | PASS (accepted limitation) | Local listing only and live mutation logs | A: 14 caught/1 unviable; C: 2 missed. Twelve have integration failures, two are unit-only under the user-accepted limitation. |
| D1 | FAIL | Sentence-by-sentence review | README line 39 in both languages makes an unsupported unqualified cross-architecture performance comparison. |
| D2 | PASS | Local document tools and semantic review | Document tools pass and named new tests actually check their promises. |
| D3 | PASS | Public prose/comment/commit review | New prose concerns project behavior/procedure, with no official-material findings or commentary. |

## D1 finding

`README.md:39` and `README.zh-TW.md:39` infer that ARM is slower than x86-64 merely from missing fast-path/NEON optimizations. That does not establish an ordering across hardware, workloads and backends. Plan §8.2 describes an older temporary patch on specific shared runners; author summaries were not adopted as independent evidence. This round did not benchmark ARM. The failure is insufficient support for the public sentence, not an observed product performance regression. The frozen criterion is not waived; no documentation was changed and no extra performance probe was opened.

See the [sentence mapping](evidence/root/documentation-review.md) and [Astra cross-check](evidence/local/docs-crosscheck.md). The final three commits independently prove limited to workflow, Python smoke test and four contract/roadmap documents, with no product-source changes.

## CI, mutation and coverage evidence

All decisive CI metadata, logs and mutation artifacts were fetched afresh from GitHub. The three crap-report artifact files additionally match the supplied backup byte for byte. Original-input hashes describe the downloaded bytes; final SHA256SUMS describes the redacted delivery, a different object.

See [CI findings](evidence/ci/findings.en.md), [eight-run SHA/job table](evidence/ci/runs-table.md), [per-file counts](evidence/ci/ci-test-counts.csv), and [mutation table](evidence/ci/mutation-table.md). Evidence preserves run/job and original line/file provenance. Each ARM runner executes 118 core unit tests, 19 nonempty permitted integration files, 20 doctests per feature set, 6 CLI tests, 17+6 FFI tests and 47 Python tests. Release coverage FFI is 14+6 without test-panic. Empty FFI lib/doctest harnesses contain no test definitions, rather than cfg-empty integration files. Ignored dump/throughput utilities are individually explained. Forbidden annexb_validator results were excluded even where CI executed them.

F6's original all-integration condition is not literally met: two FZ mutants are caught only by the guard unit test. Acceptance explicitly follows the user's later decision recorded in brief §3, rather than claiming full integration protection. A has no non-equivalent missed mutant; both x86-only C controls are missed. The old B attempt is invalid and its forbidden baseline output was not used. Replacement B has a passing 23-test baseline, 14 compiling diffs, 8 caught and 6 missed; it is report-only. The designated environment test fails for five rounding mutants; three always-reject mutants are caught by normal-path tests in the same layer. Local cargo-mutants was used only with --list --diff; the 17-entry scope matches, and no additional patch is proposed.

[C6 review](evidence/root/coverage-review.md) distinguishes actual positive ARM DA records from the reproduced cargo-crap blind spot that reports 100% for uncompiled functions. Both x86-only and concatenated coverage were recomputed; percentage alone is not execution evidence.

## Local verification and disassembly boundaries

[Local commands](evidence/local/commands.jsonl) and logs record 143 core unit tests, 20 doctests per feature set, 6 CLI tests, 23 FFI tests and 47 wheel Python tests passing. The Python Rust lib harness has zero tests and only supplies build evidence. Functional Python evidence uses a wheel built from the tested source, installed in a clean venv. Local C smoke printed success; an MSVC C4819 code-page warning is preserved as non-failing diagnostic output.

The 266-line public API matches. Public API/header/error declarations have an empty baseline-to-tested diff. Initial raw cbindgen 0.29.4 comparisons failed solely because two leading comment lines retained CRLF from the Windows config checkout. CRLF-to-LF normalization alone matches the committed blob hash; no declaration or semantic content is removed. Failed comparisons are retained. A final regeneration using the exact LF config blob from the tested commit, copied into the audit work area, produces a header byte-identical to the committed blob (header-lf-regen.log; all three steps exit 0). [Test review](evidence/local/review.md) covers X5 and the meaning of new document-contract tests.

[ARM/X3 report](evidence/arm/arm-findings.md) provides every inspected F3 return/unwind route, F5 mappings, and disassembly excerpts. The actual tested release rlib was cross-built locally with rustc 1.99.1 / LLVM 23.1.1. It is not an ARM execution or a disassembly of CI's rustc 1.100.1 output; conclusions are bounded to the inspected binary. Runtime evidence on the two ARM runners is separately supplied by CI. No post-restoration FP arithmetic was observed.

All three default library expansions plus core internals are byte-identical between snapshots without token removal. X4 therefore uses the explicit no-measurement exemption. A local Git sh clone error required an isolated archive export of the three crates plus root manifests/lockfile; failed attempts remain visible, while only the successful final workspace expansions support acceptance. All build, temporary, venv and delivery files stay in the designated work area.

## Delivery and user-only work

[delivery-qa.md](delivery-qa.md) records source cleanliness, redaction, skipped/warning review and extra format checks. [SHA256SUMS.txt](SHA256SUMS.txt) hashes the final redacted delivery, excluding itself. Full CI logs, wheels, binaries and archives remain outside the public delivery. Acceptance commands retain exit codes including failed fallbacks. No source edits, commits, pushes, CI triggers, tags or merges were performed; the original repository was not modified.

See [user-only.md](user-only.md) for exact pending material-test, Python-parity and private-checker commands. The agent did not read data/, process ISO materials or run the private checker. These pending items are separate from D1's FAIL.

## Parking lot (recorded only)

1. Future compiler motion of register-only FP work across the guard remains a risk; it was not observed in this product disassembly.
2. Multi-target CI test commands lack --no-fail-fast.
3. The allowed test list is duplicated across three jobs.
4. quality_v1_smoke.c is not built by a workflow.
5. Some tests assert only is_err rather than the reason.
6. Linux worker environment inheritance/per-unit qualification belongs to WP4a.
7. The unsupported-architecture no-op guard can still receive assumed 100% coverage.
8. numeric_guard module wording says it does not change the mode despite register-write helpers.
9. ROADMAP execution-order wording remains for later review.
10. In-call FZ has unit-only protection, already accepted by the user.
11. The C ABI rejection test lacks an RN-success assertion; same-layer normal-path tests catch always-reject mutants, and the user chose not to add a test.
12. The retained ROADMAP no-AVX2 skip sentence does not describe the new ARM scalar test precisely.
