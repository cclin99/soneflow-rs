use super::test_env::{lanes_valid4, require_simd_or_skip, FpEnv};
use super::*;

/// `saved` with subnormals flushed and rounding to nearest, the rest kept:
/// x86_64 sets FTZ and DAZ in MXCSR; aarch64 sets FZ in FPCR.
fn flushing(saved: FpEnv) -> FpEnv {
    #[cfg(target_arch = "x86_64")]
    {
        FpEnv {
            mxcsr: (saved.mxcsr & !0x6000) | 0x8040,
        }
    }
    #[cfg(target_arch = "aarch64")]
    {
        FpEnv {
            fpcr: (saved.fpcr & !(3 << 22)) | test_env::FPCR_FZ,
            fpsr: saved.fpsr,
        }
    }
}

/// The environments the predicate must leave untouched, built from `saved`
/// with rounding to nearest: the four flush settings (x86_64: FTZ and DAZ;
/// aarch64: FZ and DN), each with no exception flag and with all six set.
fn environments(saved: FpEnv) -> Vec<FpEnv> {
    let mut out = Vec::with_capacity(8);
    #[cfg(target_arch = "x86_64")]
    for mode in [0, 0x40, 0x8000, 0x8040] {
        for sticky in [0, 0x3f] {
            out.push(FpEnv {
                mxcsr: (saved.mxcsr & !(0x6000 | 0x8040 | 0x3f)) | mode | sticky,
            });
        }
    }
    #[cfg(target_arch = "aarch64")]
    {
        use test_env::{FPCR_DN, FPCR_FZ};
        for mode in [0, FPCR_FZ, FPCR_DN, FPCR_FZ | FPCR_DN] {
            // FPSR IOC, DZC, OFC, UFC, IXC (bits 0-4) and IDC (bit 7).
            for sticky in [0, 0x9f] {
                out.push(FpEnv {
                    fpcr: (saved.fpcr & !((3 << 22) | FPCR_FZ | FPCR_DN)) | mode,
                    fpsr: sticky,
                });
            }
        }
    }
    out
}

#[test]
fn c4_negative_subnormal_with_daz_is_rejected_in_each_lane() {
    if !require_simd_or_skip("c4_negative_subnormal_with_daz_is_rejected_in_each_lane") {
        return;
    }
    let _restore = FpEnv::guard();
    let control = flushing(FpEnv::read());
    control.set();
    for lane in 0..4 {
        let mut values = [0.0; 4];
        values[lane] = f64::from_bits(0x8000_0000_0000_0001);
        let before = values.map(f64::to_bits);
        // SAFETY: require_simd_or_skip checked the CPU's SIMD features; all
        // four lanes are initialized.
        let valid = unsafe { lanes_valid4(values, true, CORE_MAX) };
        assert!(!valid, "negative subnormal masked by DAZ at lane {lane}");
        assert_eq!(values.map(f64::to_bits), before);
        assert_eq!(FpEnv::read(), control);
    }
}

#[test]
fn c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr() {
    if !require_simd_or_skip("c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr") {
        return;
    }
    let _restore = FpEnv::guard();
    for control in environments(FpEnv::read()) {
        control.set();
        for upper in [f64::MAX, CORE_MAX, TW_INPUT_MAX, TW_STATE_MAX] {
            let edges = [
                0,
                1 << 63,
                1,
                0x000f_ffff_ffff_ffff,
                0x0010_0000_0000_0000,
                0x8000_0000_0000_0001,
                0x800f_ffff_ffff_ffff,
                upper.to_bits() - 1,
                upper.to_bits(),
                upper.to_bits() + 1,
                f64::MAX.to_bits(),
                (-f64::MAX).to_bits(),
                0x7ff0_0000_0000_0000,
                0xfff0_0000_0000_0000,
                0x7ff0_0000_0000_0001,
                0xfff0_0000_0000_0001,
                0x7ff8_0000_1234_5678,
                0xfff8_0000_1234_5678,
            ];
            for nonnegative in [false, true] {
                for lane in 0..4 {
                    for edge in edges {
                        let mut values = [0.0; 4];
                        values[lane] = f64::from_bits(edge);
                        check(values, nonnegative, upper, control);
                    }
                }
                let mut rng = 0xdead_beef_1234_5678u64;
                for _ in 0..4096 {
                    let values = std::array::from_fn(|_| {
                        rng ^= rng << 13;
                        rng ^= rng >> 7;
                        rng ^= rng << 17;
                        f64::from_bits(rng)
                    });
                    check(values, nonnegative, upper, control);
                }
            }
        }
    }
}

fn check(values: [f64; 4], nonnegative: bool, upper: f64, control: FpEnv) {
    let expected = values.iter().all(|&v| {
        if nonnegative {
            classify_nonnegative_bounded(v, upper).is_ok()
        } else {
            v.to_bits() & 0x7fff_ffff_ffff_ffff < 0x7ff0_0000_0000_0000
        }
    });
    // SAFETY: the test checked the CPU's SIMD features (require_simd_or_skip);
    // all four lanes are initialized.
    let actual = unsafe { lanes_valid4(values, nonnegative, upper) };
    assert_eq!(actual, expected, "{:x?}", values.map(f64::to_bits));
    assert_eq!(
        FpEnv::read(),
        control,
        "predicate changed MXCSR (aarch64: FPCR or FPSR), including sticky flags"
    );
}

#[test]
fn c4_tw_prestate_fault_cannot_be_hidden_by_overwrite() {
    use crate::zwtv::temporal_weighting::TwState;
    let mut checked = TwState::new();
    checked.inject_numeric(2, f64::NAN);
    assert_eq!(checked.advance_checked(0.0), Err(DomainFault::NonFinite));
    let mut end_only = TwState::new();
    end_only.inject_numeric(2, f64::NAN);
    end_only.advance(0.0);
    // Negative control: the end-only checker incorrectly loses the entry fault.
    assert_eq!(end_only.validate_numeric(), Ok(()));
}
