//! Test-only control of the current thread's floating-point environment, the
//! same way on both fast-path targets: MXCSR on x86_64; FPCR and FPSR on
//! aarch64 (other targets have nothing to control: every value is empty).
//!
//! The named states carry the exact words the x86_64 tests used to write by
//! hand (`0x1f80`, `0x9fc0`, ...), and their aarch64 counterparts:
//!
//! | state                         | x86_64 MXCSR | aarch64 FPCR / FPSR |
//! |-------------------------------|--------------|---------------------|
//! | `DEFAULT`                     | `0x1f80`     | `0` / `0`           |
//! | `FLUSH`                       | `0x9fc0`     | FZ / `0`            |
//! | `UNQUALIFIED_FLUSH`           | `0x9f80`     | FZ + DN / `0`       |
//! | `UNQUALIFIED_NO_FLUSH`        | `0x1fc0`     | DN / `0`            |
//! | `.rounding(Down/Up/TowardZero)` | RC `01/10/11` | RMode `2/1/3`     |
//! | `.sticky_invalid()`           | IE `0x01`    | FPSR IOC `0x01`     |
//! | `.sticky_div_by_zero()`       | ZE `0x04`    | FPSR DZC `0x02`     |
//! | `.trap_enabled()`             | OM cleared (`0x1b80` from `DEFAULT`) | FPCR IOE (bit 8), macOS only |
//!
//! The environment is per thread and new threads inherit it on Linux but not
//! on macOS, so a test sets it in the thread that calls the product code.
//! `set` and `read` are never inlined: the compiler does not treat the
//! environment as an input of floating-point operations, so these calls keep
//! the three steps (set, call the product, read back) apart.

/// FPCR FZ (bit 24): flush subnormal results and inputs to zero.
#[cfg(target_arch = "aarch64")]
pub(crate) const FPCR_FZ: u64 = 1 << 24;
/// FPCR DN (bit 25): default NaN.
#[cfg(target_arch = "aarch64")]
pub(crate) const FPCR_DN: u64 = 1 << 25;
/// FPCR IOE (bit 8): invalid-operation trap enable.
#[cfg(target_arch = "aarch64")]
pub(crate) const FPCR_IOE: u64 = 1 << 8;

/// The floating-point environment of one thread.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct FpEnv {
    #[cfg(target_arch = "x86_64")]
    pub(crate) mxcsr: u32,
    #[cfg(target_arch = "aarch64")]
    pub(crate) fpcr: u64,
    #[cfg(target_arch = "aarch64")]
    pub(crate) fpsr: u64,
}

/// The three directed rounding modes.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum Rounding {
    Down,
    Up,
    TowardZero,
}

impl FpEnv {
    /// Round to nearest, no flushing, every exception masked, no flag set.
    pub(crate) const DEFAULT: Self = Self {
        #[cfg(target_arch = "x86_64")]
        mxcsr: 0x1f80,
        #[cfg(target_arch = "aarch64")]
        fpcr: 0,
        #[cfg(target_arch = "aarch64")]
        fpsr: 0,
    };

    /// `DEFAULT` with subnormals flushed (x86_64: FTZ and DAZ; aarch64: FZ).
    /// Qualifies for the fast path.
    pub(crate) const FLUSH: Self = Self {
        #[cfg(target_arch = "x86_64")]
        mxcsr: 0x9fc0,
        #[cfg(target_arch = "aarch64")]
        fpcr: FPCR_FZ,
        #[cfg(target_arch = "aarch64")]
        fpsr: 0,
    };

    /// Flushing but not qualified: x86_64 FTZ without DAZ; aarch64 FZ with DN.
    pub(crate) const UNQUALIFIED_FLUSH: Self = Self {
        #[cfg(target_arch = "x86_64")]
        mxcsr: 0x9f80,
        #[cfg(target_arch = "aarch64")]
        fpcr: FPCR_FZ | FPCR_DN,
        #[cfg(target_arch = "aarch64")]
        fpsr: 0,
    };

    /// Not flushing and not qualified: x86_64 DAZ without FTZ; aarch64 DN.
    pub(crate) const UNQUALIFIED_NO_FLUSH: Self = Self {
        #[cfg(target_arch = "x86_64")]
        mxcsr: 0x1fc0,
        #[cfg(target_arch = "aarch64")]
        fpcr: FPCR_DN,
        #[cfg(target_arch = "aarch64")]
        fpsr: 0,
    };

    /// The current thread's environment.
    #[inline(never)]
    pub(crate) fn read() -> Self {
        Self {
            #[cfg(target_arch = "x86_64")]
            mxcsr: super::read_mxcsr(),
            #[cfg(target_arch = "aarch64")]
            fpcr: super::read_fpcr(),
            #[cfg(target_arch = "aarch64")]
            fpsr: super::read_fpsr(),
        }
    }

    /// Make this the current thread's environment.
    #[inline(never)]
    pub(crate) fn set(self) {
        #[cfg(target_arch = "x86_64")]
        super::restore_mxcsr(self.mxcsr);
        #[cfg(target_arch = "aarch64")]
        {
            super::write_fpcr(self.fpcr);
            super::write_fpsr(self.fpsr);
        }
    }

    /// Capture the current environment; it is restored when the guard drops,
    /// also while unwinding.
    pub(crate) fn guard() -> EnvGuard {
        EnvGuard(Self::read())
    }

    /// This environment with a directed rounding mode.
    pub(crate) const fn rounding(self, mode: Rounding) -> Self {
        #[cfg(target_arch = "x86_64")]
        {
            let rc = match mode {
                Rounding::Down => 0x2000,
                Rounding::Up => 0x4000,
                Rounding::TowardZero => 0x6000,
            };
            Self {
                mxcsr: (self.mxcsr & !0x6000) | rc,
            }
        }
        #[cfg(target_arch = "aarch64")]
        {
            let rmode: u64 = match mode {
                Rounding::Up => 1,
                Rounding::Down => 2,
                Rounding::TowardZero => 3,
            };
            Self {
                fpcr: (self.fpcr & !(3 << 22)) | (rmode << 22),
                fpsr: self.fpsr,
            }
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            let _ = mode;
            self
        }
    }

    /// This environment with the cumulative invalid-operation flag already set.
    pub(crate) const fn sticky_invalid(self) -> Self {
        #[cfg(target_arch = "x86_64")]
        {
            Self {
                mxcsr: self.mxcsr | 0x01,
            }
        }
        #[cfg(target_arch = "aarch64")]
        {
            Self {
                fpcr: self.fpcr,
                fpsr: self.fpsr | 0x01,
            }
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            self
        }
    }

    /// This environment with the cumulative divide-by-zero flag already set.
    pub(crate) const fn sticky_div_by_zero(self) -> Self {
        #[cfg(target_arch = "x86_64")]
        {
            Self {
                mxcsr: self.mxcsr | 0x04,
            }
        }
        #[cfg(target_arch = "aarch64")]
        {
            Self {
                fpcr: self.fpcr,
                fpsr: self.fpsr | 0x02,
            }
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            self
        }
    }

    /// This environment with one exception trap enabled, where the target lets
    /// a test write it: x86_64 unmasks overflow (OM, bit 10); macOS aarch64
    /// enables the invalid-operation trap (IOE). Linux aarch64 ignores writes
    /// to the trap-enable bits, so there is none: `None`.
    pub(crate) const fn trap_enabled(self) -> Option<Self> {
        #[cfg(target_arch = "x86_64")]
        {
            Some(Self {
                mxcsr: self.mxcsr & !0x0400,
            })
        }
        #[cfg(all(target_arch = "aarch64", target_os = "macos"))]
        {
            Some(Self {
                fpcr: self.fpcr | FPCR_IOE,
                fpsr: self.fpsr,
            })
        }
        #[cfg(not(any(
            target_arch = "x86_64",
            all(target_arch = "aarch64", target_os = "macos")
        )))]
        {
            let _ = self;
            None
        }
    }

    /// An unqualified environment that gives a finite computation the same
    /// bits as this one: the checked-path reference of an A/B test. x86_64
    /// unmasks overflow (OM), which a computation without overflow never
    /// notices; aarch64 adds DN, which only changes NaN results.
    pub(crate) const fn checked_twin(self) -> Self {
        #[cfg(target_arch = "x86_64")]
        {
            Self {
                mxcsr: self.mxcsr & !0x0400,
            }
        }
        #[cfg(target_arch = "aarch64")]
        {
            Self {
                fpcr: self.fpcr | FPCR_DN,
                fpsr: self.fpsr,
            }
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            self
        }
    }

    /// The cumulative exception flags only (x86_64: MXCSR bits 0-5; aarch64:
    /// FPSR).
    pub(crate) const fn status(self) -> u64 {
        #[cfg(target_arch = "x86_64")]
        {
            (self.mxcsr & 0x3f) as u64
        }
        #[cfg(target_arch = "aarch64")]
        {
            self.fpsr
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            0
        }
    }

    /// The cumulative underflow flag (x86_64 UE `0x10`; aarch64 UFC `0x08`).
    pub(crate) const fn underflow_flag(self) -> bool {
        #[cfg(target_arch = "x86_64")]
        {
            self.mxcsr & 0x10 != 0
        }
        #[cfg(target_arch = "aarch64")]
        {
            self.fpsr & 0x08 != 0
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            false
        }
    }

    /// The cumulative inexact flag (x86_64 PE `0x20`; aarch64 IXC `0x10`).
    pub(crate) const fn inexact_flag(self) -> bool {
        #[cfg(target_arch = "x86_64")]
        {
            self.mxcsr & 0x20 != 0
        }
        #[cfg(target_arch = "aarch64")]
        {
            self.fpsr & 0x10 != 0
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            false
        }
    }

    /// The cumulative overflow flag (x86_64 OE `0x08`; aarch64 OFC `0x04`).
    pub(crate) const fn overflow_flag(self) -> bool {
        #[cfg(target_arch = "x86_64")]
        {
            self.mxcsr & 0x08 != 0
        }
        #[cfg(target_arch = "aarch64")]
        {
            self.fpsr & 0x04 != 0
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            false
        }
    }

    /// The cumulative invalid-operation flag (x86_64 IE `0x01`; aarch64 IOC
    /// `0x01`).
    pub(crate) const fn invalid_flag(self) -> bool {
        #[cfg(target_arch = "x86_64")]
        {
            self.mxcsr & 0x01 != 0
        }
        #[cfg(target_arch = "aarch64")]
        {
            self.fpsr & 0x01 != 0
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            false
        }
    }
}

/// Hex form for test messages: on x86_64 exactly the MXCSR word, so
/// `{env:#06x}` prints what the hand-written words printed.
impl std::fmt::LowerHex for FpEnv {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        #[cfg(target_arch = "x86_64")]
        {
            std::fmt::LowerHex::fmt(&self.mxcsr, f)
        }
        #[cfg(target_arch = "aarch64")]
        {
            write!(f, "fpcr={:#x},fpsr={:#x}", self.fpcr, self.fpsr)
        }
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        {
            f.write_str("none")
        }
    }
}

/// The batch and stream backends a fast-path test runs: scalar, plus the
/// SIMD backend on a CPU that has it (x86_64: AVX2 and FMA; aarch64: NEON).
pub(crate) fn fast_path_backends() -> &'static [bool] {
    #[cfg(target_arch = "x86_64")]
    if std::is_x86_feature_detected!("avx2") && std::is_x86_feature_detected!("fma") {
        return &[false, true];
    }
    #[cfg(target_arch = "aarch64")]
    if std::arch::is_aarch64_feature_detected!("neon") {
        return &[false, true];
    }
    &[false]
}

/// Whether this CPU can run the SIMD kernels that `--lib` tests call
/// directly: AVX2 and FMA on x86_64, NEON on aarch64. It asks the hardware,
/// not the dispatch switch (`crate::simd::use_*`), so a kernel test runs even
/// while the dispatch to that kernel is still off. When the feature is
/// missing and `REQUIRE_AVX2` (x86_64) or `REQUIRE_NEON` (aarch64) is set,
/// the test fails instead of being skipped silently.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(crate) fn require_simd_or_skip(ctx: &str) -> bool {
    #[cfg(target_arch = "x86_64")]
    let (available, variable, feature) = (
        std::is_x86_feature_detected!("avx2") && std::is_x86_feature_detected!("fma"),
        "REQUIRE_AVX2",
        "AVX2 and FMA",
    );
    #[cfg(target_arch = "aarch64")]
    let (available, variable, feature) = (
        std::arch::is_aarch64_feature_detected!("neon"),
        "REQUIRE_NEON",
        "NEON",
    );
    if available {
        return true;
    }
    assert!(
        std::env::var_os(variable).is_none(),
        "{ctx}: {variable} is set but this CPU has no {feature}"
    );
    eprintln!("{ctx}: this CPU has no {feature}; skipping");
    false
}

/// `numeric_guard::lanes_valid` on four lanes given as an array, lane 0
/// first, the same way on both SIMD targets.
///
/// # Safety
/// The CPU must have the SIMD kernel's features: AVX2 on x86_64, NEON on
/// aarch64 (`require_simd_or_skip` returned true).
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(crate) unsafe fn lanes_valid4(values: [f64; 4], nonnegative: bool, upper: f64) -> bool {
    #[cfg(target_arch = "x86_64")]
    {
        // SAFETY: the caller guarantees AVX2; the load reads the four
        // initialized lanes of `values`.
        unsafe {
            super::lanes_valid(
                std::arch::x86_64::_mm256_loadu_pd(values.as_ptr()),
                nonnegative,
                upper,
            )
        }
    }
    #[cfg(target_arch = "aarch64")]
    {
        use std::arch::aarch64::vld1q_f64;
        // SAFETY: the caller guarantees NEON; each load reads two initialized
        // lanes of `values` (0-1, then 2-3).
        unsafe {
            super::lanes_valid(
                vld1q_f64(values.as_ptr()),
                vld1q_f64(values[2..].as_ptr()),
                nonnegative,
                upper,
            )
        }
    }
}

/// Restores the captured environment when dropped.
pub(crate) struct EnvGuard(FpEnv);

impl Drop for EnvGuard {
    fn drop(&mut self) {
        self.0.set();
    }
}

/// The named states give, on x86_64, exactly the words the tests used to
/// write by hand, and qualify or not as before.
#[cfg(target_arch = "x86_64")]
#[test]
fn x86_words_match_the_former_hand_written_values() {
    use super::is_mxcsr_qualified;
    let words = [
        (FpEnv::DEFAULT, 0x1f80, true),
        (FpEnv::DEFAULT.sticky_invalid(), 0x1f81, true),
        (FpEnv::DEFAULT.sticky_div_by_zero(), 0x1f84, true),
        (FpEnv::FLUSH, 0x9fc0, true),
        (FpEnv::FLUSH.sticky_invalid(), 0x9fc1, true),
        (FpEnv::FLUSH.sticky_div_by_zero(), 0x9fc4, true),
        (FpEnv::DEFAULT.rounding(Rounding::TowardZero), 0x7f80, false),
        (FpEnv::DEFAULT.rounding(Rounding::Down), 0x3f80, false),
        (FpEnv::DEFAULT.rounding(Rounding::Up), 0x5f80, false),
        (FpEnv::UNQUALIFIED_FLUSH, 0x9f80, false),
        (FpEnv::UNQUALIFIED_NO_FLUSH, 0x1fc0, false),
    ];
    for (env, word, qualified) in words {
        assert_eq!(env.mxcsr, word, "{word:#06x}");
        assert_eq!(is_mxcsr_qualified(env.mxcsr), qualified, "{word:#06x}");
        assert_eq!(format!("{env:#06x}"), format!("{word:#06x}"));
    }
    let trap = FpEnv::DEFAULT.trap_enabled().map(|env| env.mxcsr);
    assert_eq!(trap, Some(0x1b80));
    assert!(!is_mxcsr_qualified(0x1b80));
    for saved in [0x1f80u32, 0x1fa0, 0x9fc0, 0x3f80, 0x7fbf] {
        let env = FpEnv { mxcsr: saved };
        assert_eq!(
            env.rounding(Rounding::TowardZero).mxcsr,
            (saved & !0x6000) | 0x6000
        );
    }
    assert!(FpEnv { mxcsr: 0x1f90 }.underflow_flag());
    assert!(!FpEnv { mxcsr: 0x1f8f }.underflow_flag());
    assert!(FpEnv { mxcsr: 0x1f81 }.invalid_flag());
    assert!(!FpEnv { mxcsr: 0x1f84 }.invalid_flag());
}

/// On aarch64 every named state is written and read back unchanged (FPCR and
/// FPSR), so a test that sets one really runs in it.
#[cfg(target_arch = "aarch64")]
#[test]
fn aarch64_states_read_back_as_written() {
    let _restore = FpEnv::guard();
    let states = [
        Some(FpEnv::DEFAULT),
        Some(FpEnv::DEFAULT.sticky_invalid()),
        Some(FpEnv::DEFAULT.sticky_div_by_zero()),
        Some(FpEnv::FLUSH),
        Some(FpEnv::UNQUALIFIED_FLUSH),
        Some(FpEnv::UNQUALIFIED_NO_FLUSH),
        Some(FpEnv::DEFAULT.rounding(Rounding::Up)),
        Some(FpEnv::DEFAULT.rounding(Rounding::Down)),
        Some(FpEnv::DEFAULT.rounding(Rounding::TowardZero)),
        FpEnv::DEFAULT.trap_enabled(),
    ];
    let mut seen = Vec::new();
    for env in states.into_iter().flatten() {
        env.set();
        seen.push((env, FpEnv::read()));
    }
    FpEnv::DEFAULT.set();
    assert_eq!(FpEnv::FLUSH.fpcr, FPCR_FZ);
    assert_eq!(FpEnv::UNQUALIFIED_FLUSH.fpcr, FPCR_FZ | FPCR_DN);
    assert_eq!(FpEnv::UNQUALIFIED_NO_FLUSH.fpcr, FPCR_DN);
    for (env, back) in seen {
        assert_eq!(back, env, "{env:#x} reads back as written");
    }
}
