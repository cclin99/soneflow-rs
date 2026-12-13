# soneflow

**Real-time streaming psychoacoustic engine**

[![Release](https://img.shields.io/github/v/release/cclin99/soneflow-rs?color=blue)](https://github.com/cclin99/soneflow-rs/releases/latest)
[![License](https://img.shields.io/github/license/cclin99/soneflow-rs)](LICENSE)
[![Rust 1.88+](https://img.shields.io/badge/Rust-1.88%2B-CE422B?logo=rust&logoColor=white)](soneflow/)
[![C ABI](https://img.shields.io/badge/C-ABI-555555?logo=c&logoColor=white)](soneflow-ffi/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](soneflow-py/)
[![Listed in LISQM](https://img.shields.io/badge/listed_in-LISQM-25c59b?labelColor=0f7d60)](https://zhenxianli.github.io/LISQM/projects/soneflow.html)

[繁體中文](README.zh-TW.md) | English

An AI-assisted Rust engine for ISO 532-1:2017 Zwicker loudness, built to add a perceptual-loudness view alongside dBFS, LUFS, and dB SPL monitoring.


## Why this project exists

I am an infrastructure engineer, not a professional acoustics or DSP software engineer. This project began as a practical attempt to help churches understand current listening conditions more easily: conventional meters such as dBFS, LUFS, and dB SPL remain essential, but they do not by themselves express perceived loudness in **sone**, **phon**, or **specific loudness over Bark**.

The engine was developed through human-directed AI collaboration, test-first iteration, reference comparison, and repeated code review. AI assistance does not make the implementation authoritative. Acoustic researchers, DSP engineers, Rust/C/Python maintainers, measurement specialists, live-sound engineers, and other reviewers are warmly invited to inspect the assumptions, reproduce the evidence, identify mistakes, and help improve the project.

## What it provides

- ISO 532-1 stationary loudness (`loudness_zwst`)
- ISO 532-1 time-varying loudness (`loudness_zwtv`)
- Total loudness in **sone** and specific loudness in **sone/Bark**
- Sone-to-phon conversion
- DIN 45692 sharpness in **acum**, stationary, time-varying and streaming: a DIN 45692 sharpness implementation consistent with MoSQITo 1.2.1
- A stateful 48 kHz streaming path with a 2 ms output grid
- Automatic SIMD dispatch, detected at run time: AVX2+FMA on x86-64, NEON on aarch64; a scalar fallback when the CPU has neither
- Rust, C ABI, and Python interfaces
- A small calibrated-WAV CLI example
- API, SIMD, determinism, C ABI and Python checks, with MoSQITo 1.2.1 used as a compatibility baseline

The engine consumes **calibrated acoustic pressure samples in pascals**, not raw dBFS values. It complements dBFS/LUFS/dB SPL monitoring; it does not replace those meters.

## Current boundaries

- Input sample rate is exactly **48,000 Hz**. Resampling belongs upstream.
- Input calibration from digital full scale to pascals is the integrator's responsibility.
- The Rust streaming hot path is tested for no allocation after construction and does not initialize Rayon; Python `push()` necessarily allocates NumPy outputs.
- The stream has 24 input samples of algorithmic latency and marks the first 580 output frames as warm-up.
- The main loudness factors that do not depend on the input are computed once per process, by the first call made under round-to-nearest; creating a stream under round-to-nearest is such a call. A stream created under another rounding mode does not compute them, so if it is then used under round-to-nearest and no earlier call has computed them, its first `push` does. That `push` takes longer.
- Batch ZWTV uses Rayon for throughput. Do not treat batch benchmarks as audio-callback deadline evidence.
- This repository does not provide a finished VST/DAW plug-in or observability dashboard.
- On aarch64 (Linux, and macOS on Apple Silicon) the time-varying filter bank and nonlinear decay, in the batch functions and in the stream, run on the NEON backend automatically (detected at run time; `soneflow::simd::set_force_scalar(true)` forces the scalar backend), and both platforms are covered by CI (`ubuntu-24.04-arm`, `macos-15`). In a qualified floating-point environment (the default one: round to nearest, no floating-point traps enabled, no default-NaN or alternate handling mode set; flush-to-zero may be on or off) the batch functions and the stream take the fast path, as on x86-64; in any other environment they stay on the checked path. Which path runs does not change the output. On the test signals of `simd_parity`, NEON loudness differs from scalar loudness within the same tolerances as AVX2. The measured results below include NEON against scalar on both runners. Frozen output hashes are asserted bit for bit on Linux aarch64, for the scalar and the NEON backend; macOS has no frozen values (its system libm differs from glibc), so the hash checks there only print.
- ISO 532-1 loudness and DIN 45692 sharpness are implemented. Roughness, tonality, and other standards are outside this implementation.

## Architecture

```mermaid
flowchart TB
    SRC["Audio or measurement source"]
    CAL["Upstream calibration: digital samples to Pa"]
    API["Rust API, C ABI, Python, or WAV CLI"]

    SRC --> CAL --> API

    API --> ZS["Stationary batch: ZWST"]
    ZS --> ZS1["Third-octave RMS"]
    ZS1 --> ZS2["Main loudness and Bark integration"]

    API --> ZT["Time-varying batch: ZWTV"]
    ZT --> ZT1["28-band third-octave filter bank"]
    ZT1 --> ZT2["Main loudness and nonlinear decay"]
    ZT2 --> ZT3["Bark integration and temporal weighting"]

    API --> ST["Stateful stream: ZwtvStream"]
    ST --> ST1["Causal filter and temporal states"]

    ZS2 --> OS["Sone and specific loudness"]
    ZT3 --> OT["Sone time series and Bark data"]
    ST1 --> OR["Sone, phon, frame index, and flags"]

    OS --> USE["Analysis, telemetry, or user interface"]
    OT --> USE
    OR --> USE
```

The stationary front end intentionally follows the MoSQITo-compatible spectrum path. The time-varying path uses a third-octave filter bank, nonlinear decay, Bark integration, and temporal weighting. Scalar, AVX2, NEON, Rayon, binding, and streaming variants share the same core equations and are guarded by parity tests.

## Repository and data structures

```text
soneflow/
|-- soneflow/                Rust core, examples, integration tests, benchmarks
|   |-- src/dsp/             filters and reusable DSP primitives
|   |-- src/core/            main-loudness and Bark-slope equations
|   |-- src/zwst/            stationary orchestration
|   `-- src/zwtv/            batch and stateful streaming orchestration
|-- soneflow-ffi/            C ABI crate and generated public header
|-- soneflow-py/             PyO3/NumPy binding and Python tests
|-- tools/                   development, comparison, and benchmark tools
|-- docs/                    design documents and project policies
|-- Cargo.toml               workspace manifest
`-- Cargo.lock               frozen Rust dependency graph
```

The public numeric data contract is:

| Path | Input | Output |
|---|---|---|
| ZWST batch | One-dimensional 48 kHz `f64`/`float64` pressure samples in Pa, plus `free` or `diffuse` field | Total `N: f64` in sone, `N_specific[240]` in sone/Bark, and `bark[240]` |
| ZWTV batch | Same pressure array and field | `N[frames]`, `N_specific[240, frames]` (Bark-major), `bark[240]`, and exact 2 ms `time[frames]` |
| Stream | Consecutive chunks of calibrated 48 kHz pressure samples | Zero or more frames containing sone, phon, frame index, and status flags; `flush()` returns the tail |
| C ABI | Caller-owned input and output pointers with explicit lengths | The same layouts flattened into caller-owned buffers; see `soneflow-ffi/include/soneflow.h` |

Output grid: for an input of `L` samples, ZWTV batch and stream produce `ceil(ceil(L/24)/4)` points (`zwtv_out_frames`, this library's C ABI `snf_zwtv_out_frames`). Point `j` lies at `96j/48000` seconds, beginning at zero. A point depends only on samples up to its timestamp, preserving prefix causality.

## Quick start

Before using the engine, confirm that the input is 48 kHz, mono, contiguous `float64` pressure data in pascals. Do not pass normalized digital samples unless you have applied a traceable sample-to-pascal calibration. Choose `"free"` or `"diffuse"` to match the measurement setup; the library cannot infer the field condition.

Building from source (the Rust crate, the C ABI and the Python extension) requires Rust 1.88 or newer; each crate declares it as `rust-version`.

### Rust

Build from the repository root:

```powershell
cargo build --release
```

Stationary loudness:

```rust
use soneflow::{loudness_zwst, FieldType};

fn main() -> Result<(), soneflow::SoneflowError> {
    // Replace this with calibrated 48 kHz pressure samples in Pa.
    let pressure_pa = vec![0.0_f64; 48_000];
    let result = loudness_zwst(&pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{:.3} sone", result.n);
    Ok(())
}
```

Time-varying loudness:

```rust
use soneflow::{loudness_zwtv, FieldType};

fn analyze(pressure_pa: &[f64]) -> Result<(), soneflow::SoneflowError> {
    let result = loudness_zwtv(pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{} frames on a 2 ms grid", result.n.len());
    Ok(())
}
```

**Streaming specific loudness**

Rust only. `push_with_specific_loudness` and `flush_with_specific_loudness` write frames, quality records and DIN sharpness just like the sharpness methods. The last argument, `n_specific: &mut [[f64; 240]]`, receives one row in sone/Bark per frame. For row `k` in this call, let `j = out[k].t_frame_index`. Column `i` follows the batch `bark_axis` in ascending order (0.1 to 24 Bark). `n_specific[k][i]` matches `batch.n_specific[i * frames + j]`, where `frames` counts the entire signal.

A final `FAULT_FALLBACK` quality bit (quality 3) makes `n` a placeholder and all 240 values `+0.0`, including a fault earlier in the output interval or at the tail. `RECOVERING` alone (2) preserves the computed row. Even when `n < 0.1` sone the row can contain positive values. Silence can naturally yield zeros.

The 240 samples have no temporal weighting. Their sum times 0.1 Bark approximates the unweighted total, which the engine integrates by segments. The reported `n` includes temporal weighting. In example signals the sum times 0.1 differed from the unweighted total by up to 4.5%. It reached about ten times `n` at onset, fell far below `n` after the sound stopped and was about 1.2% below `n` for a steady tone after warm-up. These observations give no error bound.

Sharpness (DIN 45692, acum):

```rust
use soneflow::{sharpness_din_st, sharpness_din_tv, FieldType};

fn main() -> Result<(), soneflow::SoneflowError> {
    // Replace this with calibrated 48 kHz pressure samples in Pa.
    let pressure_pa = vec![0.0_f64; 48_000];
    let s = sharpness_din_st(&pressure_pa, 48_000.0, FieldType::Free)?;
    let s_over_time = sharpness_din_tv(&pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{s:.3} acum; {} frames on a 2 ms grid", s_over_time.len());
    Ok(())
}
```

### Python

Build the local extension with Maturin:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install maturin numpy
.venv\Scripts\maturin.exe develop --release -m soneflow-py\Cargo.toml
```

Batch API:

```python
import numpy as np
import soneflow

pressure_pa = np.zeros(48_000, dtype=np.float64)  # calibrated Pa, contiguous
n, n_specific, bark, time_s = soneflow.loudness_zwtv(
    pressure_pa, 48_000.0, "free"
)
```

Streaming API:

```python
stream = soneflow.ZwtvStream("free")
n, n_phon, frame_index, flags = stream.push(pressure_pa[:480])
tail = stream.flush()
```

Sharpness (DIN 45692, acum):

```python
s = soneflow.sharpness_din_st(pressure_pa, 48_000.0, "free")  # float
s_t, time_s = soneflow.sharpness_din_tv(pressure_pa, 48_000.0, "free")

# From a loudness result: the same bits as sharpness_din_st above.
n, n_specific, bark = soneflow.loudness_zwst(pressure_pa, 48_000.0, "free")
assert soneflow.sharpness_din_from_loudness(n, n_specific) == s

stream = soneflow.ZwtvStream("free")
n, n_phon, frame_index, flags, quality, s_frames = stream.push_with_sharpness_din(
    pressure_pa[:480]
)
tail = stream.flush_with_sharpness_din()
```

The Python input contract is contiguous `float64`. Batch functions (`loudness_zwst`, `loudness_zwtv`) reject a NaN or infinite sample with `ValueError` (core error `NonFiniteInput`, C ABI code `SNF_ERR_NONFINITE_INPUT` = 4) and write nothing; the stream zeroes the sample and reports it through the `NONFINITE_INPUT` flag because it must never fail on the audio thread. The two semantics are deliberately different.

### This library's C ABI

Build the shared library and include the generated header:

```powershell
cargo build -p soneflow-ffi --release
```

The stable v1 declarations and buffer contracts are in [`soneflow-ffi/include/soneflow.h`](soneflow-ffi/include/soneflow.h). The API includes:

- `snf_loudness_zwst`
- `snf_loudness_zwtv`
- `snf_stream_new` / `snf_stream_push` / `snf_stream_flush` / `snf_stream_free`
- `snf_sharpness_din_st` / `snf_sharpness_din_tv`
- `snf_stream_push_with_sharpness_din_v1` / `snf_stream_flush_with_sharpness_din_v1`

Callers own all batch output buffers. A stream handle is single-threaded and must not be called concurrently.

### WAV CLI example

```powershell
cargo run -p soneflow --example cli -- path\to\mono-48k.wav --calib 0.632455532
```

`--calib` is a linear multiplier from normalized WAV samples to pascals. It is **not** a dB value. The example downmixes multichannel WAV input to mono and currently computes stationary, free-field loudness.

## Sharpness (DIN 45692)

soneflow computes sharpness from its ISO 532-1 specific loudness with the DIN 45692 weighting: a DIN 45692 sharpness implementation consistent with MoSQITo 1.2.1.

- **Unit and weights.** Sharpness is in acum. The weighting is that of DIN 45692 (raised above 15.8 Bark). The 240 weights, one per specific-loudness value at 0.1, 0.2, …, 24 Bark, are a compile-time constant table generated and checked by `tools/gen_sharpness_weights.py`, so they are the same bits on every platform.
- **Low loudness.** A point whose total loudness `N` is below 0.1 sone has `S = 0`, in the stationary and the time-varying case alike. MoSQITo differs here: its stationary sharpness follows the formula for `0 < N < 0.1` and gives `NaN` for `N = 0`. soneflow always gives 0, and its output is always finite.
- **Onset peaks.** In the time-varying case the denominator is the temporally weighted total loudness `n`, while the specific loudness in the numerator is not weighted over time (as in MoSQITo). In the first frames after a sound starts, `S` therefore peaks well above its steady value. This is a property of the model, not an error.
- **No `skip`.** MoSQITo's `skip` argument is not provided. To drop the start, slice the returned arrays.
- **Batch.**
  - Rust: `sharpness_din_st` and `sharpness_din_tv` (nonlinear decay from zero state, `NlInit::Zero`), and `.sharpness_din()` on a `LoudnessStationary` or `LoudnessTimeVarying` result. For `NlInit::MosqitoTail` use `ZwtvProcessor::new().process_with(…)?.sharpness_din()`.
  - C: `snf_sharpness_din_st`, `snf_sharpness_din_tv`.
  - Python: `sharpness_din_st`, `sharpness_din_tv` (with `nl_init`), `sharpness_din_from_loudness`.
  - Errors: computing sharpness from a loudness result reports invalid input (wrong shape, a negative or non-finite value, a result that is not finite) as `SharpnessInputError` (Python `ValueError`). From a signal, the errors are those of the loudness functions.
- **Stream.**
  - Rust: `push_with_sharpness_din` and `flush_with_sharpness_din`; C: `snf_stream_push_with_sharpness_din_v1` and `snf_stream_flush_with_sharpness_din_v1`; Python: the methods of the same names, which return six arrays.
  - Each frame written gets one `S`. The frames and quality records written are the same as those of `push_with_quality`.
  - From the first frame to the tail written by `flush`, the values are bit for bit those of batch time-varying sharpness (`NlInit::Zero`) on the same signal.
  - A frame with the fault-fallback quality bit (`FAULT_FALLBACK`; C `SNF_QUALITY_FAULT_FALLBACK`, Python `QUALITY_FAULT_FALLBACK`) has `S = 0`, as its `n` is 0; read the quality record to tell it apart from a quiet frame.
  - Calls may be mixed with the other push methods. Calls that do not ask for sharpness compute nothing extra.
- **Platforms.** On targets other than x86-64 and aarch64, streaming sharpness returns `UnsupportedEnvironment`, as `push_with_quality` does.

## Integration guide

| Consumer | Recommended interface | Notes |
|---|---|---|
| Rust service or offline analyzer | `soneflow` crate | Batch ZWST/ZWTV or `ZwtvStream` |
| C, C++, Go, .NET, or another FFI host | `soneflow-ffi` | Caller-owned buffers; frozen C ABI v1 |
| Python analysis, notebooks, validation | `soneflow-py` | NumPy batch and streaming APIs; GIL released during core batch work |
| Shell/WAV check | `examples/cli.rs` | Demonstration only; calibration must be supplied |
| Prometheus/telemetry service | Rust stream or C stream | Export sone, phon, flags, and frame index; aggregate before high-cardinality export |
| Monitoring user interface | Rust or C stream API | Keep dBFS, LUFS, and dB SPL visible beside sone/phon; aggregate frames before display |

A safe panel pipeline is:

```text
audio interface -> known gain/sensitivity calibration -> pressure Pa at 48 kHz
                -> soneflow stream -> sone/phon/flags -> time aggregation -> dashboard
```

Do not infer pascals from dBFS without a traceable microphone/interface calibration. Wrong calibration shifts every loudness result. Also avoid presenting sone or phon as a hearing-safety or legal-compliance measurement unless the complete measurement chain has been independently validated for that purpose.

## Performance measurement

Batch throughput and streaming callback latency answer different questions. Measure each on the target CPU with the intended channel count and chunk size. Record build settings, SIMD dispatch, thread count, warm-up and the exact source snapshot.

```powershell
cargo bench -p soneflow --bench loudness
cargo bench -p soneflow --features internals --bench core -- filter_bank
.venv\Scripts\python.exe tools\compare_mosqito.py
```

The comparison tool measures the configured local Rust/Python environment. Interleave runs when comparing versions, and report their distributions and numerical differences together. Performance results must identify the version and environment actually measured.

## Measured results (0.6.0)

### Speed on x86-64

Measured on 2026-12-13 with the 0.6.0 Windows build on AMD Zen 2 (12 logical CPUs), Windows 10 build 19045, rustc 1.99.1, Python 3.11.9, NumPy 2.4.6 and MoSQITo 1.2.1. On a 3 s signal after one warm-up, 30 calls averaged 8.031 ms (sample SD 0.503 ms) through the Python binding and 6.722 s (SD 0.047 s) through MoSQITo, a ratio of 837 to 1.

Rust timings below are Criterion medians in milliseconds for 10 s of audio. Each row was measured once per backend. The stream processes 480 samples per call on one thread. Measure callback latency on the target host.

| Operation | Scalar | AVX2 |
|---|---:|---:|
| ZWTV batch, 12 threads | 40.28 | 27.29 |
| ZWTV batch, 1 thread | 179.23 | 88.94 |
| Third-octave filter bank, 12 threads | 12.80 | 5.37 |
| `push` | 171.30 | 73.07 |
| `push_with_quality` | 171.25 | 73.17 |
| `push_with_sharpness_din` | 173.46 | 75.43 |
| `push_with_specific_loudness` | 173.96 | 75.55 |

### Speed on aarch64

On 2026-12-13, [Linux ARM64](https://github.com/cclin99/soneflow-rs/actions/runs/49072315343) (Neoverse-N2) and [macOS 15](https://github.com/cclin99/soneflow-rs/actions/runs/49072317565) (virtual Apple M1) ran the existing paths with rustc 1.100.1 on one thread. Each cell shows 0.5.0 (`77729f1`) → the 0.6.0 implementation (`cfe0950`), in ms per 10 s of audio. The values are means of 30 Criterion medians with alternating version order. These observations on shared hosts have no pass threshold.

| Operation | Backend | Linux | macOS |
|---|---|---:|---:|
| `ZWTV` | scalar | 204.18 → 204.15 | 196.71 → 195.72 |
| `ZWTV` | neon | 116.52 → 116.37 | 65.73 → 65.69 |
| `push` | scalar | 205.64 → 205.77 | 174.05 → 174.29 |
| `push` | neon | 94.79 → 94.83 | 60.84 → 60.21 |
| `push_with_quality` | scalar | 205.61 → 205.72 | 173.06 → 174.64 |
| `push_with_quality` | neon | 94.79 → 94.83 | 59.90 → 60.93 |
| `push_with_sharpness_din` | scalar | 207.60 → 207.71 | 174.77 → 176.39 |
| `push_with_sharpness_din` | neon | 96.77 → 96.83 | 61.57 → 63.32 |

### ISO 532-1 Annex B

The test suite includes checks against ISO 532-1 Annex B. The Annex B test signals and reference values are licensed with the standard, so those checks run only with your own licensed copy (see "Verification scope"); their results are not published here.

### Agreement with MoSQITo 1.2.1

| Path and fixtures | Total loudness | Specific loudness |
|---|---|---|
| ZWST, 4 synthetic fixtures (sines, white noise) | max 4.7e-4 sone (relative max 6.2e-5) | max 1.5e-4 sone/Bark |
| ZWTV, 3 synthetic fixtures (sine, tone pulse, 60→80 dB step), same initial state as MoSQITo (`nl_init="mosqito_tail"`) | max 1.7e-4 sone, except 3.9e-3 on the step | max 2.2e-2 sone/Bark |
| ZWTV, 3 s test signal, default zero state, Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |

The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The two fixture rows retain the 0.5.0 measurements. The Python row was measured on Windows for 0.6.0. With `mosqito_tail` on the same 3 s signal the maxima were 1.16e-4 sone and 1.86e-3 sone/Bark.

| Sharpness (DIN 45692), signals generated by `tools/compare_sharpness_mosqito.py` | Sharpness |
|---|---|
| Stationary, 5 synthetic signals (sines at 250 Hz, 1, 4 and 8 kHz, white noise) | max 5.2e-4 acum (relative max 8.1e-5) |
| Time-varying, 4 synthetic signals (sines at 1 and 8 kHz, tone pulse, 60→80 dB step), `nl_init="mosqito_tail"` | max 5.8e-3 acum (relative max 6.8e-4) |
| The same loudness result given to both sharpness formulas | relative max 2.6e-15 |

The sharpness differences come from the loudness differences above: given the same specific loudness, the two formulas agree to rounding (last row; the Bark positions are computed differently, see `docs/BEHAVIOUR-CONTRACTS.md` §7). Points where either side's total loudness is below 0.1 sone, or where MoSQITo's sharpness is 0, are not compared. With `nl_init="mosqito_tail"` every compared point is within `1e-3·|S| + 1e-4` acum of MoSQITo, the tool's PASS bound. With the default zero state the first frames differ further (up to 3.7 acum), because MoSQITo seeds the nonlinear decay from the last frame; after the first 100 frames the differences are of the same size as with `mosqito_tail` (max 5.8e-3 acum). All three sharpness rows were measured on Windows for 0.6.0.

### Reproduce

```powershell
cargo bench -p soneflow --bench loudness
$env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
Remove-Item Env:RAYON_NUM_THREADS
cargo bench -p soneflow --features internals --bench core -- filter_bank
.venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
.venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
.venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
.venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
```

The MoSQITo golden tests need `data/` (see [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)). The numbers above come from the synthetic fixtures only.

`compare_mosqito.py` runs in the `.venv` that `tools/setup_env.sh` builds from `tools/requirements.lock`. In an environment of your own, install matplotlib (3.11.0 in the lock) next to MoSQITo 1.2.1: MoSQITo does not declare it as a dependency, but some of its modules import it.
Run the following for each aarch64 runner with GitHub CLI.

```sh
for runner in ubuntu-24.04-arm macos-15; do
  gh workflow run bench-ab.yml -f old=77729f1bc8ec444b5c2708e4950872c0eded6f1a \
    -f new=cfe0950dfc9fb7dabbadb78771ebb8b13791d56b -f runner="$runner" \
    -f rounds=30 -f threads=1 \
    -f 'filter=zwtv_10s_t1|stream_push_10s_480chunk|stream_push_quality_10s_480chunk|stream_push_sharpness_10s_480chunk'
done
```

## Verification scope

API checks use known inputs to examine output shapes, the time and Bark axes, input validation, state reset and chunk handling. Comparisons between Rust, the C ABI and Python check that each interface exposes the intended contract. Numerical comparisons should record input construction, calibration, initialization mode, platform and the tested source version.

Synthetic-input checks cover specific behaviors; they do not establish every test's prerequisites or complete ISO 532-1 conformance. This overview does not claim that the full test suite runs without external data. A skipped check must be reported as skipped.

MoSQITo 1.2.1 is a separate compatibility baseline. Report the settings and the quantity being compared, rather than treating a matching number as proof of all library behavior.

The ISO 532-1 Annex B test signals and reference values are licensed with the standard and are not part of this repository. To run the Annex B tests, copy the files listed under `annexb/` in [`tools/golden.sha256`](tools/golden.sha256) from your own licensed copy into `data/annexb/`, then check them with `python tools/golden_manifest.py --verify`. CI does not run these tests.

## Acknowledgements and citation

This project gratefully acknowledges **MoSQITo**, its maintainers, contributors, Eomys, and the organizations that have continued the project. MoSQITo provided an accessible, documented, validated, and reproducible reference implementation that informed this native Rust implementation and its comparisons. The reference baseline used here is MoSQITo 1.2.1.

- [MoSQITo repository](https://github.com/Eomys/MoSQITo)
- [MoSQITo documentation](https://mosqito.readthedocs.io/en/latest/)
- [MoSQITo time-varying Zwicker loudness API](https://mosqito.readthedocs.io/en/latest/source/reference/mosqito.sq_metrics.loudness.loudness_zwtv.loudness_zwtv.html)
- Green Forge Coop. *MOSQITO* (software). [https://doi.org/10.5281/zenodo.10629475](https://doi.org/10.5281/zenodo.10629475)
- R. San Millán-Castillo et al., “MOSQITO: an open-source and free toolbox for sound quality metrics in the industry and education,” INTER-NOISE 2021. [https://doi.org/10.3397/IN-2021-1767](https://doi.org/10.3397/IN-2021-1767)
- [ISO 532-1:2017 catalogue entry](https://www.iso.org/standard/63077.html)

Please cite MoSQITo in research or derived validation work according to its documentation and repository citation metadata. soneflow is not affiliated with or endorsed by the MoSQITo project.

Thanks also to **LISQM** (List of Implementations of Sound Quality Metrics), maintained by Zhenxian Li, for listing soneflow in its catalogue of open-source psychoacoustic and sound quality implementations. LISQM tracks each implementation by standard edition and by the validation it reports, which helps users compare implementations. soneflow is not affiliated with LISQM.

- [soneflow on LISQM](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
- [LISQM repository](https://github.com/ZhenxianLi/LISQM)

## Contributing and expert review

Constructive review is especially welcome in these areas:

- Loudness-model interpretation and reproducible API checks
- Filter design, state initialization, numerical analysis, and SIMD equivalence
- Acoustic calibration from microphones/interfaces to pascals
- Real-time callback P99/P99.9 behavior, denormals, and host integration
- C ABI, Python wheels, portability, and ARM/NEON work
- Accessible visualization of sone, phon, Bark distributions, warm-up, and measurement confidence
- Church/live-sound operating practices and user comprehension

When reporting a result, please include the input provenance, calibration chain, sample rate, field type, CPU/OS, exact commit, and the command used. A disagreement backed by a reproducible fixture is more valuable than a reassuring but untestable claim.

Before contributing, read [CONTRIBUTING.md](CONTRIBUTING.md) and the
[Code of Conduct](CODE_OF_CONDUCT.md). Security-sensitive reports belong in the
private path described by [SECURITY.md](SECURITY.md).

## License

This repository is licensed under [Apache License 2.0](LICENSE). Third-party names, publications, standards, test data, and software remain subject to their respective rights and licenses.
