mod common;

use soneflow::{
    loudness_zwtv, simd, zwtv_out_frames, FieldType, FrameFlags, FrameQualityV1, StreamFrame,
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

/// Deterministic white noise (xorshift64), uniform, `db` dB SPL RMS.
fn white_noise(db: f64, len: usize) -> Vec<f64> {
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

#[test]
fn stream_specific_matches_batch_bitwise() {
    {
        let _guard = ForceScalar::on();
        matrix("scalar");
    }
    #[cfg(target_arch = "x86_64")]
    if common::require_avx2_or_skip("specific T1") {
        matrix("avx2");
    }
    #[cfg(target_arch = "aarch64")]
    if common::require_neon_or_skip("specific T1") {
        matrix("neon");
    }
}

fn matrix(backend: &str) {
    let mut noise = white_noise(60., 144000);
    for block in noise.chunks_mut(24000).skip(1).step_by(2) {
        block.fill(0.);
    }
    let mut onset = vec![0.; 48000];
    onset.extend(sine(1000., 60., 48000));
    for (name, x) in [
        ("tone", sine(1000., 60., 9600)),
        ("60dB", white_noise(60., 48000)),
        ("20dB", white_noise(20., 48000)),
        ("intermittent", noise),
        ("onset", onset),
        ("silence", vec![0.; 24000]),
    ] {
        check(backend, name, &x, FieldType::Free, 0);
    }
    for (len, tail) in [(4800, 0), (4801, 1), (4824, 1), (4825, 0)] {
        for field in [FieldType::Free, FieldType::Diffuse] {
            check(backend, "tail", &white_noise(60., len), field, tail);
        }
    }
}

fn check(backend: &str, name: &str, x: &[f64], field: FieldType, tail: usize) {
    let batch = loudness_zwtv(x, FS, field).unwrap();
    let total = zwtv_out_frames(x.len());
    if name == "tail" {
        assert_eq!(total, if x.len() == 4800 { 50 } else { 51 });
    }
    for step in [1, 97, 480, 1024, 0] {
        let mut new = ZwtvStream::new(field);
        let mut old = ZwtvStream::new(field);
        for session in 0..2 {
            if session == 1 {
                new.reset();
                old.reset();
            }
            let (mut pos, mut j, mut errors, mut low) = (0, 0, 0, false);
            for n in 0.. {
                let len = if step == 0 {
                    [1, 0, 337, 98, 1024][n % 5]
                } else {
                    step
                };
                let end = (pos + len).min(x.len());
                let flushing = pos == x.len();
                let cap = ZwtvStream::max_frames_for_chunk(end - pos);
                let mut f = vec![sentinel_frame(); cap];
                let mut q = vec![sentinel_quality(); cap];
                let mut h = vec![SENTINEL; cap];
                let mut rows = vec![[SENTINEL; 240]; cap];
                let (mut g, mut r, mut u) = (f.clone(), q.clone(), h.clone());
                let (count, other) = if flushing {
                    (
                        new.flush_with_specific_loudness(&mut f, &mut q, &mut h, &mut rows),
                        old.flush_with_sharpness_din(&mut g, &mut r, &mut u),
                    )
                } else {
                    (
                        new.push_with_specific_loudness(
                            &x[pos..end],
                            &mut f,
                            &mut q,
                            &mut h,
                            &mut rows,
                        ),
                        old.push_with_sharpness_din(&x[pos..end], &mut g, &mut r, &mut u),
                    )
                };
                let count = count.unwrap();
                assert_eq!(other, Ok(count));
                assert_eq!(new.diagnostics(), old.diagnostics());
                for k in 0..count {
                    assert_eq!(f[k].t_frame_index, j as u64);
                    assert_eq!(frame_bits(&f[k]), frame_bits(&g[k]));
                    assert_eq!(q[k], r[k]);
                    assert_eq!(q[k].session_id, session);
                    assert_eq!(h[k].to_bits(), u[k].to_bits());
                    let nonzero = rows[k].iter().any(|&v| v > 0.);
                    low |= f[k].n < 0.1 && nonzero;
                    if flushing {
                        assert!(nonzero);
                        assert_eq!(j, total - 1);
                    }
                    for (i, v) in rows[k].iter().enumerate() {
                        errors +=
                            usize::from(v.to_bits() != batch.n_specific[i * total + j].to_bits());
                    }
                    j += 1;
                }
                for k in count..cap {
                    assert_eq!(frame_bits(&f[k]), frame_bits(&sentinel_frame()));
                    assert_eq!(q[k], sentinel_quality());
                    assert_eq!(h[k].to_bits(), SENTINEL.to_bits());
                    assert!(rows[k].iter().all(|v| v.to_bits() == SENTINEL.to_bits()));
                }
                if flushing {
                    assert_eq!(count, tail);
                    f.fill(sentinel_frame());
                    q.fill(sentinel_quality());
                    h.fill(SENTINEL);
                    rows.fill([SENTINEL; 240]);
                    assert_eq!(
                        new.flush_with_specific_loudness(&mut f, &mut q, &mut h, &mut rows),
                        Ok(0)
                    );
                    assert_eq!(old.flush_with_sharpness_din(&mut g, &mut r, &mut u), Ok(0));
                    assert_eq!(new.diagnostics(), old.diagnostics());
                    assert!(f
                        .iter()
                        .all(|v| frame_bits(v) == frame_bits(&sentinel_frame())));
                    assert!(q.iter().all(|v| *v == sentinel_quality()));
                    assert!(h
                        .iter()
                        .chain(rows.as_flattened())
                        .all(|v| v.to_bits() == SENTINEL.to_bits()));
                    break;
                }
                pos = end;
            }
            println!("{backend} {field:?} {name} len={} step={step} session={session} frames={j} tail={tail} mismatches={errors}",x.len());
            assert_eq!((j, errors), (total, 0));
            if name == "20dB" {
                assert!(low);
            }
        }
    }
}
