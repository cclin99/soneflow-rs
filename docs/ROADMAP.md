# soneflow project roadmap
> 對照／Pair: [中文版](ROADMAP.zh-TW.md) · source: zh · synced 2026-12-05

Current state (0.4.0): the `soneflow` crate (ISO 532-1:2017 Zwicker loudness, Rust + AVX2) with batch and streaming APIs, phon conversion, a C ABI v1 and a Python binding. 0.2.0 narrowed the public Rust API to the crate root and `soneflow::simd` and restructured the internals without changing any output. 0.2.1 is maintenance and caches the input-independent factor of `main_loudness`; under round-to-nearest the output does not change. 0.3.0 makes aarch64 (Linux and Apple Silicon) compute on the checked scalar path and adds it to CI; the Python binding moves to PyO3 0.30. 0.4.0 adds DIN 45692 sharpness (batch and streaming, Rust/C/Python); on aarch64, in a qualified floating-point environment, batch and stream take the same scalar fast path as x86-64, and the output does not change, bit for bit.

The items below are follow-on directions (recorded 2026-07-03; scope and order revised 2026-11-28). **None of them is in scope for 0.4.0.** They are listed here because they constrain the current implementation; stating the constraints now avoids rework later.

## 1. Project scope and further standards

soneflow holds the metrics of the Zwicker model only: loudness and sharpness. Other hearing models become separate projects, not modules of soneflow.

```text
This project: soneflow (Zwicker model)
  loudness (ISO 532-1:2017) -> N(t) sone, N'(z) sone/Bark, loudness level in phon
    `-- sharpness (DIN 45692, acum)   computed from the specific loudness N'; batch and streaming, released in 0.4.0

Separate project (not started): Sottek hearing model (ECMA-418-2)
  loudness, tonality, roughness, fluctuation strength

Add-ons: physical and broadcast meters (what the signal is)
  dBFS, dB SPL (needs calibration), LUFS (ITU-R BS.1770 / EBU R128), true peak
```

- phon is part of the loudness engine output (loudness level, converted from sone), not an add-on.
- Roughness and fluctuation strength are not part of soneflow; the ECMA-418-2 project provides them. This was decided on 2026-11-28 and replaces the earlier plan in which `soneflow` became an umbrella crate re-exporting other engines behind features.
- The two projects do not depend on each other, and each is tied to the edition of its own standard. A caller such as a panel can use either one or both; both keep the same interface style (push a block of audio, get frames back).
- ECMA-418-2 covers the hearing model, tonality, roughness, loudness and fluctuation strength, not sharpness; sharpness comes from soneflow.
- Psychoacoustic annoyance needs roughness and fluctuation strength, so soneflow does not provide it.
- Other models (for example Moore-Glasberg loudness, ISO 532-2) would also be separate projects. Documentation names each standard with its full reference, for example "ISO 532-1:2017".
- Add-on meters live outside the core crates (for example a `soneflow-meters` crate or the panel). LUFS and true peak can reuse the existing `ebur128` crate instead of a new implementation.
- `dsp/` (sosfilt, filtfilt, SIMD filter bank kernel) is independent of any one standard; it is an internal module, not a shared public interface.
- Batch sharpness is computed directly from `n_specific` (the full 240-point specific loudness) of `LoudnessStationary` / `LoudnessTimeVarying` (`.sharpness_din()`). The stream's `StreamFrame` still carries total loudness only; sharpness comes as a separate output of `push_with_sharpness_din` / `flush_with_sharpness_din`, one value per frame. Both batch and streaming are supported.

## 2. 64-track VST plug-in (real-time loudness metering)

The streaming API this section asks for shipped in 0.1.0 (`ZwtvStream`). The plug-in itself is a separate project (decided 2026-11-28); its target platforms include Apple Silicon.

**Requirements on the current implementation (largest impact):**
- **Streaming API**: the current API computes the whole signal as a batch. A real-time VST needs chunk-by-chunk processing with persistent filter state. The kernels already advance sample by sample with explicit state (biquad z0/z1, smoothing, nl uo/u2), so extracting `struct LoudnessStream { push(&mut self, chunk: &[f64]) -> ... }` later is a refactor, not a rewrite. **During implementation, do not bury state in globals outside function-local variables** (the current plan already complies).
- **Performance target**: 64 tracks × 48 kHz in real time = 3.07M samples per second; the zwtv hot spot is roughly 28 bands × 6 IIR per sample. The Phase 5 benchmark results must be evaluated against this target (a single-track 10 s signal must run far faster than 10 s wall-clock; 64 tracks can be parallelised across tracks with rayon, one thread per track is naturally parallel, to be added then).
- Note that the `sosfiltfilt` in zwst (zero phase, needs the full signal) **cannot be streamed**. Real-time scenarios use the zwtv path only, so this is not a problem.
- The VST framework will be evaluated at that time (nih-plug is the primary candidate).

## 3. dB SPL and sone display panel

The phon conversion shipped in 0.1.0 (`sone2phon`). The panel itself is a separate project (decided 2026-11-28).

- The engine output already contains the required data: `third_octave_levels` (dB SPL per band), `N(t)` (sone), `N_specific` (sone/Bark).
- What is missing is the phon conversion (`sone2phone`: N ≥ 1 → 40 + 10·log2(N); mosqito utils has a reference). It is tiny and will be added to the crate at that time.
- The panel itself is VST/GUI work. The engine side only has to guarantee that the output structure can be obtained incrementally (solved together with the streaming API).

## 4. C-ABI and Python bindings

Shipped in 0.1.0 (C ABI v1 and the Python binding).

- **C-ABI**: a separate `soneflow-ffi` crate (`cdylib` + `#[no_mangle] extern "C"`), flat f64 arrays plus length parameters. The current output deliberately uses flat row-major `Vec<f64>` (`n_specific` indexed as `bark_idx * n_frames + frame`) precisely to prepare for this. **Do not change it to nested Vec.**
- **Python**: pyo3 + maturin, returning numpy arrays; verification reuses the golden data directly (run mosqito and the Rust binding side by side on the Python side).
- Error handling: `SoneflowError` is already an enumerable named error; the FFI maps it to error codes.

## 5. Cross-platform: Linux (Ubuntu) and Apple M series

**All four platforms are in CI: Windows and Linux on x86-64, and Linux aarch64 and macOS (Apple M).** On aarch64 the rounding mode is read from FPCR, and batch and stream compute on the scalar path: in a qualified floating-point environment they take the same scalar fast path as x86-64, otherwise the checked path. There is no NEON kernel yet. The points below are the parts that do not depend on the platform by design:

- Pure Rust with pure Rust dependencies (thiserror, hound, criterion); no platform-specific system calls.
- The AVX2 kernel and its dispatch call sites are all inside `#[cfg(target_arch = "x86_64")]`; `avx2_available()` returns `false` at compile time on non-x86_64. On aarch64 (Apple M) the whole AVX module is excluded from compilation and the scalar path is taken automatically.
- Golden `.bin` files are f64 little-endian. Both x86-64 and Apple M (aarch64) are LE, so test data is shared across platforms.
- Toolchain scripts (`setup_env.sh`, `gen_golden.py`, `gen_tables.py`) are bash/Python and run natively on Linux/macOS.
- The later C-ABI (cdylib) and VST (nih-plug supports Win/macOS/Linux) hold on all three platforms.

**Per-platform status:**

| Platform | Build / correctness | SIMD acceleration |
|---|---|---|
| Windows / Linux x86-64 | ✅ (CI) | AVX2+FMA (runtime detection) |
| Linux aarch64, Apple M series | ✅ (CI), scalar: fast path in a qualified floating-point environment, checked path otherwise; frozen hashes asserted on Linux, printed on macOS | NEON kernel pending (see below) |

**Closed when aarch64 entered CI:**

- The rounding mode is read from FPCR RMode; outside round-to-nearest, batch calls and the stream calls with quality records return the existing `UnsupportedRounding` / `UnsupportedRoundingMode`, as on x86-64.
- The stream's denormal guard sets FPCR FZ during `push` and `flush` and restores FPCR and FPSR afterwards.
- The unit tests, `simd_parity` and `clippy -D warnings` are clean on aarch64; on aarch64 `simd_parity` asserts that the automatic dispatch is the scalar backend.
- The frozen values of `hash_gate` are grouped by (operating system, architecture): Linux aarch64 asserts the two scalar snapshots; macOS has none and prints.
- The Python N hashes for Linux aarch64 are frozen from the dump on that runner and asserted; macOS has none and prints.

**Added after that:**

- The scalar fast path: in a qualified floating-point environment (FPCR set to round to nearest, every trap disabled, the default-NaN and alternate handling modes off; flush-to-zero either way) batch and stream take the same scalar fast path as x86-64; any other environment stays on the checked path. Which path runs does not change the output, bit for bit.

**Not done yet on aarch64:**

- The NEON kernel (below).

**Apple M series NEON kernel (next main line):**

- NEON is 128-bit: `f64x2`, so 28 bands = 14 vectors (vs 7 for AVX2); FMA uses `vfmaq_f64`, branch elimination uses `vmaxq_f64`/`vminq_f64`/`vbslq_f64`. These map one-to-one onto the AVX2 kernel, so the port is mechanical.
- On aarch64 NEON is a baseline feature. **No runtime detection is needed**; compile it in directly under `#[cfg(target_arch = "aarch64")]`. Dispatch is simpler than on x86.
- Approach: copy the structure of the AVX2 kernel; the `simd_parity` test is reused as is (scalar vs NEON).
- Note: `simd_parity` skips on machines without AVX2. An all-green `cargo test` on an M-series machine only proves that scalar is correct; it does not prove that SIMD was verified.

**CI:** besides `windows-latest` and `ubuntu-latest` (x86-64, verifies the AVX2 path), `ubuntu-24.04-arm` and `macos-15` verify the aarch64 scalar path; NEON will be verified on the same two runners.

## Suggested execution order

1. Done in 0.1.0: batch ZWST/ZWTV with AVX2, C ABI v1 + Python binding, streaming API + phon conversion; 0.2.0: narrower public API, maintainability refactor, behaviour contracts; 0.2.1: maintenance, cached input-independent factor of the main loudness stage; 0.3.0: aarch64 (checked scalar) computes and is in CI; 0.4.0: sharpness (DIN 45692, batch and streaming, Rust/C/Python); aarch64 takes the scalar fast path in a qualified environment
2. Next main line: NEON kernel for aarch64
3. Separate project: Sottek hearing model (ECMA-418-2), including roughness and fluctuation strength
4. Separate project: VST plug-in and panel
