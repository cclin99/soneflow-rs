# Checking that the sharpness tests detect regressions

> 對照／Pair: [中文版](TEST-EFFECTIVENESS.zh-TW.md) · source: en · synced 2026-12-19

Run these commands from the workspace root with the native stable Rust toolchain.
The first command builds the unit tests and populates the dependency cache.
The control runner uses offline mode.

~~~sh
cargo test --locked -p soneflow --lib --no-run
python tools/check_sharpness_controls.py
python -m unittest tools/test_sharpness_controls.py
~~~

The runner requires every named T7, T7b and T9 test to pass exactly once.
It then builds temporary copies of the test crate using the dependencies
from the normal debug build. The checkout stays unchanged. A nonzero exit
alone is insufficient. Each fault must fail the specified test with status
101 and the intended diagnostic.

| Change in the temporary copy | Required observation |
| --- | --- |
| Replace stage 5 by a second stage 3 | T7 rejects the scheduled event even though the case count is unchanged |
| Change the recorded sharpness from 4 to 5 | T9 reports the first differing field and its actual and expected values |
| Exclude sharpness from equality | The negative test reports that the comparison accepted an invalid record |

The case specification lives separately from the case generator. T7 checks
the backend, floating-point environment, API order, event coordinates,
injected bits, filter and tail fault signatures, and executed write count.
T9 compares the complete records. Its negative tests use the same decision
function as the normal test. The optional SONEFLOW_T9_FULL=1 setting only
changes the diagnostic. Other modules must not rely on this test-only code.

## Evidence boundaries

1. Use probes to select a design. Freeze expected cases, failure reasons and
   acceptance criteria before inspecting candidate results.
2. Test a known good implementation and a deliberately faulty one. Keep
   compilation errors, missing tests, skips and unexpected panics separate
   from a detected fault.
3. When changing a test, keep a check outside its implementation. Explain
   any intentional change to the expected case list or mutation sites.
4. For independent acceptance, reconstruct the baseline and candidate
   from fixed sources in separate clean build directories. Record toolchain,
   configuration, source and binary hashes, named outcomes and raw logs.
   Use an independently specified oracle. Do not reuse a probe executable
   or the implementation's case generator as the acceptance reference.
5. A broken control invalidates the claims that depend on it. Preserve the
   original evidence and identify the affected cases before rerunning.
   The CI control runner is a regression check, not an independent sign-off.

The regular unit tests run on all test platforms. The additional mutation
step runs on the native Ubuntu x86-64 job. Its explicit mutation sites
cover test-only code that a default mutation scan can omit. If the code
moves, a missing or ambiguous site must fail the check.
