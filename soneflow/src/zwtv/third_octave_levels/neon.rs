//! NEON filter-bank kernel (aarch64).
//!
//! WP4b step B: only a shell that forwards to the scalar kernel, so the
//! aarch64 tests of the NEON kernel compile and run (and fail where they
//! need NEON). No dispatch reaches this module; step C adds the NEON state
//! types here.

#[cfg(feature = "internals")]
use crate::zwtv::par::ParMode;

/// NEON filter bank, with the contract of `third_octave_levels_avx2`.
///
/// Step B shell: forwards to the scalar kernel.
///
/// # Safety
/// Caller must ensure NEON is available.
#[cfg(feature = "internals")]
pub unsafe fn third_octave_levels_neon(sig: &[f64], mode: ParMode) -> (Vec<f64>, usize) {
    super::scalar::third_octave_levels_scalar_impl(sig, mode)
}
