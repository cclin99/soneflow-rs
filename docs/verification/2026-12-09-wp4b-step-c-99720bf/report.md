# Independent acceptance: WP4b step C

**PASS — 0 blockers, 2 documentation corrections, 9 parking-lot items.** This verdict covers only the local C acceptance authorized by ASTRA-BRIEF-C; it does not assert ARM runtime success or completion of WP4b.

Verifier: Astra (`gpt-6-astra`). Date: 2026-12-09 Asia/Taipei. Candidate: `99720bf1cff91ea4777c676b4a6398aa66ff7060`; baseline: `639f7cd`. Brief SHA-256 starts `44406285`; all 11 required input hashes match (`input-hashes.json`). Candidate tracked source and inputs remain unchanged; no commit/push.

## V1–V8 decision

| Gate | Result | Evidence and boundary |
|---|---|---|
| V1 scope | PASS | Exactly five specified commits; all protected-path diffs empty; dispatch remains off, levels scalar on ARM; frozen NEON values and bench labels unchanged. `logs/commits.txt`, `logs/protected-paths.txt`, static review. |
| V2 x86 | PASS | Required executable tests and tools completed; two lib configurations 191/191 each, doctests 29/29 each, integration 37+48 passed and two existing ignored entries, CLI 6, FFI 29. Hash/parity lines and all four test sets match. |
| V3 targets/MSRV | PASS | 12 x86/ARM Clippy configurations exit 0; all eight MSRV configurations pass after documented environment retries. Riscv lib 0/0; all-targets 101/101 exactly matches baseline's 14 diagnostics per feature. FFI ARM check 0. |
| V4 kernel mapping | PASS (static) | TOL 8 and NL 6 FMA call sites, operands, selections, lane order, alignment, interfaces, integer predicate and safety contracts correspond. P1 differences individually classified. No ARM execution claim. |
| V5 r3 | PASS (prediction review) | All 23 tests, all 26 fast_path sites and ten E1.13 contracts reviewed. Five turn green, 18 stay red, no additional red predicted. No selected-NEON stream versus scalar-batch bitwise test at C. |
| V6 shared/AVX2 diff | PASS | Exact merge_fault move; grouping, tail and zero-length shells preserve behavior; load/write/store helpers authorized by addendum §3; no unclassified arithmetic changes. |
| V7 counters/waivers | PASS | Isolated mutation returns 101, 189 pass and exactly the required two failures. No added allow/expect; two old header expectations removed; safety counts split between new code and old-debt cleanup. |
| V8 metrics | PASS | Product functions 627→707; all CC≤15/ploc≤80. New implementation max CC 8/ploc 35; every changed file is below 550 non-test code lines. |

## Executed results and comparisons

PowerShell launched Python subprocesses with per-command environment overrides. Stable rustc 1.99.1 runs on x86_64-pc-windows-msvc; MSRV explicitly uses +1.88. Candidate/base/mutation have separate target directories. See `commands.jsonl`, `command-exit-codes.csv`, individual `logs/`, and `execution-notes.md` for retries and uncaptured preliminary attempts. Original environment failures are retained, not silently converted to passes.

The two asserted hash lines exactly match a newly executed baseline hash gate:

```text
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
```

All eight E1.3 lines are verbatim equal to frozen B2 lines (ordering may reflect parallel test output; each line is compared exactly):

```text
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
stream n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
```

| Test list | Baseline | Candidate | Removed | Added |
|---|---|---|---|---|
| lib-default | 191 | 191 | 0 | 0 |
| lib-internals | 191 | 191 | 0 | 0 |
| integration-default | 38 | 38 | 0 | 0 |
| integration-internals | 49 | 49 | 0 | 0 |

`test-list-comparison.json` retains complete sets. `numerical-comparison.json` retains expected/actual lines. `riscv-diagnostic-comparison.json` retains both complete diagnostic sets including error code, path, line, column and message: thirteen E0433 errors in fp_environment plus the unchanged unused frames field at stream/env_tests.rs:30:5. Expected failure is comparative evidence, not riscv all-target support.

## Metrics

| Critical function | Before CC/ploc | After CC/ploc |
|---|---|---|
| `advance_sample_checked` | 14/39 | 14/38 |
| `nonlinear_with_backend` | 10/71 | 10/72 |
| `levels_with_backend` | 11/58 | 11/58 |

| Changed file (soneflow/src) | Non-test lexical code lines | Product functions |
|---|---|---|
| `numeric_guard.rs` | 239 → 279 | 23 → 25 |
| `zwtv/batch_checked/mod.rs` | 13 → 15 | 0 → 0 |
| `zwtv/batch_checked/neon.rs` | 0 → 149 | 0 → 15 |
| `zwtv/batch_checked/nl_unit.rs` | 86 → 121 | 9 → 10 |
| `zwtv/batch_checked/nonlinear.rs` | 191 → 213 | 20 → 21 |
| `zwtv/batch_checked/shared.rs` | 37 → 37 | 4 → 4 |
| `zwtv/batch_checked/tests.rs` † | 39 → 39 | 0 → 0 |
| `zwtv/mod.rs` | 14 → 16 | 0 → 0 |
| `zwtv/nonlinear_decay/avx2.rs` | 316 → 294 | 21 → 22 |
| `zwtv/nonlinear_decay/mod.rs` | 44 → 48 | 3 → 3 |
| `zwtv/nonlinear_decay/neon.rs` | 13 → 244 | 1 → 22 |
| `zwtv/nonlinear_decay/scalar.rs` | 160 → 197 | 16 → 18 |
| `zwtv/nonlinear_decay/simd_kernel_tests.rs` † | 5 → 5 | 0 → 0 |
| `zwtv/simd_common.rs` | 0 → 32 | 0 → 4 |
| `zwtv/stream/nl_stage.rs` | 179 → 174 | 19 → 19 |
| `zwtv/stream/test_stream_hooks.rs` † | 186 → 186 | 0 → 0 |
| `zwtv/stream/tests.rs` † | 21 → 21 | 0 → 0 |
| `zwtv/stream/tol_stage.rs` | 341 → 337 | 31 → 31 |
| `zwtv/third_octave_levels/avx2.rs` | 265 → 255 | 18 → 17 |
| `zwtv/third_octave_levels/mod.rs` | 53 → 59 | 3 → 3 |
| `zwtv/third_octave_levels/neon.rs` | 6 → 347 | 1 → 35 |
| `zwtv/third_octave_levels/simd_kernel_tests.rs` † | 73 → 73 | 0 → 0 |

The maximum new implementation function is nonlinear_decay/neon.rs::advance_frame_checked (8/35); third_octave_levels/neon.rs::numeric_reason_mask also has CC 8 (ploc 23). The 627→707 total covers all three crates: soneflow 524→604, FFI 43→43, Python 60→60. Moved and renamed functions are separately identified in `metrics-comparison.json`; function identity comparison alone would count such functions as new. The complete before/after analyzer output is `fnmetrics-base.json` / `fnmetrics-head.json`. † marks whole test modules: lexical code_lines can count their helpers, but they have zero product functions and effective product lines. This retains the implementation report's counting convention while distinguishing actual test-only code.

## C proof-item crosswalk and static evidence

| Plan §6 C requirement | This round |
|---|---|
| Dispatch stays off | PASS, source/diff verified. |
| E3.2 x86 outputs unchanged after shared-helper move | PASS, asserted hash lines plus unchanged constants and exact E1.3 differences; no machine-code equivalence claim. |
| 2a / E1.7 | Implementation and compilation PASS; integer contract and expected transition reviewed. ARM FZ/FPSR execution remains pending by explicit brief scope. |
| E1.13 | Shared bodies preserved; x86 execution and both ARM cross builds PASS. All ten ARM green predictions have individual reasons in static review; actual ARM result pending. |

`static-review.md` is the detailed auditable argument for V1/V4–V7, including all 23 frozen predictions, all 26 call sites, all ten E1.13 names/reasons, P1 region mapping, AVX2 hunk classification and safety accounting. E4.6/E4.9 local checks pass; `arch_check --skip-crap` intentionally omits CRAP/coverage. E5.2 delivery redaction/integrity evidence is in `delivery-audit.md`; E5.3 remains user-only.

## Findings

No blocking source defect found. C1: implementation report §5.2 mixes source FMA sites with dynamic loop executions; correct TOL count is 4+4=8, with three section-body sites and one smoother site per method. C2: the same report's broad AVX2 NaN/no-flag statement should specify quiet NaN; signaling NaN can raise invalid. Neither changes the checked entry predicate or r3 verdict. Supplied reports were not edited.

| Parking item | Independent disposition |
|---|---|
| PC-1 | Authorized by addendum §3: store4/load4/write4 are the required wrappers; all callers are in bounds. No blocker. |
| PC-2 | Extra AVX2 load/write slice checks are real; output gates pass. Performance is unmeasured and belongs to D. |
| PC-3 | The direct AVX2 due-hook test branch stays scalar on ARM. Coverage gap is disclosed; R10 covers part, R7's NL segment is not reached at C. Defer test expansion. |
| PC-4 | Remaining use_avx2 sites preserve disabled dispatch; coordinate them in D. |
| PC-5 | Remaining old expectations are unchanged; no added waiver. |
| PC-6 | nonlinear_with_backend is ploc 72/80. Monitor D's additional code. |
| PC-7 | ARM runtime unavailable; r3 remains a source-supported prediction. Obtain later workflow evidence before claiming ARM pass. |
| PC-8 | This round uses the mandated 639f7cd baseline; full riscv diagnostic locations match. Earlier 65b0edd offsets are irrelevant here. |
| PC-9 | upper must be positive and finite; current production callers satisfy that same x86/NEON precondition. No new assertion is required by C. |

All parking items are nonblocking for the authorized local C scope; future action remains the user's decision.

## Unperformed work and user-only commands

These commands are instructions for the user, and **were not executed by Astra**. Run only in the user's authorized material-bearing checkout; this acceptance clone lacks the private checker/materials.

| Working directory | User-only check | One-line command |
|---|---|---|
| checkout/soneflow | Annex B and validator, without skips or listing | `cargo test --test annexb --test annexb_validator` |
| checkout/soneflow | All five excluded golden suites | `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden` |
| checkout | MoSQITo material-dependent parity | `python -m pytest soneflow-py/tests/test_parity_mosqito.py` |
| checkout | E5.3 private material check | `python private/tools/iso_material_check.py --check` |

The user must record exit codes and final output; these results are pending. Material provisioning/regeneration tools (`tools/setup_env.sh`, `tools/gen_golden.py`, `tools/golden_manifest.py`) were also not invoked. They are not checks required for this local C verdict, and no instruction to regenerate frozen materials is implied. No `data/` programs, forbidden binary `--list`, benchmarks, remote CI, commits or pushes were run. ARM runtime, full CRAP/coverage, later D/E/F behavior and performance remain outside this round. The later disposable ARM workflow must compare r3's 23 tests individually and verify all ten E1.13 tests; no historical P1/P3 result substitutes for that run.

The existing integration ignored tests, Windows-only hash printing, intentional CRAP skip, mutation warning, environment retries and redaction process are classified in `delivery-audit.md` / `execution-notes.md`. An ignored or excluded item is never counted as a passing ARM or material test.
