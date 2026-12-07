//! NEON nonlinear-decay kernel (aarch64).
//!
//! WP4b step B: only a shell that forwards to the scalar kernel, so the
//! aarch64 tests of the NEON kernel compile and run (and fail where they
//! need NEON). No dispatch reaches this module; step C adds the NEON state
//! types here.

#[cfg(feature = "internals")]
use super::params::NlInit;
#[cfg(feature = "internals")]
use crate::zwtv::par::ParMode;

/// NEON nonlinear temporal decay, with the contract of `nl_loudness_avx2`.
///
/// Step B shell: forwards to the scalar kernel.
///
/// # Safety
/// Caller must ensure NEON is available.
#[cfg(feature = "internals")]
pub unsafe fn nl_loudness_neon(
    core: &[f64],
    n_time: usize,
    mode: ParMode,
    init: NlInit,
) -> Vec<f64> {
    super::scalar::nl_loudness_scalar_impl(core, n_time, mode, init)
}
