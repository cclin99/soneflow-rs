//! The floating-point environment contract of the public API.
//!
//! - Batch calls and the stream calls with quality records reject a rounding
//!   mode other than round-to-nearest with the existing errors; the stream
//!   errors say whether the stream was created or called in the wrong mode.
//! - The plain `push` and `flush` compute in every rounding mode.
//! - On aarch64, `push` and `flush` leave the caller's FPCR and FPSR as they
//!   found them (x86_64: `stream_contract.rs::push_and_flush_restore_mxcsr`).
//!
//! Every test sets the environment inside its own thread and restores it on
//! exit, also while unwinding: the environment is per thread, and new threads
//! inherit it on Linux but not on macOS, so nothing here relies on inheritance.

#[allow(dead_code)]
mod common;

use soneflow::{
    loudness_zwst, loudness_zwtv, FieldType, FrameQualityV1, NlInit, NumericFaultReason,
    NumericFaultStage, SoneflowError, StreamFrame, StreamUsageError, ZwtvProcessor, ZwtvStream,
};

const FS: f64 = 48_000.0;

/// `set_force_scalar` is process-global and the tests here run in parallel:
/// each holds this lock, so the one that forces the scalar backend cannot
/// change the backend of another.
static FORCE_SCALAR_LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());

fn force_scalar_lock() -> std::sync::MutexGuard<'static, ()> {
    FORCE_SCALAR_LOCK
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

/// Forces the scalar backend until dropped, then restores `false`, also
/// while unwinding.
#[cfg(target_arch = "aarch64")]
struct ForceScalar;

#[cfg(target_arch = "aarch64")]
impl ForceScalar {
    fn on() -> Self {
        soneflow::simd::set_force_scalar(true);
        ForceScalar
    }
}

#[cfg(target_arch = "aarch64")]
impl Drop for ForceScalar {
    fn drop(&mut self) {
        soneflow::simd::set_force_scalar(false);
    }
}

/// Rounding modes by the target's own encoding; 0 is round-to-nearest on
/// both targets, 1 to 3 are the three directed modes.
const DIRECTED_MODES: [u64; 3] = [1, 2, 3];

#[cfg(target_arch = "aarch64")]
mod fpenv {
    /// FPCR RMode, bits 22-23.
    const RMODE_SHIFT: u32 = 22;
    /// FPCR FZ, bit 24.
    pub const FZ: u64 = 1 << 24;

    pub fn fpcr() -> u64 {
        let value: u64;
        // SAFETY: reading FPCR is allowed at EL0 and has no side effects.
        unsafe {
            std::arch::asm!("mrs {v}, fpcr", v = out(reg) value,
                options(nomem, nostack, preserves_flags));
        }
        value
    }

    pub fn set_fpcr(value: u64) {
        // SAFETY: the tests write back a captured value, or that value with
        // only its RMode or FZ bits changed.
        unsafe {
            std::arch::asm!("msr fpcr, {v}", v = in(reg) value, options(nostack));
        }
    }

    pub fn fpsr() -> u64 {
        let value: u64;
        // SAFETY: reading FPSR is allowed at EL0 and has no side effects.
        unsafe {
            std::arch::asm!("mrs {v}, fpsr", v = out(reg) value,
                options(nomem, nostack, preserves_flags));
        }
        value
    }

    pub fn set_fpsr(value: u64) {
        // SAFETY: the tests write a captured value or cumulative exception
        // flag bits; writing FPSR changes no control state.
        unsafe {
            std::arch::asm!("msr fpsr, {v}", v = in(reg) value, options(nostack));
        }
    }

    pub fn set_rounding(mode: u64) {
        set_fpcr((fpcr() & !(3 << RMODE_SHIFT)) | (mode << RMODE_SHIFT));
    }

    /// The captured FPCR and FPSR, restored when dropped, also while unwinding.
    pub struct Restore(pub u64, pub u64);

    impl Restore {
        pub fn capture() -> Self {
            Self(fpcr(), fpsr())
        }
    }

    impl Drop for Restore {
        fn drop(&mut self) {
            set_fpcr(self.0);
            set_fpsr(self.1);
        }
    }
}

#[cfg(target_arch = "x86_64")]
mod fpenv {
    /// MXCSR rounding control, bits 13-14.
    const RC_SHIFT: u32 = 13;

    fn mxcsr() -> u32 {
        let mut value = 0u32;
        // SAFETY: x86_64 provides SSE; STMXCSR writes exactly this u32 slot.
        unsafe {
            std::arch::asm!("stmxcsr [{p}]", p = in(reg) &mut value,
                options(nostack, preserves_flags));
        }
        value
    }

    fn set_mxcsr(value: u32) {
        // SAFETY: the tests write back a captured word, or that word with only
        // its rounding-control bits changed.
        unsafe {
            std::arch::asm!("ldmxcsr [{p}]", p = in(reg) &value, options(nostack));
        }
    }

    pub fn set_rounding(mode: u64) {
        set_mxcsr((mxcsr() & !(3 << RC_SHIFT)) | ((mode as u32) << RC_SHIFT));
    }

    /// Restores MXCSR when dropped, also while unwinding.
    pub struct Restore(u32);

    impl Restore {
        pub fn capture() -> Self {
            Self(mxcsr())
        }
    }

    impl Drop for Restore {
        fn drop(&mut self) {
            set_mxcsr(self.0);
        }
    }
}

/// The batch calls return `UnsupportedRounding` in each directed mode and
/// compute in round-to-nearest.
#[test]
fn batch_calls_reject_every_directed_rounding_mode() {
    let _lock = force_scalar_lock();
    let signal = common::synth_signal();
    let expected = SoneflowError::InternalNumericFault {
        stage: NumericFaultStage::Environment,
        reason: NumericFaultReason::UnsupportedRounding,
        index: 0,
        band: None,
    };
    let _restore = fpenv::Restore::capture();
    for mode in DIRECTED_MODES {
        fpenv::set_rounding(mode);
        let zwtv = loudness_zwtv(&signal, FS, FieldType::Free).err();
        let zwst = loudness_zwst(&signal, FS, FieldType::Free).err();
        let processor = ZwtvProcessor::new()
            .process_with(&signal, FS, FieldType::Diffuse, NlInit::MosqitoTail)
            .err();
        fpenv::set_rounding(0);
        assert_eq!(zwtv.as_ref(), Some(&expected), "loudness_zwtv, mode {mode}");
        assert_eq!(zwst.as_ref(), Some(&expected), "loudness_zwst, mode {mode}");
        assert_eq!(
            processor.as_ref(),
            Some(&expected),
            "process_with, mode {mode}"
        );
    }
    assert_eq!(expected.code(), 5);
    let zwtv = loudness_zwtv(&signal, FS, FieldType::Free).expect("round-to-nearest computes");
    assert!(zwtv.n.iter().all(|n| n.is_finite()) && zwtv.n.iter().any(|&n| n > 0.0));
    let zwst = loudness_zwst(&signal, FS, FieldType::Free).expect("round-to-nearest computes");
    assert!(zwst.n.is_finite() && zwst.n > 0.0);
}

/// `push_with_quality` and `flush_with_quality` return
/// `UnsupportedRoundingMode`, with `creation` naming the environment that was
/// wrong: the one the stream was created in is checked first. A rejected call
/// changes nothing, so the same stream then works in round-to-nearest.
#[test]
fn quality_stream_calls_name_the_wrong_environment() {
    let _lock = force_scalar_lock();
    let chunk: Vec<f64> = (0..480).map(|i| 0.02 * (i as f64 * 0.13).sin()).collect();
    let cap = ZwtvStream::max_frames_for_chunk(chunk.len());
    let mut out = vec![StreamFrame::default(); cap];
    let mut quality = vec![FrameQualityV1::default(); cap];
    let called_wrong = StreamUsageError::UnsupportedRoundingMode { creation: false };
    let created_wrong = StreamUsageError::UnsupportedRoundingMode { creation: true };
    let _restore = fpenv::Restore::capture();
    for mode in DIRECTED_MODES {
        // Created in round-to-nearest, called in a directed mode.
        fpenv::set_rounding(0);
        let mut stream = ZwtvStream::new(FieldType::Free);
        fpenv::set_rounding(mode);
        let push = stream.push_with_quality(&chunk, &mut out, &mut quality);
        let flush = stream.flush_with_quality(&mut out, &mut quality);
        fpenv::set_rounding(0);
        assert_eq!(push, Err(called_wrong), "push, called in mode {mode}");
        assert_eq!(flush, Err(called_wrong), "flush, called in mode {mode}");
        assert_eq!(stream.diagnostics().incident_count, 0);
        let mut fresh = ZwtvStream::new(FieldType::Free);
        let mut fresh_out = vec![StreamFrame::default(); cap];
        let mut fresh_quality = vec![FrameQualityV1::default(); cap];
        let want = fresh
            .push_with_quality(&chunk, &mut fresh_out, &mut fresh_quality)
            .unwrap();
        let got = stream
            .push_with_quality(&chunk, &mut out, &mut quality)
            .unwrap();
        assert_eq!(got, want, "a rejected call changes nothing (mode {mode})");
        assert_eq!(out[..got], fresh_out[..want], "mode {mode}");
        assert!(stream.flush_with_quality(&mut out, &mut quality).is_ok());

        // Created in a directed mode: rejected whatever the calling mode.
        fpenv::set_rounding(mode);
        let mut stream = ZwtvStream::new(FieldType::Free);
        let both_wrong = stream.push_with_quality(&chunk, &mut out, &mut quality);
        fpenv::set_rounding(0);
        let created = stream.push_with_quality(&chunk, &mut out, &mut quality);
        let created_flush = stream.flush_with_quality(&mut out, &mut quality);
        assert_eq!(both_wrong, Err(created_wrong), "push, both in mode {mode}");
        assert_eq!(created, Err(created_wrong), "push, created in mode {mode}");
        assert_eq!(
            created_flush,
            Err(created_wrong),
            "flush, created in mode {mode}"
        );
    }
}

/// The plain `push` and `flush` return no error in any rounding mode: they
/// compute, whether the stream was created in round-to-nearest or not.
#[test]
fn plain_push_and_flush_compute_in_every_rounding_mode() {
    let _lock = force_scalar_lock();
    let signal: Vec<f64> = (0..9_600)
        .map(|i| 0.02 * (2.0 * std::f64::consts::PI * 1000.0 * i as f64 / FS).sin())
        .collect();
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
    let _restore = fpenv::Restore::capture();
    for mode in [0, 1, 2, 3] {
        for created_in_mode in [false, true] {
            fpenv::set_rounding(if created_in_mode { mode } else { 0 });
            let mut stream = ZwtvStream::new(FieldType::Free);
            fpenv::set_rounding(mode);
            let mut frames = Vec::new();
            for chunk in signal.chunks(480) {
                let written = stream.push(chunk, &mut out);
                frames.extend_from_slice(&out[..written]);
            }
            let written = stream.flush(&mut out);
            frames.extend_from_slice(&out[..written]);
            fpenv::set_rounding(0);
            let label = format!("mode {mode}, created in it: {created_in_mode}");
            assert_eq!(
                frames.len(),
                soneflow::zwtv_out_frames(signal.len()),
                "{label}"
            );
            assert!(frames.iter().all(|f| f.n.is_finite()), "{label}");
            assert!(frames.iter().any(|f| f.n > 0.0), "{label}");
        }
    }
}

/// `push` and `flush` restore FPCR and FPSR bit for bit: with FZ off and on at
/// entry, and with no cumulative exception flag and all of them set. Both
/// backends: the scalar one (forced) and NEON.
#[cfg(target_arch = "aarch64")]
#[test]
fn push_and_flush_restore_fpcr_and_fpsr() {
    let _lock = force_scalar_lock();
    {
        let _scalar = ForceScalar::on();
        assert!(!soneflow::simd::use_neon());
        check_push_and_flush_restore_fpcr_and_fpsr("scalar");
    }
    if common::require_neon_or_skip("push_and_flush_restore_fpcr_and_fpsr neon") {
        assert!(soneflow::simd::use_neon(), "the stream must run on NEON");
        check_push_and_flush_restore_fpcr_and_fpsr("neon");
    }
}

/// The FPCR and FPSR check of `push_and_flush_restore_fpcr_and_fpsr` on the
/// backend that `ZwtvStream::new` picks now.
#[cfg(target_arch = "aarch64")]
fn check_push_and_flush_restore_fpcr_and_fpsr(backend: &str) {
    use fpenv::{fpcr, fpsr, set_fpcr, set_fpsr, FZ};
    /// IOC, DZC, OFC, UFC, IXC and IDC.
    const ALL_CUMULATIVE_FLAGS: u64 = 0x9f;

    let signal = vec![0.001; 4800];
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(signal.len())];
    let restore = fpenv::Restore::capture();
    assert_eq!(
        (restore.0 >> 22) & 3,
        0,
        "the test thread starts in round-to-nearest"
    );
    for fz in [0, FZ] {
        for status in [0, ALL_CUMULATIVE_FLAGS] {
            let control = (restore.0 & !FZ) | fz;
            set_fpcr(control);
            // Construct first: `new` does ordinary FP work that may set
            // cumulative flags, and the promise is about `push` and `flush`.
            let mut stream = ZwtvStream::new(FieldType::Free);
            set_fpsr(status);
            let before = (fpcr(), fpsr());
            stream.push(&signal, &mut out);
            let after_push = (fpcr(), fpsr());
            set_fpsr(status);
            stream.flush(&mut out);
            let after_flush = (fpcr(), fpsr());
            set_fpcr(restore.0);
            set_fpsr(restore.1);
            assert_eq!(
                before,
                (control, status),
                "the entry state was set ({backend})"
            );
            assert_eq!(
                after_push, before,
                "push must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
            );
            assert_eq!(
                after_flush, before,
                "flush must restore FPCR and FPSR ({backend}, fz={fz:#x}, fpsr={status:#x})"
            );
        }
    }
}
