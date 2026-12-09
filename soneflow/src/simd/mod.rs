//! Runtime choice between a SIMD backend and the scalar backend.
//!
//! The SIMD backends are AVX2+FMA on x86_64 and NEON on aarch64, each chosen
//! at run time when the CPU supports it ([`avx2_available`],
//! [`neon_available`]).
//!
//! The SIMD and scalar backends give the same results within the documented
//! tolerances; the scalar one is the fallback on CPUs without the SIMD
//! backend's features. Forcing it lets a caller test or benchmark the
//! fallback on any machine.

use std::sync::atomic::{AtomicBool, Ordering};

static FORCE_SCALAR: AtomicBool = AtomicBool::new(false);

/// Whether this CPU supports AVX2 and FMA (detected at run time). Always
/// `false` on targets other than x86_64.
#[inline]
pub fn avx2_available() -> bool {
    #[cfg(target_arch = "x86_64")]
    {
        std::arch::is_x86_feature_detected!("avx2") && std::arch::is_x86_feature_detected!("fma")
    }
    #[cfg(not(target_arch = "x86_64"))]
    {
        false
    }
}

/// Whether this CPU supports NEON (detected at run time). Always `false` on
/// targets other than aarch64.
#[inline]
pub fn neon_available() -> bool {
    #[cfg(target_arch = "aarch64")]
    {
        std::arch::is_aarch64_feature_detected!("neon")
    }
    #[cfg(not(target_arch = "aarch64"))]
    {
        false
    }
}

/// Force the scalar backend for the whole process (`true`), or return to
/// automatic selection (`false`).
///
/// The setting covers every SIMD backend: AVX2+FMA on x86_64 and NEON on
/// aarch64 ([`use_avx2`] and [`use_neon`] both return `false` while it is
/// set).
///
/// Batch functions read the setting when they start; a `ZwtvStream` reads it
/// once, in `ZwtvStream::new`, and keeps that backend. Changing it while
/// another thread is inside a call affects only later calls.
pub fn set_force_scalar(value: bool) {
    FORCE_SCALAR.store(value, Ordering::Relaxed);
}

/// Whether a computation starting now uses the AVX2 backend:
/// [`avx2_available`] and not forced scalar by [`set_force_scalar`].
#[inline]
pub fn use_avx2() -> bool {
    avx2_available() && !FORCE_SCALAR.load(Ordering::Relaxed)
}

/// Whether a computation starting now uses the NEON backend:
/// [`neon_available`] and not forced scalar by [`set_force_scalar`].
#[inline]
pub fn use_neon() -> bool {
    neon_available() && !FORCE_SCALAR.load(Ordering::Relaxed)
}

/// Whether a computation starting now uses the target's SIMD backend:
/// [`use_avx2`] on x86_64, [`use_neon`] on aarch64, `false` on other
/// targets. The automatic backend choice of the crate; not public API.
#[inline]
pub(crate) fn use_simd() -> bool {
    #[cfg(target_arch = "x86_64")]
    {
        use_avx2()
    }
    #[cfg(target_arch = "aarch64")]
    {
        use_neon()
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        false
    }
}
