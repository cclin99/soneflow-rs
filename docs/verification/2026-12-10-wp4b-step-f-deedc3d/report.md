# Independent acceptance of WP4b step F
> 對照／Pair: [中文版](report.zh-TW.md) · source: zh · synced 2026-12-10

**Overall PASS. E4.8 PASS within this local round. Product blockers: 0. Environment blockers: 0. Corrections: 1. PF-1–PF-7 remain for the owner to disposition.**

Tested snapshot: `deedc3d60b9ded6dc4ecf61bbf69d544c2b5eb55`; baseline: `2d40746`; brief date: 2026-12-10 Asia/Taipei. The designated Astra reviewer independently checked current source and newly executed results. The implementation report was a claim inventory, never evidence. No tracked source, inputs or brief was changed; no commit/push or ISO-material processing occurred.

| Check | Result | Evidence and limit |
|---|---|---|
| V1 | PASS | Four commits, thirteen permitted files; protected diff empty; comments/description only; published changelog history untouched. Distinct base/c1/c2/c3/final target directories. All per-commit fmt, clippy, warning-free rustdoc, doctests and doc_pairs passed, including c1 internals additions and c2 ARM cross-clippy, py_compile and hash gate. commands.json, scope logs, structural-checks.json. |
| V2 | PASS | V2-facts.md independently checks facts 1–10. Both NEON stages exist in batch fast/checked and stream; signal-limited tolerances cover stream total only and batch total+specific; no scalar switch exposed by C/Python. |
| V3 | PASS | V3-changes.md and full diff. English/Chinese meanings match, dates are 2026-12-10 and source labels unchanged. Measurements, required historical text and release-checklist line 16 preserved. Hash-order comment baseline 305–308 maps to final 309–313. |
| V4 | PASS | V4-claims.md contains 109 sentence rows including internals.rs:41 and actual NEON re-exports. F64x4 sharing/intrinsics checked. No new unmeasured speed, universal tolerance, NEON/scalar bitwise-equality or unverified numerical-cause claim. |
| V5 | PASS | V5-old.md, V5-avx.md and V5-independent.md classify every hit; raw outputs retained. No current out-of-scope scalar-only/unfinished-NEON architecture claim remains. Explicit internal-comment exceptions follow BRIEF §2. |
| V6 | PASS | Both final feature sets: check, clippy on host/two ARM targets, rustdoc and doctests. fmt, hash_gate, public_api and all specified Python/document tools completed; command/exit/output records included. Corrections to evidence routing are preserved below. |
| V7 | PASS as prediction | V7-prediction.md checks the bd666f1 §5 forecast and deedc3d continuation: 19 jobs, unchanged hashes, 164 references, semver/MSRV expectations agree with source. Final remote CI not observed. |
| V8 | PASS, no blocker | V8-parking.md reviews PF-1–PF-7 without expanding implementation or testing. |

## E4.8

| Required method/threshold | Result | Evidence |
|---|---|---|
| doc_pairs.py --check | PASS | Per-commit doc-pairs logs and doc-pairs-final |
| redact_paths.py --check docs | PASS | Actual delivery redaction followed by strict folder and whole-docs checks; delivery-redaction-commands.json and logs. Strict exceeds the plan threshold. |
| Every named location no longer says ARM is scalar-only | PASS | V3/V4/V5 and scope diffs; existing behaviour contracts already name NEON and were not modified. |
| Documentation/comments/description only; Unreleased entry | PASS | Five scope logs, full diff and structural comparisons; thirteen-file list included. |

Baseline/c2/final newly built Windows hash gates have identical six synthetic hash lines and both asserted lines (hash-comparison.json). Each doctest configuration passes 29 tests. The tools unittest suite passes 334 tests and public_api matches 299 lines. Cross-target clippy proves compilation, not ARM runtime results. The 164 equal English/Chinese references are a reference count, not local execution of 164 contracts.

## Correction and recovered execution issues

C-1 / PF-2: the explicitly retained ROADMAP:65 AVX2 dispatch-call-site clause is imprecise because common dispatch uses cfg(any(x86_64,aarch64)). The brief required preserving that clause; the new NEON clause is correct. This is a correction, not an F blocker; source was not edited.

The original public_api command failed because its default doc location ignores the alternate target directory. The already-running driver's first fallback also selected doc instead of doc/soneflow. Both originals remain. After internals docs, default-feature rustdoc was freshly rebuilt and the native --doc-dir option pointed to doc/soneflow passed. Internals docs were not accepted as the public API baseline.

The first whole-docs strict scan found this round's newly written, not-yet-redacted Cargo logs. Delivery redaction then removed those paths; strict folder and whole-docs reruns passed. The original failure is retained, not hidden. The two git grep exit-1 results mean no binding scalar switch / stationary SIMD match. CRAP was explicitly skipped by the prescribed arch --skip-crap command and is not claimed as verified. No required gate had an unresolved environment failure or required escalation.

## Delivery and exclusions

Command exit codes, file inventory and redacted delivery hashes accompany the report. SHA256SUMS.json excludes itself; source-hashes.json and input-hashes.json retain their original-source meaning. All delivery artifacts are readable UTF-8 text; no redaction skips/warnings or unhandled binary/archive/table artifacts remain.

scope-and-deferred.md gives user-only commands/cwds for ISO/data tests, private ISO audit and Python material parity; MSRV and final remote CI are deferred by instruction. No bench, maturin, pytest, venv or data generator ran. These exclusions are not environment blockers. Run48345679523 is BRIEF-F background only: no remote CI raw logs were reviewed this round, only source/configuration and local results; IMPLEMENTATION-REPORT was not evidence.
