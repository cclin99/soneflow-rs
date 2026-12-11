23: ## What it provides
24: 
25: - ISO 532-1 stationary loudness (`loudness_zwst`)
26: - ISO 532-1 time-varying loudness (`loudness_zwtv`)
27: - Total loudness in **sone** and specific loudness in **sone/Bark**
28: - Sone-to-phon conversion
29: - DIN 45692 sharpness in **acum**, stationary, time-varying and streaming: a DIN 45692 sharpness implementation consistent with MoSQITo 1.2.1
30: - A stateful 48 kHz streaming path with a 2 ms output grid
31: - Automatic SIMD dispatch, detected at run time: AVX2+FMA on x86-64, NEON on aarch64; a scalar fallback when the CPU has neither
32: - Rust, C ABI, and Python interfaces
33: - A small calibrated-WAV CLI example
34: - API, SIMD, determinism, C ABI and Python checks, with MoSQITo 1.2.1 used as a compatibility baseline
35: 
36: The engine consumes **calibrated acoustic pressure samples in pascals**, not raw dBFS values. It complements dBFS/LUFS/dB SPL monitoring; it does not replace those meters.
37: 
38: ## Current boundaries
39: 
40: - Input sample rate is exactly **48,000 Hz**. Resampling belongs upstream.
41: - Input calibration from digital full scale to pascals is the integrator's responsibility.
42: - The Rust streaming hot path is tested for no allocation after construction and does not initialize Rayon; Python `push()` necessarily allocates NumPy outputs.
43: - The stream has 24 input samples of algorithmic latency and marks the first 580 output frames as warm-up.
44: - The main loudness factors that do not depend on the input are computed once per process, by the first call made under round-to-nearest; creating a stream under round-to-nearest is such a call. A stream created under another rounding mode does not compute them, so if it is then used under round-to-nearest and no earlier call has computed them, its first `push` does. That `push` takes longer.
45: - Batch ZWTV uses Rayon for throughput. Do not treat batch benchmarks as audio-callback deadline evidence.
46: - This repository does not provide a finished VST/DAW plug-in or observability dashboard.
47: - On aarch64 (Linux, and macOS on Apple Silicon) the time-varying filter bank and nonlinear decay, in the batch functions and in the stream, run on the NEON backend automatically (detected at run time; `soneflow::simd::set_force_scalar(true)` forces the scalar backend), and both platforms are covered by CI (`ubuntu-24.04-arm`, `macos-15`). In a qualified floating-point environment (the default one: round to nearest, no floating-point traps enabled, no default-NaN or alternate handling mode set; flush-to-zero may be on or off) the batch functions and the stream take the fast path, as on x86-64; in any other environment they stay on the checked path. Which path runs does not change the output. On the test signals of `simd_parity`, NEON loudness differs from scalar loudness within the same tolerances as AVX2. The measured results below include NEON against scalar on both runners. Frozen output hashes are asserted bit for bit on Linux aarch64, for the scalar and the NEON backend; macOS has no frozen values (its system libm differs from glibc), so the hash checks there only print.
48: - ISO 532-1 loudness and DIN 45692 sharpness are implemented. Roughness, tonality, and other standards are outside this implementation.
49: 
294: ## Measured results (0.5.0)
295: 
296: Measured on 2026-12-11 from the product code of 0.5.0 (tag `v0.5.0`). The x86-64 tables come from one machine: Windows 10 (build 19045), AMD Zen 2 CPU (family 23 model 113, 12 logical CPUs), rustc 1.99.1, Python 3.11.9, NumPy 2.4.6, MoSQITo 1.2.1. The aarch64 table comes from two GitHub-hosted CI runners and is described there. Other machines will give other timings; the commands to reproduce are listed below the tables. Under round-to-nearest, 0.5.0 computes loudness and sharpness on x86-64 bit for bit what 0.4.0 computes when both are built on the same machine. Timings taken on different days differ by several percent, so do not read a version difference from this table and an older one: on 2026-12-10, in 30 alternating runs of the single-thread AVX2 batch row on this machine, the product code of 0.4.0 and the code that became 0.5.0 both took 89.2 ms on average (`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`), while this table shows 87.3 ms and the 0.4.0 table showed 91.5 ms; MoSQITo, which did not change, took 6.77 s here and 6.69 s on 2026-12-05.
297: 
298: ### Speed on x86-64
299: 
300: | Measurement | Result |
301: |---|---|
302: | ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 7.76 ms (sd 0.51 ms), MoSQITo 6.765 s (sd 0.045 s): about 871x faster; 386x real time vs 0.44x |
303: | ZWTV, 10 s signal, Rust batch, 12 threads | scalar 38.5 ms, AVX2 25.0 ms |
304: | ZWTV, 10 s signal, Rust batch, 1 thread (`RAYON_NUM_THREADS=1`) | scalar 179.0 ms, AVX2 87.3 ms |
305: | Third-octave filter bank, 10 s signal, 12 threads | scalar 13.2 ms, AVX2 5.46 ms |
306: | Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 174.6 ms, AVX2 74.9 ms (about 75 µs per 10 ms chunk on average) |
307: | Stream with sharpness (`push_with_sharpness_din`), same signal and chunks, one thread | scalar 177.4 ms, AVX2 76.9 ms; `push_with_quality` in the same run: scalar 176.0 ms, AVX2 74.8 ms |
308: 
309: Rust timings are Criterion medians. The Python row and the single-thread batch row were each measured three times and show the middle run (for the single-thread row, the middle run of each backend); the other rows are single runs. Batch throughput is not callback latency; measure the stream on the target host before relying on it in an audio callback.
310: 
311: ### Speed on aarch64 (GitHub-hosted CI runners)
312: 
313: Measured on 2026-12-11 from the same commit with the manual workflows `bench-ab.yml` and `compare-mosqito.yml`, on two GitHub-hosted runners: `ubuntu-24.04-arm` (Linux, Neoverse-N2, 4 cores, rustc 1.100.1, Python 3.11.18) and `macos-15` (macOS 15.8.3, Apple M1 (Virtual), 3 cores, rustc 1.100.1, Python 3.11.9). Both are shared machines, and their CPUs differ: do not compare the two columns with each other, or either of them with the x86-64 table.
314: 
315: | Measurement | `ubuntu-24.04-arm` | `macos-15` |
316: |---|---|---|
317: | ZWTV, 10 s signal, Rust batch, 1 thread | scalar 203.6 ms, NEON 116.0 ms (1.75x) | scalar 235.3 ms, NEON 87.1 ms (2.70x) |
318: | Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 205.5 ms, NEON 94.8 ms (2.17x) | scalar 206.5 ms, NEON 72.5 ms (2.85x) |
319: | ZWTV, 10 s signal, Rust batch, every core of the runner | 4 threads: scalar 69.4 ms, NEON 49.2 ms (1.41x); standard error of the paired difference 0.078 ms | 3 threads: scalar 102.0 ms, NEON 50.4 ms (2.02x); standard error of the paired difference 3.0 ms; noisy, indicative only |
320: | ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 10.8 ms (sd 0.83 ms), MoSQITo 3.602 s (sd 0.011 s): about 333x faster | soneflow 30.1 ms (sd 23.6 ms), MoSQITo 4.152 s (sd 0.471 s): about 138x faster; noisy, indicative only |
321: 
322: The three Rust rows are not measured the way the x86-64 rows are. Each number is the mean over 30 rounds of the per-round Criterion median; in every round both backends run from the same build, and the order alternates from round to round. In the two single-thread rows NEON is faster than scalar on both runners by more than the noise: the mean paired difference plus 1.699 standard errors is below zero. The multi-core row has no pass criterion. On `macos-15` the rounds vary widely: in every Rust row the sample standard deviation over the 30 rounds is 9 % to 17 % of the mean, against 1.2 % or less on `ubuntu-24.04-arm`, so read that column as indicative.
323: 
328: ### Agreement with MoSQITo 1.2.1
329: 
330: | Path and fixtures | Total loudness | Specific loudness |
331: |---|---|---|
332: | ZWST, 4 synthetic fixtures (sines, white noise) | max 4.7e-4 sone (relative max 6.2e-5) | max 1.5e-4 sone/Bark |
333: | ZWTV, 3 synthetic fixtures (sine, tone pulse, 60→80 dB step), same initial state as MoSQITo (`nl_init="mosqito_tail"`) | max 1.7e-4 sone, except 3.9e-3 on the step | max 2.2e-2 sone/Bark |
334: | ZWTV, 3 s test signal, default zero state, Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |
335: 
336: The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The fixture rows come from the MoSQITo golden fixtures. All three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0. The two fixture rows were measured on x86-64 only; the third row was also measured on `ubuntu-24.04-arm` and on `macos-15`, and both give the same two numbers.
337: 
338: | Sharpness (DIN 45692), signals generated by `tools/compare_sharpness_mosqito.py` | Sharpness |
339: |---|---|
340: | Stationary, 5 synthetic signals (sines at 250 Hz, 1, 4 and 8 kHz, white noise) | max 5.2e-4 acum (relative max 8.1e-5) |
341: | Time-varying, 4 synthetic signals (sines at 1 and 8 kHz, tone pulse, 60→80 dB step), `nl_init="mosqito_tail"` | max 5.8e-3 acum (relative max 6.8e-4) |
342: | The same loudness result given to both sharpness formulas | relative max 2.6e-15 |
343: 
344: The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). The three rows were measured again for 0.5.0 on the x86-64 machine and are the same as for 0.4.0; `ubuntu-24.04-arm` gives the same numbers, and `macos-15` gives the same first two rows and 2.8e-15 in the last row.
345: 
346: ### Reproduce
347: 
348: ```powershell
349: cargo bench -p soneflow --bench loudness
350: $env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
351: cargo bench -p soneflow --features internals --bench core -- filter_bank
352: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
353: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
354: .venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
355: .venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
356: cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
357: ```
358: 
359: The MoSQITo golden tests need `data/` (see [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)). The numbers above come from the synthetic fixtures only.
360: 
361: `compare_mosqito.py` runs in the `.venv` that `tools/setup_env.sh` builds from `tools/requirements.lock`. In an environment of your own, install matplotlib (3.11.0 in the lock) next to MoSQITo 1.2.1: MoSQITo does not declare it as a dependency, but some of its modules import it.
362: 
363: The aarch64 table comes from two manual workflows. With the GitHub CLI, in a repository where Actions can run them:
364: 
365: ```sh
366: gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=1 -f runner=ubuntu-24.04-arm -f filter=zwtv_10s_t1/scalar/480000 -f new_filter=zwtv_10s_t1/neon/480000
367: gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
368: gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
369: ```
370: 
371: `old` and `new` are the same commit. For the stream row the two filters are `stream_push_10s_480chunk/scalar` and `stream_push_10s_480chunk/neon`; for the other column, `runner=macos-15`. Each run uploads its raw output (the Criterion estimates of every round and a summary, or the output of the three comparison commands) as an artifact.
372: 