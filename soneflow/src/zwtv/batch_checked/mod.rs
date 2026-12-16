//! Fallible batch stages sharing the checked scalar and SIMD state kernels
//! (AVX2 on x86_64, NEON on aarch64).
//!
//! One file per stage (`levels`, `nonlinear`, `temporal`) plus the output
//! checks (`validate`); `dispatch` runs a stage's bands or band groups on
//! Rayon or sequentially. `batch_hooks` and `test_counters` exist only in
//! test builds.
#[cfg(target_arch = "x86_64")]
mod avx2;
#[cfg(test)]
#[allow(dead_code)]
pub mod batch_hooks;
mod levels;
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
mod levels_simd;
#[cfg(target_arch = "aarch64")]
mod neon;
mod nl_unit;
mod nonlinear;
mod shared;
mod temporal;
#[cfg(test)]
pub(super) mod test_counters;
mod tol_unit;
mod validate;

pub(super) use levels::levels;
pub(super) use nonlinear::nonlinear_validated_core;
pub(super) use temporal::temporal;
pub(super) use validate::{validate_core, validate_slopes_chunks};

// Used only by the unit tests in `tests.rs`.
#[cfg(test)]
use {nonlinear::nonlinear, validate::validate_slopes};

#[cfg(test)]
mod env_tests;
#[cfg(test)]
mod lane_path_tests;
#[cfg(test)]
mod tests;
