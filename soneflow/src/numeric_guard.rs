//! Internal domain checks; callers supply fixed finite, nonnegative bounds.
//! These checks neither normalize values nor change the floating-point mode.
//!
//! Terms used in the checked time-varying stages (`zwtv::batch_checked`,
//! `zwtv::stream`):
//!
//! - **R**: the reference checked path. It validates every value at every
//!   step and decides the exact fault coordinate, reason and state.
//! - **Execution unit**: a stream block or a batch worker task. Each unit
//!   reads its floating-point environment once: `unit_qualified` when it
//!   never restores it, `capture_unit_env` when a replay may restore it. On
//!   x86_64 that is MXCSR, and the unit is **qualified** when the word passes
//!   `is_mxcsr_qualified`. On aarch64 it is FPCR (plus FPSR when a replay may
//!   restore it), and the unit is qualified when FPCR passes
//!   `is_fpcr_qualified`. Other targets are never qualified. Only qualified
//!   units take a fast path.
//! - **D0**: the qualified fast path. Its entry predicate checks the stored
//!   state with integer operations only (`is_nonnegative_bounded`); if that
//!   fails, the unit goes to R before anything is speculated.
//! - **D1, D2**: the checks after a speculative block. D1 validates the state
//!   (`validate_numeric`); D2 tests the block's non-finiteness accumulator
//!   (`nonfinite_mask_bit`). If either fails, the block is replayed on R from
//!   its entry state with the entry environment restored (`restore_unit_env`).
//! - **Due flags**: a stage's stored state is *due* when it must be validated
//!   before its next use. Rule a: every public push call starts with all flags
//!   due. Rule b: the end of an R replay sets all flags due. Rule c (tests
//!   only): a hook that writes a stage's state makes that stage due. Rule d
//!   (batch nonlinear decay): state seeded from the input
//!   (`NlInit::MosqitoTail`) is due before its first use.
#[cfg(all(test, any(target_arch = "x86_64", target_arch = "aarch64")))]
mod c4_tests;
#[cfg(test)]
pub(crate) mod test_env;
pub(crate) const CORE_MAX: f64 = 1e306;
pub(crate) const TW_INPUT_MAX: f64 = 2.402e307;
pub(crate) const TW_STATE_MAX: f64 = 2.0 * TW_INPUT_MAX;

/// Exact all-lane success test; failures still use the caller's detailed scan.
/// `upper` is one of the fixed positive finite product bounds (never -0); the
/// function does not assert this.
/// Integer operations preserve negative subnormals under DAZ and MXCSR flags.
///
/// # Safety
/// The caller must ensure AVX2 is available.
#[cfg(target_arch = "x86_64")]
#[inline]
#[target_feature(enable = "avx2")]
pub(crate) unsafe fn lanes_valid(
    value: std::arch::x86_64::__m256d,
    nonnegative: bool,
    upper: f64,
) -> bool {
    use std::arch::x86_64::*;
    let bits = _mm256_castpd_si256(value);
    let zero = _mm256_setzero_si256();
    let magnitude = _mm256_and_si256(bits, _mm256_set1_epi64x(i64::MAX));
    let mut invalid = _mm256_cmpgt_epi64(magnitude, _mm256_set1_epi64x(0x7fef_ffff_ffff_ffff));
    if nonnegative {
        let negative = _mm256_cmpgt_epi64(zero, bits);
        let is_zero = _mm256_cmpeq_epi64(magnitude, zero);
        invalid = _mm256_or_si256(invalid, _mm256_andnot_si256(is_zero, negative));
        invalid = _mm256_or_si256(
            invalid,
            _mm256_cmpgt_epi64(magnitude, _mm256_set1_epi64x(upper.to_bits() as i64)),
        );
    }
    _mm256_testz_si256(invalid, invalid) != 0
}

/// aarch64 form of [`lanes_valid`]: lanes 0 and 1 in `lo`, lanes 2 and 3 in
/// `hi`; the same exact all-lane success test. It reads the raw bits with
/// integer operations only (no floating-point compare), so FPSR is neither
/// read nor written and FZ cannot hide a negative subnormal.
///
/// `upper` must be positive and finite. Every caller in the product code
/// passes one of the fixed positive finite product bounds, which meets this;
/// the function does not assert it.
///
/// # Safety
/// The caller must ensure NEON is available.
#[cfg(target_arch = "aarch64")]
#[inline]
#[target_feature(enable = "neon")]
pub(crate) unsafe fn lanes_valid(
    lo: std::arch::aarch64::float64x2_t,
    hi: std::arch::aarch64::float64x2_t,
    nonnegative: bool,
    upper: f64,
) -> bool {
    use std::arch::aarch64::{vgetq_lane_u64, vorrq_u64};
    let invalid = vorrq_u64(
        invalid_lanes(lo, nonnegative, upper),
        invalid_lanes(hi, nonnegative, upper),
    );
    (vgetq_lane_u64::<0>(invalid) | vgetq_lane_u64::<1>(invalid)) == 0
}

/// The x86_64 test of [`lanes_valid`] on two lanes, step for step: all ones
/// in a lane that fails, zero in a lane that passes.
#[cfg(target_arch = "aarch64")]
#[inline]
#[target_feature(enable = "neon")]
fn invalid_lanes(
    value: std::arch::aarch64::float64x2_t,
    nonnegative: bool,
    upper: f64,
) -> std::arch::aarch64::uint64x2_t {
    use std::arch::aarch64::*;
    let bits = vreinterpretq_s64_f64(value);
    let zero = vdupq_n_s64(0);
    let magnitude = vandq_s64(bits, vdupq_n_s64(i64::MAX));
    let mut invalid = vcgtq_s64(magnitude, vdupq_n_s64(0x7fef_ffff_ffff_ffff));
    if nonnegative {
        let negative = vcgtq_s64(zero, bits);
        let is_zero = vceqq_s64(magnitude, zero);
        invalid = vorrq_u64(invalid, vbicq_u64(negative, is_zero));
        invalid = vorrq_u64(
            invalid,
            vcgtq_s64(magnitude, vdupq_n_s64(upper.to_bits() as i64)),
        );
    }
    invalid
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum DomainFault {
    NonFinite,
    Negative,
    AboveUpper,
}

impl DomainFault {
    pub(crate) const fn reason_mask(self) -> u32 {
        match self {
            Self::NonFinite => 1,
            Self::Negative => 2,
            Self::AboveUpper => 4,
        }
    }
}

/// `upper` is a fixed finite nonnegative product bound, not arbitrary user input.
pub(crate) fn classify_nonnegative_bounded(value: f64, upper: f64) -> Result<(), DomainFault> {
    let bits = value.to_bits();
    let magnitude = bits & 0x7fff_ffff_ffff_ffff;
    if magnitude >= 0x7ff0_0000_0000_0000 {
        Err(DomainFault::NonFinite)
    } else if bits >> 63 != 0 && magnitude != 0 {
        Err(DomainFault::Negative)
    } else if magnitude > (upper.to_bits() & 0x7fff_ffff_ffff_ffff) {
        Err(DomainFault::AboveUpper)
    } else {
        Ok(())
    }
}

/// Pure integer D0 entry predicate bit-exact equivalent to
/// `classify_nonnegative_bounded(value, upper).is_ok()` for any positive finite `upper`.
/// Accepts `+0.0`, `-0.0`, and finite positive values `<= upper`; rejects NaN, ±Inf,
/// negative non-zero (including negative subnormals flushed on input), and values `> upper`.
/// Uses integer bit operations only (zero FP comparisons, zero FP status flag effects).
#[inline(always)]
pub(crate) fn is_nonnegative_bounded(value: f64, upper: f64) -> bool {
    let bits = value.to_bits();
    bits <= upper.to_bits() || bits == 0x8000_0000_0000_0000
}

pub(crate) fn validate_core(core: &[f64; 21]) -> Result<(), (usize, DomainFault)> {
    for (band, &value) in core.iter().enumerate() {
        classify_nonnegative_bounded(value, CORE_MAX).map_err(|reason| (band, reason))?;
    }
    Ok(())
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum RoundingEnvironment {
    KnownRn,
    NonRn,
    Unknown,
}

pub(crate) fn read_rounding_environment() -> RoundingEnvironment {
    match rounding_bits() {
        Some(0) => RoundingEnvironment::KnownRn,
        Some(_) => RoundingEnvironment::NonRn,
        None => RoundingEnvironment::Unknown,
    }
}

/// Single-read MXCSR capture for one x86_64 execution unit (see the module
/// docs); the AVX2 batch kernels and the x86_64 tests use it. Always `Some`.
#[cfg(target_arch = "x86_64")]
#[inline(always)]
pub(crate) fn read_unit_mxcsr() -> Option<u32> {
    Some(read_mxcsr())
}

/// Qualification only: read the current unit's floating-point environment once
/// and report whether it qualifies for a fast path (see the module docs). For
/// units that never restore the environment.
///
/// x86_64: MXCSR passes `is_mxcsr_qualified`. aarch64: FPCR (read once; FPSR
/// is not read) passes `is_fpcr_qualified`. Other targets: never qualified.
#[inline(always)]
pub(crate) fn unit_qualified() -> bool {
    #[cfg(target_arch = "x86_64")]
    {
        is_mxcsr_qualified(read_mxcsr())
    }
    #[cfg(target_arch = "aarch64")]
    {
        is_fpcr_qualified(read_fpcr())
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        false
    }
}

/// The restorable floating-point environment of one execution unit: what a
/// cold replay writes back before its first floating-point operation.
///
/// x86_64: the whole MXCSR word. aarch64: FPCR and FPSR. Other targets never
/// capture one, so the type is a placeholder that is never constructed.
#[cfg(target_arch = "x86_64")]
pub(crate) type UnitEnv = u32;
/// See the x86_64 definition: the control register (rounding mode, FZ,
/// traps) and the status register (cumulative exception flags).
#[cfg(target_arch = "aarch64")]
#[derive(Clone, Copy)]
pub(crate) struct UnitEnv {
    fpcr: u64,
    fpsr: u64,
}
/// See the x86_64 definition; never constructed on this target.
#[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
pub(crate) type UnitEnv = u64;

/// Capture a restorable environment: read the current unit's environment once
/// and return it only if it qualifies for a fast path (see the module docs).
/// For units that may replay: the replay restores it with `restore_unit_env`.
///
/// x86_64: `Some(mxcsr)` when MXCSR passes `is_mxcsr_qualified`. aarch64:
/// FPCR and FPSR, returned when FPCR passes `is_fpcr_qualified`. Other
/// targets: always `None`.
#[inline(always)]
pub(crate) fn capture_unit_env() -> Option<UnitEnv> {
    #[cfg(target_arch = "x86_64")]
    {
        Some(read_mxcsr()).filter(|&m| is_mxcsr_qualified(m))
    }
    #[cfg(target_arch = "aarch64")]
    {
        let fpcr = read_fpcr();
        let fpsr = read_fpsr();
        is_fpcr_qualified(fpcr).then_some(UnitEnv { fpcr, fpsr })
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        None
    }
}

/// Re-read the environment at a later block boundary of a unit that
/// `capture_unit_env` already qualified, without qualifying it again: the
/// value a replay of that block restores.
///
/// x86_64: `Some(mxcsr)`. aarch64: `Some` of FPCR and FPSR. Other targets:
/// always `None`.
#[inline(always)]
pub(crate) fn read_unit_env() -> Option<UnitEnv> {
    #[cfg(target_arch = "x86_64")]
    {
        Some(read_mxcsr())
    }
    #[cfg(target_arch = "aarch64")]
    {
        Some(UnitEnv {
            fpcr: read_fpcr(),
            fpsr: read_fpsr(),
        })
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        None
    }
}

/// Write back an environment captured on this thread (cold replay path only).
///
/// x86_64: writes the whole MXCSR word (`restore_mxcsr`). aarch64: writes FPSR
/// first, then FPCR. The speculative block left its exception flags in FPSR,
/// and the replay must start from the flags the block started with to end as
/// if it had run checked from the start; nothing writes FPCR during
/// speculation, and it is written back as well to mirror x86_64 (cold path
/// only). Neither write declares `preserves_flags` (which on aarch64 also
/// covers FPSR) or `nomem`, so the compiler treats them as changing the flags
/// and memory; the callers keep the replay out of line so its first
/// floating-point operation comes after both writes. Other targets never
/// capture an environment, so there is nothing to write.
#[inline(always)]
pub(crate) fn restore_unit_env(env: UnitEnv) {
    #[cfg(target_arch = "x86_64")]
    restore_mxcsr(env);
    #[cfg(target_arch = "aarch64")]
    {
        write_fpsr(env.fpsr);
        write_fpcr(env.fpcr);
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    let _ = env;
}

/// Pure integer qualification predicate on a captured MXCSR word:
/// RN rounding (`bits 13..=14 == 0`), all six exception masks set (`bits 7..=12 == 0x3f`),
/// and `(FTZ, DAZ)` in `{(0, 0), (1, 1)}` (`bit 15 == bit 6`).
/// Compiled on every target in test builds for its truth-table test.
#[cfg(any(target_arch = "x86_64", test))]
#[inline(always)]
pub(crate) const fn is_mxcsr_qualified(mxcsr: u32) -> bool {
    (mxcsr & 0x7f80) == 0x1f80 && ((mxcsr >> 15) & 1) == ((mxcsr >> 6) & 1)
}

/// Pure integer qualification predicate on a captured aarch64 FPCR word:
/// qualified iff `fpcr & 0x02C0_9F07 == 0`, that is round-to-nearest (RMode,
/// bits 22-23), every trap disabled (IOE, DZE, OFE, UFE, IXE, IDE: bits 8-12
/// and 15), and DN (bit 25), AH (bit 1), FIZ (bit 0) and NEP (bit 2) clear.
/// FZ (bit 24) qualifies either way; FZ16 (bit 19) and AHP (bit 26) only
/// concern half precision and are not looked at.
/// Compiled on every target in test builds for its truth-table test.
#[cfg(any(target_arch = "aarch64", test))]
#[inline(always)]
pub(crate) const fn is_fpcr_qualified(fpcr: u64) -> bool {
    fpcr & 0x02C0_9F07 == 0
}

/// Restore a previously captured MXCSR word on x86_64 (cold replay path only).
/// Must NOT declare `preserves_flags`: Rust treats MXCSR exception flags as flags.
#[cfg(target_arch = "x86_64")]
#[inline(always)]
pub(crate) fn restore_mxcsr(mxcsr: u32) {
    // SAFETY: `mxcsr` was captured by `read_unit_mxcsr()` on this x86_64 thread.
    unsafe {
        std::arch::asm!(
            "ldmxcsr [{ptr}]",
            ptr = in(reg) &mxcsr,
            options(nostack),
        );
    }
}

/// Branchless D2 non-finiteness accumulator word: bit 63 is set iff `value` is NaN or ±Inf.
/// Uses integer operations only (zero FP comparisons, no effect on the
/// floating-point status flags: MXCSR on x86_64, FPSR on aarch64).
#[inline(always)]
pub(crate) fn nonfinite_mask_bit(value: f64) -> u64 {
    (value.to_bits() & 0x7fff_ffff_ffff_ffff).wrapping_add(0x0010_0000_0000_0000)
}

fn rounding_bits() -> Option<u32> {
    #[cfg(target_arch = "x86_64")]
    {
        Some(read_mxcsr() & 0x6000)
    }
    // FPCR RMode, bits 22-23; 0 is round-to-nearest.
    #[cfg(target_arch = "aarch64")]
    {
        Some(((read_fpcr() >> 22) & 3) as u32)
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    {
        None
    }
}

/// The aarch64 floating-point control register (rounding mode, FZ, traps).
#[cfg(target_arch = "aarch64")]
#[inline(always)]
pub(crate) fn read_fpcr() -> u64 {
    let value: u64;
    // SAFETY: reading FPCR is permitted at EL0 and has no side effects.
    unsafe {
        std::arch::asm!("mrs {v}, fpcr", v = out(reg) value,
            options(nomem, nostack, preserves_flags));
    }
    value
}

/// Write FPCR. Callers write back a value read on this thread, or that value
/// with FZ set.
#[cfg(target_arch = "aarch64")]
#[inline(always)]
pub(crate) fn write_fpcr(value: u64) {
    // SAFETY: the value comes from `read_fpcr` on this thread, with at most
    // FZ changed; FPCR is per thread and writable at EL0.
    unsafe {
        std::arch::asm!("msr fpcr, {v}", v = in(reg) value, options(nostack));
    }
}

/// The aarch64 floating-point status register (cumulative exception flags).
#[cfg(target_arch = "aarch64")]
#[inline(always)]
pub(crate) fn read_fpsr() -> u64 {
    let value: u64;
    // SAFETY: reading FPSR is permitted at EL0 and has no side effects.
    unsafe {
        std::arch::asm!("mrs {v}, fpsr", v = out(reg) value,
            options(nomem, nostack, preserves_flags));
    }
    value
}

/// Restore FPSR to a value read on this thread. Must NOT declare
/// `preserves_flags`: Rust counts FPSR among the flags on aarch64.
#[cfg(target_arch = "aarch64")]
#[inline(always)]
pub(crate) fn write_fpsr(value: u64) {
    // SAFETY: the value comes from `read_fpsr` on this thread; FPSR holds
    // status flags only and is writable at EL0.
    unsafe {
        std::arch::asm!("msr fpsr, {v}", v = in(reg) value, options(nostack));
    }
}

#[cfg(target_arch = "x86_64")]
#[inline(always)]
fn read_mxcsr() -> u32 {
    let mut control = 0u32;
    // SAFETY: x86_64 provides SSE; STMXCSR writes exactly this live u32 slot.
    unsafe {
        std::arch::asm!("stmxcsr [{ptr}]", ptr = in(reg) &mut control,
            options(nostack, preserves_flags));
    }
    control
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bounds_and_adjacent_values() {
        for upper in [CORE_MAX, TW_INPUT_MAX, TW_STATE_MAX] {
            for bits in [0, 1, 1u64 << 63, upper.to_bits() - 1, upper.to_bits()] {
                let value = f64::from_bits(bits);
                assert_eq!(classify_nonnegative_bounded(value, upper), Ok(()));
                assert_eq!(value.to_bits(), bits);
            }
            assert_eq!(
                classify_nonnegative_bounded(f64::from_bits(upper.to_bits() + 1), upper),
                Err(DomainFault::AboveUpper)
            );
            assert_eq!(
                classify_nonnegative_bounded(f64::MAX, upper),
                Err(DomainFault::AboveUpper)
            );
        }
    }

    #[test]
    fn fault_precedence_and_first_band() {
        for bits in [
            0x7ff0_0000_0000_0000,
            0xfff0_0000_0000_0000,
            0x7ff0_0000_0000_0001,
            0xfff8_0000_0000_1234,
        ] {
            assert_eq!(
                classify_nonnegative_bounded(f64::from_bits(bits), CORE_MAX),
                Err(DomainFault::NonFinite)
            );
        }
        for value in [-1.0, -f64::MAX, f64::from_bits(0x8000_0000_0000_0001)] {
            assert_eq!(
                classify_nonnegative_bounded(value, CORE_MAX),
                Err(DomainFault::Negative)
            );
        }
        let mut core = [0.0; 21];
        assert_eq!(validate_core(&core), Ok(()));
        core[20] = f64::INFINITY;
        core[3] = -1.0;
        assert_eq!(validate_core(&core), Err((3, DomainFault::Negative)));
        core[3] = 0.0;
        assert_eq!(validate_core(&core), Err((20, DomainFault::NonFinite)));
        assert_ne!(RoundingEnvironment::Unknown, RoundingEnvironment::KnownRn);
    }

    #[cfg(target_arch = "x86_64")]
    struct Restore(u32);
    #[cfg(target_arch = "x86_64")]
    impl Drop for Restore {
        fn drop(&mut self) {
            set_mxcsr(self.0);
        }
    }
    #[cfg(target_arch = "x86_64")]
    fn set_mxcsr(control: u32) {
        // SAFETY: tests only restore a captured value or change its documented
        // rounding/FTZ/DAZ bits, leaving reserved bits and exception masks intact.
        unsafe {
            std::arch::asm!("ldmxcsr [{ptr}]", ptr = in(reg) &control,
                options(readonly, nostack, preserves_flags));
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[test]
    fn daz_does_not_hide_negative_subnormal() {
        let _restore = Restore(read_mxcsr());
        set_mxcsr((_restore.0 & !0x6000) | 0x8040);
        let value = std::hint::black_box(f64::from_bits(0x8000_0000_0000_0001));
        let naive_negative = value < 0.0;
        assert!(
            !naive_negative,
            "negative control must expose DAZ comparison masking"
        );
        assert_eq!(
            classify_nonnegative_bounded(value, CORE_MAX),
            Err(DomainFault::Negative)
        );
        assert!(
            !is_nonnegative_bounded(value, CORE_MAX),
            "D0 entry predicate must reject negative subnormal under DAZ"
        );
        assert!(
            is_nonnegative_bounded(f64::from_bits(0x8000_0000_0000_0000), CORE_MAX),
            "D0 entry predicate must accept -0.0 under DAZ"
        );
        for upper in [CORE_MAX, TW_INPUT_MAX, TW_STATE_MAX] {
            for bits in [
                0u64,
                1,
                0x0010_0000_0000_0000,
                1.0_f64.to_bits(),
                upper.to_bits() - 1,
                upper.to_bits(),
                upper.to_bits() + 1,
                f64::MAX.to_bits(),
                0x7ff0_0000_0000_0000,
                0x7ff0_0000_0000_0001,
                0x7ff8_0000_0000_1234,
                0x8000_0000_0000_0000,
                0x8000_0000_0000_0001,
                0x8010_0000_0000_0000,
                (-1.0_f64).to_bits(),
                0xfff0_0000_0000_0000,
                0xfff0_0000_0000_0001,
                0xfff8_0000_0000_5678,
            ] {
                let v = f64::from_bits(bits);
                assert_eq!(
                    is_nonnegative_bounded(v, upper),
                    classify_nonnegative_bounded(v, upper).is_ok(),
                    "bit-exact mismatch for bits={bits:#018x} upper={upper}"
                );
            }
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[test]
    fn modes_are_read_only_and_restore_on_unwind() {
        let saved = read_mxcsr();
        let _restore = Restore(saved);
        for mode in [0, 0x2000, 0x4000, 0x6000] {
            let control = (saved & !0x6000) | mode;
            set_mxcsr(control);
            let expected = if mode == 0 {
                RoundingEnvironment::KnownRn
            } else {
                RoundingEnvironment::NonRn
            };
            assert_eq!(read_rounding_environment(), expected);
            assert_eq!(read_mxcsr(), control);
        }
        set_mxcsr(saved);
        let caught = std::panic::catch_unwind(|| {
            let _restore = Restore(read_mxcsr());
            set_mxcsr((saved & !0x6000) | 0x6000);
            panic!("exercise restoration");
        });
        assert!(caught.is_err());
        assert_eq!(read_mxcsr(), saved);
    }

    /// FPCR RMode (bits 22-23) is read, never written: 0 is round-to-nearest.
    #[cfg(target_arch = "aarch64")]
    #[test]
    fn fpcr_rounding_modes_are_read_only() {
        fn fpcr() -> u64 {
            let value: u64;
            // SAFETY: reading FPCR is allowed at EL0 and has no side effects.
            unsafe {
                std::arch::asm!("mrs {v}, fpcr", v = out(reg) value,
                    options(nomem, nostack, preserves_flags));
            }
            value
        }
        fn set_fpcr(value: u64) {
            // SAFETY: a captured value, or that value with only RMode changed.
            unsafe {
                std::arch::asm!("msr fpcr, {v}", v = in(reg) value, options(nostack));
            }
        }
        let saved = fpcr();
        let mut seen = Vec::new();
        for mode in [0u64, 1, 2, 3] {
            let control = (saved & !(3 << 22)) | (mode << 22);
            set_fpcr(control);
            seen.push((mode, read_rounding_environment(), fpcr() == control));
        }
        set_fpcr(saved);
        for (mode, environment, unchanged) in seen {
            let expected = if mode == 0 {
                RoundingEnvironment::KnownRn
            } else {
                RoundingEnvironment::NonRn
            };
            assert_eq!(environment, expected, "RMode {mode}");
            assert!(
                unchanged,
                "reading the rounding mode must not change FPCR (RMode {mode})"
            );
        }
        assert_eq!(fpcr(), saved);
    }

    /// T1: the aarch64 qualification predicate. Qualified iff no bit of
    /// `0x02C0_9F07` is set; FZ never disqualifies.
    #[test]
    fn fpcr_qualification_predicate_truth_table() {
        const MASK: u64 = 0x02C0_9F07;
        const FZ: u64 = 1 << 24;
        assert!(is_fpcr_qualified(0), "all-zero FPCR qualifies");
        assert!(is_fpcr_qualified(FZ), "FZ alone qualifies");
        for bit in 0..64 {
            let word = 1u64 << bit;
            assert_eq!(
                is_fpcr_qualified(word),
                word & MASK == 0,
                "single bit {bit} (word {word:#x})"
            );
        }
        assert!(
            !is_fpcr_qualified(3 << 22),
            "RMode 3 (both bits) disqualifies"
        );
        for bit in (0..64).filter(|&b| MASK >> b & 1 == 1) {
            assert!(
                !is_fpcr_qualified(FZ | 1 << bit),
                "FZ does not qualify bit {bit}"
            );
        }
    }

    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    #[test]
    fn unsupported_target_is_unknown() {
        assert_eq!(read_rounding_environment(), RoundingEnvironment::Unknown);
    }
}
