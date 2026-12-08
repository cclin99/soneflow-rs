# WP4b step B — independent acceptance round 3

Overall **PASS**, zero blocking findings. This accepts only the two unused-item fixes and the specified regression checks under the user's R3 ruling. It does not assert that riscv all-targets compilation is green, or supersede R1/R2 conclusions outside this narrow scope.

Tested commit: `0a67bd5d67324ece4b0626fc702ff0173cc382f5`; previous round: `46071f7`; third-architecture error baseline: `65b0edd`. Date: 2026-12-08 (Asia/Taipei). Independent verifier: Astra. No product changes, commits or pushes.

Fixed completion conditions: snapshot/input/scope verification; all R3-V1–V3 judgments; bilingual reports and evidence; redaction/integrity checks with R1/R2 unchanged. No exploratory probe or additional target was needed.

| Gate | Result | Evidence |
|---|---|---|
| R3-V1 | PASS | `logs/scope-*`: exactly one commit, two files, +4/-1; no product/API/lock/FFI change or added allow/expect |
| R3-V2 | PASS (comparison) | `riscv-comparison.json`; both feature configurations have identical complete diagnostic multisets; four clippy invocations exit 101 |
| R3-V3 | PASS | fmt and all six x86/ARM clippy invocations exit 0; asserted lines exact; simd_parity 6 passed; static ARM order and both architecture test sets unchanged |

## R3-V1

The exact diff is preserved. On x86_64 the sharpness binding stays mutable. On neither x86_64 nor aarch64 it becomes immutable. The preexisting aarch64 binding at :299 and its control flow are untouched. `simd_parity_signal` gains only an x86_64/aarch64 cfg. No exemption was added. Full diff numstat, rather than a hand-picked file list alone, establishes that every other tracked path, including `soneflow/public-api.txt`, is unchanged.

## R3-V2 and parking items

Both default and internals builds at both snapshots returned **101**. Each has 14 errors: thirteen `E0433` references to missing `fpenv` in `fp_environment`, and one `field frames is never read` in the lib-test target. The compiler also emits the same E0433 explanatory failure-note, giving 15 compiler-message records per configuration. Cargo's compile-failed summaries and build-failed warning remain in full stderr logs. They are not reported as successful commands.

Normalized full diagnostic multisets are equal, not merely their counts. Comparison preserves message, level, code, nested children, primary/secondary source spans, source text, labels, columns and suggestions. Only snapshot root paths and line/byte locations are normalized; duplicate rendered diagnostics are preserved separately as text. No error/warning is filtered. New and removed sets are empty in both configurations. Neither new unused_mut nor unused simd_parity_signal remains.

Parking P-R3-1: baseline `fp_environment` has 13 missing-fpenv errors on riscv64. Parking P-R3-2: baseline lib-test `frames` is unused on riscv64. Both were reproduced at `65b0edd`, are unchanged at HEAD, and are explicitly deferred by the user. They are not new B/B2 blockers and were not repaired. Corrections: none. Blocking findings: none.

## R3-V3

All six clippy commands (host x86, aarch64 Linux, aarch64 Darwin; default/internals; all-targets; -D warnings) and fmt return 0. The x86 hash gate passes with REQUIRE_AVX2=1 and HASH_GATE_DUMP_ONLY=0. Its two asserted lines exactly match the brief. The internals simd_parity run under REQUIRE_AVX2=1 reports 6 passed / 0 failed.

On Linux aarch64 in assertion mode the sequence remains scalar at hash_gate.rs:277, scalar tail :279–282, scalar sharpness :299 through :193–196, then the NEON guard :301 -> :207 -> common/mod.rs:157. On Darwin dump-only mode it remains :269 -> :207 -> common/mod.rs:157 before return, as R2 established. This is source analysis plus cross-compilation, not measured ARM execution. The exact pre/post source transformation in static-checks.json proves there are no hidden changes in either file.

All test declarations/attributes are identical. The sole helper cfg is true on x86 and aarch64. Its three calls at :303, :352, :447 are gated by x86, aarch64, and either respectively. Six x86 tests were enumerated at 46071f7 and HEAD; their complete --list stdout is equal. The six ARM tests are unchanged by static proof and both cross-target feature builds compile; no ARM binary was run. Test names and cfg attributes are recorded in static-checks.json.

## Execution and delivery boundaries

Each snapshot used its own fresh CARGO_TARGET_DIR; previous (46071f7), baseline (65b0edd), and HEAD binaries could not substitute for one another. The first cold riscv build took several minutes; process observation showed progress from libc to thiserror build scripts, so it was allowed to complete. There was no killed process, retry or omitted check. A default-permission process-inspection call was denied; the read-only inspection was repeated with authorized escalation. This was an observation-tool permission issue, not a build failure. Verification writes were authorized through escalation from the start. Compiler JSON mode was added only to retain machine-readable diagnostic detail.

`commands.jsonl` records argv, cwd, explicit environment, UTC start and exit for each scripted verification command; `logs/` holds complete stdout/stderr. Preflight source/brief reads and read-only process observations are session tool records, not product checks. `source-hashes.json` means original unredacted source bytes. `initial-preservation.json`/`final-preservation.json` mean original inputs and previous-delivery bytes, including both earlier receipts/manifests. Delivery manifest hashes instead mean the final redacted files; it includes the R3 receipt and excludes only itself. Read-only receipt verification should enumerate the manifest scope, check every size/hash, ensure no unlisted file, and recheck protected-file hashes.

No R1/R2 passed matrix was rerun beyond the R3 brief. No extra architecture, benchmark, ARM/riscv execution, CI, public-api tool matrix, mutation testing, forbidden ISO/data access, checker, or Python parity was performed. All-targets clippy compiles test code; it does not execute those tests. No official material was read, quoted or delivered. All newly delivered files are textual UTF-8; no binaries or archives are included. Path-redaction and manual inspection results are in delivery-audit.md and manual-path-review.json. The ISO checker is explicitly user-only and is not claimed as passed. Optional user commands (not R3 evidence):

```powershell
# User only, repository root; not executed by agent:
python private/tools/iso_material_check.py --check
# User only, soneflow; not executed by agent, outside this R3 matrix:
cargo test --test annexb --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, soneflow-py; not executed by agent:
python -m pytest tests/test_parity_mosqito.py
```

Delivery tooling correction: the first supplemental path scanner stopped finalization with false positives from JSON escape sequences. The candidate evidence is retained in manual-path-review-v1.json and path-scan-v1-correction.json. A corrected JSON-decoding, boundary-aware scanner resolved these; no product test was rerun or criterion changed.
