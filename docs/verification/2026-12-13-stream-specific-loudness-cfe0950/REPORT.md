# Soneflow 0.6.0 stream-specific loudness independent acceptance (stage D)
> 對照／Pair: [中文版](REPORT.zh-TW.md) · source: en · synced 2026-12-13

**Technical verdict: PASS. Final verdict: PENDING.** The user assigned Astra to replace Claude for this independent review. Candidate CI, data-free local checks and all ten formal 30-pair performance groups pass. User-only E5.5 is not executed; technical success does not constitute final acceptance. No product changes or push.

- Candidate C: `cfe0950dfc9fb7dabbadb78771ebb8b13791d56b`
- Baseline: `77729f1bc8ec444b5c2708e4950872c0eded6f1a`
- [Candidate CI 49045622365](https://github.com/cclin99/soneflow-rs/actions/runs/49045622365): 19/19 successful jobs.
- Preregistration SHA-256 (original input): `7c06161ceb4339d24c7234a158a92975a6a468ea7dea772e90c3c4bf43d6cf28`.

Platforms: local Windows 10 build19045, AMD Ryzen 5 3600, 12 logical processors, scalar and AVX2; rustc/cargo 1.99.1, LLVM23.1.1. Candidate CI covers Windows/Linux x86-64 and Linux/macOS aarch64, scalar and native automatic SIMD. No invented cross-platform numerical summaries. Unknown environment and post-slopes failure limitations are explicit in the static record.

## Method and evidence boundaries

Each arm uses a complete independent git archive, separate target directory and one benchmark build; B on/off share the candidate binary. Settings: CODEGEN_UNITS=1 and RAYON_NUM_THREADS=1; direct Criterion `--bench --noplot`, independent CRITERION_HOME per invocation. All 30 alternating rounds, 600 medians and 180 invocations are retained, without exclusions or remeasurement. Formal interval: 2026-12-13 08:56:46–11:23:21 Asia/Taipei. Pre-run CPU load was 5%; process inventory retained. Exact full_ids, order, non-overlap, raw-to-ledger equality and an independent second formula calculation pass. Criterion warnings that six seconds cannot fit ten samples extended actual sampling under the fixed defaults; settings and samples were not changed.

A uses paired new-minus-old differences, sample variance denominator 29, SE=s/√30 and upper=mean+1.699×SE, bounded by 1% of the old mean. B uses per-pair on/off ratios with the same upper formula, bounded by 1.10. A columns below are percentages of the old mean; B columns are ratios.

| Group | Old/off mean ms | New/on mean ms | Mean difference % / ratio | Upper % / ratio | Limit | Result |
|---|---:|---:|---:|---:|---:|---|
| A `zwtv_10s_t1/scalar/480000` | 185.550509 | 184.805116 | -0.401720 | -0.130244 | 1% | PASS |
| A `zwtv_10s_t1/avx2/480000` | 92.817635 | 92.751470 | -0.071285 | 0.235098 | 1% | PASS |
| A `stream_push_10s_480chunk/scalar` | 174.964008 | 174.810608 | -0.087675 | 0.129171 | 1% | PASS |
| A `stream_push_10s_480chunk/avx2` | 74.363386 | 74.018913 | -0.463229 | -0.202712 | 1% | PASS |
| A `stream_push_quality_10s_480chunk/scalar` | 174.938711 | 175.032806 | 0.053788 | 0.298097 | 1% | PASS |
| A `stream_push_quality_10s_480chunk/avx2` | 74.174899 | 74.008527 | -0.224296 | -0.043997 | 1% | PASS |
| A `stream_push_sharpness_10s_480chunk/scalar` | 177.155482 | 176.807347 | -0.196514 | -0.014376 | 1% | PASS |
| A `stream_push_sharpness_10s_480chunk/avx2` | 76.482618 | 76.277169 | -0.268622 | -0.092674 | 1% | PASS |
| B `avx2` | 73.944242 | 76.561695 | 1.035415 | 1.037323 | 1.10 | PASS |
| B `scalar` | 174.864392 | 177.724386 | 1.016363 | 1.019060 | 1.10 | PASS |

### Order strata (15 pairs each)

| Group | Old/off first | New/on first | Unit |
|---|---:|---:|---|
| A `zwtv_10s_t1/scalar/480000` | -0.689552841 | -0.801233933 | ms difference |
| A `zwtv_10s_t1/avx2/480000` | -0.130517361 | -0.001813012 | ms difference |
| A `stream_push_10s_480chunk/scalar` | -0.180437438 | -0.126363656 | ms difference |
| A `stream_push_10s_480chunk/avx2` | -0.513703191 | -0.175241696 | ms difference |
| A `stream_push_quality_10s_480chunk/scalar` | 0.710195697 | -0.522004693 | ms difference |
| A `stream_push_quality_10s_480chunk/avx2` | -0.200496649 | -0.132246680 | ms difference |
| A `stream_push_sharpness_10s_480chunk/scalar` | -0.046481829 | -0.649787983 | ms difference |
| A `stream_push_sharpness_10s_480chunk/avx2` | -0.104491792 | -0.306406722 | ms difference |
| B `avx2` | 1.034497872 | 1.036331610 | ratio |
| B `scalar` | 1.014675222 | 1.018051750 | ratio |

## Evidence item decisions

| Item | Status | Platform/scope | Evidence | Finding |
|---|---|---|---|---|
| E1.1 | PASS | CI + Win | T1; checks/t1-numbers.log; ci/*-tests.txt | Same-backend batch equality; 280 printed cases, zero mismatches; tail lengths 4800/4801/4824/4825 produce 50/51/51/51 frames and 0/1/1/0 first-flush frames. |
| E1.2 | PASS | CI + Win | T1; checks/t1-numbers.log | Five chunkings and reset; continuous global indices and bitwise equality. |
| E1.3 | PASS | CI + Win | T8; checks/t8-numbers.log | SIMD/scalar maximum observed absolute difference 3.512e-13; worst diff/tolerance 0.07208. Both aarch64 CI jobs pass. |
| E1.4 | PASS | CI + Win | T3a-d; checks/lib.log; SCOPE-AND-STATIC.md | Positive-zero fallback; nonzero recovery matched against pre-copy calculations; fault hits asserted. Post-slopes failure uses direct construction only. |
| E1.5 | PASS | CI + Win | T1 20dB; checks/t1-numbers.log | At least one n < 0.1 frame has nonzero specific loudness. |
| E1.6 | PASS | CI + Win/static | T2; checks/lib.log; SCOPE-AND-STATIC.md | Dynamic rejection/atomicity/tail sentinels; same-error ordering and Unknown checked statically. |
| E1.7 | PASS | CI + Win | T5 mixed/reset; checks/lib.log | All four flush choices; both resets, session increment and creation validity. |
| E1.8 | PASS | CI + Win | T9; checks/lib.log | Extreme rows finite and nonnegative. |
| E1.9 | PASS | CI + Win | checks/doc.log; checks/doc-internals.log | Both new executable examples pass. |
| E2.1 | PASS | CI + Win | checks/hash-gate.log; static/protected-diff.txt | HASH_GATE_DUMP_ONLY unset; Windows frozen scalar/AVX2 and sharpness assertions executed; frozen source unchanged. |
| E2.2 | PASS | CI + Win | candidate-ci.json; checks-summary.json; test-inventory.json | 19/19 candidate CI jobs successful, including MSRV; local default/internals libraries 212 each; all 201 baseline names retained. |
| E2.3 | PASS | CI + Win | T1/T3; checks/lib.log; checks/t1-numbers.log | Frame, quality, sharpness and diagnostics equal to sharpness entry points, including faults. |
| E2.4 | PASS | CI + static | static/public-api.txt; checks/public-api.log; candidate-ci.json | Exactly two additions, complete signatures checked; existing public declarations unchanged; semver CI passes. |
| E2.5 | PASS | static | static/protected-diff.txt | C ABI and Python diff empty. |
| E3.1 | PASS | Win | analysis-batch-1.json; raw-audit.json; criterion/ | Eight groups pass on the first complete 30-pair batch. |
| E3.2 | PASS | Win | analysis-batch-1.json; raw-audit.json; criterion/ | AVX2 upper ratio 1.037323018; scalar 1.019059963, both <= 1.10. |
| E3.3 | DEFERRED | aarch64 | plan r5 section 6 | Moved to release stage R; observational, not a D acceptance item. |
| E4.1 | PASS | CI + Win | checks/integration.log; ci/*-tests.txt | Allocation counters remain zero, including first call, recovery and real flush. |
| E4.2 | PASS | CI + Win/static | checks/integration.log; SCOPE-AND-STATIC.md | Global pool remains uninitialized; static stream/checked/replay/finish call chains do not reach Rayon. |
| E4.3 | PASS | CI + Win/static | T4 and T3; checks/lib.log; SCOPE-AND-STATIC.md | Per-session/per-tick event matching, zero/one counts and total cross-checks pass. |
| E5.1 | PASS | CI + Win | candidate-ci.json; checks/doc-pairs.log | CI contracts and tools jobs pass; paired documents checked. |
| E5.2 | PASS | static | static/documents-diff.txt; SCOPE-AND-STATIC.md | Both language versions cover plan 4.1 and 5.1; measured examples carry no error guarantee. |
| E5.3 | PASS | static | static/documents-diff.txt | Both roadmaps correct public third-octave/phon claims. |
| E5.4 | PASS | CI + Win/static | checks/arch.log; checks/fnmetrics-check.log; metrics-summary.md; static/protected-diff.txt | No new exemptions or raised limits; local architecture skips CRAP explicitly, while CI arch with CRAP passes. |
| E5.5 | PENDING | user only | User report required against V | No ISO materials, derived golden data or material-check output processed by this reviewer. |
| E5.6 | PASS pre-commit / PENDING final | delivery | redaction-audit.json; SHA256SUMS | Delivery text redacted and inspected; final post-commit/blob and evidence-CI closure recorded externally. |
| E5.7 | Technical PASS / Final PENDING | D / later closure | REPORT.md; REPORT.zh-TW.md | D technical acceptance passes; final acceptance awaits E5.5, V evidence checks and V CI. |
| E5.8 | PASS | static | static/documents-diff.txt | CONTRIBUTING heading and crate README list updated. |

## Static and documentation audit

Candidate line references for same-error capacity order, Unknown mapping, fast/checked/replay/finish call chains, FAULT_FALLBACK zeroing and T4 trace placement are in `SCOPE-AND-STATIC.md`. T3d direct construction is not a claim of an actual injected post-slopes failure. Architecture counts are 451 lines for emitter and 318 for mod, below 550. Complete function data are in `function-metrics.json` and `metrics-summary.md`; no CC>15 or ploc>80. CI excerpts contain named tests/results and retain original-log hashes; CI and local evidence are distinguished.

Both README/contract languages cover Rust-only scope, per-frame arrangement/batch indexing, Bark order, temporal-weighted n relationship, fallback/recovery, low-level/nonfinite input, capacities/order/rejection atomicity, unwritten tails, mixing/reset/first and repeated flush, and real-time properties. Contract sections 7 and 8 include the new methods. The 4.5%, tenfold and 1.2% observations are examples without guarantees. Both roadmaps, CONTRIBUTING and crate README meet the checklist.

## Delivery and pending work

All delivered files are inspectable text; no binaries, ZIPs or ISO data. `redaction-audit.json` records both redaction passes, skips/warnings and additional format inspection. `SHA256SUMS` hashes the post-redaction files, excludes itself and is identified by its V blob ID. Original preregistration, source archives, executables and raw CI-log hashes continue to describe the original inputs, not byte-identical redacted copies. The external closure record binds C/V and keeps E5.5, evidence CI and final acceptance pending. Do not push V before the user reports E5.5 against V and separately authorizes the push; no merge or release. E3.3 remains in R. Parking lot: no additional work introduced by this review.

Delivery copies use canonical LF before hashing to match Git blobs; external originals remain unchanged. Whitespace context markers in captured diffs are preserved.
