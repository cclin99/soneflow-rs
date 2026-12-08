# WP4b step B, round 2 independent acceptance

Date: 2026-12-08 (Asia/Taipei). Reviewer: Astra (gpt-6-astra). Tested commit: `46071f745e82dc5c697222ffbbf5463d3d8f1980`; baseline: `ba5c85c`. **FAIL: one blocker, zero corrections, zero new parking items.** All required checks completed despite the blocker. No product edits, commits, pushes, performance measurements or ARM execution.

## Results

| Gate | Result | Evidence |
|---|---|---|
| R2-V1 | PASS | New test both features, both counter mutants killed at the specified final assertion; source review and metrics |
| R2-V2 | FAIL | Requested Linux ARM/macOS/x86 order is correct; new P6 unused_mut violates the any-configuration prohibition |
| R2-V3 | PASS | All five execution steps and five list steps match the comment; setup steps match; YAML noncomment text identical |
| R2-V4 | PASS | G7 paths and new R13 match source; 10 guard + 3 type 2a + 10 type 2b = 23; lib 12 per feature |
| R2-V5 | PASS (specified regression matrix) | Four-file scope; no product/API/lock/header change; fmt, 12 clippy checks, 2 lib suites, 2 CI lists, 5 Python checks pass |

## Blocker B2-1: newly redundant mutability on other architectures

`soneflow/tests/hash_gate.rs:328-329` declares mutable sharpness_asserted on every non-aarch64 architecture. Subsequent pushes are exclusively x86_64 (:330-334) or aarch64 (:335-343); other architectures only read this binding. Baseline initialized an empty Vec and unconditionally pushed scalar, so its mutability was needed. Moving that push into assert_scalar_sharpness left the caller unnecessarily mutable.

The paired `p6-base-projection.rs` / `p6-projection.rs` checks compile the projected other-architecture local branch on the host with `rustc --emit=metadata -D warnings`: baseline exit 0, HEAD exit 1 (`variable does not need to be mutable`, unused_mut). This is a **host-compiled branch projection, not a third-architecture whole-crate cross-build**. The original cfg branches, absence of any other mutation, and baseline diff establish the finding. BRIEF-B section 1 prohibits unused warnings in any configuration; R2-V2 explicitly applies that rule to P6. Absence from CI does not exempt it. P6 is blocking rather than a parking item.

## R2-V1: stream specific loudness

The test begins with the hardware-based require guard. Explicit scalar/SIMD backend arguments avoid the process-global force flag. The three copied signal function bodies are character-for-character equal after module indentation/visibility adjustment; both FS constants equal 48000. The complete end-to-end set is bursts and onset. Other synthetic signals are not members of that end-to-end set.

Each backend resets recorder and counter, pushes 480-sample chunks, then flushes sharpness. Nonempty records and equal counts are asserted. Every `[f64;240]` is compared element by element against scalar at rtol 1e-10 / atol 1e-12, with NaN failure. Both signal metrics are printed and tolerance checks completed before final positive SIMD-block assertions at :1170.

The additional SharpnessRecord spec array exists only under cfg(test). The existing emitter.rs:442 observation point is unchanged; no product observation point was added or moved. T9 retains full struct equality and drained-recorder checks while adding the array equality condition. This is within the expressly adjudicated scope.

Both feature builds pass the new test. Each isolated mutation runs it once: delete the counter write; change the SIMD run to scalar. Both exit 101 at the named test's :1170 with the exact bursts no-SIMD-block panic, rather than an unrelated failure. The counter-removal copy emits a dead_code warning for the deliberately orphaned recorder function; it is mutation-only, not a tested-source warning.

On aarch64, cfg includes this test and the hardware NEON guard succeeds. At step B, non-x86 TolKernel::new_pair ignores the SIMD argument and constructs Scalar; counter writes are x86-only. Both signal comparisons therefore predict zero differences and equal nonempty records, then the bursts zero-counter assertion fails. Both ARM targets and features compile the test successfully. **Execution and zero metrics on ARM are source predictions, not measured ARM results.** This matches R13 type 2b, green at D (potentially C if explicit backend and counter are connected).

### E1.3 freshly measured metrics

new-test-0/1 means default/internals. Integration metrics come from this round's CI-list regression, not the implementer's report. Total and specific loudness are shown separately.

| Run | Quantity and signal | Max abs | Max relative | Worst diff/tol |
|---|---|---:|---:|---:|
| new-test-0 | stream n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| new-test-0 | stream n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| new-test-1 | stream n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| new-test-1 | stream n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| integration-internals | batch n bursts | 3.082e-13 | 5.251e-14 | 5.240e-4 |
| integration-internals | batch n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| integration-internals | stream n bursts | 3.082e-13 | 5.251e-14 | 5.240e-4 |
| integration-internals | batch n onset | 2.061e-13 | 8.975e-15 | 8.971e-5 |
| integration-internals | batch n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| integration-internals | stream n onset | 2.061e-13 | 8.975e-15 | 8.971e-5 |

## R2-V2: requested order and x86 equivalence

Linux aarch64 with dump=0 and REQUIRE_NEON=1 prints scalar values, asserts scalar and tail at :277/:279-282, asserts scalar sharpness at :299 through :193-196, then reaches :301 -> :207 -> common/mod.rs:157 and fails the NEON guard. The three constants and messages are unchanged. macOS dump-only reaches :269 -> :207 -> common/mod.rs:157 before return. These are static control-flow conclusions, not runtime claims.

x86 preserves scalar, tail, AVX2, AVX2 tail assertion order; loudness asserted output; scalar sharpness and AVX2 sharpness assertions; sharpness asserted output. All four baseline/HEAD by dump=0/1 hash_gate runs pass. All program output is literally equal in each mode, including both asserted lines. Raw Cargo streams differ in build/source/target/timing metadata and remain preserved in hash-raw-*.diff. Removing only Cargo Compiling/Finished/Running/build-lock-wait metadata and substituting harness elapsed seconds yields byte-for-byte equal complete normalized output. No program output, ordering or number was ignored. See hash-comparison.json, hash-program-*.txt and empty hash-normalized-v2-*.diff. All frozen constant declarations are identical; EXPECTED_NEON* remain zero placeholders.

## R2-V3/V4: workflow and red-list revision

Exactly five execution steps have continue-on-error and --no-fail-fast; five list-only steps have continue-on-error only and execute no tests; the three setup steps have neither. Setup failure stops ordinary subsequent steps. Removing comment-only lines leaves exactly identical YAML text. Test lists remain a subset of ci.yml without prohibited tests.

G7's revised paths and line numbers match. R13's :1170-1173 assertion, first failure at bursts and both-feature lib inclusion match. Other frozen entries' source files are unchanged, and the recorder extension does not alter their decisions. The revised 23 is a count of unique tests, not feature/runner invocations: 10 guards, 3 type 2a, 10 type 2b; 12 lib reds per feature. No newly predicted ARM-passing test; T9 remains passing with its stronger literal, and the extreme-input test still uses its original four fields. P6 is outside these two ARM runner red sets and separately violates the any-configuration rule.

## R2-V5: requested regression

Exactly the four permitted files changed; both src files are cfg(test)-only. Product calculations, public-api.txt, Cargo.lock and FFI headers are identical. No added lint exemptions or unsafe; Option::expect is not a lint exemption. fmt passes. All 12 host/Linux ARM/macOS ARM by default/internals by all-targets/lib clippy -D warnings checks pass. Both lib suites pass 191 tests. The two CI integration lists pass 37 and 48 tests, respectively, with one existing explicit ignored test each; ignored tests are not counted as executed passes: dump_py_bitwise_contract_hashes is a manual freeze, and silence_throughput_within_20pct_of_sine is a performance test. The cross-Linux filter-bank hash comparison in simd_parity only prints on Windows; its not-Linux message and differing values are not this round's failure and do not prove Linux cross-architecture hash parity. public_api, module_graph, arch_check --skip-crap, fnmetrics and ci_test_lists all exit 0. CRAP was explicitly skipped; no coverage, CI or performance claim.

## Boundaries and delivery

Only the requested R2 regression matrix was run. P5/P7/P8 were not reverified or repaired. No new parking items. No prohibited ISO test/checker, data read or official material processing. The following are user-only commands, not PASS evidence:

```powershell
# User only, from soneflow; not run by the agent:
cargo test --test annexb --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, from repository root; not run by the agent:
python private/tools/iso_material_check.py --check
# User only, from soneflow-py; not run by the agent:
python -m pytest tests/test_parity_mosqito.py
```


Generators/setup_env and other parity tools were not run. No ARM execution, CI run, expanded doc/FFI/full unittest matrix. Seven required input prefixes match; original complete input/source SHA-256 values are in initial-hashes.json/source-hashes.json, distinct from redacted delivery hashes. R1 evidence and its receipt, inputs and tracked repository content remain unchanged. HEAD, baseline and both mutations have separate fresh target directories. commands.jsonl/exit-codes.md record commands, exits, cwd, environment and logs. The initial sandbox write denial and authorized retry are recorded in environment-note.txt.

Delivery is processed by redact_paths then --check --strict, with skipped/warnings reviewed and manual unknown-path inspection. All delivered files are UTF-8 text, no binary/ZIP. integrity-manifest.json hashes final redacted files and external receipt, excluding only itself. See delivery-audit.md and final-preservation.json. READY-FOR-RECEIPT means delivery is complete; the product verdict remains FAIL.
