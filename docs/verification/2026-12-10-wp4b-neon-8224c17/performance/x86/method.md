# E3.6 method / 量測方法

One valid foreground batch, 30 alternating pairs, no exclusions, no retries. 一批有效前景量測，30 輪奇舊先／偶新先，未剔除或重跑。

Start 2026-12-10 22:00:26.052969 +08:00; end 23:00:17.205836 +08:00. Both git archives extracted to fresh perf-old/perf-new; separate target-perf-old/target-perf-new. Existing tmp/base-943c6f5 was not used.

old tar SHA256 `128057ecc2c4fd69c48f6b7df4c065e3a2dabf06d8eb002f1ea62398817209a5`; new tar `a874d8ba12ef336ccfffd74754672ff84ee799fa0125cec8f3ff0dc9b9834750`.

Both builds: `cargo bench -p soneflow --bench loudness --no-run --locked`, default features, CARGO_PROFILE_BENCH_CODEGEN_UNITS=1, RAYON_NUM_THREADS=1. Rust 1.99.1 (58cf8f9c35b355199727627d07ae34a4e2846d67), LLVM23.1.1, x86_64-pc-windows-msvc; full `rustc -Vv` in commands/005-toolchain.log. Build exit 0 both sides. No compilation between rounds. Each direct benchmark subprocess was awaited before the next; no parallel/background/detached work. 每輪每側直接執行 benchmark，等待結束後才繼續。

Arguments `--bench --noplot "zwtv_10s_t1|stream_push_10s_480chunk"`; new empty CRITERION_HOME each side/round. Exactly the four required benchmarks selected. Frozen sample_size10, measurement_time6s, default warmup3s. No extra warmup, round1 retained. Criterion's automatic extension where ten samples exceed 6s and outlier notices are retained; they caused no exclusion. Gnuplot unavailable/plotters fallback is recorded. No protocol deviation.

`batch-1/execution.json` records every exact command, times, exit codes and executable SHA256. All60 sides exit0. `processes-before.txt` and `processes-after.txt` contain timed CPU top20 and relevant process snapshots. Own Codex CLI PID12428 and child shells are the verifier; no concurrent cargo/rustc/other bench was observed at endpoints. Existing Claude desktop/VSCode UI processes were distinguished from build agents; post-measure-process attribution is retained. The user's idle pledge was accepted; endpoint snapshots cannot guarantee inactivity throughout. 使用者已同意不用機器；程序快照無法證明全程完全無其他負載，這是量測限制。

Per round use median.point_estimate ns from each original estimates.json. d=new-old; sample SD divisor29; SE=SD/sqrt30; upper=dbar+1.699SE. Compare upper <=0.01*old mean. All30 pairs retained; old-first/new-first each15. Original raw files remain unchanged; delivery hashes apply after path redaction. Source/binary/archive hashes describe originals.
