# Local execution details

All cargo targets: work-local/target. TEMP/TMP/TMPDIR: work-local/tmp. DUMP_ONLY=0 and REQUIRE_AVX2=1 for all numerical checks. Every test invocation is explicitly allowed by acceptance section 1; no excluded data test was executed, and no ignored test was explicitly enabled. py_contract_dump's normal invocation remains ignored; stream_contract's timing test is ignored by its original annotation.

Python setup commands (exit codes in venv.log and pip-tools.log): python -m venv work-local/venv; work-local/venv/Scripts/python.exe -m pip install maturin pytest. The venv was newly created for this acceptance. Wheel build/install/pytest commands are recorded in wheel.py and individual logs. No pytest cache or Python bytecode is written into the source tree.

API/error invariance: git diff --exit-code 1d0cd5b d221907 -- soneflow/src/error.rs soneflow/src/core/calc_slopes/checked.rs soneflow-ffi/src soneflow-py/src soneflow/public-api.txt soneflow-ffi/include/soneflow.h returned 0 with no diff. This covers the existing Rust error variants/code mapping, C ABI constants, and Python error translation. cbindgen reports exactly 0.29.4. Generated header is written to work-local/soneflow.h, never overwriting the checked-in header.

C smoke supplementary check uses the CI MSVC command, with explicit /Fo and /Fe to work-local and DLL lookup via PATH. C4819 codepage warnings are retained in the log; they are not numerical failures. No source was edited.

Header comparison: raw checkout/generated and git-blob/generated comparisons were unequal, so both initial byte-comparison logs retain EXIT_CODE=1. Inspection found only newline differences: checkout has 371 CRLF, committed blob has 371 LF, generated output has 2 CRLF inherited from cbindgen.toml multiline header plus LF in the generated body. Normalizing CRLF to LF only gives identical SHA-256 d15241c28cd21dd8405f37ed97b2fe01887d2e79f97490e11db462ebad6cb60a (header-normalized-compare.log, exit 0). Header API content matches exactly; do not claim raw binary identity.

D2 actual results: doc_pairs.py --check exit 0 / ok; contract_tests.py exit 0 / 111 named tests; redact_paths.py --check docs exit 0 / clean, no skipped or warnings. arch_check.py --skip-crap exit 0 (CRAP deliberately not checked here; C6 separate), fnmetrics.py --check exit 0 (no functions exceed CC15/PLOC80). Product stream/mod.rs line count is 694.

Follow-up exact-byte header check: supplied cbindgen 0.29.4 the exact LF config blob from d221907 (written only to work-local/audit-cbindgen.toml) and regenerated to work-local/audit-soneflow.h. The result is raw-byte identical to the committed header (SHA-256 d15241c28cd21dd8405f37ed97b2fe01887d2e79f97490e11db462ebad6cb60a). All git-show/cbindgen steps exit 0; see header-lf-regen.log. This independently confirms Windows checkout newline provenance of the initial differences. Original byte-comparison failures are retained.

Final local summary / 本機總結:
- X1 PASS: debug/release Rust hash gates explicitly assert scalar and AVX2 with both initialization modes; internals SIMD parity passes; clean-venv wheel pytest passes 47 tests, N hashes explicitly asserted on (win32, x86_64) for Zero and MosqitoTail.
- X2 PASS for permitted checks: 143 core unit tests, both 20 doctests, 6 CLI tests, both CI integration lists, 23 FFI integration tests with test-panic, public API 266-line check, exact LF-config header regeneration, unchanged error/API diff. Python Rust --lib contains 0 tests; the 47 wheel Python tests supply actual Python execution. Local MSVC C smoke prints smoke ok. Forbidden data tests remain user-run.
- X5 PASS: each changed old test/helper hunk reviewed, no x86 assertion removal/relaxation; see review.md.
- F4 tools PASS: arch_check --skip-crap and fnmetrics --check exit 0; stream/mod.rs product count 694. Static F4 belongs to ARM examiner.
- D2 PASS: doc_pairs ok, contract_tests 111 references, redact docs clean (no skipped), and new rows mapped to assertion semantics.
- Independent cross-check: C6 PASS based on positive raw ARM coverage hits; D1 FAIL for unqualified README claim slower than x86-64; D3 PASS for added public prose/comments/commit messages. See docs-crosscheck.md.

產品/測試/文件未改；git status --porcelain 為空。No source changes. Initial header byte comparison failures are explained and superseded by exact raw-byte match from LF config, not hidden. No ISO/data tests, local mutations, pushes, or CI triggers were performed.
