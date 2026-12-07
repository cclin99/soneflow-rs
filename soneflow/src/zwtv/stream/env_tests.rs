//! The floating-point environment around the stream fast path (WP4a T3-T7b).
//!
//! Each test sets the environment in its own thread, right before the call
//! it is about, and restores it on exit (`FpEnv::guard`).
use super::*;
#[cfg(all(target_arch = "aarch64", target_os = "linux"))]
use crate::numeric_guard::test_env::FPCR_IOE;
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};
use std::hint::black_box;

/// A 1 kHz burst, then silence long enough for the high bands of the filter
/// bank to decay into the subnormal range.
fn burst_then_silence() -> Vec<f64> {
    (0..9_600)
        .map(|i| {
            let x = (i as f64 * std::f64::consts::TAU * 1000.0 / 48_000.0).sin() * 0.02;
            if i < 1_000 {
                x
            } else {
                0.0
            }
        })
        .collect()
}

/// What one stream run produced (per frame: index, `n` and `n_phon` bits,
/// flags, quality bits or 0 without quality records), and the counters and
/// environment it left.
struct StreamRun {
    frames: Vec<(u64, u64, u64, u32, u32)>,
    counts: test_stream_hooks::StreamTolCounts,
    env_after_pushes: FpEnv,
}

/// Create a stream and push `signal` in 480-sample chunks with `env` as the
/// environment of the creating and calling thread. `quality` selects
/// `push_with_quality` (round-to-nearest only); otherwise the plain `push`,
/// which computes in a directed rounding mode too.
#[inline(never)]
fn run_stream_in(env: FpEnv, simd: bool, signal: &[f64], quality: bool) -> StreamRun {
    let cap = ZwtvStream::max_frames_for_chunk(480);
    let mut out = vec![StreamFrame::default(); cap];
    let mut records = vec![FrameQualityV1::default(); cap];
    let mut frames = Vec::new();
    env.set();
    let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
    test_stream_hooks::reset();
    env.set();
    for chunk in signal.chunks(480) {
        let written = if quality {
            stream
                .push_with_quality(black_box(chunk), &mut out, &mut records)
                .expect("round-to-nearest push")
        } else {
            stream.push(black_box(chunk), &mut out)
        };
        frames.extend(out[..written].iter().enumerate().map(|(k, f)| {
            (
                f.t_frame_index,
                f.n.to_bits(),
                f.n_phon.to_bits(),
                f.flags.bits(),
                if quality { records[k].quality_bits } else { 0 },
            )
        }));
    }
    let env_after_pushes = FpEnv::read();
    let counts = test_stream_hooks::snapshot();
    FpEnv::DEFAULT.set();
    StreamRun {
        frames,
        counts,
        env_after_pushes,
    }
}

/// T3: a caller with FZ = 1 qualifies. The stream takes the speculative path
/// and gives the bits of the checked path in the same environment; FPCR and
/// FPSR are as the caller left them. The checked reference runs with DN
/// added: DN makes the environment unqualified and only changes NaN results,
/// which a finite signal does not produce.
#[cfg(target_arch = "aarch64")]
#[test]
fn flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly() {
    let _restore = FpEnv::guard();
    let signal = burst_then_silence();
    let checked_env = FpEnv::UNQUALIFIED_FLUSH; // FZ and DN
    for &simd in fast_path_backends() {
        let fast = run_stream_in(FpEnv::FLUSH, simd, &signal, true);
        let checked = run_stream_in(checked_env, simd, &signal, true);
        assert_eq!(
            checked.counts.spec_blocks, 0,
            "the reference runs checked, simd={simd}"
        );
        assert_eq!(
            checked.counts.env_fallbacks, 20,
            "the reference runs checked, simd={simd}"
        );
        assert_eq!(
            fast.env_after_pushes,
            FpEnv::FLUSH,
            "FPCR and FPSR restored, simd={simd}"
        );
        assert_eq!(checked.env_after_pushes, checked_env, "simd={simd}");
        assert_eq!(
            fast.frames, checked.frames,
            "frames bit for bit, simd={simd}"
        );
        assert_eq!(
            fast.counts.env_fallbacks, 0,
            "FZ = 1 qualifies: no environment fallback, simd={simd}"
        );
        assert_eq!(
            fast.counts.spec_blocks, 20,
            "one speculative block per push, simd={simd}"
        );
    }
}

/// T4: DN = 1 does not qualify: every push falls back to the checked path,
/// with the bits of the default environment, and DN is still 1 afterwards.
/// The default-environment reference takes the fast path, so this test is
/// also the evidence that, in the default environment (FZ = 0), the fast path
/// gives the bits of the checked path.
#[cfg(target_arch = "aarch64")]
#[test]
fn default_nan_caller_falls_back_with_unchanged_bits() {
    let _restore = FpEnv::guard();
    let signal = burst_then_silence();
    let dn = FpEnv::UNQUALIFIED_NO_FLUSH; // DN alone
    for &simd in fast_path_backends() {
        let reference = run_stream_in(FpEnv::DEFAULT, simd, &signal, true);
        let with_dn = run_stream_in(dn, simd, &signal, true);
        assert_eq!(
            with_dn.counts.env_fallbacks, 20,
            "DN = 1 falls back, simd={simd}"
        );
        assert_eq!(
            with_dn.counts.spec_blocks, 0,
            "DN = 1 never speculates, simd={simd}"
        );
        assert_eq!(
            with_dn.frames, reference.frames,
            "frames bit for bit, simd={simd}"
        );
        assert_eq!(
            with_dn.env_after_pushes, dn,
            "DN is still 1 after the calls, simd={simd}"
        );
        assert_eq!(
            reference.counts.env_fallbacks, 0,
            "the default environment qualifies: no environment fallback, simd={simd}"
        );
        assert_eq!(
            reference.counts.spec_blocks, 20,
            "one speculative block per push, simd={simd}"
        );
    }
}

/// T5: a directed rounding mode at the call, or at creation, sends every push
/// to the checked path; the caller's environment is restored.
#[test]
fn directed_rounding_at_call_or_creation_falls_back() {
    let _restore = FpEnv::guard();
    let signal: Vec<f64> = burst_then_silence()[..2_400].to_vec();
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
    for &simd in fast_path_backends() {
        for mode in [Rounding::Down, Rounding::Up, Rounding::TowardZero] {
            let directed = FpEnv::DEFAULT.rounding(mode);
            let called = run_stream_in(directed, simd, &signal, false);
            assert_eq!(called.counts.env_fallbacks, 5, "{mode:?} at the call");
            assert_eq!(called.counts.spec_blocks, 0, "{mode:?} at the call");
            assert_eq!(called.env_after_pushes, directed, "{mode:?} restored");

            directed.set();
            let mut created = ZwtvStream::with_backend(FieldType::Free, simd);
            test_stream_hooks::reset();
            FpEnv::DEFAULT.set();
            for chunk in signal.chunks(480) {
                created.push(black_box(chunk), &mut out);
            }
            let after = FpEnv::read();
            let counts = test_stream_hooks::snapshot();
            assert_eq!(counts.env_fallbacks, 5, "{mode:?} at creation");
            assert_eq!(counts.spec_blocks, 0, "{mode:?} at creation");
            assert_eq!(after, FpEnv::DEFAULT, "{mode:?} at creation");
        }
    }
}

/// T6 (x86_64, macOS aarch64): an enabled exception trap sends the call to
/// the checked path, with the bits of the default environment. The test only
/// sets the bit and uses a signal that cannot raise the exception.
#[cfg(any(target_arch = "x86_64", target_os = "macos"))]
#[test]
fn enabled_trap_falls_back() {
    let _restore = FpEnv::guard();
    let signal: Vec<f64> = burst_then_silence()[..2_400].to_vec();
    let trap = FpEnv::DEFAULT
        .trap_enabled()
        .expect("this target lets a test enable a trap");
    for &simd in fast_path_backends() {
        let reference = run_stream_in(FpEnv::DEFAULT, simd, &signal, false);
        let run = run_stream_in(trap, simd, &signal, false);
        assert_eq!(run.counts.env_fallbacks, 5, "trap {trap:#x}");
        assert_eq!(run.counts.spec_blocks, 0, "trap {trap:#x}");
        assert_eq!(run.env_after_pushes, trap, "trap {trap:#x} restored");
        assert_eq!(run.frames, reference.frames, "trap {trap:#x}: same bits");
    }
}

/// T6 (Linux aarch64): the trap-enable bits ignore writes, so no caller can
/// enable a trap; IOE reads back as 0.
#[cfg(all(target_arch = "aarch64", target_os = "linux"))]
#[test]
fn trap_enable_bit_is_not_writable() {
    let _restore = FpEnv::guard();
    let wanted = FpEnv {
        fpcr: FPCR_IOE,
        fpsr: 0,
    };
    wanted.set();
    let back = FpEnv::read();
    FpEnv::DEFAULT.set();
    assert_eq!(back.fpcr & FPCR_IOE, 0, "IOE must not be writable");
}

/// T7: a cold replay restores the block-entry environment before the checked
/// path's first floating-point operation. The record point in
/// `push_cold_replay_with_env_restore` reads the environment right after the
/// restore; its cumulative flags must be the caller's (block 0 starts with
/// them). Without the restore they would also hold the flags the speculative
/// block raised on the `f64::MAX` sample (overflow, inexact), and `push`
/// alone could not show it: its guard restores the caller's flags on return.
#[test]
fn cold_replay_starts_from_the_block_entry_flags() {
    let _restore = FpEnv::guard();
    let mut signal: Vec<f64> = burst_then_silence()[..480].to_vec();
    signal[100] = f64::MAX;
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
    for &simd in fast_path_backends() {
        for entry in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.sticky_invalid(),
            FpEnv::FLUSH,
        ] {
            FpEnv::DEFAULT.set();
            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
            test_stream_hooks::reset();
            let _ = test_stream_hooks::take_replay_envs();
            entry.set();
            stream.push(black_box(&signal), &mut out);
            let after = FpEnv::read();
            FpEnv::DEFAULT.set();
            let replay_flags: Vec<u64> = test_stream_hooks::take_replay_envs()
                .iter()
                .map(|env| env.status())
                .collect();
            let counts = test_stream_hooks::snapshot();
            let label = format!("entry {entry:#x}, simd={simd}");
            assert_eq!(after, entry, "push restores the caller ({label})");
            assert_eq!(
                replay_flags,
                vec![entry.status()],
                "one replay, starting from the block-entry flags ({label})"
            );
            assert_eq!(counts.spec_blocks, 1, "{label}");
            assert_eq!(counts.cold_replays, 1, "{label}");
            assert_eq!(stream.diagnostics().incident_count, 1, "{label}");
        }
    }
}

/// T7b: as T7, but the replay happens in the second block of one push, so it
/// must start from that block's entry flags, which differ from the first
/// block's: the caller's flags, plus the inexact flag the accepted first
/// block (an ordinary signal) left, without the overflow the second block's
/// speculation raised on the `f64::MAX` sample. Restoring the first block's
/// entry flags would lose the inexact flag; restoring nothing would keep the
/// overflow.
#[test]
fn cold_replay_in_a_later_block_starts_from_that_block_entry_flags() {
    let _restore = FpEnv::guard();
    let mut signal: Vec<f64> = burst_then_silence()[..960].to_vec();
    signal[580] = f64::MAX;
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(960)];
    for &simd in fast_path_backends() {
        for entry in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.sticky_invalid(),
            FpEnv::FLUSH,
        ] {
            let label = format!("entry {entry:#x}, simd={simd}");
            assert!(!entry.inexact_flag(), "premise ({label})");
            assert!(!entry.overflow_flag(), "premise ({label})");
            FpEnv::DEFAULT.set();
            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
            test_stream_hooks::reset();
            let _ = test_stream_hooks::take_replay_envs();
            entry.set();
            stream.push(black_box(&signal), &mut out);
            let after = FpEnv::read();
            FpEnv::DEFAULT.set();
            let replays = test_stream_hooks::take_replay_envs();
            let counts = test_stream_hooks::snapshot();
            assert_eq!(after, entry, "push restores the caller ({label})");
            assert_eq!(replays.len(), 1, "one replay ({label})");
            let start = replays[0];
            assert_eq!(
                start.status() & entry.status(),
                entry.status(),
                "the replay keeps the caller's flags ({label})"
            );
            assert!(
                start.inexact_flag(),
                "the replay keeps the first block's inexact flag ({label})"
            );
            assert!(
                !start.overflow_flag(),
                "the replay drops the speculative overflow flag ({label})"
            );
            assert_eq!(counts.spec_blocks, 2, "{label}");
            assert_eq!(counts.cold_replays, 1, "{label}");
            assert_eq!(stream.diagnostics().incident_count, 1, "{label}");
        }
    }
}
