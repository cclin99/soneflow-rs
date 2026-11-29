# D1 / D3 source review

D1: FAIL (unsupported general performance wording). D3: PASS. Review basis: the complete public-document diff, product-comment diff, nine commit messages, and new test/workflow comment scan, all restricted to the baseline-to-tested range. Astra local_regression independently reviewed the documents and commit messages and agreed with the performance finding and D3 conclusion.

| Public statement / changed location (both language files where present) | Independent evidence / boundary |
|---|---|
| README current boundaries: ARM batch/stream compute on scalar checked path | numeric_guard FPCR RMode branch; read_unit_mxcsr returns None on ARM; compiled ARM source and ARM CI functional tests (F2/F4/F5, C2) |
| README / ROADMAP: both ARM platforms are in CI | workflow matrix plus live run 46254458749 head and job records (C1) |
| README: no fast path, no NEON | read_unit_mxcsr and target-gated x86 implementation (F4) |
| README: therefore slower than x86-64 | NOT established as a general statement. Lack of these optimizations does not prove ordering across all x86 and ARM machines/workloads. Plan 8.2 records a historical probe on specific shared runners and an earlier temporary patch; it is not a new measurement of d221907 and was not treated as independent acceptance evidence. No ARM performance run was requested or performed. |
| README / ROADMAP / contracts / release checklist: Linux ARM frozen hashes asserted | hash table diff and explicit Rust/Python assertion lines in live run (C3/C4) |
| Same documents: macOS frozen-value checks only dump | platform table has no macOS entry; workflow sets dump-only; live Rust and Python log identifies dump-only (C3). This concerns frozen output values; other test assertions still execute. |
| macOS libm differs from glibc | platform-specific library provenance explains why a universal frozen-value contract was not adopted. Current CI shows different synthetic hashes; this is not a proof attributing every bit difference exclusively to libm. The detailed five-function probe remains historical design rationale, not a fresh WP1 measurement. |
| Contracts: FZ during stream, FPCR/FPSR restored including entry-state combinations | tests/fp_environment.rs restoration test plus denormal unit test; both ARM CI runs; actual rlib control flow (F3/F5). FZ during the call is unit-only as already accepted by the user. |
| Contracts: ARM scalar dispatch, same backend properties | simd_parity automatic_dispatch_is_the_scalar_backend and both ARM executed result (F5/C2) |
| Contracts: non-RN batch/quality error, creation flag, plain push/flush compute, runtime main-loudness rounding | fp_environment tests, numeric_guard unit test, checked slope test, and main_loudness_rounding; both ARM CI results (F5). |
| Release checklist: explicit ARM hash assertion must be read; Python freeze from ARM dump | live hash output and independent two-run dump comparison (C3/C4); future release checklist is a procedure, not a statement that this round released anything. |
| ROADMAP §5: prior compile/environment/guard/hash gaps closed | cross clippy/check, runtime tests, FPCR guard, explicit hash records (F1–F5/C1–C4). |
| ROADMAP: fast path and NEON remain future work | product target gates and no implementation of ARM fast qualification (F4). |
| CHANGELOG Unreleased: supported ARM operation/error/restoration; x86 behavior unchanged | functional tests, ARM disassembly, and X1/X3/X5. Version remains 0.2.1; title 0.3.0 describes planned work, not a version bump. |

The last three commits change only `.github/workflows/ci.yml`, `soneflow-py/tests/test_smoke.py`, and four documents (two contracts and two roadmap files). `last-three-file-scope.log` records the independent exact list; no product source is in that range.

D3: added/rewritten public prose concerns this project's platform support, checks, floating-point behavior, or development procedure. No finding or commentary about official source/standard/Annex material was introduced. Existing licensing/scope mentions are not a new material analysis. No licensed material was opened to make this judgment.

Parking-lot wording: ROADMAP's retained sentence that simd_parity skips on machines without AVX2 does not describe the newly added ARM scalar-dispatch test. The individual x86 AVX2 comparisons remain target-gated. This existing adjacent wording is recorded for later correction, without modifying the frozen snapshot.
