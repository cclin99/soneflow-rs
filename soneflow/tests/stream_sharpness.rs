//! WP3 T6 and T8: the sharpness that `ZwtvStream::push_with_sharpness_din` /
//! `flush_with_sharpness_din` write, against the batch
//! `loudness_zwtv(..).sharpness_din()`, bit for bit, from the first frame
//! through the flushed tail, for several chunkings, on every backend this
//! machine has; the frames and quality records against `push_with_quality`;
//! `reset`, empty chunks, repeated flush; and streams that mix the calls.
//! Synthetic signals only (no files).

mod common;

use soneflow::{
    loudness_zwtv, simd, FieldType, FrameFlags, FrameQualityV1, StreamFrame, StreamUsageError,
    ZwtvStream,
};
use std::f64::consts::{PI, SQRT_2};

const FS: f64 = 48_000.0;
const SENTINEL: f64 = f64::from_bits(0x7ff8_dead_beef_0001);

fn sine(freq: f64, db: f64, len: usize) -> Vec<f64> {
    let peak = 2e-5 * 10f64.powf(db / 20.0) * SQRT_2;
    (0..len)
        .map(|i| peak * (2.0 * PI * freq * i as f64 / FS).sin())
        .collect()
}

/// 1 kHz, 70 dB, 10 ms (480 samples) from 0.2 s, in 0.5 s of silence.
fn tone_burst() -> Vec<f64> {
    let burst = sine(1_000.0, 70.0, 480);
    let mut signal = vec![0.0; 24_000];
    signal[9_600..10_080].copy_from_slice(&burst);
    signal
}

/// 0.3 s of silence, then 0.4 s of a 1 kHz 60 dB sine: frames with
/// `N < 0.1` and with `N >= 0.1` in one signal.
fn silence_then_sine() -> Vec<f64> {
    let mut signal = vec![0.0; 14_400];
    signal.extend(sine(1_000.0, 60.0, 19_200));
    signal
}

fn signals() -> Vec<(&'static str, Vec<f64>)> {
    vec![
        ("synthetic", common::synth_signal()),
        ("sine 1 kHz 60 dB", sine(1_000.0, 60.0, 24_000)),
        ("sine 8 kHz 60 dB", sine(8_000.0, 60.0, 24_000)),
        ("tone burst 1 kHz 70 dB 10 ms", tone_burst()),
        ("silence then sine", silence_then_sine()),
    ]
}

/// Chunk lengths covering `len`: fixed, or deterministic pseudo-random in
/// `0..=1000` with an empty chunk at every fifth call.
fn chunkings(len: usize) -> Vec<(String, Vec<usize>)> {
    let fixed = |size: usize| {
        let mut lens = vec![size; len / size];
        if !len.is_multiple_of(size) {
            lens.push(len % size);
        }
        lens
    };
    let mut random = Vec::new();
    let mut state = 0x2545_f491_4f6c_dd1d_u64;
    let mut covered = 0;
    while covered < len {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        let size = if random.len() % 5 == 4 {
            0
        } else {
            (state % 1_001) as usize
        };
        let size = size.min(len - covered);
        random.push(size);
        covered += size;
    }
    random.push(0);
    vec![
        ("chunk 1".into(), fixed(1)),
        ("chunk 24".into(), fixed(24)),
        ("chunk 480".into(), fixed(480)),
        ("random chunks".into(), random),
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

/// The three caller buffers of one call, filled with sentinels.
struct Buffers {
    out: Vec<StreamFrame>,
    quality: Vec<FrameQualityV1>,
    s: Vec<f64>,
}

impl Buffers {
    fn new(len: usize) -> Self {
        Self {
            out: vec![sentinel_frame(); len],
            quality: vec![sentinel_quality(); len],
            s: vec![SENTINEL; len],
        }
    }

    /// Whether the slots from `from` on still hold the sentinels.
    fn untouched_from(&self, from: usize) -> bool {
        self.out[from..]
            .iter()
            .all(|f| frame_bits(f) == frame_bits(&sentinel_frame()))
            && self.quality[from..]
                .iter()
                .all(|q| *q == sentinel_quality())
            && self.s[from..]
                .iter()
                .all(|v| v.to_bits() == SENTINEL.to_bits())
    }
}

/// What one stream wrote; `s` holds sharpness bits (empty for
/// `push_with_quality` runs).
#[derive(Debug, Default, PartialEq)]
struct Run {
    frames: Vec<FrameBits>,
    quality: Vec<FrameQualityV1>,
    s: Vec<u64>,
}

impl Run {
    fn take(&mut self, b: &Buffers, written: usize, sharpness: bool) {
        self.frames.extend(b.out[..written].iter().map(frame_bits));
        self.quality.extend_from_slice(&b.quality[..written]);
        if sharpness {
            self.s.extend(b.s[..written].iter().map(|v| v.to_bits()));
        }
    }
}

/// Run `signal` in chunks of `lens` through the sharpness calls and flush.
/// Every call leaves the unwritten slots alone; an empty chunk writes
/// nothing and returns Ok(0).
fn run_sharpness(stream: &mut ZwtvStream, signal: &[f64], lens: &[usize], label: &str) -> Run {
    let mut run = Run::default();
    let mut pos = 0;
    for &len in lens {
        let chunk = &signal[pos..pos + len];
        pos += len;
        let mut b = Buffers::new(ZwtvStream::max_frames_for_chunk(len));
        let written = stream
            .push_with_sharpness_din(chunk, &mut b.out, &mut b.quality, &mut b.s)
            .unwrap();
        if len == 0 {
            assert_eq!(written, 0, "{label}: empty chunk");
        }
        assert!(
            b.untouched_from(written),
            "{label}: unwritten slots changed"
        );
        run.take(&b, written, true);
    }
    assert_eq!(pos, signal.len(), "{label}");
    let mut b = Buffers::new(2);
    let written = stream
        .flush_with_sharpness_din(&mut b.out, &mut b.quality, &mut b.s)
        .unwrap();
    assert!(
        b.untouched_from(written),
        "{label}: flush wrote past its frames"
    );
    run.take(&b, written, true);
    run
}

/// The same chunks through `push_with_quality` / `flush_with_quality`.
fn run_quality(stream: &mut ZwtvStream, signal: &[f64], lens: &[usize]) -> Run {
    let mut run = Run::default();
    let mut pos = 0;
    for &len in lens {
        let chunk = &signal[pos..pos + len];
        pos += len;
        let mut b = Buffers::new(ZwtvStream::max_frames_for_chunk(len));
        let written = stream
            .push_with_quality(chunk, &mut b.out, &mut b.quality)
            .unwrap();
        run.take(&b, written, false);
    }
    let mut b = Buffers::new(2);
    let written = stream
        .flush_with_quality(&mut b.out, &mut b.quality)
        .unwrap();
    run.take(&b, written, false);
    run
}

fn new_stream() -> ZwtvStream {
    ZwtvStream::new(FieldType::Free)
}

/// T6 for one signal on the current backend.
fn check_signal(backend: &str, name: &str, signal: &[f64]) {
    let label = format!("{backend} {name}");
    let batch = loudness_zwtv(signal, FS, FieldType::Free).unwrap();
    let want: Vec<u64> = batch
        .sharpness_din()
        .unwrap()
        .iter()
        .map(|s| s.to_bits())
        .collect();

    let mut chunk_480 = None;
    for (chunking, lens) in chunkings(signal.len()) {
        let label = format!("{label}, {chunking}");
        let got = run_sharpness(&mut new_stream(), signal, &lens, &label);
        assert_eq!(got.s.len(), want.len(), "{label}: frame count");
        for (j, (a, b)) in got.s.iter().zip(&want).enumerate() {
            assert_eq!(
                a,
                b,
                "{label} frame {j}: stream {:e}, batch {:e}",
                f64::from_bits(*a),
                f64::from_bits(*b)
            );
        }
        let quality = run_quality(&mut new_stream(), signal, &lens);
        assert_eq!(got.frames, quality.frames, "{label}: frames");
        assert_eq!(got.quality, quality.quality, "{label}: quality records");
        if chunking == "chunk 480" {
            chunk_480 = Some((lens, got));
        }
    }
    let (lens, reference) = chunk_480.unwrap();

    // S is +0.0 below 0.1 sone and positive from it on.
    let (mut below, mut above) = (0, 0);
    for (j, (frame, &bits)) in reference.frames.iter().zip(&reference.s).enumerate() {
        let (n, s) = (f64::from_bits(frame.1), f64::from_bits(bits));
        if n < 0.1 {
            assert_eq!(bits, 0, "{label} frame {j}: N = {n:e}, S = {s:e}");
            below += 1;
        } else {
            assert!(
                s.is_finite() && s > 0.0,
                "{label} frame {j}: N = {n:e}, S = {s:e}"
            );
            above += 1;
        }
    }
    assert!(above > 0, "{label}: no frame with N >= 0.1");
    if name == "silence then sine" {
        assert!(below > 0, "{label}: no frame with N < 0.1");
    }

    // reset: half the signal, reset, then all of it, as a new stream.
    let mut stream = new_stream();
    let half = &signal[..signal.len() / 2];
    run_sharpness(&mut stream, half, &[half.len()], &label);
    stream.reset();
    let again = run_sharpness(&mut stream, signal, &lens, &label);
    assert_eq!(again.frames, reference.frames, "{label}: reset frames");
    assert_eq!(again.s, reference.s, "{label}: reset sharpness");

    // Repeated flush: Ok(0) and nothing written; the checks still apply.
    let mut b = Buffers::new(2);
    assert_eq!(
        stream.flush_with_sharpness_din(&mut b.out, &mut b.quality, &mut b.s),
        Ok(0),
        "{label}: second flush"
    );
    assert!(b.untouched_from(0), "{label}: second flush wrote");
    assert_eq!(
        stream.flush_with_sharpness_din(&mut b.out, &mut b.quality, &mut []),
        Err(StreamUsageError::OutputCapacity),
        "{label}: flushed stream, empty sharpness buffer"
    );
    assert!(b.untouched_from(0), "{label}: rejected flush wrote");

    check_mixed(&label, signal, &reference);
}

/// T8: a stream that starts with `push` and continues with the sharpness
/// call, and one that alternates `push_with_quality` and the sharpness call,
/// write the frames of `reference` (the sharpness calls throughout, chunks of
/// 480), and the sharpness of `reference` wherever they write it.
fn check_mixed(label: &str, signal: &[f64], reference: &Run) {
    let cap = ZwtvStream::max_frames_for_chunk(480);
    for mix in ["push first", "alternating"] {
        let label = format!("{label}, mixed {mix}");
        let mut stream = new_stream();
        let mut frames = Vec::new();
        let mut compared = 0;
        for (k, chunk) in signal.chunks(480).enumerate() {
            let mut b = Buffers::new(cap);
            let sharpness_call = match mix {
                "push first" => k >= 5,
                _ => k % 2 == 1,
            };
            let written = if sharpness_call {
                stream
                    .push_with_sharpness_din(chunk, &mut b.out, &mut b.quality, &mut b.s)
                    .unwrap()
            } else if mix == "push first" {
                stream.push(chunk, &mut b.out)
            } else {
                stream
                    .push_with_quality(chunk, &mut b.out, &mut b.quality)
                    .unwrap()
            };
            for i in 0..written {
                let index = b.out[i].t_frame_index as usize;
                frames.push(frame_bits(&b.out[i]));
                if sharpness_call {
                    assert_eq!(
                        b.s[i].to_bits(),
                        reference.s[index],
                        "{label}: frame {index}"
                    );
                    compared += 1;
                }
            }
        }
        let mut b = Buffers::new(2);
        let written = stream
            .flush_with_sharpness_din(&mut b.out, &mut b.quality, &mut b.s)
            .unwrap();
        for i in 0..written {
            let index = b.out[i].t_frame_index as usize;
            frames.push(frame_bits(&b.out[i]));
            assert_eq!(
                b.s[i].to_bits(),
                reference.s[index],
                "{label}: flushed frame {index}"
            );
            compared += 1;
        }
        assert_eq!(frames, reference.frames, "{label}: frames");
        assert!(compared > 0, "{label}: nothing compared");
    }
}

/// Forces the scalar backend until dropped, then restores `false`.
struct ForceScalar;

impl ForceScalar {
    fn on() -> Self {
        simd::set_force_scalar(true);
        ForceScalar
    }
}

impl Drop for ForceScalar {
    fn drop(&mut self) {
        simd::set_force_scalar(false);
    }
}

// FORCE_SCALAR is process-global. Keep this integration test file to one
// #[test] so flag changes cannot race another test in this binary. Streams
// are created after each switch: `ZwtvStream::new` picks its backend then.
#[test]
fn stream_sharpness_equals_batch_sharpness_bitwise() {
    let signals = signals();
    let mut asserted = Vec::new();

    {
        let _scalar = ForceScalar::on();
        for (name, signal) in &signals {
            check_signal("scalar", name, signal);
        }
    }
    asserted.push("scalar");

    #[cfg(target_arch = "x86_64")]
    if common::require_avx2_or_skip("stream sharpness T6 avx2") {
        for (name, signal) in &signals {
            check_signal("avx2", name, signal);
        }
        asserted.push("avx2");
    }
    #[cfg(target_arch = "aarch64")]
    if common::require_neon_or_skip("stream sharpness T6 neon") {
        for (name, signal) in &signals {
            check_signal("neon", name, signal);
        }
        asserted.push("neon");
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    eprintln!("stream sharpness T6: no SIMD backend on this architecture");

    eprintln!("stream sharpness T6: asserted {asserted:?}");
}
