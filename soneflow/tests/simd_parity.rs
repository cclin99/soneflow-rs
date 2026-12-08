#[allow(dead_code)]
mod common;

use common::assert_close;
#[cfg(target_arch = "x86_64")]
use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_avx2;
#[cfg(target_arch = "aarch64")]
use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_neon;
use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_scalar_with;
#[cfg(target_arch = "x86_64")]
use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_avx2;
#[cfg(target_arch = "aarch64")]
use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_neon;
use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_scalar;
use soneflow::internals::zwtv::ParMode;
use soneflow::{simd, FieldType, NlInit};
use std::sync::{Mutex, MutexGuard};

const FS: f64 = 48_000.0;

/// `set_force_scalar` is process-global and the tests here run in parallel:
/// every test that switches it or reads the automatic dispatch holds this
/// lock. The kernel tests call a kernel directly and do not need it.
static FORCE_SCALAR_LOCK: Mutex<()> = Mutex::new(());

fn lock() -> MutexGuard<'static, ()> {
    FORCE_SCALAR_LOCK
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

/// Forces the scalar backend until dropped, then restores `false`, also
/// while unwinding.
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

/// True when this CPU has the target's SIMD backend (x86_64: AVX2; aarch64:
/// NEON). Without it: fails under `REQUIRE_AVX2` / `REQUIRE_NEON`, otherwise
/// logs and returns false so the caller can skip.
fn simd_backend_or_skip(ctx: &str) -> bool {
    #[cfg(target_arch = "x86_64")]
    {
        common::require_avx2_or_skip(ctx)
    }
    #[cfg(target_arch = "aarch64")]
    {
        common::require_neon_or_skip(ctx)
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        eprintln!("{ctx}: no SIMD backend on this architecture; skipping");
        false
    }
}

fn bits(x: &[f64]) -> Vec<u64> {
    x.iter().map(|v| v.to_bits()).collect()
}

/// The 48,000-sample ±0.01 LCG signal of the filter-bank comparison.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
fn simd_parity_signal() -> Vec<f64> {
    let mut state = 0x12345678u64;
    (0..48_000)
        .map(|_| {
            state = state
                .wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            ((state >> 11) as f64 / (1u64 << 53) as f64 - 0.5) * 0.02
        })
        .collect()
}

/// Uniform in [-1, 1) from a 64-bit LCG.
fn lcg(seed: &mut u64) -> f64 {
    *seed = seed
        .wrapping_mul(6364136223846793005)
        .wrapping_add(1442695040888963407);
    ((*seed >> 11) as f64 / (1u64 << 53) as f64) * 2.0 - 1.0
}

/// The five synthetic 3 s signals of the WP4b P1 probe, by name.
fn synthetic_signals() -> Vec<(&'static str, Vec<f64>)> {
    let n = 48_000 * 3;
    let tau = 2.0 * std::f64::consts::PI;
    let time = |i: usize| i as f64 / FS;
    let tones = (0..n)
        .map(|i| {
            let t = time(i);
            0.25 * (tau * 440.0 * t).sin()
                + 0.10 * (tau * 1760.0 * t).sin()
                + 0.04 * (tau * 6400.0 * t).sin()
        })
        .collect();
    let mut seed = 1u64;
    let noise: Vec<f64> = (0..n).map(|_| 0.3 * lcg(&mut seed)).collect();
    let quiet = noise.iter().map(|x| x * 1e-3).collect();
    let chirp = (0..n)
        .map(|i| {
            let t = time(i);
            0.5 * (tau * (50.0 * t + 1500.0 * t * t)).sin()
        })
        .collect();
    let mut seed = 7u64;
    let bursts = (0..n)
        .map(|i| {
            if (i / 9_600) % 2 == 0 {
                0.8 * lcg(&mut seed)
            } else {
                0.0
            }
        })
        .collect();
    vec![
        ("tones", tones),
        ("noise", noise),
        ("noise_-60dB", quiet),
        ("chirp", chirp),
        ("bursts", bursts),
    ]
}

/// The end-to-end signals (E1.3): intermittent noise (the case closest to
/// the tolerance in the 2026-12-07 x86_64 measurement) and a tone onset after
/// silence.
fn end_to_end_signals() -> Vec<(&'static str, Vec<f64>)> {
    let bursts = synthetic_signals()
        .into_iter()
        .find(|(name, _)| *name == "bursts")
        .expect("bursts")
        .1;
    let tau = 2.0 * std::f64::consts::PI;
    let onset = (0..48_000 * 2)
        .map(|i| {
            if i < 24_000 {
                0.0
            } else {
                0.5 * (tau * 1000.0 * i as f64 / FS).sin()
            }
        })
        .collect();
    vec![("bursts", bursts), ("onset", onset)]
}

/// Prints the largest absolute and relative difference and the worst
/// difference-to-tolerance ratio, then asserts `assert_close`.
fn report_and_assert_close(got: &[f64], want: &[f64], rtol: f64, atol: f64, ctx: &str) {
    assert_eq!(got.len(), want.len(), "{ctx}: length mismatch");
    let (mut max_abs, mut max_rel, mut worst) = (0.0_f64, 0.0_f64, 0.0_f64);
    for (g, w) in got.iter().zip(want) {
        let diff = (g - w).abs();
        max_abs = max_abs.max(diff);
        if *w != 0.0 {
            max_rel = max_rel.max(diff / w.abs());
        }
        worst = worst.max(diff / (atol + rtol * w.abs()));
    }
    println!("{ctx}: max abs {max_abs:.3e}, max rel {max_rel:.3e}, worst diff/tol {worst:.3e}");
    assert_close(got, want, rtol, atol, ctx);
}

/// Runs `f` with the scalar backend forced, then with the automatic backend,
/// which must be a SIMD backend.
fn scalar_then_simd<T>(f: impl Fn() -> T) -> (T, T) {
    let _lock = lock();
    let scalar = {
        let _scalar = ForceScalar::on();
        f()
    };
    assert!(
        simd::use_avx2() || simd::use_neon(),
        "the automatic backend is not a SIMD backend"
    );
    (scalar, f())
}

/// The automatic dispatch: with the scalar backend forced, no SIMD backend is
/// used and the output is the scalar kernels' output, bit for bit; otherwise
/// it is the CPU's SIMD backend (x86_64: AVX2; aarch64: NEON) and the output
/// is that kernel's output, bit for bit. Other targets have only the scalar
/// backend.
#[test]
fn automatic_dispatch_is_the_detected_simd_backend() {
    use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_with;
    use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_with_mode;

    let _lock = lock();
    let sig: Vec<f64> = (0..9_600).map(|i| (i as f64 * 0.13).sin() * 0.05).collect();
    let n_time = 500usize;
    let core = common::synth_core(n_time);
    let inits = [NlInit::Zero, NlInit::MosqitoTail];

    {
        let _scalar = ForceScalar::on();
        assert!(!simd::use_avx2());
        assert!(!simd::use_neon());
        let (auto, auto_n_time) = third_octave_levels_with_mode(&sig, ParMode::Sequential);
        let (scalar, scalar_n_time) = third_octave_levels_scalar(&sig);
        assert_eq!(auto_n_time, scalar_n_time);
        assert!(auto_n_time > 0);
        assert_eq!(
            bits(&auto),
            bits(&scalar),
            "filter bank: forced dispatch vs scalar"
        );
        for init in inits {
            let auto = nl_loudness_with(&core, n_time, ParMode::Sequential, init);
            let scalar = nl_loudness_scalar_with(&core, n_time, init);
            assert_eq!(
                bits(&auto),
                bits(&scalar),
                "nl: forced dispatch vs scalar ({init:?})"
            );
        }
    }

    #[cfg(target_arch = "x86_64")]
    {
        assert!(!simd::neon_available());
        assert!(!simd::use_neon());
        if !common::require_avx2_or_skip("automatic_dispatch_is_the_detected_simd_backend") {
            return;
        }
        assert!(simd::use_avx2());
        let (auto, auto_n_time) = third_octave_levels_with_mode(&sig, ParMode::Sequential);
        // SAFETY: require_avx2_or_skip checked AVX2 (and FMA, which
        // `avx2_available` requires as well).
        let (kernel, kernel_n_time) =
            unsafe { third_octave_levels_avx2(&sig, ParMode::Sequential) };
        assert_eq!(auto_n_time, kernel_n_time);
        assert_eq!(bits(&auto), bits(&kernel), "filter bank: dispatch vs avx2");
        for init in inits {
            let auto = nl_loudness_with(&core, n_time, ParMode::Sequential, init);
            // SAFETY: as above.
            let kernel = unsafe { nl_loudness_avx2(&core, n_time, ParMode::Sequential, init) };
            assert_eq!(
                bits(&auto),
                bits(&kernel),
                "nl: dispatch vs avx2 ({init:?})"
            );
        }
    }

    #[cfg(target_arch = "aarch64")]
    {
        assert!(!simd::avx2_available());
        assert!(!simd::use_avx2());
        if !common::require_neon_or_skip("automatic_dispatch_is_the_detected_simd_backend") {
            return;
        }
        assert!(simd::use_neon());
        let (auto, auto_n_time) = third_octave_levels_with_mode(&sig, ParMode::Sequential);
        // SAFETY: require_neon_or_skip checked NEON.
        let (kernel, kernel_n_time) =
            unsafe { third_octave_levels_neon(&sig, ParMode::Sequential) };
        assert_eq!(auto_n_time, kernel_n_time);
        assert_eq!(bits(&auto), bits(&kernel), "filter bank: dispatch vs neon");
        for init in inits {
            let auto = nl_loudness_with(&core, n_time, ParMode::Sequential, init);
            // SAFETY: as above.
            let kernel = unsafe { nl_loudness_neon(&core, n_time, ParMode::Sequential, init) };
            assert_eq!(
                bits(&auto),
                bits(&kernel),
                "nl: dispatch vs neon ({init:?})"
            );
        }
    }

    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        assert!(!simd::avx2_available());
        assert!(!simd::neon_available());
        let (auto, _) = third_octave_levels_with_mode(&sig, ParMode::Sequential);
        let (scalar, _) = third_octave_levels_scalar(&sig);
        assert_eq!(
            bits(&auto),
            bits(&scalar),
            "filter bank: dispatch vs scalar"
        );
    }
}

#[cfg(target_arch = "x86_64")]
#[test]
fn filter_bank_avx2_matches_scalar() {
    if !common::require_avx2_or_skip("filter_bank_avx2_matches_scalar") {
        return;
    }

    let sig = simd_parity_signal();

    let (scalar, scalar_n_time) = third_octave_levels_scalar(&sig);
    // SAFETY: require_avx2_or_skip checked AVX2 and FMA.
    let (avx2, avx2_n_time) = unsafe { third_octave_levels_avx2(&sig, ParMode::Sequential) };

    assert_eq!(avx2_n_time, scalar_n_time);
    assert_close(&avx2, &scalar, 1e-10, 1e-12, "avx2 vs scalar");
}

#[cfg(target_arch = "x86_64")]
#[test]
fn nl_loudness_avx2_matches_scalar() {
    if !common::require_avx2_or_skip("nl_loudness_avx2_matches_scalar") {
        return;
    }

    let n_time = 500usize;
    let mut core = vec![0.0; 21 * n_time];
    for band in 0..21 {
        for t in 0..n_time {
            let phase = (t as f64 / 40.0 + band as f64).sin();
            core[band * n_time + t] = (phase * 0.6 + 0.5).max(0.0);
        }
    }

    for init in [NlInit::Zero, NlInit::MosqitoTail] {
        let scalar = nl_loudness_scalar_with(&core, n_time, init);
        // SAFETY: require_avx2_or_skip checked AVX2 and FMA.
        let avx2 = unsafe { nl_loudness_avx2(&core, n_time, ParMode::Sequential, init) };
        assert_close(
            &avx2,
            &scalar,
            1e-12,
            1e-14,
            &format!("nl avx2 vs scalar ({init:?})"),
        );
    }
}

/// E1.1 on aarch64: the NEON filter bank against the scalar one, on the
/// ±0.01 LCG signal only (the tolerance holds for that signal).
#[cfg(target_arch = "aarch64")]
#[test]
fn filter_bank_neon_matches_scalar() {
    if !common::require_neon_or_skip("filter_bank_neon_matches_scalar") {
        return;
    }

    let sig = simd_parity_signal();

    let (scalar, scalar_n_time) = third_octave_levels_scalar(&sig);
    // SAFETY: require_neon_or_skip checked NEON.
    let (neon, neon_n_time) = unsafe { third_octave_levels_neon(&sig, ParMode::Sequential) };

    assert_eq!(neon_n_time, scalar_n_time);
    assert_close(&neon, &scalar, 1e-10, 1e-12, "neon vs scalar");
}

/// E1.2 on aarch64: the NEON nonlinear decay against the scalar one, with
/// both initial states.
#[cfg(target_arch = "aarch64")]
#[test]
fn nl_loudness_neon_matches_scalar() {
    if !common::require_neon_or_skip("nl_loudness_neon_matches_scalar") {
        return;
    }

    let n_time = 500usize;
    let core = common::synth_core(n_time);

    for init in [NlInit::Zero, NlInit::MosqitoTail] {
        let scalar = nl_loudness_scalar_with(&core, n_time, init);
        // SAFETY: require_neon_or_skip checked NEON.
        let neon = unsafe { nl_loudness_neon(&core, n_time, ParMode::Sequential, init) };
        assert_close(
            &neon,
            &scalar,
            1e-12,
            1e-14,
            &format!("nl neon vs scalar ({init:?})"),
        );
    }
}

/// E1.3: the stream on the SIMD backend against the forced scalar backend,
/// total loudness per frame, at the filter-bank tolerance.
#[test]
fn stream_simd_matches_scalar_end_to_end() {
    if !simd_backend_or_skip("stream_simd_matches_scalar_end_to_end") {
        return;
    }
    for (name, sig) in end_to_end_signals() {
        let (scalar, simd) = scalar_then_simd(|| {
            common::run_chunked(&sig, std::iter::empty())
                .iter()
                .map(|frame| frame.n)
                .collect::<Vec<f64>>()
        });
        assert!(!scalar.is_empty(), "{name}");
        report_and_assert_close(&simd, &scalar, 1e-10, 1e-12, &format!("stream n {name}"));
    }
}

/// E1.3: the batch `loudness_zwtv` on the SIMD backend against the forced
/// scalar backend, total and specific loudness, at the filter-bank tolerance.
#[test]
fn batch_simd_matches_scalar_end_to_end() {
    if !simd_backend_or_skip("batch_simd_matches_scalar_end_to_end") {
        return;
    }
    for (name, sig) in end_to_end_signals() {
        let (scalar, simd) =
            scalar_then_simd(|| soneflow::loudness_zwtv(&sig, FS, FieldType::Free).unwrap());
        report_and_assert_close(&simd.n, &scalar.n, 1e-10, 1e-12, &format!("batch n {name}"));
        report_and_assert_close(
            &simd.n_specific,
            &scalar.n_specific,
            1e-10,
            1e-12,
            &format!("batch n_specific {name}"),
        );
    }
}

/// E1.1 across architectures: the SIMD filter bank's output hash for the P1
/// signals and the LCG signal. P3 found NEON on Linux aarch64 and AVX2 on
/// Linux x86_64 bit for bit equal (same operations, same glibc); Linux
/// asserts those values, other systems only print theirs.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64() {
    const EXPECTED: [(&str, u64); 6] = [
        ("tones", 0xfa023ea43e45b97c),
        ("noise", 0xcb2736af59026e24),
        ("noise_-60dB", 0x78f06f612038a1a5),
        ("chirp", 0xe72f1e98551e24c0),
        ("bursts", 0xe8ebb5645372cd35),
        ("simd_parity_signal", 0x20e6f7a6ecc79d28),
    ];
    if !simd_backend_or_skip("filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64") {
        return;
    }
    let mut signals = synthetic_signals();
    signals.push(("simd_parity_signal", simd_parity_signal()));
    let mut mismatches = Vec::new();
    for ((name, sig), (expected_name, expected)) in signals.iter().zip(EXPECTED) {
        assert_eq!(*name, expected_name);
        #[cfg(target_arch = "x86_64")]
        // SAFETY: simd_backend_or_skip checked AVX2 and FMA.
        let (levels, _) = unsafe { third_octave_levels_avx2(sig, ParMode::Sequential) };
        #[cfg(target_arch = "aarch64")]
        // SAFETY: simd_backend_or_skip checked NEON.
        let (levels, _) = unsafe { third_octave_levels_neon(sig, ParMode::Sequential) };
        let hash = common::fnv1a_f64(&levels);
        println!("filter bank simd hash {name}: {hash:#018x}");
        if hash != expected {
            mismatches.push(format!("{name}: {hash:#018x} != {expected:#018x}"));
        }
    }
    #[cfg(target_os = "linux")]
    assert!(
        mismatches.is_empty(),
        "filter bank hashes differ from the Linux cross-architecture values: {mismatches:?}"
    );
    #[cfg(not(target_os = "linux"))]
    println!("not Linux: hashes printed only, not asserted ({mismatches:?} differ)");
}
