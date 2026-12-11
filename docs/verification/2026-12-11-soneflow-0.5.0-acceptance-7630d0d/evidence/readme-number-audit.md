# README raw-number and rounding audit

No benchmark or MoSQITo comparison was executed by this audit. Inputs are the supplied immutable raw records. The values below are calculated directly from raw Criterion median.point_estimate, raw rounds.csv values, or the original stdout/JSON. All sources and original SHA-256 values are indexed in source-references.md.

| README line (both languages) | Quantity | Raw value | Once-rounded display | Source | Match |
|---|---|---|---|---|---|
| 305 | filter_bank_10s_t12/avx2/480000 | 5.463327513227513 | 5.46 | `inputs/measure/2026-12-11-0.5.0-bb35b66/criterion/filter_bank/filter_bank_10s_t12/avx2/480000/new/estimates.json median.point_estimate / 1e6` | PASS |
| 305 | filter_bank_10s_t12/scalar/480000 | 13.236665046296297 | 13.2 | `inputs/measure/2026-12-11-0.5.0-bb35b66/criterion/filter_bank/filter_bank_10s_t12/scalar/480000/new/estimates.json median.point_estimate / 1e6` | PASS |
| 304 | zwtv_10s_t1/scalar/480000 | 178.9570525 | 179.0 | `inputs/measure/2026-12-11-0.5.0-bb35b66/criterion/t1_run3/zwtv_10s_t1/scalar/480000/new/estimates.json` | PASS |
| 304 | zwtv_10s_t1/avx2/480000 | 87.33526111111111 | 87.3 | `inputs/measure/2026-12-11-0.5.0-bb35b66/criterion/t1_run1/zwtv_10s_t1/avx2/480000/new/estimates.json` | PASS |
| 302 | soneflow mean ms | 7.763 | 7.76 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | soneflow SD ms | 0.508 | 0.51 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | MoSQITo mean s | 6.765113 | 6.765 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | MoSQITo SD s | 0.045109 | 0.045 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | ratio | 871.44 | 871 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | soneflow real time | 386.4411 | 386 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 302 | MoSQITo real time | 0.4435 | 0.44 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 317 | a1-48696841796 scalar ms | 203.57593729068782 | 203.6 | `inputs/bench/a1-48696841796/artifacts/bench-ab-ubuntu-24.04-arm-48696841796/rounds.csv; summary.json agrees` | PASS |
| 317 | a1-48696841796 NEON ms | 116.003835267209 | 116.0 | `inputs/bench/a1-48696841796/artifacts/bench-ab-ubuntu-24.04-arm-48696841796/rounds.csv; summary.json agrees` | PASS |
| 317 | a1-48696841796 ratio | 1.754906954772322 | 1.75 | `inputs/bench/a1-48696841796/artifacts/bench-ab-ubuntu-24.04-arm-48696841796/rounds.csv; summary.json agrees` | PASS |
| 318 | a2-48696859428 scalar ms | 205.53915239431217 | 205.5 | `inputs/bench/a2-48696859428/artifacts/bench-ab-ubuntu-24.04-arm-48696859428/rounds.csv; summary.json agrees` | PASS |
| 318 | a2-48696859428 NEON ms | 94.7922723738426 | 94.8 | `inputs/bench/a2-48696859428/artifacts/bench-ab-ubuntu-24.04-arm-48696859428/rounds.csv; summary.json agrees` | PASS |
| 318 | a2-48696859428 ratio | 2.1683112689155193 | 2.17 | `inputs/bench/a2-48696859428/artifacts/bench-ab-ubuntu-24.04-arm-48696859428/rounds.csv; summary.json agrees` | PASS |
| 317 | a3-48696877466 scalar ms | 235.31356739073414 | 235.3 | `inputs/bench/a3-48696877466/artifacts/bench-ab-macos-15-48696877466/rounds.csv; summary.json agrees` | PASS |
| 317 | a3-48696877466 NEON ms | 87.11213038703042 | 87.1 | `inputs/bench/a3-48696877466/artifacts/bench-ab-macos-15-48696877466/rounds.csv; summary.json agrees` | PASS |
| 317 | a3-48696877466 ratio | 2.7012721000538003 | 2.70 | `inputs/bench/a3-48696877466/artifacts/bench-ab-macos-15-48696877466/rounds.csv; summary.json agrees` | PASS |
| 318 | a4-48696896196 scalar ms | 206.53312794450397 | 206.5 | `inputs/bench/a4-48696896196/artifacts/bench-ab-macos-15-48696896196/rounds.csv; summary.json agrees` | PASS |
| 318 | a4-48696896196 NEON ms | 72.51299674688491 | 72.5 | `inputs/bench/a4-48696896196/artifacts/bench-ab-macos-15-48696896196/rounds.csv; summary.json agrees` | PASS |
| 318 | a4-48696896196 ratio | 2.848222211328984 | 2.85 | `inputs/bench/a4-48696896196/artifacts/bench-ab-macos-15-48696896196/rounds.csv; summary.json agrees` | PASS |
| 319 | a5-48696915450 scalar ms | 69.43780855371031 | 69.4 | `inputs/bench/a5-48696915450/artifacts/bench-ab-ubuntu-24.04-arm-48696915450/rounds.csv; summary.json agrees` | PASS |
| 319 | a5-48696915450 NEON ms | 49.20506094929013 | 49.2 | `inputs/bench/a5-48696915450/artifacts/bench-ab-ubuntu-24.04-arm-48696915450/rounds.csv; summary.json agrees` | PASS |
| 319 | a5-48696915450 ratio | 1.4111924101724354 | 1.41 | `inputs/bench/a5-48696915450/artifacts/bench-ab-ubuntu-24.04-arm-48696915450/rounds.csv; summary.json agrees` | PASS |
| 319 | a5-48696915450 paired SE ms | 0.07753111937837072 | 0.078 | `inputs/bench/a5-48696915450/artifacts/bench-ab-ubuntu-24.04-arm-48696915450/rounds.csv; summary.json agrees` | PASS |
| 319 | a6-48696934029 scalar ms | 101.95093781225198 | 102.0 | `inputs/bench/a6-48696934029/artifacts/bench-ab-macos-15-48696934029/rounds.csv; summary.json agrees` | PASS |
| 319 | a6-48696934029 NEON ms | 50.42384741864418 | 50.4 | `inputs/bench/a6-48696934029/artifacts/bench-ab-macos-15-48696934029/rounds.csv; summary.json agrees` | PASS |
| 319 | a6-48696934029 ratio | 2.0218793890478834 | 2.02 | `inputs/bench/a6-48696934029/artifacts/bench-ab-macos-15-48696934029/rounds.csv; summary.json agrees` | PASS |
| 319 | a6-48696934029 paired SE ms | 2.970465644251221 | 3.0 | `inputs/bench/a6-48696934029/artifacts/bench-ab-macos-15-48696934029/rounds.csv; summary.json agrees` | PASS |
| 320 | m1-48696952399 soneflow mean ms | 10.819 | 10.8 | `inputs/mosq/m1-48696952399/artifacts/compare-mosqito-ubuntu-24.04-arm-48696952399/loudness-zero.txt` | PASS |
| 320 | m1-48696952399 soneflow SD ms | 0.833 | 0.83 | `inputs/mosq/m1-48696952399/artifacts/compare-mosqito-ubuntu-24.04-arm-48696952399/loudness-zero.txt` | PASS |
| 320 | m1-48696952399 MoSQITo mean s | 3.601842 | 3.602 | `inputs/mosq/m1-48696952399/artifacts/compare-mosqito-ubuntu-24.04-arm-48696952399/loudness-zero.txt` | PASS |
| 320 | m1-48696952399 MoSQITo SD s | 0.01107 | 0.011 | `inputs/mosq/m1-48696952399/artifacts/compare-mosqito-ubuntu-24.04-arm-48696952399/loudness-zero.txt` | PASS |
| 320 | m1-48696952399 speed | 332.92 | 333 | `inputs/mosq/m1-48696952399/artifacts/compare-mosqito-ubuntu-24.04-arm-48696952399/loudness-zero.txt` | PASS |
| 320 | m2-48696969788 soneflow mean ms | 30.07 | 30.1 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/loudness-zero.txt` | PASS |
| 320 | m2-48696969788 soneflow SD ms | 23.573 | 23.6 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/loudness-zero.txt` | PASS |
| 320 | m2-48696969788 MoSQITo mean s | 4.151652 | 4.152 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/loudness-zero.txt` | PASS |
| 320 | m2-48696969788 MoSQITo SD s | 0.471187 | 0.471 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/loudness-zero.txt` | PASS |
| 320 | m2-48696969788 speed | 138.07 | 138 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/loudness-zero.txt` | PASS |
| 296 | historical AVX2 old mean ms | 89.2413760704365 | 89.2 | `repo/docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/batch-1/analysis/summary.json` | PASS |
| 296 | historical AVX2 new mean ms | 89.2413739484127 | 89.2 | `same summary.json` | PASS |
| 296 | current MoSQITo mean seconds | 6.765113 | 6.77 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 296 | historical MoSQITo middle run seconds | 6.686955 | 6.69 | `inputs/measure/2026-12-05-0.4.0-0bc8388/compare_mosqito.txt run 1` | PASS |
| 332 | ZWST absolute N maximum | 0.0004738 | 4.7e-4 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 332 | ZWST relative N maximum | 6.156e-05 | 6.2e-5 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 332 | ZWST specific maximum | 0.0001501 | 1.5e-4 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 333 | ZWTV non-step absolute N maximum | 0.0001748 | 1.7e-4 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 333 | ZWTV step absolute N maximum | 0.003941 | 3.9e-3 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 333 | ZWTV specific maximum | 0.02209 | 2.2e-2 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 336 | zero-state step maximum | 0.05575 | 5.6e-2 | `inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt` | PASS |
| 334 | zero-state Python N max | 0.005806071 | 5.8e-3 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt` | PASS |
| 334 | zero-state Python specific N max | 0.03245252 | 3.2e-2 | `same stdout` | PASS |
| 340 | stationary_abs | 0.0005244657804821529 | 5.2e-4 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 340 | stationary_rel | 8.146904925861459e-05 | 8.1e-5 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 341 | tv_abs | 0.005808081624216754 | 5.8e-3 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 341 | tv_rel | 0.0006817898956110787 | 6.8e-4 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 342 | formula | 2.616065224087066e-15 | 2.6e-15 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 344 | zero_whole_abs | 3.7194754979726774 | 3.7 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 344 | zero_trim_abs | 0.005808081624216754 | 5.8e-3 | `inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json` | PASS |
| 344 | macOS formula max relative | 2.8340706594276568e-15 | 2.8e-15 | `inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/sharpness.json` | PASS |

## Methods, selection and non-timing numbers

- C1=bb35b66db9eccc9fa0050e19451f0a0da9b8f5fc; C2 adds only README translations and CHANGELOG. All six bench environment records name full C1 as both old/new; all eight run.json records use workflow head 6791b5d, attempt 1, and dates after preregistration. They are distinct concepts.
- Python means rank 7.612, 7.763, 7.836 ms; run 2 is selected. Single-thread scalar medians rank 178.608913, 178.957053, 180.443933 ms (run 3); AVX2 rank 87.114523, 87.335261, 87.393139 ms (run 1). No double rounding is used for display or tripwire.
- Four x86 tripwire baselines are the v0.4.0 README displayed values 183.6, 91.5, 172.4, 74.2 ms, as preregistered. Raw changes are -2.5288385%, -4.5516272%, +1.2650873%, +0.9155930%. No >+3% value, so no repeat or 30-round regression probe is required.
- Stream 10 s / 480-sample chunks at 48,000 Hz = 1000 chunks, each 10 ms; 74.879370 ms / 1000 = 74.879370 microseconds, displayed about 75 microseconds. Signal construction and lengths are recorded by the original benchmark/tool outputs.
- x86 environment is Windows build 19045, AMD Family 23 Model 113 / Zen 2, 12 logical CPUs, rustc 1.99.1, Python 3.11.9, numpy 2.4.6, MoSQITo 1.2.1. Linux ARM is Neoverse-N2 / 4 cores / Python 3.11.18; macOS 15.8.3 is Apple M1 (Virtual) / 3 cores / Python 3.11.9; both CI rustc 1.100.1. Values are traced to environment.txt and original local stdout, not inferred from the lock comment.
- Multi-core bench names establish N=4 and N=3. macOS Rust sample SD / mean ranges 9.47%-16.81%; Linux maximum is 1.16%, consistent with “9%-17%” and “1.2% or less”. The macOS multi-core row flags noise; the column-wide warning also discloses single-thread variance. No cross-machine timing comparison is made.
- Accuracy fixture counts 4 ZWST / 3 ZWTV and sharpness 5 stationary / 4 time-varying are counted from MSTAT categories and sharpness.json. The sharpness floor 0.1 sone, 1e-3 relative plus 1e-4 absolute bound, 100-frame trim and formula criterion come from sharpness.json.rules. Zero violations and PASS are present.
- Q4: Linux ARM has identical displayed loudness row 3 and all three sharpness rows; macOS has identical loudness row 3 and sharpness rows 1-2, but formula 2.834071...e-15 -> 2.8e-15. Both language versions explicitly separate this macOS number. The two fixture-based loudness rows are expressly x86-only.
- v0.4.0 and C2 accuracy display values are unchanged in the README diff; both sharpness JSON documents are exactly equal after removing versions. Ten MSTAT rows match in order. Table comparison stdout reports PASS for ZUP/RNS/USL. No data/ program was executed.
- English/Chinese measured-line numeric token comparison differs only at lines 304 and 317: English uses “1 thread” while Chinese says “單執行緒”; line 304 Chinese still includes RAYON_NUM_THREADS=1. All displayed measurement numbers agree.
- Reproduce includes all three workflow commands with rounds=30, threads=1/all, same old/new commit, correct scalar/NEON filters and iterations=30, plus the stream and macOS variants in prose. The legacy golden command is user-only and was not run.
- The historical version comparison is explicitly dated 2026-12-10 and tied to the WP4b evidence; today’s measurement is dated 2026-12-11. This transparent substitution is supported by E4.1/E2.7, not represented as a new performance experiment.

Numeric display checks: 62; all match both languages: True.
