//! WP3 stage B, crate-internal tests of the stream sharpness: T6 (qualified
//! and checked environments, cold replay, check order), T7 (sharpness does
//! not change loudness, with faults), T7b (the 240 values are computed only
//! for sharpness calls) and T9 (extreme inputs and the premises of the
//! overflow bound). Also WP4b E1.3 for the stream's specific loudness (SIMD
//! against scalar backend), read from the T9 recorder.
//!
//! The checked-path reference environment is `FpEnv::DEFAULT.checked_twin()`.
//! On x86_64 it unmasks the overflow exception, so nothing that overflows (an
//! `f64::MAX` sample, a finite out-of-domain injection) runs under it.
use super::*;
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};
use crate::numeric_guard::CORE_MAX;
use std::f64::consts::{PI, SQRT_2};
use std::hint::black_box;
use stream_hooks::StreamHookEvent;
use test_stream_hooks::{SharpnessRecord, StreamTolCounts};

mod controls;

const FS: f64 = 48_000.0;
const SENTINEL: f64 = f64::from_bits(0x7ff8_dead_beef_0001);
/// The sample that gets `f64::MAX` or `NaN` in T6: inside the ninth
/// 480-sample call, `[3_840, 4_320)`.
const BAD_AT: usize = 4_000;

pub(super) fn sine(freq: f64, db: f64, len: usize) -> Vec<f64> {
    let peak = 2e-5 * 10f64.powf(db / 20.0) * SQRT_2;
    (0..len)
        .map(|i| peak * (2.0 * PI * freq * i as f64 / FS).sin())
        .collect()
}

/// 1 kHz, 60 dB, 0.2 s.
pub(super) fn tone() -> Vec<f64> {
    sine(1_000.0, 60.0, 9_600)
}

/// Deterministic white noise (xorshift64), uniform, `db` dB SPL RMS.
pub(super) fn white_noise(db: f64, len: usize) -> Vec<f64> {
    let amplitude = 2e-5 * 10f64.powf(db / 20.0) * 3f64.sqrt();
    let mut state = 0x9e37_79b9_7f4a_7c15_u64;
    (0..len)
        .map(|_| {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            let unit = (state >> 11) as f64 / (1u64 << 53) as f64;
            amplitude * (2.0 * unit - 1.0)
        })
        .collect()
}

/// The five signals of the T6 integration test (`tests/stream_sharpness.rs`):
/// `common::synth_signal()` written out, two 60 dB sines, a 70 dB tone burst,
/// and silence followed by a sine.
pub(super) fn t6_signals() -> Vec<(&'static str, Vec<f64>)> {
    let synth = (0..48_000)
        .map(|i| {
            let t = i as f64 / FS;
            0.25 * (2.0 * PI * 440.0 * t).sin()
                + 0.10 * (2.0 * PI * 1_760.0 * t).sin()
                + 0.04 * (2.0 * PI * 6_400.0 * t).sin()
        })
        .collect();
    let burst_tone = sine(1_000.0, 70.0, 480);
    let burst = (0..24_000)
        .map(|i| {
            if (9_600..10_080).contains(&i) {
                burst_tone[i - 9_600]
            } else {
                0.0
            }
        })
        .collect();
    let mut silence_then_sine = vec![0.0; 14_400];
    silence_then_sine.extend(sine(1_000.0, 60.0, 19_200));
    vec![
        ("synthetic", synth),
        ("sine 1 kHz 60 dB", sine(1_000.0, 60.0, 24_000)),
        ("sine 8 kHz 60 dB", sine(8_000.0, 60.0, 24_000)),
        ("tone burst 1 kHz 70 dB 10 ms", burst),
        ("silence then sine", silence_then_sine),
    ]
}

/// Index, `n` and `n_phon` bits, flags and the reserved word of a frame.
type FrameBits = (u64, u64, u64, u32, u32);

fn frame_bits(frame: &StreamFrame) -> FrameBits {
    (
        frame.t_frame_index,
        frame.n.to_bits(),
        frame.n_phon.to_bits(),
        frame.flags.bits(),
        frame._reserved,
    )
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Api {
    Legacy,
    Quality,
    Sharpness,
}

/// What one stream wrote: frames, quality records (not for `Legacy`),
/// sharpness bits (`Sharpness` only), frames per public call (flush last)
/// and the diagnostic snapshot at the end.
#[derive(Clone, Debug, Default, PartialEq)]
struct Run {
    frames: Vec<FrameBits>,
    quality: Vec<FrameQualityV1>,
    s: Vec<u64>,
    calls: Vec<usize>,
    diag: Option<DiagnosticSnapshotV1>,
}

impl Run {
    fn n(&self, i: usize) -> f64 {
        f64::from_bits(self.frames[i].1)
    }

    /// Frames written by the first `calls` public calls.
    fn prefix(&self, calls: usize) -> usize {
        self.calls[..calls].iter().sum()
    }

    fn collect(&mut self, api: Api, written: usize, b: &Buffers) {
        self.calls.push(written);
        self.frames.extend(b.out[..written].iter().map(frame_bits));
        if api != Api::Legacy {
            self.quality.extend_from_slice(&b.quality[..written]);
        }
        if api == Api::Sharpness {
            self.s.extend(b.s[..written].iter().map(|v| v.to_bits()));
        }
    }

    fn count(&self, bits_set: u32, bits_clear: u32) -> usize {
        self.quality
            .iter()
            .filter(|q| q.quality_bits & bits_set != 0 && q.quality_bits & bits_clear == 0)
            .count()
    }
}

/// The three caller buffers of one call.
struct Buffers {
    out: Vec<StreamFrame>,
    quality: Vec<FrameQualityV1>,
    s: Vec<f64>,
}

fn sentinel_frame() -> StreamFrame {
    StreamFrame {
        t_frame_index: u64::MAX,
        n: SENTINEL,
        n_phon: SENTINEL,
        flags: FrameFlags::default(),
        _reserved: 0xdead_beef,
    }
}

fn sentinel_quality() -> FrameQualityV1 {
    FrameQualityV1 {
        version: 0xdead_beef,
        quality_bits: u32::MAX,
        t_frame_index: u64::MAX,
        session_id: u64::MAX,
        recovery_generation: u64::MAX,
        first_affected_internal: u64::MAX,
        through_internal: u64::MAX,
        stage_mask: u32::MAX,
        reason_mask: u32::MAX,
    }
}

impl Buffers {
    /// Buffers of these lengths, filled with sentinels.
    fn new((out, quality, s): (usize, usize, usize)) -> Self {
        Self {
            out: vec![sentinel_frame(); out],
            quality: vec![sentinel_quality(); quality],
            s: vec![SENTINEL; s],
        }
    }

    fn untouched(&self) -> bool {
        self.out
            .iter()
            .all(|f| frame_bits(f) == frame_bits(&sentinel_frame()))
            && self.quality.iter().all(|q| *q == sentinel_quality())
            && self.s.iter().all(|v| v.to_bits() == SENTINEL.to_bits())
    }

    fn push(&mut self, stream: &mut ZwtvStream, chunk: &[f64], api: Api) -> usize {
        match api {
            Api::Legacy => stream.push(black_box(chunk), &mut self.out),
            Api::Quality => stream
                .push_with_quality(black_box(chunk), &mut self.out, &mut self.quality)
                .unwrap(),
            Api::Sharpness => stream
                .push_with_sharpness_din(
                    black_box(chunk),
                    &mut self.out,
                    &mut self.quality,
                    &mut self.s,
                )
                .unwrap(),
        }
    }

    fn flush(&mut self, stream: &mut ZwtvStream, api: Api) -> usize {
        match api {
            Api::Legacy => stream.flush(&mut self.out),
            Api::Quality => stream
                .flush_with_quality(&mut self.out, &mut self.quality)
                .unwrap(),
            Api::Sharpness => stream
                .flush_with_sharpness_din(&mut self.out, &mut self.quality, &mut self.s)
                .unwrap(),
        }
    }
}

/// Push `signal` in `chunk`-sample chunks through `api` into `run`.
fn push_all(stream: &mut ZwtvStream, signal: &[f64], chunk: usize, api: Api, run: &mut Run) {
    let cap = ZwtvStream::max_frames_for_chunk(chunk);
    let mut buffers = Buffers::new((cap, cap, cap));
    for part in signal.chunks(chunk) {
        let written = buffers.push(stream, part, api);
        run.collect(api, written, &buffers);
    }
}

/// Flush through `api` into `run` and take the diagnostic snapshot.
fn flush_into(stream: &mut ZwtvStream, api: Api, run: &mut Run) {
    let mut buffers = Buffers::new((2, 2, 2));
    let written = buffers.flush(stream, api);
    run.collect(api, written, &buffers);
    run.diag = Some(stream.diagnostics());
}

fn run_api(stream: &mut ZwtvStream, signal: &[f64], chunk: usize, api: Api) -> Run {
    let mut run = Run::default();
    push_all(stream, signal, chunk, api, &mut run);
    flush_into(stream, api, &mut run);
    run
}

/// A new stream created and run with `env` as the thread's environment (as
/// `env_tests::run_stream_in`), and the path counters of the run. The
/// sharpness log is reset after creation.
fn run_in(
    env: FpEnv,
    simd: bool,
    signal: &[f64],
    chunk: usize,
    api: Api,
) -> (Run, StreamTolCounts) {
    env.set();
    let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
    test_stream_hooks::reset();
    test_stream_hooks::reset_sharpness();
    env.set();
    let run = run_api(&mut stream, signal, chunk, api);
    let counts = test_stream_hooks::snapshot();
    FpEnv::DEFAULT.set();
    (run, counts)
}

/// As `run_in`, with `events` installed as the hook schedule.
fn run_scheduled(
    env: FpEnv,
    simd: bool,
    signal: &[f64],
    events: &[StreamHookEvent],
    api: Api,
) -> Run {
    stream_hooks::install_schedule(events.to_vec());
    let (run, _) = run_in(env, simd, signal, 480, api);
    let writes = stream_hooks::executed_writes();
    stream_hooks::clear_schedule();
    assert_eq!(writes, events.len(), "scheduled writes for {api:?}");
    run
}

/// Frames, quality records, sharpness and frames per call, bit for bit.
fn assert_same_output(a: &Run, b: &Run, label: &str) {
    assert_eq!(a.calls, b.calls, "{label}: frames per call");
    assert_eq!(a.frames, b.frames, "{label}: frames");
    assert_eq!(a.quality, b.quality, "{label}: quality records");
    assert_eq!(a.s, b.s, "{label}: sharpness bits");
}

/// The loudness side of a sharpness run against a `push_with_quality` run:
/// frames, quality records, frames per call and the diagnostic snapshot.
fn assert_same_loudness(sharp: &Run, quality: &Run, label: &str) {
    assert_eq!(sharp.calls, quality.calls, "{label}: frames per call");
    assert_eq!(sharp.frames, quality.frames, "{label}: frames");
    assert_eq!(sharp.quality, quality.quality, "{label}: quality records");
    assert_eq!(sharp.diag, quality.diag, "{label}: diagnostic snapshot");
}

/// One value per frame; a fault-fallback frame or `n < 0.1` gives +0.0
/// (bits 0); any other frame a finite positive value.
fn assert_sharpness_rules(run: &Run, label: &str) {
    assert_eq!(run.s.len(), run.frames.len(), "{label}");
    for (i, &bits) in run.s.iter().enumerate() {
        let (n, s) = (run.n(i), f64::from_bits(bits));
        let fallback = run.quality[i].quality_bits & diagnostics::FAULT_FALLBACK != 0;
        if fallback || n < 0.1 {
            assert_eq!(
                bits, 0,
                "{label} frame {i}: n = {n:e}, fallback = {fallback}, S = {s:e}"
            );
        } else {
            assert!(
                s.is_finite() && s > 0.0,
                "{label} frame {i}: n = {n:e}, S = {s:e}"
            );
        }
    }
    assert!(
        run.s.iter().any(|&bits| f64::from_bits(bits) > 0.0),
        "{label}: no positive sharpness at all"
    );
}

// ---------------------------------------------------------------- T6

/// T6: the qualified environment (speculative path) and its checked twin
/// (every call on the checked path) write the same frames, quality records
/// and sharpness, bit for bit.
#[test]
fn t6_qualified_and_checked_environments_write_the_same_bits() {
    let _restore = FpEnv::guard();
    let signal = tone();
    for &simd in fast_path_backends() {
        let label = format!("simd={simd}");
        let (fast, fast_counts) = run_in(FpEnv::DEFAULT, simd, &signal, 480, Api::Sharpness);
        let (checked, checked_counts) = run_in(
            FpEnv::DEFAULT.checked_twin(),
            simd,
            &signal,
            480,
            Api::Sharpness,
        );
        assert!(fast_counts.spec_blocks > 0, "{label}: {fast_counts:?}");
        assert_eq!(fast_counts.env_fallbacks, 0, "{label}: {fast_counts:?}");
        assert_eq!(checked_counts.spec_blocks, 0, "{label}: {checked_counts:?}");
        assert!(
            checked_counts.env_fallbacks > 0,
            "{label}: {checked_counts:?}"
        );
        assert_sharpness_rules(&fast, &label);
        assert_same_output(&fast, &checked, &label);
    }
}

/// T6: an `f64::MAX` sample fails its speculative block, which replays on
/// the checked path. DEFAULT only (under the checked twin it would raise
/// the unmasked overflow exception on x86_64), so the reference is the
/// `push_with_quality` stream in the same environment; the sharpness the
/// checked `emit` writes is compared bit for bit in
/// `t6_qualified_and_checked_environments_write_the_same_bits`.
#[test]
fn t6_cold_replay_keeps_loudness_and_the_sharpness_rules() {
    let _restore = FpEnv::guard();
    let clean = tone();
    let mut bad = clean.clone();
    bad[BAD_AT] = f64::MAX;
    for &simd in fast_path_backends() {
        let label = format!("cold replay, simd={simd}");
        let (sharp, counts) = run_in(FpEnv::DEFAULT, simd, &bad, 480, Api::Sharpness);
        let (quality, _) = run_in(FpEnv::DEFAULT, simd, &bad, 480, Api::Quality);
        let (reference, _) = run_in(FpEnv::DEFAULT, simd, &clean, 480, Api::Sharpness);
        assert_eq!(counts.cold_replays, 1, "{label}: {counts:?}");
        assert_eq!(counts.env_fallbacks, 0, "{label}: {counts:?}");
        assert_same_loudness(&sharp, &quality, &label);
        let before = sharp.prefix(BAD_AT / 480);
        assert!(before > 0, "{label}");
        assert_eq!(
            sharp.s[..before],
            reference.s[..before],
            "{label}: frames before the replayed block"
        );
        assert!(
            sharp.count(diagnostics::FAULT_FALLBACK, 0) > 0,
            "{label}: no fault-fallback frame"
        );
        assert_sharpness_rules(&sharp, &label);
    }
}

/// T6: a `NaN` sample does not replay: the fast path zeroes it and sets
/// `NONFINITE_INPUT`. The result equals the checked twin's, bit for bit
/// (the zeroed computation does not overflow).
#[test]
fn t6_nan_sample_zeroed_on_the_fast_path_matches_the_checked_twin() {
    let _restore = FpEnv::guard();
    let mut signal = tone();
    signal[BAD_AT] = f64::NAN;
    for &simd in fast_path_backends() {
        let label = format!("NaN sample, simd={simd}");
        let (fast, fast_counts) = run_in(FpEnv::DEFAULT, simd, &signal, 480, Api::Sharpness);
        let (checked, checked_counts) = run_in(
            FpEnv::DEFAULT.checked_twin(),
            simd,
            &signal,
            480,
            Api::Sharpness,
        );
        assert_eq!(fast_counts.cold_replays, 0, "{label}: {fast_counts:?}");
        assert!(fast_counts.spec_blocks > 0, "{label}: {fast_counts:?}");
        assert!(
            checked_counts.env_fallbacks > 0,
            "{label}: {checked_counts:?}"
        );
        assert!(
            fast.frames
                .iter()
                .any(|f| f.3 & FrameFlags::NONFINITE_INPUT.bits() != 0),
            "{label}: NONFINITE_INPUT not raised"
        );
        assert_sharpness_rules(&fast, &label);
        assert_same_output(&fast, &checked, &label);
    }
}

/// `call` must return `Err(want)` and leave the three buffers (filled with
/// sentinels, lengths `sizes`), the timeline, the flush state and the
/// diagnostics as they were.
fn assert_rejected(
    stream: &mut ZwtvStream,
    sizes: (usize, usize, usize),
    want: StreamUsageError,
    label: &str,
    call: impl FnOnce(&mut ZwtvStream, &mut Buffers) -> Result<usize, StreamUsageError>,
) {
    let mut buffers = Buffers::new(sizes);
    let consumed = stream.consumed_samples;
    let flushed = stream.flushed;
    let diag = stream.diagnostics();
    assert_eq!(call(stream, &mut buffers), Err(want), "{label}");
    assert!(buffers.untouched(), "{label}: a buffer was written");
    assert_eq!(stream.consumed_samples, consumed, "{label}: timeline");
    assert_eq!(stream.flushed, flushed, "{label}: flush state");
    assert_eq!(stream.diagnostics(), diag, "{label}: diagnostics");
}

/// `push_with_sharpness_din(chunk)` in `env`; the thread is back in DEFAULT
/// afterwards.
fn push_in(
    env: FpEnv,
    chunk: &[f64],
) -> impl FnOnce(&mut ZwtvStream, &mut Buffers) -> Result<usize, StreamUsageError> + '_ {
    move |stream, b| {
        env.set();
        let result = stream.push_with_sharpness_din(chunk, &mut b.out, &mut b.quality, &mut b.s);
        FpEnv::DEFAULT.set();
        result
    }
}

/// `flush_with_sharpness_din` in `env`; the thread is back in DEFAULT
/// afterwards.
fn flush_in(
    env: FpEnv,
) -> impl FnOnce(&mut ZwtvStream, &mut Buffers) -> Result<usize, StreamUsageError> {
    move |stream, b| {
        env.set();
        let result = stream.flush_with_sharpness_din(&mut b.out, &mut b.quality, &mut b.s);
        FpEnv::DEFAULT.set();
        result
    }
}

/// T6: the usage checks of `push_with_sharpness_din`, each with a case that
/// breaks two of them to show which comes first, and nothing changes on
/// error. After each rejection the same stream runs the whole signal as a
/// new stream does.
#[test]
fn t6_push_checks_run_first_in_order_and_change_nothing() {
    use StreamUsageError::{
        AfterFlush, OutputCapacity, QualityCapacity, TimelineExhausted, UnsupportedRoundingMode,
    };
    let _restore = FpEnv::guard();
    let signal = tone();
    let chunk = &signal[..480];
    let need = ZwtvStream::max_frames_for_chunk(chunk.len());
    let rn = FpEnv::DEFAULT;
    let down = FpEnv::DEFAULT.rounding(Rounding::Down);
    for &simd in fast_path_backends() {
        rn.set();
        let new_stream = || ZwtvStream::with_backend(FieldType::Free, simd);
        let fresh = run_api(&mut new_stream(), &signal, 480, Api::Sharpness);
        let cases = [
            (
                "out, quality and sharpness short: out first",
                (need - 1, need - 1, need - 1),
                rn,
                OutputCapacity,
            ),
            (
                "quality and sharpness short: quality first",
                (need, need - 1, need - 1),
                rn,
                QualityCapacity,
            ),
            (
                "sharpness short and rounding down at the call: sharpness first",
                (need, need, need - 1),
                down,
                OutputCapacity,
            ),
            (
                "rounding down at the call",
                (need, need, need),
                down,
                UnsupportedRoundingMode { creation: false },
            ),
        ];
        for (name, sizes, env, want) in cases {
            let label = format!("{name}, simd={simd}");
            let mut stream = new_stream();
            assert_rejected(&mut stream, sizes, want, &label, push_in(env, chunk));
            let after = run_api(&mut stream, &signal, 480, Api::Sharpness);
            assert_eq!(after, fresh, "{label}: the stream afterwards");
        }

        // An empty chunk needs capacity 2 for every buffer, and with it
        // returns Ok(0) without writing.
        let label = format!("empty chunk, simd={simd}");
        let mut stream = new_stream();
        assert_rejected(
            &mut stream,
            (2, 2, 1),
            OutputCapacity,
            &label,
            push_in(rn, &[]),
        );
        let mut buffers = Buffers::new((2, 2, 2));
        assert_eq!(
            push_in(rn, &[])(&mut stream, &mut buffers),
            Ok(0),
            "{label}"
        );
        assert!(buffers.untouched(), "{label}");
        assert_eq!(run_api(&mut stream, &signal, 480, Api::Sharpness), fresh);

        // The timeline comes before the capacities.
        let label = format!("timeline exhausted and out short, simd={simd}");
        let mut stream = new_stream();
        stream.consumed_samples = u64::MAX;
        assert_rejected(
            &mut stream,
            (need - 1, 0, 0),
            TimelineExhausted,
            &label,
            push_in(rn, chunk),
        );
        stream.consumed_samples = 0;
        assert_eq!(run_api(&mut stream, &signal, 480, Api::Sharpness), fresh);

        // After flush comes before the timeline and the capacities. A reset
        // starts a new session, so the quality records then differ from a
        // new stream's in the session; frames and sharpness do not.
        let label = format!("after flush, timeline exhausted, all short, simd={simd}");
        let mut stream = new_stream();
        assert_eq!(
            flush_in(rn)(&mut stream, &mut Buffers::new((2, 2, 2))),
            Ok(0)
        );
        stream.consumed_samples = u64::MAX;
        assert_rejected(
            &mut stream,
            (0, 0, 0),
            AfterFlush,
            &label,
            push_in(rn, chunk),
        );
        stream.consumed_samples = 0;
        assert_rejected(
            &mut stream,
            (0, 0, 0),
            AfterFlush,
            &label,
            push_in(rn, chunk),
        );
        stream.reset();
        let after = run_api(&mut stream, &signal, 480, Api::Sharpness);
        assert_eq!(
            (&after.frames, &after.s),
            (&fresh.frames, &fresh.s),
            "{label}"
        );

        // A stream created in a directed rounding mode: the creation
        // environment comes after the capacities and before the call's.
        // It never qualifies afterwards, so there is no follow-up run.
        down.set();
        let mut stream = new_stream();
        rn.set();
        let label = format!("rounding down at creation, simd={simd}");
        let creation = UnsupportedRoundingMode { creation: true };
        assert_rejected(
            &mut stream,
            (need, need, need),
            creation,
            &label,
            push_in(rn, chunk),
        );
        assert_rejected(
            &mut stream,
            (need, need, need),
            creation,
            &label,
            push_in(down, chunk),
        );
        assert_rejected(
            &mut stream,
            (need, need, need - 1),
            OutputCapacity,
            &label,
            push_in(rn, chunk),
        );
    }
}

/// T6: the usage checks of `flush_with_sharpness_din`, in order, and
/// nothing changes on error; after each rejection the same stream flushes
/// as a new stream does. After a flush the checks still apply, and passing
/// them returns Ok(0) without writing.
#[test]
fn t6_flush_checks_run_first_in_order_and_change_nothing() {
    use StreamUsageError::{
        OutputCapacity, QualityCapacity, TimelineExhausted, UnsupportedRoundingMode,
    };
    let _restore = FpEnv::guard();
    let signal = &tone()[..4_800];
    let rn = FpEnv::DEFAULT;
    let down = FpEnv::DEFAULT.rounding(Rounding::Down);
    for &simd in fast_path_backends() {
        rn.set();
        let pushed = || {
            let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
            let mut run = Run::default();
            push_all(&mut stream, signal, 480, Api::Sharpness, &mut run);
            (stream, run)
        };
        let fresh = {
            let (mut stream, mut run) = pushed();
            flush_into(&mut stream, Api::Sharpness, &mut run);
            run
        };
        let cases = [
            ("all three empty: out first", (0, 0, 0), rn, OutputCapacity),
            (
                "quality and sharpness empty: quality first",
                (1, 0, 0),
                rn,
                QualityCapacity,
            ),
            (
                "sharpness empty and rounding down: sharpness first",
                (1, 1, 0),
                down,
                OutputCapacity,
            ),
            (
                "rounding down at the call",
                (1, 1, 1),
                down,
                UnsupportedRoundingMode { creation: false },
            ),
        ];
        for (name, sizes, env, want) in cases {
            let label = format!("flush: {name}, simd={simd}");
            let (mut stream, mut run) = pushed();
            assert_rejected(&mut stream, sizes, want, &label, flush_in(env));
            flush_into(&mut stream, Api::Sharpness, &mut run);
            assert_eq!(run, fresh, "{label}: the flush afterwards");
        }

        // The timeline comes before the capacities.
        let label = format!("flush: timeline exhausted and all empty, simd={simd}");
        let (mut stream, mut run) = pushed();
        let emitted = *stream.emitter.emitted_internal_mut();
        *stream.emitter.emitted_internal_mut() = u64::MAX;
        assert_rejected(
            &mut stream,
            (0, 0, 0),
            TimelineExhausted,
            &label,
            flush_in(rn),
        );
        *stream.emitter.emitted_internal_mut() = emitted;
        flush_into(&mut stream, Api::Sharpness, &mut run);
        assert_eq!(run, fresh, "{label}: the flush afterwards");

        // After a flush: the checks still apply, then Ok(0) without writing.
        let label = format!("second flush, simd={simd}");
        assert_rejected(&mut stream, (1, 1, 0), OutputCapacity, &label, flush_in(rn));
        let mut buffers = Buffers::new((1, 1, 1));
        assert_eq!(flush_in(rn)(&mut stream, &mut buffers), Ok(0), "{label}");
        assert!(buffers.untouched(), "{label}");
        assert_eq!(stream.diagnostics(), fresh.diag.unwrap(), "{label}");
    }
}

// ---------------------------------------------------------------- T7

/// A fault scenario of T7: the signal, the hook schedule, a signal that
/// equals it up to the first fault, and the first public call the fault
/// can affect.
struct Scenario {
    name: String,
    signal: Vec<f64>,
    events: Vec<StreamHookEvent>,
    clean: Vec<f64>,
    first_faulty_call: usize,
    tail_fault: bool,
}

/// 1 kHz, 60 dB, 0.3 s.
fn long_tone() -> Vec<f64> {
    sine(1_000.0, 60.0, 14_400)
}

/// One write of `value` to `stage` (2 held core, 3 NL, 5 TW) at sample 100
/// of the fourth public call.
fn injection(stage: u32, value: f64) -> Scenario {
    let (band, field) = match stage {
        2 => (5, 0),
        3 => (3, 0),
        _ => (0, 0),
    };
    Scenario {
        name: format!("stage {stage} = {value:e}"),
        signal: long_tone(),
        events: vec![StreamHookEvent {
            public_call_id: 3,
            sample: 100,
            stage,
            band,
            field,
            raw_u64: value.to_bits(),
        }],
        clean: long_tone(),
        first_faulty_call: 3,
        tail_fault: false,
    }
}

/// The scenarios a run in `env` may take: every one in DEFAULT; in the
/// checked twin (x86_64: overflow unmasked) only non-finite injections.
fn scenarios(checked_twin: bool) -> Vec<Scenario> {
    let mut list = Vec::new();
    let values: &[f64] = if checked_twin {
        &[f64::NAN, f64::INFINITY, f64::NEG_INFINITY]
    } else {
        &[f64::NAN, f64::INFINITY, -1.0, f64::MAX]
    };
    for stage in [2, 3, 5] {
        for &value in values {
            list.push(injection(stage, value));
        }
    }
    if checked_twin {
        return list;
    }
    // A filter fault without hooks: `[0.0, f64::MAX]` after 0.1 s.
    let mut filter = long_tone();
    filter[4_800] = 0.0;
    filter[4_801] = f64::MAX;
    list.push(Scenario {
        name: "filter fault [0.0, f64::MAX]".into(),
        signal: filter,
        events: Vec::new(),
        clean: long_tone(),
        first_faulty_call: 10,
        tail_fault: false,
    });
    // A fault the flush delivers: the last call is `[0.0, f64::MAX]`. An
    // earlier fault at sample 2_001 gives recovering frames before it.
    let mut tail = long_tone();
    tail[2_001] = f64::MAX;
    tail.extend([0.0, f64::MAX]);
    let mut clean = long_tone();
    clean.extend([0.0, 0.0]);
    list.push(Scenario {
        name: "tail fault delivered by flush".into(),
        signal: tail,
        events: Vec::new(),
        clean,
        first_faulty_call: 4,
        tail_fault: true,
    });
    list
}

/// One table per backend and environment. Only the no-fault reference
/// repeats. Preserve the tail length, signed zeros and NaN payloads.
#[derive(Default)]
struct CleanRuns {
    runs: std::collections::HashMap<Vec<u64>, Run>,
}

impl CleanRuns {
    fn get(&mut self, signal: &[f64], compute: impl FnOnce() -> Run) -> &Run {
        let bits = signal.iter().map(|sample| sample.to_bits()).collect();
        self.runs.entry(bits).or_insert_with(compute)
    }
}

#[test]
fn t7_clean_runs_reuse_only_identical_bits_in_the_same_table() {
    let mut refs = CleanRuns::default();
    let nan = f64::from_bits(0x7ff8_0000_0000_0001);
    let other_nan = f64::from_bits(nan.to_bits() + 1);
    let signal = [nan, 0.0];
    let reference = Run {
        s: vec![42],
        ..Run::default()
    };
    refs.get(&signal, || reference.clone());
    assert_eq!(refs.get(&[nan, 0.0], || panic!("recomputed")), &reference);
    for different in [
        &[nan, -0.0][..],
        &[other_nan, 0.0],
        &[nan, 1.0],
        &[nan, 0.0, 0.0],
    ] {
        assert_eq!(refs.get(different, Run::default), &Run::default());
    }
    let mut other = CleanRuns::default();
    assert_eq!(other.get(&signal, Run::default), &Run::default());
}

/// T7: under the same signal and hook schedule, `push_with_sharpness_din`
/// writes the frames, quality records and diagnostics of `push_with_quality`;
/// fault-fallback frames have S = +0.0, recovering frames follow the rules,
/// and frames before the fault have the sharpness of a run without it.
#[test]
fn t7_sharpness_calls_leave_loudness_unchanged_through_faults() {
    let _restore = FpEnv::guard();
    let mut schedule = controls::Schedule::default();
    let mut clean_counts = Vec::new();
    for &simd in fast_path_backends() {
        for (env, twin) in [
            (FpEnv::DEFAULT, false),
            (FpEnv::DEFAULT.checked_twin(), true),
        ] {
            let cases = scenarios(twin);
            assert_eq!(cases.len(), if twin { 9 } else { 14 });
            let mut calls = 0;
            let mut references = CleanRuns::default();
            for scenario in cases {
                let label = format!("{}, simd={simd}, checked twin={twin}", scenario.name);
                let sharp = schedule.run(
                    env,
                    simd,
                    &scenario.signal,
                    &scenario.events,
                    Api::Sharpness,
                );
                let quality =
                    schedule.run(env, simd, &scenario.signal, &scenario.events, Api::Quality);
                let clean = references.get(&scenario.clean, || {
                    calls += 1;
                    run_in(env, simd, &scenario.clean, 480, Api::Sharpness).0
                });
                assert_same_loudness(&sharp, &quality, &label);
                assert!(
                    sharp.count(diagnostics::FAULT_FALLBACK, 0) > 0,
                    "{label}: no fault-fallback frame"
                );
                assert!(
                    sharp.count(diagnostics::RECOVERING, diagnostics::FAULT_FALLBACK) > 0,
                    "{label}: no recovering frame without fault fallback"
                );
                assert_sharpness_rules(&sharp, &label);
                let before = sharp.prefix(scenario.first_faulty_call);
                assert!(before > 0, "{label}");
                assert_eq!(
                    sharp.s[..before],
                    clean.s[..before],
                    "{label}: frames before the fault"
                );
                if scenario.tail_fault {
                    assert_eq!(sharp.calls.last(), Some(&1), "{label}: flush frame");
                    let last = sharp.quality.last().unwrap();
                    assert_ne!(
                        last.quality_bits & diagnostics::FAULT_FALLBACK,
                        0,
                        "{label}"
                    );
                    assert_eq!(sharp.s.last(), Some(&0), "{label}");
                }
            }
            clean_counts.push(calls);
        }
    }
    schedule.finish();
    let backends = fast_path_backends().len();
    assert_eq!(clean_counts.iter().sum::<usize>(), 3 * backends);
    assert_eq!(clean_counts, [2, 1].repeat(backends));
}

// ---------------------------------------------------------------- T7b

/// T7b: `push`, `flush`, `push_with_quality` and `flush_with_quality` never
/// compute the 240 values; the sharpness calls compute them exactly once
/// per written frame, on the speculative and on the checked path.
#[test]
fn t7b_only_sharpness_calls_compute_specific_loudness() {
    let _restore = FpEnv::guard();
    let signal = tone();
    for &simd in fast_path_backends() {
        let mut path_counts = Vec::new();
        for env in [FpEnv::DEFAULT, FpEnv::DEFAULT.checked_twin()] {
            let label = format!("simd={simd}, env {env:#x}");
            for api in [Api::Legacy, Api::Quality] {
                let (run, _) = run_in(env, simd, &signal, 480, api);
                assert!(!run.frames.is_empty(), "{label} {api:?}");
                assert_eq!(test_stream_hooks::spec_calcs(), 0, "{label} {api:?}");
            }
            let (run, counts) = run_in(env, simd, &signal, 480, Api::Sharpness);
            assert_eq!(
                test_stream_hooks::spec_calcs(),
                run.frames.len(),
                "{label}: one computation per written frame"
            );
            path_counts.push(counts);
        }
        let (fast, checked) = (path_counts[0], path_counts[1]);
        assert!(fast.spec_blocks > 0 && fast.env_fallbacks == 0, "{fast:?}");
        assert!(
            checked.spec_blocks == 0 && checked.env_fallbacks > 0,
            "{checked:?}"
        );
    }
}

// ---------------------------------------------------------------- T9

/// The smallest `n_visible / total` and the largest `k = Σ 0.1·N'ᵢ / total`
/// seen, over records with `total > 0` and `n_visible >= 0.1`.
struct BoundStats {
    max_k: f64,
    min_ratio: f64,
    points: usize,
}

/// The two premises of the bound `S <= 5290 k`, for every record with
/// `n_visible >= 0.1`.
fn check_records(records: &[SharpnessRecord], label: &str, stats: &mut BoundStats) {
    for r in records.iter().filter(|r| r.n_visible >= 0.1) {
        if r.total == 0.0 {
            assert_eq!(r.tenth_sum, 0.0, "{label}: {r:?}");
            assert_eq!(r.s, 0.0, "{label}: {r:?}");
            continue;
        }
        assert!(r.total > 0.0, "{label}: {r:?}");
        assert!(r.n_visible >= 0.00278 * r.total, "{label}: {r:?}");
        let k = r.tenth_sum / r.total;
        assert!(r.s <= 5290.0 * k, "{label}: k = {k:e}, {r:?}");
        stats.max_k = stats.max_k.max(k);
        stats.min_ratio = stats.min_ratio.min(r.n_visible / r.total);
        stats.points += 1;
    }
}

fn assert_finite_nonnegative(run: &Run, label: &str) {
    assert_eq!(run.s.len(), run.frames.len(), "{label}");
    for (i, &bits) in run.s.iter().enumerate() {
        let s = f64::from_bits(bits);
        assert!(s.is_finite() && s >= 0.0, "{label} frame {i}: S = {s:e}");
    }
}

/// T9: extreme inputs give finite, non-negative sharpness, and every
/// written frame with its 240 values computed meets the two premises of the
/// overflow bound. Also with in-domain core values of `CORE_MAX` and its
/// half written to the held core (stage 2) and the NL state (stage 3).
/// DEFAULT only.
#[test]
fn t9_extreme_inputs_and_the_premises_of_the_overflow_bound() {
    let _restore = FpEnv::guard();
    let impulses = (0..24_000)
        .map(|i| if i % 4_800 == 0 { 1_000.0 } else { 0.0 })
        .collect();
    let mut signals = vec![
        ("sine 1 kHz 140 dB", sine(1_000.0, 140.0, 24_000)),
        ("white noise 130 dB", white_noise(130.0, 24_000)),
        ("sine 8 kHz 120 dB", sine(8_000.0, 120.0, 24_000)),
        ("impulses of 1000 Pa every 4800 samples", impulses),
    ];
    signals.extend(t6_signals());
    let mut stats = BoundStats {
        max_k: 0.0,
        min_ratio: f64::INFINITY,
        points: 0,
    };
    for &simd in fast_path_backends() {
        for (name, signal) in &signals {
            let label = format!("{name}, simd={simd}");
            let (run, _) = run_in(FpEnv::DEFAULT, simd, signal, 480, Api::Sharpness);
            assert_finite_nonnegative(&run, &label);
            check_records(
                &test_stream_hooks::take_sharpness_records(),
                &label,
                &mut stats,
            );
        }
        for stage in [2, 3] {
            for band in [0, 10, 20] {
                for value in [CORE_MAX, CORE_MAX / 2.0] {
                    let label = format!("stage {stage} band {band} = {value:e}, simd={simd}");
                    let event = StreamHookEvent {
                        public_call_id: 3,
                        sample: 100,
                        stage,
                        band,
                        field: 0,
                        raw_u64: value.to_bits(),
                    };
                    let run =
                        run_scheduled(FpEnv::DEFAULT, simd, &tone(), &[event], Api::Sharpness);
                    assert_finite_nonnegative(&run, &label);
                    assert_eq!(run.count(diagnostics::FAULT_FALLBACK, 0), 0, "{label}");
                    let records = test_stream_hooks::take_sharpness_records();
                    assert!(
                        records
                            .iter()
                            .any(|r| r.n_visible >= 0.1 && r.total >= value * 1e-3),
                        "{label}: no valid frame with the injected magnitude"
                    );
                    check_records(&records, &label, &mut stats);
                }
            }
        }
    }
    assert!(stats.points > 0);
    eprintln!(
        "stream sharpness T9: max k = {:e}, min n_visible / total = {:e} ({} points)",
        stats.max_k, stats.min_ratio, stats.points
    );
}

// Only format on failure. The complete vector equality below remains the oracle.
fn t9_message(actual: &[SharpnessRecord], expected: &[SharpnessRecord], full: bool) -> String {
    let paired = actual.len().min(expected.len());
    let mut differences = 0;
    let mut first = String::new();
    for (index, (a, e)) in actual.iter().zip(expected).enumerate() {
        let mut compare = |field: std::fmt::Arguments<'_>, left: f64, right: f64| {
            if left != right {
                if differences == 0 {
                    first = format!("record[{index}].{field}: actual={left:?} expected={right:?}");
                }
                differences += 1;
            }
        };
        compare(format_args!("total"), a.total, e.total);
        compare(format_args!("tenth_sum"), a.tenth_sum, e.tenth_sum);
        compare(format_args!("n_visible"), a.n_visible, e.n_visible);
        compare(format_args!("s"), a.s, e.s);
        for (bin, (&left, &right)) in a.spec.iter().zip(&e.spec).enumerate() {
            compare(format_args!("spec[{bin}]"), left, right);
        }
    }

    // An unpaired record counts once, regardless of the number of fields.
    if differences == 0 && actual.len() != expected.len() {
        let kind = if actual.len() < expected.len() {
            "missing"
        } else {
            "extra"
        };
        first = format!("record[{paired}] {kind}");
    }
    differences += actual.len().abs_diff(expected.len());
    let summary = format!(
        "T9 recorder: actual={} expected={} differences={differences}; {first}",
        actual.len(),
        expected.len()
    );
    if full {
        format!("{summary}\nactual: {actual:?}\nexpected: {expected:?}")
    } else {
        format!("{summary}\nRerun with SONEFLOW_T9_FULL=1 for full records.")
    }
}

#[test]
fn t9_summary_identifies_the_last_bin_and_offers_full_records() {
    let expected = SharpnessRecord {
        total: 1.0,
        tenth_sum: 2.0,
        n_visible: 3.0,
        s: 4.0,
        spec: [0.25; 240],
    };
    let mut actual = expected;
    actual.spec[239] = 0.75;

    let short = t9_message(&[actual], &[expected], false);
    assert!(short.len() <= 512);
    assert!(short.contains("T9 recorder: actual=1 expected=1 differences=1"));
    assert!(short.contains("record[0].spec[239]: actual=0.75 expected=0.25"));
    assert!(short.contains("SONEFLOW_T9_FULL=1"));
    assert!(!short.contains("spec: ["));

    let full = t9_message(&[actual], &[expected], true);
    assert!(full.contains(&format!("{actual:?}")));
    assert!(full.contains(&format!("{expected:?}")));
}

#[test]
fn t9_summary_counts_fields_then_unpaired_records_using_float_equality() {
    let expected = SharpnessRecord {
        total: -0.0,
        tenth_sum: f64::NAN,
        n_visible: 3.0,
        s: 4.0,
        spec: [0.0; 240],
    };
    let mut actual = expected;
    actual.total = 0.0;
    actual.s = 5.0;
    actual.spec[0] = 1.0;
    actual.spec[239] = 2.0;

    let message = t9_message(&[actual, actual], &[expected], false);
    assert!(message.contains("actual=2 expected=1 differences=5"));
    assert!(message.contains("record[0].tenth_sum: actual=NaN expected=NaN"));

    let missing = t9_message(&[], &[expected], false);
    assert!(missing.contains("differences=1"));
    assert!(missing.contains("record[0] missing"));
    let extra = t9_message(&[actual], &[], false);
    assert!(extra.contains("record[0] extra"));
}

/// The T9 recorder pairs each computed frame with the next sharpness write
/// and ignores a write without one.
#[test]
fn t9_recorder_pairs_each_computed_frame_with_its_write() {
    let (actual, expected) = recorder_pair();
    if let Err(message) = check_records_match(&actual, &expected) {
        panic!("{message}");
    }
}

fn recorder_pair() -> (Vec<SharpnessRecord>, Vec<SharpnessRecord>) {
    test_stream_hooks::reset_sharpness();
    test_stream_hooks::record_sharpness_write(1.0, &[1.0; 240], 2.0);
    test_stream_hooks::record_spec_calc(3.0);
    test_stream_hooks::record_sharpness_write(0.5, &[0.25; 240], 4.0);
    test_stream_hooks::record_sharpness_write(0.5, &[0.25; 240], 5.0);
    assert_eq!(test_stream_hooks::spec_calcs(), 1);
    let tenth_sum = (0..240).fold(0.0, |sum, _| sum + 0.1 * 0.25);
    let actual = test_stream_hooks::take_sharpness_records();
    let expected = vec![SharpnessRecord {
        total: 3.0,
        tenth_sum,
        n_visible: 0.5,
        s: 4.0,
        spec: [0.25; 240],
    }];
    assert!(test_stream_hooks::take_sharpness_records().is_empty());
    (actual, expected)
}

// Positive and negative cases must exercise exactly the same comparison.
fn check_records_match(
    actual: &[SharpnessRecord],
    expected: &[SharpnessRecord],
) -> Result<(), String> {
    if actual == expected {
        Ok(())
    } else {
        let full = std::env::var("SONEFLOW_T9_FULL").as_deref() == Ok("1");
        Err(t9_message(actual, expected, full))
    }
}

// ------------------------------------------------- WP4b E1.3 (stream)

/// The end-to-end signals of `tests/simd_parity.rs` (WP4b E1.3), copied
/// word for word: `lcg`, `synthetic_signals` and `end_to_end_signals` there.
/// `--lib` cannot import an integration test, so the two places must change
/// together.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(super) mod e1_3_signals {
    use super::FS;

    /// Uniform in [-1, 1) from a 64-bit LCG.
    fn lcg(seed: &mut u64) -> f64 {
        *seed = seed
            .wrapping_mul(6364136223846793005)
            .wrapping_add(1442695040888963407);
        ((*seed >> 11) as f64 / (1u64 << 53) as f64) * 2.0 - 1.0
    }

    /// The five synthetic 3 s signals of the WP4b P1 probe, by name.
    fn synthetic_signals() -> Vec<(&'static str, Vec<f64>)> {
        let n = 48_000 * 3;
        let tau = 2.0 * std::f64::consts::PI;
        let time = |i: usize| i as f64 / FS;
        let tones = (0..n)
            .map(|i| {
                let t = time(i);
                0.25 * (tau * 440.0 * t).sin()
                    + 0.10 * (tau * 1760.0 * t).sin()
                    + 0.04 * (tau * 6400.0 * t).sin()
            })
            .collect();
        let mut seed = 1u64;
        let noise: Vec<f64> = (0..n).map(|_| 0.3 * lcg(&mut seed)).collect();
        let quiet = noise.iter().map(|x| x * 1e-3).collect();
        let chirp = (0..n)
            .map(|i| {
                let t = time(i);
                0.5 * (tau * (50.0 * t + 1500.0 * t * t)).sin()
            })
            .collect();
        let mut seed = 7u64;
        let bursts = (0..n)
            .map(|i| {
                if (i / 9_600) % 2 == 0 {
                    0.8 * lcg(&mut seed)
                } else {
                    0.0
                }
            })
            .collect();
        vec![
            ("tones", tones),
            ("noise", noise),
            ("noise_-60dB", quiet),
            ("chirp", chirp),
            ("bursts", bursts),
        ]
    }

    /// The end-to-end signals (E1.3): intermittent noise (the case closest to
    /// the tolerance in the 2026-12-07 x86_64 measurement) and a tone onset
    /// after silence.
    pub(in crate::zwtv::stream) fn end_to_end_signals() -> Vec<(&'static str, Vec<f64>)> {
        let bursts = synthetic_signals()
            .into_iter()
            .find(|(name, _)| *name == "bursts")
            .expect("bursts")
            .1;
        let tau = 2.0 * std::f64::consts::PI;
        let onset = (0..48_000 * 2)
            .map(|i| {
                if i < 24_000 {
                    0.0
                } else {
                    0.5 * (tau * 1000.0 * i as f64 / FS).sin()
                }
            })
            .collect();
        vec![("bursts", bursts), ("onset", onset)]
    }
}

/// The 240 specific-loudness values of every output frame of a sharpness
/// run of `signal` on the given backend: 480-sample `push_with_sharpness_din`
/// calls (`tests/common::run_chunked` with no leading chunk sizes), then
/// `flush_with_sharpness_din`. Also the SIMD fast-path blocks it ran.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
fn stream_specific_loudness(simd: bool, signal: &[f64]) -> (Vec<[f64; 240]>, usize) {
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    let mut stream = ZwtvStream::with_backend(FieldType::Free, simd);
    test_stream_hooks::reset_sharpness();
    test_stream_hooks::reset_backend();
    run_api(&mut stream, signal, 480, Api::Sharpness);
    let records = test_stream_hooks::take_sharpness_records();
    let spec = records.iter().map(|r| r.spec).collect();
    (spec, test_stream_hooks::simd_fast_blocks())
}

/// WP4b E1.3, stream specific loudness: the 240 values of every output frame
/// on the SIMD backend (`with_backend(.., true)`) against the scalar backend
/// (`with_backend(.., false)`), `|a - b| <= atol + rtol·|b|` with scalar as
/// `b`, at the filter-bank tolerance (`rtol = 1e-10`, `atol = 1e-12`). As
/// `report_and_assert_close` in `tests/simd_parity.rs`, it prints the largest
/// absolute and relative difference and the worst difference-to-tolerance
/// ratio per signal before asserting. It asserts that the SIMD run ran SIMD
/// fast-path blocks last, so a red log still shows the differences. No
/// `set_force_scalar` in `--lib` (WP4b step B, section 3).
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn stream_simd_specific_loudness_matches_scalar_end_to_end() {
    use crate::numeric_guard::test_env::require_simd_or_skip;
    if !require_simd_or_skip("stream_simd_specific_loudness_matches_scalar_end_to_end") {
        return;
    }
    let (rtol, atol) = (1e-10, 1e-12);
    let mut simd_blocks = Vec::new();
    for (name, signal) in e1_3_signals::end_to_end_signals() {
        let ctx = format!("stream n_specific {name}");
        let (scalar, _) = stream_specific_loudness(false, &signal);
        let (simd, blocks) = stream_specific_loudness(true, &signal);
        assert!(!scalar.is_empty(), "{ctx}: no scalar record");
        assert!(!simd.is_empty(), "{ctx}: no SIMD record");
        assert_eq!(simd.len(), scalar.len(), "{ctx}: record count");
        let (mut max_abs, mut max_rel, mut worst) = (0.0_f64, 0.0_f64, 0.0_f64);
        let mut first_failure = None;
        for (frame, (a, b)) in simd.iter().zip(&scalar).enumerate() {
            for (i, (g, w)) in a.iter().zip(b).enumerate() {
                let diff = (g - w).abs();
                let tol = atol + rtol * w.abs();
                max_abs = max_abs.max(diff);
                if *w != 0.0 {
                    max_rel = max_rel.max(diff / w.abs());
                }
                worst = worst.max(diff / tol);
                if first_failure.is_none() && (diff > tol || diff.is_nan()) {
                    first_failure = Some(format!(
                        "{ctx} frame {frame} [{i}]: got {g:e}, want {w:e}, |diff|={diff:e} > tol {tol:e}"
                    ));
                }
            }
        }
        println!("{ctx}: max abs {max_abs:.3e}, max rel {max_rel:.3e}, worst diff/tol {worst:.3e}");
        if let Some(failure) = first_failure {
            panic!("{failure}");
        }
        simd_blocks.push((name, blocks));
    }
    for (name, blocks) in simd_blocks {
        assert!(
            blocks > 0,
            "stream n_specific {name}: the SIMD backend ran no SIMD fast-path block"
        );
    }
}
