//! Unit contract of the checked SIMD filter-bank kernel (`TolGroupState` and
//! its lane check), written once for every SIMD backend. The tests reach the
//! kernel through the name `simd_kernel` and read or write its vectors only as
//! `[f64; 4]` arrays, lane 0 first, and the floating-point environment only
//! through `FpEnv`.
//!
//! Compiled on x86_64 only for now, against the AVX2 kernel; the aarch64 NEON
//! kernel joins through the same name.

use super::avx2 as simd_kernel;
use crate::numeric_guard::test_env::{lanes_valid4, require_simd_or_skip, FpEnv};
use crate::numeric_guard::{classify_nonnegative_bounded, DomainFault};
use simd_kernel::{check_lanes_of, lanes, TolGroupState};

/// Field numbers of `TolGroupState::inject_raw_bits`: `z0[s]` is `2 * s`,
/// `z1[s]` is `2 * s + 1`, `sm[s]` is `6 + s`.
const Z0_0: usize = 0;
const Z1_2: usize = 5;
const SM_2: usize = 8;

/// Fixed copy of the lane check (`lanes_valid`, then a lane scan), for the
/// floating-environment regression comparison only. The result expectations
/// of the tests are decoded independently from raw bits.
///
/// # Safety
/// The CPU must have the SIMD kernel's features.
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn check_lanes_reference(
    values: [f64; 4],
    nonnegative: bool,
) -> Result<(), (usize, DomainFault)> {
    // SAFETY: the caller guarantees the kernel's CPU features.
    if unsafe { lanes_valid4(values, nonnegative, f64::MAX) } {
        return Ok(());
    }
    for (lane, v) in values.into_iter().enumerate() {
        if !v.is_finite() {
            return Err((lane, DomainFault::NonFinite));
        }
        if nonnegative {
            classify_nonnegative_bounded(v, f64::MAX).map_err(|e| (lane, e))?;
        }
    }
    Ok(())
}

/// Every environment the cold-boundary test runs in, built from `saved`: the
/// four rounding modes, the four flush settings and all 64 combinations of
/// the six cumulative exception flags. x86_64: MXCSR rounding control, FTZ
/// and DAZ, and flags bits 0-5. aarch64: FPCR RMode, FZ and DN, and the FPSR
/// flags IOC, DZC, OFC, UFC, IXC and IDC.
fn environments(saved: FpEnv) -> Vec<FpEnv> {
    let mut out = Vec::with_capacity(4 * 4 * 64);
    for rounding in 0..4u32 {
        for flush in 0..4u32 {
            for sticky in 0..=0x3fu32 {
                #[cfg(target_arch = "x86_64")]
                {
                    let rounding = rounding << 13;
                    let mode = [0, 0x40, 0x8000, 0x8040][flush as usize];
                    out.push(FpEnv {
                        mxcsr: (saved.mxcsr & !(0x6000 | 0x8040 | 0x3f)) | rounding | mode | sticky,
                    });
                }
                #[cfg(target_arch = "aarch64")]
                {
                    use crate::numeric_guard::test_env::{FPCR_DN, FPCR_FZ};
                    let mode = [0, FPCR_FZ, FPCR_DN, FPCR_FZ | FPCR_DN][flush as usize];
                    let sticky = u64::from(sticky);
                    out.push(FpEnv {
                        fpcr: (saved.fpcr & !((3 << 22) | FPCR_FZ | FPCR_DN))
                            | (u64::from(rounding) << 22)
                            | mode,
                        // Bits 0-4 are IOC, DZC, OFC, UFC, IXC; bit 7 is IDC.
                        fpsr: (sticky & 0x1f) | ((sticky & 0x20) << 2),
                    });
                }
            }
        }
    }
    out
}

#[test]
fn c5_cold_boundary_routes_fault_vector() {
    if !require_simd_or_skip("c5_cold_boundary_routes_fault_vector") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    let result = unsafe { check_lanes_of([f64::INFINITY, 0.0, 0.0, 0.0], false) };
    assert_eq!(result, Err((0, DomainFault::NonFinite)));
}

#[test]
fn c5_cold_boundary_routes_nonnegative_flag() {
    if !require_simd_or_skip("c5_cold_boundary_routes_nonnegative_flag") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    let result = unsafe { check_lanes_of([-1.0, 0.0, 0.0, 0.0], true) };
    assert_eq!(result, Err((0, DomainFault::Negative)));
}

const COLD_BOUNDARY_RAWS: [u64; 15] = [
    0,
    1 << 63,
    1,
    0x000f_ffff_ffff_ffff,
    0x8000_0000_0000_0001,
    0x800f_ffff_ffff_ffff,
    0xbff0_0000_0000_0000,
    0x7fef_ffff_ffff_ffff,
    0xffef_ffff_ffff_ffff,
    0x7ff0_0000_0000_0000,
    0xfff0_0000_0000_0000,
    0x7ff0_0000_0000_0001,
    0xfff0_0000_0000_0001,
    0x7ff8_0000_1234_5678,
    0xfff8_0000_1234_5678,
];

#[test]
fn c5_cold_boundary_preserves_vector_flag_and_complete_mxcsr() {
    if !require_simd_or_skip("c5_cold_boundary_preserves_vector_flag_and_complete_mxcsr") {
        return;
    }
    let saved = FpEnv::read();
    let _restore = FpEnv::guard();
    for control in environments(saved) {
        control.set();
        for nonnegative in [false, true] {
            for lane in 0..4 {
                for raw in COLD_BOUNDARY_RAWS {
                    let mut values = [0.0; 4];
                    values[lane] = f64::from_bits(raw);
                    // A valid subnormal before a later bad lane exercises
                    // the old scan's reachable sticky-flag behavior.
                    if lane > 0 {
                        values[0] = f64::from_bits(1);
                    }
                    let expected = if (raw >> 52) & 0x7ff == 0x7ff {
                        Err((lane, DomainFault::NonFinite))
                    } else if nonnegative && raw >> 63 != 0 && raw & 0x7fff_ffff_ffff_ffff != 0 {
                        Err((lane, DomainFault::Negative))
                    } else {
                        Ok(())
                    };
                    control.set();
                    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
                    let result = unsafe { check_lanes_of(values, nonnegative) };
                    let actual = FpEnv::read();
                    control.set();
                    // SAFETY: as above.
                    let reference = unsafe { check_lanes_reference(values, nonnegative) };
                    let reference_control = FpEnv::read();
                    assert_eq!(
                        result, expected,
                        "wrapper raw={raw:x} lane={lane} nonnegative={nonnegative}"
                    );
                    assert_eq!(reference, expected);
                    assert_eq!(
                        actual, reference_control,
                        "complete MXCSR (aarch64: FPCR and FPSR) differs from the reference lane scan"
                    );
                    if expected.is_ok() {
                        assert_eq!(
                            actual, control,
                            "fast-success changed complete MXCSR (aarch64: FPCR and FPSR)"
                        );
                    }
                }
            }
        }
    }
}

#[test]
fn c4_negative_smoother_is_checked_before_daz_overwrite() {
    if !require_simd_or_skip("c4_negative_smoother_is_checked_before_daz_overwrite") {
        return;
    }
    let _restore = FpEnv::guard();
    FpEnv::FLUSH.set();
    for group in 0..7 {
        for lane in 0..4 {
            let mut values = [0.0; 4];
            values[lane] = f64::from_bits(0x8000_0000_0000_0001);
            // SAFETY: require_simd_or_skip checked the kernel's CPU features.
            unsafe {
                let mut checked = TolGroupState::new(group);
                let mut end_only = TolGroupState::new(group);
                checked.set_field_lanes(SM_2, values);
                end_only.set_field_lanes(SM_2, values);
                assert!(
                    matches!(checked.advance_checked(0.0), Err((l, DomainFault::Negative)) if l == lane)
                );
                assert_eq!(checked.numeric_reason_mask(), 2);
                let after = checked.field_lanes(SM_2);
                assert_eq!(after.map(f64::to_bits), values.map(f64::to_bits));
                end_only.advance(0.0);
                // Removing entry validation would silently lose this fault.
                assert_eq!(end_only.validate_numeric(), Ok(()));
            }
        }
    }
}

#[test]
fn c4_field_first_selection_is_not_lane_precedence() {
    if !require_simd_or_skip("c4_field_first_selection_is_not_lane_precedence") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    unsafe {
        let mut state = TolGroupState::new(0);
        state.set_field_lanes(Z0_0, [0.0, 0.0, 0.0, f64::NAN]);
        state.set_field_lanes(SM_2, [-1.0, 0.0, 0.0, 0.0]);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::Negative)));
        assert_eq!(state.numeric_reason_mask(), 3);
        let field_first = check_lanes_of(state.field_lanes(Z0_0), false);
        // Negative control: field-first incorrectly selects lane 3.
        assert_eq!(field_first, Err((3, DomainFault::NonFinite)));
        state.set_field_lanes(Z0_0, [f64::NAN, 0.0, 0.0, 0.0]);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::NonFinite)));
        assert_eq!(state.numeric_reason_mask(), 3);
    }
}

#[test]
fn lowest_lane_wins_across_all_persistent_fields() {
    if !require_simd_or_skip("lowest_lane_wins_across_all_persistent_fields") {
        return;
    }
    // SAFETY: require_simd_or_skip checked the kernel's CPU features.
    unsafe {
        let mut state = TolGroupState::new(0);
        state.set_field_lanes(Z0_0, [0.0, 0.0, 0.0, f64::NAN]);
        state.set_field_lanes(Z1_2, [f64::INFINITY, 0.0, 0.0, 0.0]);
        assert_eq!(state.validate_numeric(), Err((0, DomainFault::NonFinite)));
        state.reset();
        state.set_field_lanes(Z0_0, [0.0, 0.0, 0.0, f64::NAN]);
        state.set_field_lanes(SM_2, [0.0, -1.0, 0.0, 0.0]);
        assert_eq!(state.validate_numeric(), Err((1, DomainFault::Negative)));
    }
}

#[test]
fn normal_vector_updates_keep_all_lane_bits() {
    if !require_simd_or_skip("normal_vector_updates_keep_all_lane_bits") {
        return;
    }
    for group in 0..7 {
        // SAFETY: require_simd_or_skip checked the kernel's CPU features.
        unsafe {
            let mut old = TolGroupState::new(group);
            let mut checked = TolGroupState::new(group);
            for i in 0..200 {
                let sample = (i as f64 * 0.13).sin() * 0.2;
                let a = lanes(old.advance(sample));
                let b = lanes(checked.advance_checked(sample).unwrap());
                assert_eq!(a.map(f64::to_bits), b.map(f64::to_bits));
            }
        }
    }
}
