# x86 measurement method

Candidate: 79f414e43084f429e5e583e90081b706feaf6ee3. Baseline: 9c0a43b63a7ff17a088010cd8872dea207ec6949.

Both frozen Git archives were extracted using Windows tar into separate short directories. Old tar SHA-256: 7f2cf8107533b391f4981180d683161450b6c4c0fc7fd6fcf290e9e0fdf44ae9. New tar SHA-256: e6f4abe69edca4f95a5748de32a0c6cf23f5f010dac02713c7ab488b7a2003b8. Each had one separate-target default-feature `cargo bench --bench loudness --no-run --locked --offline` build with CARGO_PROFILE_BENCH_CODEGEN_UNITS=1; no build happened between rounds. Source/build records are commands/bench-build-old.json and commands/bench-build-new.json, with full output and compiler record. Binary SHA-256 is in binaries.json.

All verification builds, tests, source analyses and preparations finished first. The parent agent explicitly stopped other local tool work before the measurement notice. CPU/process preflight was taken from 2026-12-05T11:21:32.6556748+08:00 to 2026-12-05T11:21:37.2014262+08:00; raw process lists, cumulative CPU top 20, processor model and inherited Rust flags are in preflight.json. Observed build processes: 0. Existing editor/agent-helper process names alone cannot prove unrelated activity. Initial preflight found two CPU-heavy Vite services; after explicit user authorization, their PID/name/full-command/parent/creation-time identities were verified and only PID 28924 and PID 6844 were stopped (exit 0). No process tree or other service was stopped. Initial and post-stop preflights, identity checks and outcomes are retained. Chrome activity remained at the final preflight (PID 22132 about 101% of one core); this is a recorded limitation, not an invented CPU acceptance cutoff. The user may have used the machine; absence of such activity cannot be guaranteed.

The top twenty processes by CPU delta over the recorded 4.54575-second sample (100% means one fully occupied core):

| PID | Process | CPU seconds in sample | Percent of one core |
|---|---|---|---|
| 22132 | chrome | 4.59375 | 101.056 |
| 41844 | powershell | 3.01562 | 66.3394 |
| 2484 | chrome | 1.34375 | 29.5606 |
| 20336 | chrome | 1.21875 | 26.8107 |
| 40328 | chrome | 1.1875 | 26.1233 |
| 31120 | chrome | 0.6875 | 15.124 |
| 25624 | chrome | 0.296875 | 6.53082 |
| 32440 | chrome | 0.25 | 5.49964 |
| 31544 | chrome | 0.140625 | 3.09355 |
| 26960 | audiodg | 0.140625 | 3.09355 |
| 29352 | chrome | 0.109375 | 2.40609 |
| 26776 | Code | 0.078125 | 1.71864 |
| 4476 | Code | 0.046875 | 1.03118 |
| 11360 | claude | 0.03125 | 0.687455 |
| 41320 | chrome | 0.03125 | 0.687455 |
| 11872 | Code | 0.03125 | 0.687455 |
| 15984 | Code | 0.03125 | 0.687455 |
| 33468 | chrome | 0.03125 | 0.687455 |
| 20344 | chrome | 0.03125 | 0.687455 |
| 38856 | chrome | 0.015625 | 0.343728 |

Measurement start: 2026-12-05T11:22:05.538760+08:00. End: 2026-12-05T12:50:45.559516+08:00.

The foreground Python harness executes one prebuilt executable synchronously at a time; no background or parallel benchmark is launched. RAYON_NUM_THREADS=1. Every round/arm uses a fresh CRITERION_HOME. Odd rounds run old then new (or off then on); even rounds reverse the pair. Thirty rounds are kept in their original order with none discarded and no added warmup round. Criterion's original sample_size(10), 6-second measurement time and default warmup remain unchanged.

Regression uses the literal filter `zwtv_10s_t1|stream_push_10s_480chunk`, four existing groups only. Cost uses two separate invocations, each with only `stream_push_quality_10s_480chunk` or `stream_push_sharpness_10s_480chunk`; it never combines the arms in one invocation. The recorder checks exact expected paths, including avx2 (not auto_scalar_fallback), before accepting each completed arm. Raw estimates.json files are copied byte-for-byte; other Criterion output is not delivered. Per-invocation command, start/end, exit and output tail remain beside full logs.

The independent statistics script reads only median.point_estimate (ns) from each raw file. Sample SD uses n-1=29; SE=SD/sqrt(30). Regression pairs new-old and compares mean(d)+1.699*SE against 1% of the old 30-round mean. Cost pairs on/off and compares mean(r)+1.699*SE_r against 1.10. PASS is evaluated first. A failing regression bound with 1.699*SE above the 1% limit is UNDETERMINED; otherwise FAIL. A failing cost bound with mean(r)<=1.10 is UNDETERMINED; otherwise FAIL. No threshold, estimator, selected round or product code was changed after measurement. No cause investigation was run for a failing result.

Deviation: none in the registered measurement procedure. A preliminary .ps1 launch was blocked by the local execution policy (exit 1); the same read-only commands ran inline successfully without changing policy. An initial overly strict wait for browser idleness was corrected before measurement using BRIEF 3.4.5: browser load is reported, while no additional CPU gate is imposed. The before/after decision records remain available. Initial public-API rustdoc path routing and verifier heading lookup happened before measurement and are separately retained; they do not change either benchmark build or sample. This result describes this machine, toolchain and run, not another platform or an audio-callback deadline.

Delivered helper scripts require WP3_ACCEPTANCE_ROOT pointing to the original acceptance workspace. The original data-free repo and supplied inputs must be present there; no licensed ISO materials are needed or permitted for these helpers. The source-review runner module is shared by the command and measurement recipes.
