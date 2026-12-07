//! T5: sharpness from a signal (`sharpness_din_st`, `sharpness_din_tv`)
//! against sharpness from the loudness result of the same signal, bit for
//! bit, on every backend this machine has. Synthetic signals only (no files).

use soneflow::{
    loudness_zwst, loudness_zwtv, sharpness_din_st, sharpness_din_tv, simd, zwtv_out_frames,
    FieldType,
};
use std::f64::consts::{PI, SQRT_2};

const FS: f64 = 48_000.0;
/// 0.5 s.
const LEN: usize = 24_000;

/// Peak of a sine at `db` dB SPL, in Pa.
fn sine_peak(db: f64) -> f64 {
    2e-5 * 10f64.powf(db / 20.0) * SQRT_2
}

fn sine(freq: f64, db: f64) -> Vec<f64> {
    let peak = sine_peak(db);
    (0..LEN)
        .map(|i| peak * (2.0 * PI * freq * i as f64 / FS).sin())
        .collect()
}

/// 1 kHz, 70 dB, 10 ms (480 samples) from 0.2 s, silence elsewhere.
fn tone_burst() -> Vec<f64> {
    let peak = sine_peak(70.0);
    let start = 9_600;
    (0..LEN)
        .map(|i| {
            if (start..start + 480).contains(&i) {
                peak * (2.0 * PI * 1_000.0 * (i - start) as f64 / FS).sin()
            } else {
                0.0
            }
        })
        .collect()
}

/// Deterministic white noise (xorshift64), uniform, 60 dB SPL RMS.
fn white_noise() -> Vec<f64> {
    let amplitude = 2e-5 * 1_000.0 * 3f64.sqrt(); // RMS of U(-a, a) is a / sqrt(3)
    let mut state = 0x9e37_79b9_7f4a_7c15_u64;
    (0..LEN)
        .map(|_| {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            let unit = (state >> 11) as f64 / (1u64 << 53) as f64; // [0, 1)
            amplitude * (2.0 * unit - 1.0)
        })
        .collect()
}

fn signals() -> Vec<(&'static str, Vec<f64>)> {
    vec![
        ("sine 1 kHz 60 dB", sine(1_000.0, 60.0)),
        ("sine 8 kHz 60 dB", sine(8_000.0, 60.0)),
        ("tone burst 1 kHz 70 dB 10 ms", tone_burst()),
        ("white noise 60 dB", white_noise()),
    ]
}

fn assert_valid(label: &str, n: f64, s: f64) {
    assert!(s.is_finite() && s >= 0.0, "{label}: S = {s:e}");
    if n >= 0.1 {
        assert!(s > 0.0, "{label}: N = {n:e} >= 0.1 but S = {s:e}");
    }
}

fn check_signal(backend: &str, name: &str, signal: &[f64]) {
    let label = format!("{backend} {name}");

    let loudness = loudness_zwst(signal, FS, FieldType::Free).unwrap();
    let from_loudness = loudness.sharpness_din().unwrap();
    let from_signal = sharpness_din_st(signal, FS, FieldType::Free).unwrap();
    assert_eq!(
        from_signal.to_bits(),
        from_loudness.to_bits(),
        "{label} stationary: {from_signal:e} vs {from_loudness:e}"
    );
    assert_valid(&format!("{label} stationary"), loudness.n, from_signal);

    let loudness = loudness_zwtv(signal, FS, FieldType::Free).unwrap();
    let from_loudness = loudness.sharpness_din().unwrap();
    let from_signal = sharpness_din_tv(signal, FS, FieldType::Free).unwrap();
    assert_eq!(from_signal.len(), zwtv_out_frames(signal.len()), "{label}");
    assert_eq!(from_signal.len(), from_loudness.len(), "{label}");
    for (j, (a, b)) in from_signal.iter().zip(&from_loudness).enumerate() {
        assert_eq!(
            a.to_bits(),
            b.to_bits(),
            "{label} frame {j}: {a:e} vs {b:e}"
        );
        assert_valid(&format!("{label} frame {j}"), loudness.n[j], *a);
    }
}

/// True when AVX2 is available; with `REQUIRE_AVX2` set and no AVX2, fails
/// (as `hash_gate` does), so the AVX2 run is never skipped silently in CI.
fn avx2_or_skip() -> bool {
    if simd::avx2_available() {
        return true;
    }
    assert!(
        std::env::var_os("REQUIRE_AVX2").is_none(),
        "sharpness T5: REQUIRE_AVX2 is set but AVX2 is unavailable"
    );
    eprintln!("sharpness T5: AVX2 not available; skipping it");
    false
}

/// True when NEON is available; with `REQUIRE_NEON` set and no NEON, fails
/// (as `hash_gate` does), so the NEON run is never skipped silently in CI.
#[cfg(target_arch = "aarch64")]
fn neon_or_skip() -> bool {
    if simd::neon_available() {
        return true;
    }
    assert!(
        std::env::var_os("REQUIRE_NEON").is_none(),
        "sharpness T5: REQUIRE_NEON is set but NEON is unavailable"
    );
    eprintln!("sharpness T5: NEON not available; skipping it");
    false
}

/// Forces the scalar backend until dropped, then restores `false`.
struct ForceScalar;

impl ForceScalar {
    fn on() -> Self {
        simd::set_force_scalar(true);
        ForceScalar
    }
}

impl Drop for ForceScalar {
    fn drop(&mut self) {
        simd::set_force_scalar(false);
    }
}

// FORCE_SCALAR is process-global. Keep this integration test file to one
// #[test] so flag changes cannot race another test in this binary.
#[test]
fn sharpness_from_signal_equals_sharpness_from_loudness_bitwise() {
    let signals = signals();
    let mut asserted = Vec::new();

    {
        let _scalar = ForceScalar::on();
        for (name, signal) in &signals {
            check_signal("scalar", name, signal);
        }
    }
    asserted.push("scalar");

    if avx2_or_skip() {
        for (name, signal) in &signals {
            check_signal("avx2", name, signal);
        }
        asserted.push("avx2");
    }
    #[cfg(target_arch = "aarch64")]
    if neon_or_skip() {
        for (name, signal) in &signals {
            check_signal("neon", name, signal);
        }
        asserted.push("neon");
    }
    eprintln!("sharpness T5: asserted {asserted:?}");
}
