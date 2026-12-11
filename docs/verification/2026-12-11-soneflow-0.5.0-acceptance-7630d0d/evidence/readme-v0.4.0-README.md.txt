23: - A stateful 48 kHz streaming path with a 2 ms output grid
24: - Automatic AVX2+FMA dispatch on supported x86-64 CPUs, with a scalar fallback
25: - Rust, C ABI, and Python interfaces
26: - A small calibrated-WAV CLI example
27: - API, SIMD, determinism, C ABI and Python checks, with MoSQITo 1.2.1 used as a compatibility baseline
28: 
29: The engine consumes **calibrated acoustic pressure samples in pascals**, not raw dBFS values. It complements dBFS/LUFS/dB SPL monitoring; it does not replace those meters.
30: 
31: ## Current boundaries
32: 
33: - Input sample rate is exactly **48,000 Hz**. Resampling belongs upstream.
34: - Input calibration from digital full scale to pascals is the integrator's responsibility.
35: - The Rust streaming hot path is tested for no allocation after construction and does not initialize Rayon; Python `push()` necessarily allocates NumPy outputs.
36: - The stream has 24 input samples of algorithmic latency and marks the first 580 output frames as warm-up.
37: - The main loudness factors that do not depend on the input are computed once per process, by the first call made under round-to-nearest; creating a stream under round-to-nearest is such a call. A stream created under another rounding mode does not compute them, so if it is then used under round-to-nearest and no earlier call has computed them, its first `push` does. That `push` takes longer.
38: - Batch ZWTV uses Rayon for throughput. Do not treat batch benchmarks as audio-callback deadline evidence.
39: - This repository does not provide a finished VST/DAW plug-in or observability dashboard.
40: - On aarch64 (Linux, and macOS on Apple Silicon) the batch functions and the stream compute on the scalar path, and both platforms are covered by CI (`ubuntu-24.04-arm`, `macos-15`). In a qualified floating-point environment (the default one: round to nearest, no floating-point traps enabled, no default-NaN or alternate handling mode set; flush-to-zero may be on or off) they take the same scalar fast path as x86-64; in any other environment they stay on the checked path. Which path runs does not change the output. aarch64 has no NEON kernel yet; the measured results below are x86-64 only. Frozen output hashes are asserted bit for bit on Linux aarch64; macOS has no frozen values (its system libm differs from glibc), so the hash checks there only print.
41: - ISO 532-1 loudness and DIN 45692 sharpness are implemented. Roughness, tonality, and other standards are outside this implementation.
42: 
43: ## Architecture
44: 
45: ```mermaid
46: flowchart TB
47:     SRC["Audio or measurement source"]
48:     CAL["Upstream calibration: digital samples to Pa"]
49:     API["Rust API, C ABI, Python, or WAV CLI"]
287: ## Measured results (0.4.0)
288: 
289: Measured on 2026-12-05 from the product code of 0.4.0 (tag `v0.4.0`): Windows 10 (build 19045), AMD Zen 2 CPU (family 23 model 113, 12 logical CPUs), rustc 1.99.1, Python 3.11.9, NumPy 2.4.6, MoSQITo 1.2.1. Other machines will give other timings; the commands to reproduce are listed below the tables. All rows are x86-64; aarch64 timings have not been measured yet. Under round-to-nearest, 0.4.0 computes loudness bit for bit what 0.3.0 computes on x86-64 when both are built on the same machine. Timings taken on different days differ by several percent, so do not read a version difference from this table and an older one: on this day, in 30 alternating runs of the single-thread AVX2 batch row, the 0.3.0 build took 90.9 ms on average (its own table shows 89.7 ms) and 0.4.0 took 90.8 ms; MoSQITo, which did not change, took 6.69 s here and 6.71 s on 2026-12-01.
290: 
291: ### Speed
292: 
293: | Measurement | Result |
294: |---|---|
295: | ZWTV, 3 s test signal, Python binding vs MoSQITo 1.2.1 (30 runs each, after one warm-up) | soneflow 8.04 ms (sd 0.48 ms), MoSQITo 6.687 s (sd 0.018 s): about 832x faster; 373x real time vs 0.45x |
296: | ZWTV, 10 s signal, Rust batch, 12 threads | scalar 40.9 ms, AVX2 28.0 ms |
297: | ZWTV, 10 s signal, Rust batch, 1 thread (`RAYON_NUM_THREADS=1`) | scalar 183.6 ms, AVX2 91.5 ms |
298: | Third-octave filter bank, 10 s signal, 12 threads | scalar 12.9 ms, AVX2 5.38 ms |
299: | Stream, 10 s signal pushed in 480-sample (10 ms) chunks, one thread | scalar 172.4 ms, AVX2 74.2 ms (about 74 µs per 10 ms chunk on average) |
300: | Stream with sharpness (`push_with_sharpness_din`), same signal and chunks, one thread | scalar 175.2 ms, AVX2 76.3 ms; `push_with_quality` in the same run: scalar 173.1 ms, AVX2 74.3 ms |
301: 
302: Rust timings are Criterion medians. The Python row and the single-thread batch row were each measured three times and show the middle run (for the single-thread row, the middle run of each backend); the other rows are single runs. Batch throughput is not callback latency; measure the stream on the target host before relying on it in an audio callback.
303: 
308: ### Agreement with MoSQITo 1.2.1
309: 
310: | Path and fixtures | Total loudness | Specific loudness |
311: |---|---|---|
312: | ZWST, 4 synthetic fixtures (sines, white noise) | max 4.7e-4 sone (relative max 6.2e-5) | max 1.5e-4 sone/Bark |
313: | ZWTV, 3 synthetic fixtures (sine, tone pulse, 60→80 dB step), same initial state as MoSQITo (`nl_init="mosqito_tail"`) | max 1.7e-4 sone, except 3.9e-3 on the step | max 2.2e-2 sone/Bark |
314: | ZWTV, 3 s test signal, default zero state, Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |
315: 
316: The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The fixture rows come from the MoSQITo golden fixtures. All three rows were measured again for 0.4.0 and are the same as for 0.3.0.
317: 
318: | Sharpness (DIN 45692), signals generated by `tools/compare_sharpness_mosqito.py` | Sharpness |
319: |---|---|
320: | Stationary, 5 synthetic signals (sines at 250 Hz, 1, 4 and 8 kHz, white noise) | max 5.2e-4 acum (relative max 8.1e-5) |
321: | Time-varying, 4 synthetic signals (sines at 1 and 8 kHz, tone pulse, 60→80 dB step), `nl_init="mosqito_tail"` | max 5.8e-3 acum (relative max 6.8e-4) |
322: | The same loudness result given to both sharpness formulas | relative max 2.6e-15 |
323: 
324: The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum).
325: 
326: ### Reproduce
327: 
328: ```powershell
329: cargo bench -p soneflow --bench loudness
330: $env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
331: cargo bench -p soneflow --features internals --bench core -- filter_bank
332: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
333: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
334: .venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
335: .venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
336: cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
337: ```
338: 
339: The MoSQITo golden tests need `data/` (see [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)). The numbers above come from the synthetic fixtures only.
340: 
341: `compare_mosqito.py` runs in the `.venv` that `tools/setup_env.sh` builds from `tools/requirements.lock`. In an environment of your own, install matplotlib (3.11.0 in the lock) next to MoSQITo 1.2.1: MoSQITo does not declare it as a dependency, but some of its modules import it.
342: 