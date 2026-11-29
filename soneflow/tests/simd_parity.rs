#[allow(dead_code)]
mod common;

#[cfg(target_arch = "x86_64")]
use common::assert_close;
#[cfg(target_arch = "x86_64")]
use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_avx2;
use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_scalar_with;
#[cfg(target_arch = "x86_64")]
use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_avx2;
use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_scalar;
use soneflow::internals::zwtv::ParMode;
use soneflow::NlInit;

/// Targets other than x86_64 have only the scalar backend: the automatic
/// dispatch reports no AVX2 and its output is the scalar kernels' output, bit
/// for bit (the AVX2 comparisons below do not compile there).
#[cfg(not(target_arch = "x86_64"))]
#[test]
fn automatic_dispatch_is_the_scalar_backend() {
    use soneflow::internals::zwtv::nonlinear_decay::nl_loudness_with;
    use soneflow::internals::zwtv::third_octave_levels::third_octave_levels_with_mode;

    assert!(!soneflow::simd::avx2_available());
    assert!(!soneflow::simd::use_avx2());
    let bits = |x: &[f64]| x.iter().map(|v| v.to_bits()).collect::<Vec<_>>();

    let sig: Vec<f64> = (0..9_600).map(|i| (i as f64 * 0.13).sin() * 0.05).collect();
    let (auto, auto_n_time) = third_octave_levels_with_mode(&sig, ParMode::Sequential);
    let (scalar, scalar_n_time) = third_octave_levels_scalar(&sig);
    assert_eq!(auto_n_time, scalar_n_time);
    assert!(auto_n_time > 0);
    assert_eq!(
        bits(&auto),
        bits(&scalar),
        "filter bank: dispatch vs scalar"
    );

    let n_time = 500usize;
    let core = common::synth_core(n_time);
    for init in [NlInit::Zero, NlInit::MosqitoTail] {
        let auto = nl_loudness_with(&core, n_time, ParMode::Sequential, init);
        let scalar = nl_loudness_scalar_with(&core, n_time, init);
        assert_eq!(
            bits(&auto),
            bits(&scalar),
            "nl: dispatch vs scalar ({init:?})"
        );
    }
}

#[cfg(target_arch = "x86_64")]
#[test]
fn filter_bank_avx2_matches_scalar() {
    if !common::require_avx2_or_skip("filter_bank_avx2_matches_scalar") {
        return;
    }

    let mut state = 0x12345678u64;
    let sig: Vec<f64> = (0..48_000)
        .map(|_| {
            state = state
                .wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            ((state >> 11) as f64 / (1u64 << 53) as f64 - 0.5) * 0.02
        })
        .collect();

    let (scalar, scalar_n_time) = third_octave_levels_scalar(&sig);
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
