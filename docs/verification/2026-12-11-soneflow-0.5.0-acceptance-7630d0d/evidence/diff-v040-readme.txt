diff --git a/README.md b/README.md
index 7f276c8..ec2e67a 100644
--- a/README.md
+++ b/README.md
@@ -4,0 +5,7 @@
+[![Release](https://img.shields.io/github/v/release/cclin99/soneflow-rs?color=blue)](https://github.com/cclin99/soneflow-rs/releases/latest)
+[![License](https://img.shields.io/github/license/cclin99/soneflow-rs)](LICENSE)
+[![Rust 1.88+](https://img.shields.io/badge/Rust-1.88%2B-CE422B?logo=rust&logoColor=white)](soneflow/)
+[![C ABI](https://img.shields.io/badge/C-ABI-555555?logo=c&logoColor=white)](soneflow-ffi/)
+[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](soneflow-py/)
+[![Listed in LISQM](https://img.shields.io/badge/listed_in-LISQM-25c59b?labelColor=0f7d60)](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+
@@ -24 +31 @@ The engine was developed through human-directed AI collaboration, test-first ite
-- Automatic AVX2+FMA dispatch on supported x86-64 CPUs, with a scalar fallback
+- Automatic SIMD dispatch, detected at run time: AVX2+FMA on x86-64, NEON on aarch64; a scalar fallback when the CPU has neither
@@ -40 +47 @@ The engine consumes **calibrated acoustic pressure samples in pascals**, not raw
-- On aarch64 (Linux, and macOS on Apple Silicon) the batch functions and the stream compute on the scalar path, and both platforms are covered by CI (`ubuntu-24.04-arm`, `macos-15`). In a qualified floating-point environment (the default one: round to nearest, no floating-point traps enabled, no default-NaN or alternate handling mode set; flush-to-zero may be on or off) they take the same scalar fast path as x86-64; in any other environment they stay on the checked path. Which path runs does not change the output. aarch64 has no NEON kernel yet; the measured results below are x86-64 only. Frozen output hashes are asserted bit for bit on Linux aarch64; macOS has no frozen values (its system libm differs from glibc), so the hash checks there only print.
+- On aarch64 (Linux, and macOS on Apple Silicon) the time-varying filter bank and nonlinear decay, in the batch functions and in the stream, run on the NEON backend automatically (detected at run time; `soneflow::simd::set_force_scalar(true)` forces the scalar backend), and both platforms are covered by CI (`ubuntu-24.04-arm`, `macos-15`). In a qualified floating-point environment (the default one: round to nearest, no floating-point traps enabled, no default-NaN or alternate handling mode set; flush-to-zero may be on or off) the batch functions and the stream take the fast path, as on x86-64; in any other environment they stay on the checked path. Which path runs does not change the output. On the test signals of `simd_parity`, NEON loudness differs from scalar loudness within the same tolerances as AVX2. The measured results below include NEON against scalar on both runners. Frozen output hashes are asserted bit for bit on Linux aarch64, for the scalar and the NEON backend; macOS has no frozen values (its system libm differs from glibc), so the hash checks there only print.
@@ -74 +81 @@ flowchart TB
-The stationary front end intentionally follows the MoSQITo-compatible spectrum path. The time-varying path uses a third-octave filter bank, nonlinear decay, Bark integration, and temporal weighting. Scalar, AVX2, Rayon, binding, and streaming variants share the same core equations and are guarded by parity tests.
+The stationary front end intentionally follows the MoSQITo-compatible spectrum path. The time-varying path uses a third-octave filter bank, nonlinear decay, Bark integration, and temporal weighting. Scalar, AVX2, NEON, Rayon, binding, and streaming variants share the same core equations and are guarded by parity tests.
@@ -287 +294 @@ The comparison tool measures the configured local Rust/Python environment. Inter
-## Measured results (0.4.0)
+## Measured results (0.5.0)
@@ -289 +296 @@ The comparison tool measures the configured local Rust/Python environment. Inter
-Measured on 2026-12-05 from the product code of 0.4.0 (tag `v0.4.0`): Windows 10 (build 19045), AMD Zen 2 CPU (family 23 model 113, 12 logical CPUs), rustc 1.99.1, Python 3.11.9, NumPy 2.4.6, MoSQITo 1.2.1. Other machines will give other timings; the commands to reproduce are listed below the tables. All rows are x86-64; aarch64 timings have not been measured yet. Under round-to-nearest, 0.4.0 computes loudness bit for bit what 0.3.0 computes on x86-64 when both are built on the same machine. Timings taken on different days differ by several percent, so do not read a version difference from this table and an older one: on this day, in 30 alternating runs of the single-thread AVX2 batch row, the 0.3.0 build took 90.9 ms on average (its own table shows 89.7 ms) and 0.4.0 took 90.8 ms; MoSQITo, which did not change, took 6.69 s here and 6.71 s on 2026-12-01.
+Measured on 2026-12-11 from the product code of 0.5.0 (tag `v0.5.0`). The x86-64 tables come from one machine: Windows 10 (build 19045), AMD Zen 2 CPU (family 23 model 113, 12 logical CPUs), rustc 1.99.1, Python 3.11.9, NumPy 2.4.6, MoSQITo 1.2.1. The aarch64 table comes from two GitHub-hosted CI runners and is described there. Other machines will give other timings; the commands to reproduce are listed below the tables. Under round-to-nearest, 0.5.0 computes loudness and sharpness on x86-64 bit for bit what 0.4.0 computes when both are built on the same machine. Timings taken on different days differ by several percent, so do not read a version difference from this table and an older one: on 2026-12-10, in 30 alternating runs of the single-thread AVX2 batch row on this machine, the product code of 0.4.0 and the code that became 0.5.0 both took 89.2 ms on average (`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`), while this table shows 87.3 ms and the 0.4.0 table showed 91.5 ms; MoSQITo, which did not change, took 6.77 s here and 6.69 s on 2026-12-05.
@@ -291 +298 @@ Measured on 2026-12-05 from the product code of 0.4.0 (tag `v0.4.0`): Windows 10
-### Speed
+### Speed on x86-64
@@ -295,6 +302,6 @@ Measured on 2026-12-05 from the product code of 0.4.0 (tag `v0.4.0`): Windows 10
-| ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 8.04 ms (sd 0.48 ms), MoSQITo 6.687 s (sd 0.018 s): about 832x faster; 373x real time vs 0.45x |
-| ZWTV, 10 s signal, Rust batch, 12 threads | scalar 40.9 ms, AVX2 28.0 ms |
-| ZWTV, 10 s signal, Rust batch, 1 thread (`RAYON_NUM_THREADS=1`) | scalar 183.6 ms, AVX2 91.5 ms |
-| Third-octave filter bank, 10 s signal, 12 threads | scalar 12.9 ms, AVX2 5.38 ms |
-| Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 172.4 ms, AVX2 74.2 ms (about 74 µs per 10 ms chunk on average) |
-| Stream with sharpness (`push_with_sharpness_din`), same signal and chunks, one thread | scalar 175.2 ms, AVX2 76.3 ms; `push_with_quality` in the same run: scalar 173.1 ms, AVX2 74.3 ms |
+| ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 7.76 ms (sd 0.51 ms), MoSQITo 6.765 s (sd 0.045 s): about 871x faster; 386x real time vs 0.44x |
+| ZWTV, 10 s signal, Rust batch, 12 threads | scalar 38.5 ms, AVX2 25.0 ms |
+| ZWTV, 10 s signal, Rust batch, 1 thread (`RAYON_NUM_THREADS=1`) | scalar 179.0 ms, AVX2 87.3 ms |
+| Third-octave filter bank, 10 s signal, 12 threads | scalar 13.2 ms, AVX2 5.46 ms |
+| Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 174.6 ms, AVX2 74.9 ms (about 75 µs per 10 ms chunk on average) |
+| Stream with sharpness (`push_with_sharpness_din`), same signal and chunks, one thread | scalar 177.4 ms, AVX2 76.9 ms; `push_with_quality` in the same run: scalar 176.0 ms, AVX2 74.8 ms |
@@ -303,0 +311,13 @@ Rust timings are Criterion medians. The Python row and the single-thread batch r
+### Speed on aarch64 (GitHub-hosted CI runners)
+
+Measured on 2026-12-11 from the same commit with the manual workflows `bench-ab.yml` and `compare-mosqito.yml`, on two GitHub-hosted runners: `ubuntu-24.04-arm` (Linux, Neoverse-N2, 4 cores, rustc 1.100.1, Python 3.11.18) and `macos-15` (macOS 15.8.3, Apple M1 (Virtual), 3 cores, rustc 1.100.1, Python 3.11.9). Both are shared machines, and their CPUs differ: do not compare the two columns with each other, or either of them with the x86-64 table.
+
+| Measurement | `ubuntu-24.04-arm` | `macos-15` |
+|---|---|---|
+| ZWTV, 10 s signal, Rust batch, 1 thread | scalar 203.6 ms, NEON 116.0 ms (1.75x) | scalar 235.3 ms, NEON 87.1 ms (2.70x) |
+| Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 205.5 ms, NEON 94.8 ms (2.17x) | scalar 206.5 ms, NEON 72.5 ms (2.85x) |
+| ZWTV, 10 s signal, Rust batch, every core of the runner | 4 threads: scalar 69.4 ms, NEON 49.2 ms (1.41x); standard error of the paired difference 0.078 ms | 3 threads: scalar 102.0 ms, NEON 50.4 ms (2.02x); standard error of the paired difference 3.0 ms; noisy, indicative only |
+| ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 10.8 ms (sd 0.83 ms), MoSQITo 3.602 s (sd 0.011 s): about 333x faster | soneflow 30.1 ms (sd 23.6 ms), MoSQITo 4.152 s (sd 0.471 s): about 138x faster; noisy, indicative only |
+
+The three Rust rows are not measured the way the x86-64 rows are. Each number is the mean over 30 rounds of the per-round Criterion median; in every round both backends run from the same build, and the order alternates from round to round. In the two single-thread rows NEON is faster than scalar on both runners by more than the noise: the mean paired difference plus 1.699 standard errors is below zero. The multi-core row has no pass criterion. On `macos-15` the rounds vary widely: in every Rust row the sample standard deviation over the 30 rounds is 9 % to 17 % of the mean, against 1.2 % or less on `ubuntu-24.04-arm`, so read that column as indicative.
+
@@ -316 +336 @@ The test suite includes checks against ISO 532-1 Annex B. The Annex B test signa
-The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The fixture rows come from the MoSQITo golden fixtures. All three rows were measured again for 0.4.0 and are the same as for 0.3.0.
+The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The fixture rows come from the MoSQITo golden fixtures. All three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0. The two fixture rows were measured on x86-64 only; the third row was also measured on `ubuntu-24.04-arm` and on `macos-15`, and both give the same two numbers.
@@ -324 +344 @@ The specific-loudness differences are expected: where a slope ends inside a 0.1
-The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum).
+The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). The three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0; `ubuntu-24.04-arm` gives the same numbers, and `macos-15` gives the same first two rows and 2.8e-15 in the last row.
@@ -342,0 +363,10 @@ The MoSQITo golden tests need `data/` (see [`docs/GOLDEN-REGEN-SOP.md`](docs/GOL
+The aarch64 table comes from two manual workflows. With the GitHub CLI, in a repository where Actions can run them:
+
+```sh
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=1 -f runner=ubuntu-24.04-arm -f filter=zwtv_10s_t1/scalar/480000 -f new_filter=zwtv_10s_t1/neon/480000
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
+gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
+```
+
+`old` and `new` are the same commit. For the stream row the two filters are `stream_push_10s_480chunk/scalar` and `stream_push_10s_480chunk/neon`; for the other column, `runner=macos-15`. Each run uploads its raw output (the Criterion estimates of every round and a summary, or the output of the three comparison commands) as an artifact.
+
@@ -365,0 +396,5 @@ Please cite MoSQITo in research or derived validation work according to its docu
+Thanks also to **LISQM** (List of Implementations of Sound Quality Metrics), maintained by Zhenxian Li, for listing soneflow in its catalogue of open-source psychoacoustic and sound quality implementations. LISQM tracks each implementation by standard edition and by the validation it reports, which helps users compare implementations. soneflow is not affiliated with LISQM.
+
+- [soneflow on LISQM](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+- [LISQM repository](https://github.com/ZhenxianLi/LISQM)
+
diff --git a/README.zh-TW.md b/README.zh-TW.md
index 3a6b454..114e6af 100644
--- a/README.zh-TW.md
+++ b/README.zh-TW.md
@@ -4,0 +5,7 @@
+[![Release](https://img.shields.io/github/v/release/cclin99/soneflow-rs?color=blue)](https://github.com/cclin99/soneflow-rs/releases/latest)
+[![License](https://img.shields.io/github/license/cclin99/soneflow-rs)](LICENSE)
+[![Rust 1.88+](https://img.shields.io/badge/Rust-1.88%2B-CE422B?logo=rust&logoColor=white)](soneflow/)
+[![C ABI](https://img.shields.io/badge/C-ABI-555555?logo=c&logoColor=white)](soneflow-ffi/)
+[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](soneflow-py/)
+[![Listed in LISQM](https://img.shields.io/badge/listed_in-LISQM-25c59b?labelColor=0f7d60)](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+
@@ -24 +31 @@
-- 支援的 x86-64 CPU 自動使用 AVX2+FMA，否則回退 scalar
+- 執行期偵測、自動 SIMD 分派：x86-64 用 AVX2+FMA，aarch64 用 NEON；CPU 都不支援時回退 scalar
@@ -40 +47 @@
-- aarch64（Linux，以及 Apple Silicon 的 macOS）上，批次函式與串流都能運算，走 scalar 路徑；兩個平台都在 CI 裡（`ubuntu-24.04-arm`、`macos-15`）。浮點環境合格時（也就是預設的環境：捨入到最近、沒有開啟浮點陷阱、沒有設 default-NaN 或其他替代處理模式；flush-to-zero 開或關都可以），走與 x86-64 相同的 scalar 快路徑；其他環境照舊走檢查路徑。走哪一條路徑都不影響輸出。aarch64 還沒有 NEON kernel；下方的實測結果只有 x86-64。凍結的輸出雜湊在 Linux aarch64 上逐位元斷言；macOS 沒有凍結值（系統的 libm 與 glibc 不同），雜湊檢查在那裡只印出。
+- aarch64（Linux，以及 Apple Silicon 的 macOS）上，批次函式與串流裡的時變濾波器組與非線性衰減自動用 NEON 後端（執行期偵測；`soneflow::simd::set_force_scalar(true)` 可強制改用 scalar 後端）；兩個平台都在 CI 裡（`ubuntu-24.04-arm`、`macos-15`）。浮點環境合格時（也就是預設的環境：捨入到最近、沒有開啟浮點陷阱、沒有設 default-NaN 或其他替代處理模式；flush-to-zero 開或關都可以），批次函式與串流走快路徑，與 x86-64 相同；其他環境照舊走檢查路徑。走哪一條路徑都不影響輸出。在 `simd_parity` 的測試訊號上，NEON 與 scalar 的響度差異落在與 AVX2 相同的容差內。下方的實測結果含兩個 runner 上 NEON 對 scalar 的量測。凍結的輸出雜湊在 Linux aarch64 上逐位元斷言，scalar 與 NEON 兩個後端都有；macOS 沒有凍結值（系統的 libm 與 glibc 不同），雜湊檢查在那裡只印出。
@@ -74 +81 @@ flowchart TB
-穩態前端刻意維持與 MoSQITo 相容的頻譜路徑；時變路徑則包含 1/3 倍頻程濾波、非線性衰減、Bark 積分與時間加權。Scalar、AVX2、Rayon、binding 與 streaming 版本共用同一套核心方程，並以 parity tests 看守。
+穩態前端刻意維持與 MoSQITo 相容的頻譜路徑；時變路徑則包含 1/3 倍頻程濾波、非線性衰減、Bark 積分與時間加權。Scalar、AVX2、NEON、Rayon、binding 與 streaming 版本共用同一套核心方程，並以 parity tests 看守。
@@ -287 +294 @@ cargo bench -p soneflow --features internals --bench core -- filter_bank
-## 實測結果（0.4.0）
+## 實測結果（0.5.0）
@@ -289 +296 @@ cargo bench -p soneflow --features internals --bench core -- filter_bank
-2026-12-05 以 0.4.0 的產品程式碼（tag `v0.4.0`）量測：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。換一台機器時間會不同；重現指令列在表格下方。各列都是 x86-64；aarch64 的耗時還沒量。在 round-to-nearest 下，0.4.0 在 x86-64 的響度計算結果與同一台機器上建置的 0.3.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：同一天輪流量單執行緒 AVX2 批次那一列各 30 次，0.3.0 平均 90.9 ms（它自己的表是 89.7 ms），0.4.0 是 90.8 ms；沒有改動的 MoSQITo 這次是 6.69 s，2026-12-01 是 6.71 s。
+2026-12-11 以 0.5.0 的產品程式碼（tag `v0.5.0`）量測。x86-64 的表來自同一台機器：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。aarch64 的表來自兩個 GitHub 代管的 CI runner，環境寫在那張表前面。換一台機器時間會不同；重現指令列在表格下方。在 round-to-nearest 下，0.5.0 在 x86-64 的響度與尖銳度計算結果與同一台機器上建置的 0.4.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：2026-12-10 在這台機器上輪流量單執行緒 AVX2 批次那一列各 30 次，0.4.0 的產品程式碼與後來成為 0.5.0 的程式碼平均都是 89.2 ms（`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`），這張表是 87.3 ms，0.4.0 的表是 91.5 ms；沒有改動的 MoSQITo 這次是 6.77 s，2026-12-05 是 6.69 s。
@@ -291 +298 @@ cargo bench -p soneflow --features internals --bench core -- filter_bank
-### 速度
+### x86-64 的速度
@@ -295,6 +302,6 @@ cargo bench -p soneflow --features internals --bench core -- filter_bank
-| ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 8.04 ms（標準差 0.48 ms），MoSQITo 6.687 s（標準差 0.018 s）：約快 832 倍；即時倍率 373 倍對 0.45 倍 |
-| ZWTV，10 秒訊號，Rust 批次，12 執行緒 | scalar 40.9 ms，AVX2 28.0 ms |
-| ZWTV，10 秒訊號，Rust 批次，單執行緒（`RAYON_NUM_THREADS=1`） | scalar 183.6 ms，AVX2 91.5 ms |
-| 三分之一倍頻程濾波器組，10 秒訊號，12 執行緒 | scalar 12.9 ms，AVX2 5.38 ms |
-| 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 172.4 ms，AVX2 74.2 ms（平均每 10 ms 區塊約 74 µs） |
-| 串流加尖銳度（`push_with_sharpness_din`），訊號與分塊同上，單執行緒 | scalar 175.2 ms，AVX2 76.3 ms；同一次量的 `push_with_quality`：scalar 173.1 ms，AVX2 74.3 ms |
+| ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 7.76 ms（標準差 0.51 ms），MoSQITo 6.765 s（標準差 0.045 s）：約快 871 倍；即時倍率 386 倍對 0.44 倍 |
+| ZWTV，10 秒訊號，Rust 批次，12 執行緒 | scalar 38.5 ms，AVX2 25.0 ms |
+| ZWTV，10 秒訊號，Rust 批次，單執行緒（`RAYON_NUM_THREADS=1`） | scalar 179.0 ms，AVX2 87.3 ms |
+| 三分之一倍頻程濾波器組，10 秒訊號，12 執行緒 | scalar 13.2 ms，AVX2 5.46 ms |
+| 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 174.6 ms，AVX2 74.9 ms（平均每 10 ms 區塊約 75 µs） |
+| 串流加尖銳度（`push_with_sharpness_din`），訊號與分塊同上，單執行緒 | scalar 177.4 ms，AVX2 76.9 ms；同一次量的 `push_with_quality`：scalar 176.0 ms，AVX2 74.8 ms |
@@ -303,0 +311,13 @@ Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那
+### aarch64 的速度（GitHub 代管的 CI runner）
+
+2026-12-11 以同一個 commit、用手動觸發的 workflow `bench-ab.yml` 與 `compare-mosqito.yml` 在兩個 GitHub 代管的 runner 上量測：`ubuntu-24.04-arm`（Linux、Neoverse-N2、4 核心、rustc 1.100.1、Python 3.11.18）與 `macos-15`（macOS 15.8.3、Apple M1 (Virtual)、3 核心、rustc 1.100.1、Python 3.11.9）。兩者都是共用的機器，CPU 也不同：兩欄不要互相比較，也不要拿任何一欄和 x86-64 的表比較。
+
+| 量測 | `ubuntu-24.04-arm` | `macos-15` |
+|---|---|---|
+| ZWTV，10 秒訊號，Rust 批次，單執行緒 | scalar 203.6 ms，NEON 116.0 ms（1.75 倍） | scalar 235.3 ms，NEON 87.1 ms（2.70 倍） |
+| 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 205.5 ms，NEON 94.8 ms（2.17 倍） | scalar 206.5 ms，NEON 72.5 ms（2.85 倍） |
+| ZWTV，10 秒訊號，Rust 批次，用 runner 的全部核心 | 4 執行緒：scalar 69.4 ms，NEON 49.2 ms（1.41 倍）；成對差的標準誤 0.078 ms | 3 執行緒：scalar 102.0 ms，NEON 50.4 ms（2.02 倍）；成對差的標準誤 3.0 ms；雜訊大，僅供參考 |
+| ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 10.8 ms（標準差 0.83 ms），MoSQITo 3.602 s（標準差 0.011 s）：約快 333 倍 | soneflow 30.1 ms（標準差 23.6 ms），MoSQITo 4.152 s（標準差 0.471 s）：約快 138 倍；雜訊大，僅供參考 |
+
+三列 Rust 的量法和 x86-64 各列不同。每個數字是 30 輪的平均，每輪取 Criterion 中位數；每一輪兩個 backend 都用同一份建置，先後順序逐輪交換。兩列單執行緒在兩個 runner 上，NEON 都比 scalar 快，而且超出雜訊：成對差的平均加 1.699 倍標準誤小於零。多核心那一列沒有設通過門檻。`macos-15` 各輪之間差異很大：每一列 Rust 的 30 輪樣本標準差是平均的 9% 到 17%，`ubuntu-24.04-arm` 則不超過 1.2%，所以那一欄只供參考。
+
@@ -316 +336 @@ Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那
-比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都為 0.4.0 重新量過，數值與 0.3.0 相同。
+比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同。兩列 fixture 只在 x86-64 量；第三列另外在 `ubuntu-24.04-arm` 與 `macos-15` 量過，兩邊的兩個數字都相同。
@@ -324 +344 @@ Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那
-尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。
+尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同；`ubuntu-24.04-arm` 量到相同的數字，`macos-15` 前兩列相同、最後一列是 2.8e-15。
@@ -342,0 +363,10 @@ MoSQITo golden 測試需要 `data/`（見 [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLD
+aarch64 那張表來自兩個手動觸發的 workflow。用 GitHub CLI，在能跑這些 Actions 的 repo 裡：
+
+```sh
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=1 -f runner=ubuntu-24.04-arm -f filter=zwtv_10s_t1/scalar/480000 -f new_filter=zwtv_10s_t1/neon/480000
+gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
+gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
+```
+
+`old` 與 `new` 是同一個 commit。串流那一列的兩個 filter 是 `stream_push_10s_480chunk/scalar` 與 `stream_push_10s_480chunk/neon`；另一欄把 `runner` 改成 `macos-15`。每個 run 會把原始輸出（每一輪的 Criterion 估計值與摘要，或三條比對指令的輸出）上傳成 artifact。
+
@@ -365,0 +396,5 @@ ISO 532-1 Annex B 的測試訊號與參考值隨標準授權，不在本 repo 
+也感謝 Zhenxian Li 維護的 **LISQM**（List of Implementations of Sound Quality Metrics）收錄 soneflow。LISQM 依標準版本整理開源心理聲學與音質指標的實作，並列出各實作公開的驗證，方便使用者比較。本專案與 LISQM 無隸屬關係。
+
+- [LISQM 上的 soneflow](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
+- [LISQM repository](https://github.com/ZhenxianLi/LISQM)
+
