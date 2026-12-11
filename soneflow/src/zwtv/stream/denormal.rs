//! Flush-to-zero / denormals-are-zero for the duration of a stream call, so
//! decaying filter states never hit the subnormal slow path on the audio
//! thread. The previous environment is restored on drop: MXCSR on x86_64,
//! FPCR and FPSR on aarch64.

#![cfg_attr(
    target_arch = "x86_64",
    expect(
        clippy::undocumented_unsafe_blocks,
        reason = "unsafe blocks from 0.1.0 without SAFETY comments; remove once documented"
    )
)]

#[cfg(target_arch = "x86_64")]
pub(super) struct DenormalGuard {
    saved: u32,
}

#[cfg(target_arch = "x86_64")]
impl DenormalGuard {
    /// FTZ (bit 15) | DAZ (bit 6).
    const FTZ_DAZ: u32 = 0x8040;

    pub(super) fn new() -> Self {
        #[allow(deprecated)]
        let saved = unsafe { std::arch::x86_64::_mm_getcsr() };
        #[allow(deprecated)]
        unsafe {
            std::arch::x86_64::_mm_setcsr(saved | Self::FTZ_DAZ)
        };
        Self { saved }
    }
}

#[cfg(target_arch = "x86_64")]
impl Drop for DenormalGuard {
    fn drop(&mut self) {
        #[allow(deprecated)]
        unsafe {
            std::arch::x86_64::_mm_setcsr(self.saved)
        };
    }
}

/// aarch64: FPCR FZ flushes subnormal results to zero and treats subnormal
/// inputs as zero, as FTZ and DAZ do together on x86_64. FPCR and FPSR (the
/// cumulative exception flags) are both restored on drop, as the whole MXCSR
/// is on x86_64.
#[cfg(target_arch = "aarch64")]
pub(super) struct DenormalGuard {
    fpcr: u64,
    fpsr: u64,
}

#[cfg(target_arch = "aarch64")]
impl DenormalGuard {
    /// FZ (bit 24).
    const FZ: u64 = 1 << 24;

    pub(super) fn new() -> Self {
        use crate::numeric_guard::{read_fpcr, read_fpsr, write_fpcr};
        let fpcr = read_fpcr();
        let fpsr = read_fpsr();
        write_fpcr(fpcr | Self::FZ);
        Self { fpcr, fpsr }
    }
}

#[cfg(target_arch = "aarch64")]
impl Drop for DenormalGuard {
    fn drop(&mut self) {
        crate::numeric_guard::write_fpcr(self.fpcr);
        crate::numeric_guard::write_fpsr(self.fpsr);
    }
}

#[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
pub(super) struct DenormalGuard;

#[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
impl DenormalGuard {
    pub(super) fn new() -> Self {
        Self
    }
}

#[cfg(all(test, target_arch = "aarch64"))]
mod tests {
    use super::DenormalGuard;
    use std::hint::black_box;

    const FZ: u64 = 1 << 24;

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
        // SAFETY: a captured value, or that value with only FZ changed.
        unsafe { std::arch::asm!("msr fpcr, {v}", v = in(reg) value, options(nostack)) };
    }
    fn fpsr() -> u64 {
        let value: u64;
        // SAFETY: reading FPSR is allowed at EL0 and has no side effects.
        unsafe {
            std::arch::asm!("mrs {v}, fpsr", v = out(reg) value,
                options(nomem, nostack, preserves_flags));
        }
        value
    }
    fn set_fpsr(value: u64) {
        // SAFETY: a captured value or cumulative flag bits; no control state.
        unsafe { std::arch::asm!("msr fpsr, {v}", v = in(reg) value, options(nostack)) };
    }

    /// While the guard lives FZ is 1, so a subnormal result is flushed to zero;
    /// on drop FPCR and FPSR are the values from before the guard, with FZ off
    /// or on at entry and the flags the guarded work raised cleared again.
    #[test]
    fn guard_sets_fz_and_restores_fpcr_and_fpsr() {
        let (saved_control, saved_status) = (fpcr(), fpsr());
        let mut seen = Vec::new();
        for entry_fz in [0, FZ] {
            let control = (saved_control & !FZ) | entry_fz;
            set_fpcr(control);
            set_fpsr(0);
            let inside = {
                let _guard = DenormalGuard::new();
                let fz = fpcr() & FZ;
                // 2^-1022 / 2^20 is subnormal: zero under FZ. The compiler does
                // not order FP arithmetic after an FPCR write, so the quotient
                // goes through `black_box` here, while the guard still lives;
                // otherwise the division may run after the guard is dropped.
                let tiny = black_box(black_box(f64::MIN_POSITIVE) / black_box(1048576.0));
                (fz, tiny.to_bits())
            };
            seen.push((entry_fz, control, inside, fpcr(), fpsr()));
        }
        set_fpcr(saved_control);
        set_fpsr(saved_status);
        for (entry_fz, control, (fz, tiny), after_control, after_status) in seen {
            assert_eq!(
                fz, FZ,
                "FZ is set inside the guard (entry FZ {entry_fz:#x})"
            );
            assert_eq!(tiny, 0, "a subnormal result is flushed inside the guard");
            assert_eq!(
                after_control, control,
                "FPCR is restored (entry FZ {entry_fz:#x})"
            );
            assert_eq!(after_status, 0, "FPSR is restored (entry FZ {entry_fz:#x})");
        }
    }
}
