# WP4a aarch64 fast path: independent acceptance, round 2

**Overall: PASS. R1, R2, R3 and R5 established; R4's key arm established (excluded from the overall verdict); R6 established with no new blocker. B2: accepted by the user, not relabeled PASS.**

Zero blockers. Three corrections (R3's raw-object identity claim, the public_api directory argument, and the historical nature of mutation results); parking remains as listed below. ISO/data tests and the private material check remain for the user personally. This is not an ISO-conformity or complete materials-acceptance verdict.

Reviewer: Astra, independent of the implementer. Completion date: 2026-12-03, Asia/Taipei. Frozen tested SHA `08aba6323ca3c1a291eafa8a9093d4592621c2f3`; previous `6d80036dd8ae852b17406bb1c95a436f898abb81`; baseline `48782cd22088a92f9211130e4a7af35ec24a9fe4`. Current BRIEF.md SHA-256 `c2b96231e9cf4c1da082eeab5b4aacc0bf0ae16e2c4a4196bc4c037caacd617e`. The verdict follows this round's contract and user exceptions. No thresholds, product code or existing assertions were changed, and no performance was remeasured.

## R1: B1 closed, established

The same T4 in `env_tests.rs:117–140` asserts default reference `env_fallbacks == 0`, `spec_blocks == 20`; DN reference `env_fallbacks == 20`, `spec_blocks == 0`; and equal `frames`. `run_stream_in:41–77` converts N and phon with `to_bits()` and also compares frame indices, flags and quality bits. Both sides use the same finite burst/silence signal, scalar backend and quality=true, reset the environment for creation and pushes, and reset thread-local counters. `numeric_guard/test_env.rs:55–94` defines default FPCR/FPSR=0/0 and DN reference=FPCR_DN/0. Both have FZ=0, RN and equal other conditions; only DN differs, without affecting this finite signal's results.

The counters sufficiently establish fast-path entry: `stream/fast.rs:98–100` records `on_spec_block` immediately before `advance_block_spec`, proving that 20 blocks enter speculation. This does not claim that all blocks swap successfully or that no cold replay occurs. Replay belongs to the fast-path controller. Preregistration requires reaching the fast path plus bitwise equality, not zero replays; swaps/cold_replays assertions are therefore not missing requirements. The entire T3 (FZ=1) is unchanged from the previous SHA, including its assertions.

In CI `run-47115536065.log`, macOS T4 is ok at line 559 and 138 tests pass at 580; Ubuntu ARM T4 is ok at 7466 and 138 pass at 7488; ARM coverage also confirms these at 9947/9969. x86 Windows line 2356 and Linux line 11544 report 151 tests. Local x86 cannot execute aarch64-only T4; the ARM finding relies on the provided CI records.

## R2: scope and comments established

Exactly seven files, 22 insertions and 11 deletions. Every replaced product-file line is a whole-line `//` or `///` comment on both sides, each file keeps its line count, and removing whole-line comments from `git show` LF content leaves identical files. This avoids worktree CRLF differences. SequenceMatcher finds only two insertions in env_tests.rs, totaling 11 lines (three documentation lines and eight assertion lines), no deletion or modification, and no new ignore/cfg/early return. T3 is unchanged. Tests, benches, FFI, Python, tools, .github, docs, CHANGELOG, workspace/crate manifests and lockfile, and public-api have no changes. Rust/Python frozen-hash files are unchanged. See `source-review/checks.json` for method and line-level checks.

Each README changes only line 39; everything else, including the whole Measured results (0.3.0) section, is unchanged. The new bilingual sentences agree; the tables below contain Windows x86-64 measurements only and the no-NEON statement agrees with the implementation. doc_pairs exits 0. Revised comments agree with integer-bit predicates, direct checked D0 fallback before speculation, worker/unit qualification, and TW environment capture. NL capture remains short-circuited by `ctx.qualified && unit_qualified()`; “once” means at most once for a qualified worker, not a mandatory read for every unqualified worker. No new wording found that would cause incorrect product use.

## R3: reuse of x86 evidence established

Previous and candidate snapshots were independently exported with git archive (only workspace/crate files needed for building) and built in separate new targets `build-r2-prev` and `build-r2-new`. Both `cargo bench --manifest-path ... --bench loudness --no-run --locked --offline` commands exited 0. No benchmark was executed. rustc/cargo are 1.99.1, compiler LLVM is 23.1.1; the disassembler is LLVM23.1.5 from toolchain1.100.0. Full commands, elapsed build durations and tails are retained under commands.

The rlib comparison removes `.llvm.<digits>` variation while preserving instruction operands, branch offsets and duplicate bodies. All 1130 normalized symbol groups match, with zero changed or one-sided groups. This counting includes cleanup fragments and differs from the commissioner's 1066 selection; counts were not forced to agree. Direct COFF-byte comparison establishes equal `.text/.rdata` multisets in all 16 objects. Across all objects, the `.text/.rdata/.data/.xdata/.pdata` content multisets all match.

**Correction C-R3:** The claim “all sections are identical in the original order in each of 16 objects, with only LLVM hashes differing” did not reproduce fully in these fresh builds. Objects00/07 have different .data placement and section/symbol/relocation indices; 14/16 ordered inventories match. The original unequal findings remain in `codegen/R3.json`. This is not an arithmetic difference, as the final linked-image comparison directly shows.

Additionally, the actual first-round measured `build-perf-new`, freshly built6d80036 and candidate08aba63 loudness.exe images have byte-identical whole `.text`, `.data`, `.pdata` and `.reloc` sections. The `.text` SHA-256 is `f78ed85914a018d632392cd2fbf45f0de2bc227ce05b6834c6d2f13e5b00e43f`. Differences in `.rdata` are confined to three 4-byte debug-directory timestamps and the 16-byte CodeView PDB GUID. Masking only those fields gives SHA-256 `e98e5ae8f7836b926404c46301d4b0f42864d60cf4ac0a85f4f92891f0215007` for all three. Original binary hashes and masked-data hashes remain separate; whole-executable byte identity is not claimed.

Thus this round verifies final linked code placement and principal data, beyond rlib equivalence, and **sufficiently supports retaining the previous x86 performance evidence under the user's exception**. It does not guarantee identical future wall-clock measurements, which remain affected by OS load and measurement noise, and it is not a new performance measurement. B2 retains the previous 1.480570ms upper bound versus 0.897453ms limit: accepted by the user. See first-round report.md lines17 and135; this row was not rejudged.

## R4: key PB2 arm established, causal scope limited

Both baseline and candidate used RELEASE/BENCH_CODEGEN_UNITS=1, with separate targets `build-r2-base-cgu1` and `build-r2-new-cgu1`; both builds exited0. Of 447 functions, 446 same-named bodies match and zero differ. Only `fast_x86::push_cold_replay_with_mxcsr_restore` becomes `fast::push_cold_replay_with_env_restore`; each has 17 instructions, identical after the corresponding rename. `codegen/R4.json` retains the summary and sole difference list.

This supports identical x86 function instructions under this toolchain's single-CGU configuration, and supports an explanation involving CGU configuration. This arm alone cannot establish which source change triggers the default16-CGU partition, or that partitioning alone explains all B2 wall-clock differences. Other PB2 arms were not repeated. R4 does not affect the overall verdict. No performance was measured.

## R5: all four ARM cells established

For each of two runs, all 30 rounds, two groups and old/new sides were recomputed from 240 `new/estimates.json` files using `median.point_estimate`, never the Criterion `base/` copy. No rounds were excluded. Recalculation preceded comparison with rounds.csv, summary.json and summary.md. d=new-old; sample SD uses denominator 29; SE=SD/√30; upper=mean(d)+1.699SE must be strictly below 0. CSV values agree exactly. The maximum JSON-summary difference is 2.9802322387695312e-8ns from floating-point aggregation order; all Markdown values agree at three decimal places. The candidate is faster in 30/30 rounds in each cell.

| Runner | Group | old mean ms | new mean ms | d mean ms | SE ms | upper ms | Result |
|---|---|---:|---:|---:|---:|---:|---|
| ubuntu-24.04-arm | stream | 382.614952275 | 205.476797859 | -177.138154416 | 0.272115507 | -176.675830169 | Established |
| ubuntu-24.04-arm | batch | 298.305343825 | 203.986874485 | -94.318469340 | 0.356724447 | -93.712394505 | Established |
| macos-15 | stream | 407.690984392 | 190.396503628 | -217.294480764 | 4.767495143 | -209.194506516 | Established |
| macos-15 | batch | 305.495756922 | 213.197147456 | -92.298609466 | 5.608940404 | -82.769019719 | Established |

Full per-version distributions follow; all per-round values, paired SD and original hashes are in performance/aarch64.

| Runner / group | Side | Mean ms | Sample SD ms | Median ms | Min ms | Max ms |
|---|---|---:|---:|---:|---:|---:|
| ubuntu-24.04-arm / stream | old | 382.614952275 | 1.450507479 | 382.412733125 | 380.271601500 | 385.601549750 |
| ubuntu-24.04-arm / stream | new | 205.476797859 | 0.096242178 | 205.459884924 | 205.353407157 | 205.748994563 |
| ubuntu-24.04-arm / batch | old | 298.305343825 | 1.875714097 | 297.601963167 | 295.809967833 | 303.662591000 |
| ubuntu-24.04-arm / batch | new | 203.986874485 | 0.301840914 | 203.881436219 | 203.416858813 | 204.563554048 |
| macos-15 / stream | old | 407.690984392 | 35.505483578 | 394.748192625 | 368.472750000 | 523.527552000 |
| macos-15 / stream | new | 190.396503628 | 19.101143398 | 184.813143467 | 166.267617825 | 233.057576500 |
| macos-15 / batch | old | 305.495756922 | 31.304576759 | 299.787604125 | 266.091361167 | 388.134520750 |
| macos-15 / batch | new | 213.197147456 | 13.987326691 | 208.713398076 | 195.859684583 | 249.548729167 |

T, the macOS candidate stream mean, is **190.396503628ms**, below 310 ms. Under the contract the user decides whether WP3 should precede WP4b; this review does not change scheduling.

The full logs of Ubuntu run47115542875 and macOS run47115547642 each contain 120 timestamped result lines, confirming 60 old/new invocations covering 30 rounds and two benchmarks. Every odd round is old→new and every even round new→old; timestamps are ordered and logged values agree with artifacts. Export/build and timed-round environments record full old SHA `48782cd22088a92f9211130e4a7af35ec24a9fe4` and new SHA `08aba6323ca3c1a291eafa8a9093d4592621c2f3`. `run-order.json` contains per-round timestamps/line references and SHA evidence; `input-hashes.json` records each original estimates hash. This is offline verification of supplied records, not a live rebuild of remote runners or cryptographic supply-chain attestation.

## R6: CI and local gates established

The CI JSON identifies the correct headSha, attempt 2 and 17/17 successful jobs. Conditional steps that did not execute are not treated as passed. `source-review/ci-jobs.json` lists every skipped step by job: ARM tests skip require AVX2; non-Linux-ARM tests skip Python hash printing; only Ubuntu x86 executes cbindgen/header checking, with the other three FFI jobs skipping it; C smoke/setup steps are conditional by platform. The specified data-free gates are supported independently of those conditional skips.

Rust asserted evidence: Ubuntu ARM line7625 and ARM coverage10167 contain both scalar cases; Ubuntu x86 line11692 and arch6636 contain all four including AVX2. The two Linux Python hash tests pass at x86 lines4310–4311 and ARM8518–8519, with asserted output at x864358/4361 and ARM8566/8569. Contracts line13294 reports matched111/111; arch6835–6841 reports PASS for cycles/layers/unruled/unsupported/crap/size/forbid; semver12460 reports no semver update required. Windows/macOS dump-only output is not treated as a frozen-hash assertion.

These local results were executed this round and were not replaced by CI evidence:

| Command record | Exit | Evidence |
|---|---:|---|
| [ lib-default ](commands/lib-default.json) | 0 | 151 passed, 0 failed |
| [ lib-internals ](commands/lib-internals.json) | 0 | 151 passed, 0 failed |
| [ hash-gate ](commands/hash-gate.json) | 0 | 1 passed; scalar/scalar mosqito_tail/avx2/avx2 mosqito_tail asserted |
| [ doc-tests ](commands/doc-tests.json) | 0 | 20 passed, 0 failed |
| [ fmt ](commands/fmt.json) | 0 | no output |
| [ clippy-x86 ](commands/clippy-x86.json) | 0 | finished, no warnings |
| [ clippy-arm ](commands/clippy-arm.json) | 0 | finished, no warnings |
| [ rustdoc ](commands/rustdoc.json) | 0 | generated default-feature docs |
| [ doc-pairs ](commands/doc-pairs.json) | 0 | ok |
| [ public-api ](commands/public-api.json) | 1 | FileNotFoundError: default repo/target path; retained failed invocation |
| [ public-api-explicit-doc-dir ](commands/public-api-explicit-doc-dir.json) | 0 | public_api: ok (266 lines) |
| [ arch-check ](commands/arch-check.json) | 0 | cycles/layers/unruled/unsupported/size/forbid PASS; crap SKIPPED (--skip-crap) |
| [ fnmetrics ](commands/fnmetrics.json) | 0 | over limits: 0 |
| [ docs-redaction ](commands/docs-redaction.json) | 0 | clean |

**Correction C-API:** Literal `python tools/public_api.py --check` exited1 because it hard-codes repo/target/doc while this review obeyed isolated CARGO_TARGET_DIR. Its already-supported `--doc-dir` option pointed to this round's freshly generated default-feature rustdoc and exited0,266 lines. Both commands remain recorded; neither tool nor tested product was modified. Two failed nongating diagnostics also remain recorded: Win32_Process access denied; and a read-only summary query accidentally importing a helper with initialization writes was denied by the sandbox, then succeeded using direct reads. No rejected product action was concealed.

**Correction C-MUT:** The scoped reason for not rerunning is established: product changes are comments only and tests only gain assertions while existing failure assertions remain. Under identical mutations and stable execution conditions this does not weaken detection. However, “can only stay the same or improve” is not an unconditional guarantee about toolchain, timeout or unviable outcomes. Previous 10 caught/0 missed/2 unviable on each platform is historical 6d80036 evidence (first-round report.md line95), not a fresh 08aba63 run. No new weakening or product-code change was found requiring a rerun this round; no new blocker is added.

## Parking and user-only checks

Retain the implementer's parking items: shared MXCSR wording in nl_unit.rs, shared.rs, emitter.rs and stream/denormal.rs; wording for numeric_guard nonfinite_mask_bit and batch_checked/tests; both BEHAVIOUR-CONTRACTS languages not mentioning FPCR/FPSR. They are not repaired here and the contract is not expanded. The frozen0.3.0 README measurement section retains historical “aarch64 not measured” wording; its time scope relative to the new sentence could be clarified as a parked documentation correction. No new product-output/API-use blocker was found.

The following are exclusively for the user personally. None was executed, no relevant test binary was enumerated, and no data or official material was read. Run all three commands from the root of the full authorized repository. Material checking additionally requires manual coverage of rewritten code, renamed-column sequences, binaries and ZIP files.

```powershell
# User only; run all three commands from the authorized full repository root.
cargo test --manifest-path soneflow/Cargo.toml --locked --offline --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

## Delivery integrity and limitations

All snapshots, targets, TEMP/TMP and evidence stay in the specified acceptance root; default cargo home is used only as the offline dependency cache. Final repo git status is empty. Existing repo/docs/verification evidence was not opened; only the permitted previous delivery was cited. inputs, inputs2 and the previous delivery were not written. No push, CI trigger, cargo mutants, performance measurement or product repair occurred.

See `delivery-audit.md` for redaction and final manifest verification; commands contains exit codes/tails. Delivery contains UTF-8 text, derived statistics, hashes and difference summaries only: no full disassembly, binary, ZIP, ISO material or input copies. `.gitattributes` is `* -text`. MANIFEST.sha256 covers every post-redaction delivery file except itself. Original input/rlib/exe hashes continue to identify original files, not redacted copies. Parent SUMMARY.md is checked separately. PASS applies only to the permitted second-round scope; all user-material gates remain pending.

Redaction write and final `--check --strict` both exit 0, with clean check output; skipped 0 and warnings 0. Per-file UTF-8 and additional-format review found no uncovered files. MANIFEST is recomputed after processing and all filenames/hashes are verified; see delivery-audit.md.
