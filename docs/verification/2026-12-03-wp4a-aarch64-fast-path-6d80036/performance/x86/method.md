# x86 measurement method / 量測方法

Windows x86_64, AMD Ryzen 5 3600, 6 cores / 12 logical processors. Rust 1.99.1 (58cf8f9c3), LLVM23.1.1, x86_64-pc-windows-msvc. Complete rustc output: commands/environment.log; CPU: cpu.json.

Batch start: 2026-12-03T08:22:27.4073273+08:00. End: 2026-12-03T09:22:35.8389244+08:00. Elapsed about 60m08s. The original brief estimated 90 minutes; no duration was shortened or sample setting changed.

快照為 baseline48782cd22088a92f9211130e4a7af35ec24a9fe4 與 candidate6d80036dd8ae852b17406bb1c95a436f898abb81；git archive 匯出至獨立 perf-old/perf-new，再用 Windows tar 解出，各自 target，預設 feature、locked/offline，各建置一次。Both versions used separate archived sources/targets and one build each. Archive and executable SHA-256 are in build-inputs.json. Archive hashes identify the original tar files, not delivery text.

Build command per version: `cargo bench --manifest-path <snapshot>/soneflow/Cargo.toml --bench loudness --no-run --locked --offline`. Run: `<binary> --bench --noplot "zwtv_10s_t1|stream_push_10s_480chunk"`. RAYON_NUM_THREADS=1; unique CRITERION_HOME per round/version. TEMP/TMP/CARGO_TARGET_DIR stayed inside acceptance root. HASH_GATE_DUMP_ONLY unset. The harness inherited REQUIRE_AVX2=1 (relevant to hash test, not benchmark selection).

Foreground PowerShell loop invoked a synchronous Python runner for each of 30 rounds. Odd old→new; even new→old. Each subprocess completed before the next; no parallel/background measurements and no build/test/disassembly/other local analysis during measurement. Only progress polling/messages occurred. All60 child exits=0; foreground loop exit=0. Each round has completed.json with timestamps and order. No missing/duplicate rounds; exact4 labels matched on every side, including actual avx2 labels. 240 estimates.json copied byte-for-byte. No Criterion base/plots/raw samples shipped.

bench設定未改：sample_size10、measurement_time6s、預設暖機3s；不加暖機輪，第1輪保留；全部30輪不剔除。The only elapsed-time difference from the brief is the shorter actual total. No statistical/protocol deviation.

Before batch: processes-before.json records top20 cumulativeCPU at08:21:36; activity-before.json and agent-activity-before.json sample recent CPU. build-process-check.json is empty (no cargo/rustc/rustdoc/clippy/loudness). Existing Claude/Codex processes were present, mostly zero short-intervalCPU, small deltas0.03125s/0.015625s observed. Parent confirmed no local work and notified user to idle. This supports no known competing build/task, not proof that every existing agent/user stayed inactive for the hour. Background browser/editor activity and scheduler/thermal variation cannot be excluded. No affinity, priority or power-plan manipulation was introduced.

Independent recomputation: `python recompute.py <this-directory>`. Input exclusively each round's original estimates median.point_estimate(ns), converted to ms. Paired d=new-old; sample SD denominator29; SE=s_d/sqrt30; upper=dbar+1.699SE; limit=oldmean*.01. First test upper≤limit. Only when false, margin>limit means UNDETERMINED; otherwise FAIL. All four full distributions in summary.md/recomputed.json,120 paired rows in rounds.csv. BatchAVX2 FAIL is retained; no root-cause work or optional rerun.
