//! Unit contract of the checked SIMD nonlinear-decay kernel (`NlGroupState`),
//! written once for every SIMD backend. The tests reach the kernel through
//! the name `simd_kernel` and build or read its vectors only as `[f64; 4]`
//! arrays, lane 0 first.
//!
//! Compiled on x86_64 only for now, against the AVX2 kernel; the aarch64 NEON
//! kernel joins through the same name.

use super::avx2 as simd_kernel;
use super::params::nl_coeffs;
use crate::numeric_guard::test_env::require_simd_or_skip;
use crate::numeric_guard::DomainFault;
use simd_kernel::{from_lanes, lanes, NlConsts, NlGroupState};

#[test]
fn c4_field_and_lane_ties_preserve_all_reasons() {
    if !require_simd_or_skip("c4_field_and_lane_ties_preserve_all_reasons") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    unsafe {
        let mut state = NlGroupState::zero();
        state.inject_numeric(0, 3, f64::NAN);
        state.inject_numeric(1, 0, -1.0);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::Negative)));
        assert_eq!(state.numeric_reason_mask(), 3);
        state.inject_numeric(0, 0, f64::NAN);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::NonFinite)));
        assert_eq!(state.numeric_reason_mask(), 3);
    }
}

#[test]
fn lowest_lane_in_either_persistent_field_is_reported() {
    if !require_simd_or_skip("lowest_lane_in_either_persistent_field_is_reported") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    unsafe {
        let mut state = NlGroupState::zero();
        state.inject_numeric(0, 3, f64::NAN);
        state.inject_numeric(1, 0, -1.0);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::Negative)));
    }
}

#[test]
fn vector_subnormal_interpolation_and_updates_preserve_bits() {
    if !require_simd_or_skip("vector_subnormal_interpolation_and_updates_preserve_bits") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    unsafe {
        let constants = NlConsts::new(nl_coeffs());
        let mut old = NlGroupState::zero();
        let mut checked = NlGroupState::zero();
        for (row, next) in [
            (f64::from_bits(13), 0.0),
            (0.0, 0.0),
            (1.0, 0.0),
            (0.0, 10.0),
            (10.0, 1.0),
        ] {
            let a = from_lanes([row; 4]);
            let b = from_lanes([next; 4]);
            let x = lanes(old.advance_frame(a, b, &constants));
            let y = lanes(checked.advance_frame_checked(a, b, &constants).unwrap());
            assert_eq!(x.map(f64::to_bits), y.map(f64::to_bits));
        }
    }
}
