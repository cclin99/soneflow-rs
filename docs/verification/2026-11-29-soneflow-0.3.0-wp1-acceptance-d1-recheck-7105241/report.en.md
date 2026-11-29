# soneflow WP1 independent D1 recheck

**D1: PASS. Overall WP1 verdict for `7105241b030372372a681ddc4b567c888a2b8c16`: PASS, retaining accepted limitations and user-only pending checks.** All four items pass: diff scope, bilingual replacement and adjacent claims, three tools, and live CI metadata. Reviewer: Astra (gpt-6-astra), 2026-11-29 Asia/Taipei. This round only performs those four checks; numerical, disassembly, mutation and per-file CI acceptance were not rerun.

| New check | Verdict and evidence |
|---|---|
| 1 Diff scope | PASS. Parent d2219079c5167a3c8801c814280e2ce121446cd6. Full diff changes only line 39 of each README, one deletion/one addition each. No product, test, CI or other documentation changes. See snapshot, diff-numstat and diff stdout evidence. |
| 2 Wording | PASS. “and its speed has not been measured” and “速度也還沒有量測” agree and withdraw the unsupported cross-architecture ordering. In the current WP1 product-snapshot context, ARM speed has not been measured. Historical temporary-patch probes are explicitly distinguished below. |
| 3 Tools | PASS. Fresh doc_pairs --check: ok; contract_tests: ok (111 tests); redact_paths --check docs: clean; all exit 0. contract_tests checks source references, not execution of 111 tests. |
| 4 Live CI | PASS. Read-only gh api independently retrieved run 46266355960 and its jobs. Full head SHA matches; workflow_dispatch, attempt 1, completed/success; all 15 jobs completed/success. See evidence/jobs-summary.md and raw metadata. No logs/artifacts downloaded or CI triggered. |

## Every claim on line 39

| Claim | Evidence and boundary |
|---|---|
| ARM batch and stream use checked scalar | Inherited C2/F2/F4/F5 source, build and execution evidence; this round proves product code unchanged. |
| Linux ARM and Apple Silicon macOS in CI | Fresh test/ffi/py jobs include ubuntu-24.04-arm and macos-15. Runner architecture and actual execution contents remain inherited C1/C2 evidence; metadata is not a fresh test-count audit. |
| No ARM fast path or NEON | Inherited F4, unaffected by wording change; absence of optimizations does not establish universal speed ordering. |
| Speed not measured | Applies to the accepted product snapshot. Prior report/documentation-review explicitly record no ARM performance measurement. Plan section 8.2 had a historical probe using an earlier temporary patch on specific shared runners. The sentence is not proof that no ARM probe ever existed; that old probe is not a measurement of this snapshot. Its measurement material was not reopened or processed here. |
| Linux ARM frozen hashes asserted bitwise | Inherited C3/C4 raw Rust/Python logs and constants, valid under the confirmed zero product/CI change. |
| macOS no frozen values, hash checks only print; differing libm | Inherited C3 and documentation review. Applies to frozen-value checks, not all macOS assertions. Different library provenance is the existing design rationale, not fresh proof that libm alone explains every bit difference. |

The unchanged adjacent claims remain supported with these boundaries, in both languages.

## Individually inherited results

Every row below is a prior d221907 result carried forward to 7105241 solely because this round verifies the two-line README-only diff. These are not newly executed results. Sources: [prior report](../2026-11-29-soneflow-0.3.0-wp1-acceptance-d221907/report.en.md) and [documentation review](../2026-11-29-soneflow-0.3.0-wp1-acceptance-d221907/evidence/root/documentation-review.md). D1 is replaced by this recheck. D2 tools are fresh, but contract-test semantic inspection is inherited.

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
| D2 | PASS | Local document tools and semantic review | Document tools pass and named new tests actually check their promises. |
| D3 | PASS | Public prose/comment/commit review | New prose concerns project behavior/procedure, with no official-material findings or commentary. |

## Limitations, delivery and parking lot

F6 retains the user's accepted limitation: A 14 caught/1 unviable, C 2 missed; 12 caught mutants had integration failures and two FZ mutants were caught only by a unit test. Integration coverage is not claimed for all. Three always-reject C ABI mutations were caught by normal-path tests at the same layer rather than the rejection/flags test; no additional tests added. X4 remains an X3-based measurement exemption, not a new performance value. F3 remains limited to the previously inspected toolchain artifact. macOS still has no frozen hashes and ARM has no fast path/NEON. All previous limitations and 12 parking-lot entries remain applicable. No new out-of-scope findings or fixes.

ISO/data checks, Python parity and private ISO checker remain **user-only, pending, not failures**. No data/ or ISO material was read, no checker run and no output processed. Exact user commands are in [user-only.md](user-only.md). This is not ISO conformity, complete material validation or release authorization.

All three tool sources were reviewed before execution and documented contract source targets were checked to exclude data/private (evidence/tool-safety.txt). Before/after repo porcelain outputs are empty. No product/test/document edits, commits, pushes, tags, merges or CI triggers; original working repository and previous delivery untouched. commands.json and evidence/ retain argv, stdout/stderr and exit codes. See delivery-qa.md for redaction and format inspection. SHA256SUMS.txt covers final redacted delivery bytes excluding itself; input-identities.json records original input identity hashes.
