# V4 Independent Performance Verification Method

- **Date**: 2026-12-02 (Asia/Taipei)
- **Verifier**: Gemini 4 Neon (independent verifier)
- **Commits**:
  - Baseline: `f7dc8df466543388f324e8aef63d3eecfab60bc6` (`f7dc8df`, `main`)
  - Candidate: `c21368fa3d4cfccc122e88f696a9146cc688b89a` (`c21368f`, `refactor/wp2-split-stream`)
- **Snapshot archives** (exported via `git -C repo archive --format=tar` and extracted with Windows native `C:\Windows\System32\tar.exe` into sibling `perf-base` and `perf-new`):
  - `perf-base.tar` SHA-256: `E4783670CED9FC0DDD6F84498E62D87E4FD30ACDCA72A30F951E5EF3F994ADDD`
  - `perf-new.tar` SHA-256: `93C100D0853BD9CFA8F74546621A47CDEDB877962624CCEB615F2B01D77C38BA`
- **Toolchain** (identical for both snapshots):
  - `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, host `x86_64-pc-windows-msvc`, LLVM `23.1.1`
  - `cargo 1.99.1 (5f94df478 2026-08-27)`
- **Environment & isolation**:
  - `TEMP` / `TMP` = `<WORK_DIR>\tmp`, `PYTHONDONTWRITEBYTECODE=1`, default `CARGO_HOME` (offline build using cached crates).
  - Separate build directories: `CARGO_TARGET_DIR=<WORK_DIR>\perf-base-target` and `<WORK_DIR>\perf-new-target`.
  - Pre-build before timing (default features, no `[profile]` overrides):
    - `cargo bench --manifest-path <WORK_DIR>\perf-base\soneflow\Cargo.toml --bench loudness --no-run --offline` (exit 0)
    - `cargo bench --manifest-path <WORK_DIR>\perf-new\soneflow\Cargo.toml --bench loudness --no-run --offline` (exit 0)
  - All other verifier builds, tests, lints, and doc generations were completely stopped before timing began.
- **Measurement procedure**:
  - Command executed in each snapshot's `soneflow\` directory with `RAYON_NUM_THREADS=1`:
    `cargo bench --offline --bench loudness -- --noplot "zwtv_10s_t1|stream_push_10s_480chunk"`
  - Strict sequential foreground interleaved order: `base1, new1, base2, new2, base3, new3` (no parallel or background agent work).
  - Criterion default warm-up (`3.0 s`); bench file configures `sample_size(10)` and `measurement_time(6 s)`. No extra warm-up round; first round retained.
  - Batch 1 wall-clock window: `2026-12-02T00:45:27+08:00` to `2026-12-02T00:52:04+08:00` (all 6 rounds exit 0).
  - Immediately after each round, all four untouched `estimates.json` files were copied into `batch1/<round>/` and verified that `auto_scalar_fallback` was absent (all auto-dispatch labels were `avx2`).
  - Statistic per round: `median.point_estimate` (ns).
  - Aggregation per arm & version: median of 3 rounds; full range = `max - min`.
  - Noise gate: any arm/version with `range / median > 0.05` triggers one complete second 6-round batch (preserving Batch 1). Batch 1 maximum `range / median` across all 8 arm×version cells was `0.010211` (≤ 0.05), so no retry was triggered.
  - Pass criterion (all 4 arms): `new_median - base_median <= max(base_range, new_range)`. Percentages are not used as a decision criterion.
- **Discrepancies between `prereg.md` and `2026-11-28-soneflow-0.2.1-acceptance-ddbe9e2/performance/method.md`** (`prereg.md` governs per brief §3.4):
  1. `CARGO_HOME`: 0.2.1 `method.md` line 5 set `CARGO_HOME=<root>/cargo-home`; `prereg.md` and the WP2 brief specify using the default `CARGO_HOME` with `--offline`. Followed `prereg.md` / brief.
  2. Additional AVX2 improvement condition: 0.2.1 `method.md` line 11 required `candidate median < baseline median` for AVX2 (specific to 0.2.1 N2); `prereg.md` Section 2 requires only `new_median - base_median <= max(base_range, new_range)` across all four arms (WP2 is a pure refactor). Followed `prereg.md`.
  3. 0.2.1 `method.md` lines 13–15 covered N2 `llvm-objdump` inspection, which is outside WP2 scope.
- **Limitation**:
  - Although zero other agent workloads ran during Batch 1, background OS or user workstation activity on this Windows host cannot be guaranteed absent. This risk is bounded by the preregistered `range / median <= 0.05` noise gate (observed max `0.010211`, well under the 0.05 threshold).
