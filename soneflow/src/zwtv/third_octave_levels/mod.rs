//! ISO 532-1 Annex A third-octave filter bank: 28 bands filtered at 48 kHz,
//! squared, smoothed and sampled every `DEC_FACTOR` samples as levels in dB,
//! returned row-major `(28, n_time)`.
//!
//! `coeffs` holds the band coefficients, `scalar` the scalar kernel and
//! `avx2` (x86_64) or `neon` (aarch64) the SIMD kernel of the target, named
//! `simd_kernel` here; this module only picks the backend.

#[cfg(target_arch = "x86_64")]
mod avx2;
mod coeffs;
#[cfg(target_arch = "aarch64")]
mod neon;
mod scalar;
#[cfg(all(test, any(target_arch = "x86_64", target_arch = "aarch64")))]
mod simd_kernel_tests;

#[cfg(target_arch = "x86_64")]
use avx2 as simd_kernel;
#[cfg(all(target_arch = "x86_64", feature = "internals"))]
pub use avx2::third_octave_levels_avx2;
#[cfg(all(target_arch = "x86_64", any(test, feature = "internals")))]
use avx2::third_octave_levels_avx2 as third_octave_levels_simd;
pub(crate) use coeffs::intensity_to_db;
#[cfg(feature = "internals")]
pub use coeffs::{center_frequency, smoothing_coeff, TOB_B};
#[cfg(target_arch = "aarch64")]
use neon as simd_kernel;
#[cfg(all(target_arch = "aarch64", feature = "internals"))]
pub use neon::third_octave_levels_neon;
#[cfg(all(target_arch = "aarch64", any(test, feature = "internals")))]
use neon::third_octave_levels_neon as third_octave_levels_simd;
#[cfg(target_arch = "aarch64")]
pub(crate) use neon::F64x4;
#[cfg(feature = "internals")]
pub use scalar::third_octave_levels_scalar;
pub(crate) use scalar::TolBandState;
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(crate) use simd_kernel::{store4, TolGroupState};

pub use crate::zwtv::grid::time_axis;
#[cfg(feature = "internals")]
pub use crate::zwtv::grid::DEC_FACTOR;
#[cfg(any(test, feature = "internals"))]
use crate::zwtv::par::ParMode;

#[cfg(any(test, feature = "internals"))]
pub(crate) fn third_octave_levels_with_mode_and_backend(
    sig: &[f64],
    mode: ParMode,
    simd: bool,
) -> (Vec<f64>, usize) {
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    let _ = simd;
    #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
    if simd {
        // SAFETY: callers pass `simd` only where the kernel's CPU features
        // (AVX2 and FMA, or NEON) are available.
        return unsafe { third_octave_levels_simd(sig, mode) };
    }
    scalar::third_octave_levels_scalar_impl(sig, mode)
}

#[cfg(any(test, feature = "internals"))]
pub fn third_octave_levels_with_mode(sig: &[f64], mode: ParMode) -> (Vec<f64>, usize) {
    third_octave_levels_with_mode_and_backend(sig, mode, crate::simd::use_simd())
}

#[cfg(feature = "internals")]
pub fn third_octave_levels(sig: &[f64]) -> (Vec<f64>, usize) {
    third_octave_levels_with_mode(sig, ParMode::Rayon)
}
