use super::*;
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};
use sharpness_tests::{sine, t6_signals, tone, white_noise};
use stream_hooks::StreamHookEvent;
use test_stream_hooks as log;
const MARK: f64 = -99.;
type Row = [f64; 240];

#[derive(Debug, PartialEq)]
struct Point {
    frame: (u64, u64, u64, u32, u32),
    q: FrameQualityV1,
    h: u64,
    row: [u64; 240],
}
struct Buffers {
    f: Vec<StreamFrame>,
    q: Vec<FrameQualityV1>,
    h: Vec<f64>,
    r: Vec<Row>,
}
impl Buffers {
    fn new([a, b, c, d]: [usize; 4]) -> Self {
        Self {
            f: vec![
                StreamFrame {
                    n: MARK,
                    n_phon: MARK,
                    t_frame_index: u64::MAX,
                    _reserved: 42,
                    flags: FrameFlags::WARMUP
                };
                a
            ],
            q: vec![
                FrameQualityV1 {
                    version: 42,
                    ..Default::default()
                };
                b
            ],
            h: vec![MARK; c],
            r: vec![[MARK; 240]; d],
        }
    }
    fn call(
        &mut self,
        z: &mut ZwtvStream,
        x: Option<&[f64]>,
        mode: usize,
    ) -> Result<usize, StreamUsageError> {
        let Self { f, q, h, r } = self;
        match (x, mode) {
            (Some(x), 0) => Ok(z.push(x, f)),
            (None, 0) => Ok(z.flush(f)),
            (Some(x), 1) => z.push_with_quality(x, f, q),
            (None, 1) => z.flush_with_quality(f, q),
            (Some(x), 2) => z.push_with_sharpness_din(x, f, q, h),
            (None, 2) => z.flush_with_sharpness_din(f, q, h),
            (Some(x), _) => z.push_with_specific_loudness(x, f, q, h, r),
            (None, _) => z.flush_with_specific_loudness(f, q, h, r),
        }
    }
    fn check(&self, n: usize) {
        let empty = Self::new([1; 4]);
        assert!(self.f[n..].iter().all(|f| *f == empty.f[0]));
        assert!(self.q[n..].iter().all(|q| *q == empty.q[0]));
        assert!(self.h[n..]
            .iter()
            .chain(self.r[n..].as_flattened())
            .all(|v| *v == MARK));
    }
    fn point(&self, k: usize) -> Point {
        let f = self.f[k];
        Point {
            frame: (
                f.t_frame_index,
                f.n.to_bits(),
                f.n_phon.to_bits(),
                f.flags.bits(),
                f._reserved,
            ),
            q: self.q[k],
            h: self.h[k].to_bits(),
            row: self.r[k].map(f64::to_bits),
        }
    }
}
#[derive(Default, PartialEq, Debug)]
struct Run {
    points: Vec<Point>,
    calls: Vec<(usize, DiagnosticSnapshotV1)>,
    computed_fallback: usize,
    skipped_fallback: usize,
}
fn call(z: &mut ZwtvStream, x: Option<&[f64]>, mode: usize, run: &mut Run) {
    let start = *z.emitter.emitted_internal_mut();
    let mut b = Buffers::new([x.map_or(2, |v| ZwtvStream::max_frames_for_chunk(v.len())); 4]);
    log::start_trace();
    let n = b.call(z, x, mode).unwrap();
    b.check(n);
    let trace = log::take_trace();
    let session = z.diagnostics().session_id;
    let finish = *z.emitter.emitted_internal_mut();
    assert_eq!(trace.ticks.len() as u64, finish - start);
    let mut events = trace.calculations.iter();
    let (mut k, mut expected) = (0, 0);
    for (tick, (id, index, reached, ok)) in (start..finish).zip(trace.ticks) {
        assert_eq!((id, index), (session, tick));
        if tick % 4 != 0 {
            continue;
        }
        let p = b.point(k);
        assert_eq!(p.frame.0, tick / 4);
        if mode >= 1 {
            assert_eq!((p.q.session_id, p.q.t_frame_index), (session, tick / 4));
        }
        let fallback = p.q.quality_bits & 1 != 0;
        if mode >= 1 && !ok {
            assert!(fallback);
        }
        if mode >= 2 && reached {
            expected += 1;
            let (sid, i, row) = events.next().unwrap();
            assert_eq!((*sid, *i), (session, tick));
            if fallback && ok && row.iter().any(|v| *v > 0.) {
                run.computed_fallback += 1;
            }
            if mode == 3 && !fallback {
                assert_eq!(p.row, row.map(f64::to_bits));
            }
        } else if fallback {
            run.skipped_fallback += 1;
        }
        if mode == 3 && fallback {
            assert_eq!(p.row, [0; 240]);
            assert_eq!(p.q.quality_bits, 3);
        }
        run.points.push(p);
        k += 1;
    }
    assert_eq!(k, n);
    assert!(events.next().is_none());
    assert_eq!(log::spec_calcs(), expected);
    run.calls.push((n, z.diagnostics()));
}
fn event(stage: u32, sample: usize, value: f64) -> StreamHookEvent {
    StreamHookEvent {
        public_call_id: 0,
        sample,
        stage,
        band: 0,
        field: 0,
        raw_u64: value.to_bits(),
    }
}
fn run(simd: bool, x: &[f64], mode: usize, events: &[StreamHookEvent], tail: bool) -> Run {
    let mut z = ZwtvStream::with_backend(FieldType::Free, simd);
    log::reset();
    stream_hooks::install_schedule(events.to_vec());
    let mut r = Run::default();
    call(&mut z, Some(x), mode, &mut r);
    assert_eq!(stream_hooks::executed_writes(), events.len());
    stream_hooks::clear_schedule();
    if tail {
        z.emitter.inject_numeric(2, 0, 0, f64::NAN);
    }
    call(&mut z, None, mode, &mut r);
    if tail {
        assert_eq!(r.calls.last().unwrap().0, 1);
        assert_eq!(r.points.last().unwrap().q.quality_bits, 3);
    }
    call(&mut z, None, mode, &mut r);
    assert_eq!(r.calls.last().unwrap().0, 0);
    assert_eq!(r.points.len(), crate::zwtv_out_frames(x.len()));
    r
}
fn paired(simd: bool, x: &[f64], events: &[StreamHookEvent], tail: bool) -> Run {
    let old = run(simd, x, 2, events, tail);
    let new = run(simd, x, 3, events, tail);
    assert_eq!(old.calls, new.calls);
    for (a, b) in old.points.iter().zip(&new.points) {
        assert_eq!((a.frame, a.q, a.h), (b.frame, b.q, b.h));
    }
    new
}
fn recovered(r: &Run) {
    let first = r.points.iter().position(|p| p.q.quality_bits == 3).unwrap();
    assert!(first > 0 && r.points[first - 1].row != [0; 240]);
    assert!(r.points[first + 1..]
        .iter()
        .any(|p| p.q.quality_bits == 2 && p.row != [0; 240]));
}
#[test]
fn t3a_faults_and_t4_tick_accounting() {
    let _guard = FpEnv::guard();
    let x = tone();
    for &simd in fast_path_backends() {
        for stage in [0, 1, 2, 3, 5] {
            for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
                let schedule: Vec<_> = (stage != 0)
                    .then(|| event(stage, 1540, bad))
                    .into_iter()
                    .collect();
                FpEnv::DEFAULT.set();
                let fast = paired(simd, &x, &schedule, false);
                let c = log::snapshot();
                assert!(c.spec_blocks > 0);
                if stage != 0 {
                    recovered(&fast);
                    assert!(fast.skipped_fallback > 0);
                    if stage == 1 {
                        assert!(c.entry_due_replays > 0);
                    } else {
                        assert!(c.downstream_restarts > 0);
                    }
                    let clean = run(simd, &x, 3, &[], false);
                    assert_eq!(fast.points[..16], clean.points[..16]);
                }
                FpEnv::DEFAULT.checked_twin().set();
                let checked = paired(simd, &x, &schedule, false);
                assert!(log::snapshot().env_fallbacks > 0);
                if stage != 0 {
                    recovered(&checked);
                }
                assert_eq!(checked, fast);
            }
        }
    }
}
#[test]
fn t3b_cold_replay() {
    let _guard = FpEnv::guard();
    FpEnv::DEFAULT.set();
    for &simd in fast_path_backends() {
        let mut x = tone();
        let clean = run(simd, &x, 3, &[], false);
        x[4000] = f64::MAX;
        let r = paired(simd, &x, &[], false);
        assert!(log::snapshot().cold_replays > 0);
        assert_eq!(r.points[..40], clean.points[..40]);
        assert!(r.points[..40].iter().any(|p| p.row != [0; 240]));
        recovered(&r);
    }
}
#[test]
fn t3c_nonfinite_samples() {
    let _guard = FpEnv::guard();
    for &simd in fast_path_backends() {
        for v in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            FpEnv::DEFAULT.set();
            let mut x = tone();
            x[4000] = 0.;
            let zero = run(simd, &x, 3, &[], false);
            x[4000] = v;
            let fast = paired(simd, &x, &[], false);
            FpEnv::DEFAULT.checked_twin().set();
            let checked = paired(simd, &x, &[], false);
            assert_eq!(fast, checked);
            let mut hit = false;
            for (mut a, b) in fast.points.into_iter().zip(zero.points) {
                assert_eq!(a.q.quality_bits, 0);
                let mask = FrameFlags::NONFINITE_INPUT.bits();
                if a.frame.3 & mask != 0 {
                    hit |= a.row != [0; 240];
                    a.frame.3 &= !mask;
                }
                assert_eq!(a, b);
            }
            assert!(hit);
        }
    }
}
#[test]
fn t3d_pending_and_tail() {
    let _guard = FpEnv::guard();
    for &simd in fast_path_backends() {
        for env in [FpEnv::DEFAULT, FpEnv::DEFAULT.checked_twin()] {
            env.set();
            let x = sine(1000., 90., 4801);
            let pending = paired(simd, &x, &[event(3, 1465, f64::NAN)], false);
            assert!(pending.computed_fallback > 0);
            let current = paired(simd, &x, &[event(3, 1540, f64::NAN)], false);
            assert!(current.skipped_fallback > 0);
            let tail = paired(simd, &x, &[], true);
            assert!(tail.skipped_fallback > 0);
        }
    }
}
#[test]
fn t4_all_entries() {
    let _guard = FpEnv::guard();
    for env in [FpEnv::DEFAULT, FpEnv::DEFAULT.checked_twin()] {
        env.set();
        for mode in 0..4 {
            let mut z = ZwtvStream::new(FieldType::Free);
            let mut r = Run::default();
            call(&mut z, Some(&[]), mode, &mut r);
            assert_eq!(r.calls[0].0, 0);
            call(&mut z, Some(&tone()[..4801]), mode, &mut r);
            call(&mut z, None, mode, &mut r);
            call(&mut z, None, mode, &mut r);
            assert_eq!(r.calls[2].0, 1);
            assert_eq!(r.calls[3].0, 0);
        }
    }
}

#[test]
fn t3d_failed_result_is_never_copied() {
    let mut dst = [-1.; 240];
    let record = FrameQualityV1 {
        quality_bits: 3,
        ..Default::default()
    };
    sink::write_specific(&mut dst, &[2.; 240], record);
    assert_eq!(dst.map(f64::to_bits), [0; 240]);
}
fn state(z: &mut ZwtvStream) -> impl PartialEq + std::fmt::Debug + use<> {
    (
        z.consumed_samples,
        z.tol.sample_phase,
        *z.emitter.emitted_internal_mut(),
        z.emitter.held_bits(),
        z.flushed,
        z.residual_flags(),
        z.diagnostics(),
        z.tol.kernel_numeric_bits(),
    )
}
fn primed(simd: bool) -> ZwtvStream {
    let mut z = ZwtvStream::with_backend(FieldType::Free, simd);
    let mut b = Buffers::new([3; 4]);
    assert_eq!(b.call(&mut z, Some(&[0.01; 97]), 3), Ok(1));
    b.check(1);
    z
}
fn reject(z: &mut ZwtvStream, x: Option<&[f64]>, sizes: [usize; 4], error: StreamUsageError) {
    let before = state(z);
    let mut b = Buffers::new(sizes);
    assert_eq!(b.call(z, x, 3), Err(error));
    assert_eq!(state(z), before);
    b.check(0);
}
fn retry(z: &mut ZwtvStream, x: Option<&[f64]>, simd: bool) {
    let mut other = primed(simd);
    let (mut a, mut b) = (Run::default(), Run::default());
    for input in [x, None] {
        call(z, input, 3, &mut a);
        call(&mut other, input, 3, &mut b);
    }
    assert_eq!(a, b);
}
#[test]
fn t2_atomic_checks() {
    use StreamUsageError::*;
    let _guard = FpEnv::guard();
    let rn = FpEnv::DEFAULT;
    let down = rn.rounding(Rounding::Down);
    for &simd in fast_path_backends() {
        for x in [
            Some(&[0.02; 480][..]),
            Some(&[][..]),
            Some(&[0.1][..]),
            None,
        ] {
            let cap = x.map_or(1, |a| ZwtvStream::max_frames_for_chunk(a.len()));
            for i in 0..4 {
                for multiple in [false, true] {
                    rn.set();
                    let mut z = primed(simd);
                    let mut sizes = [cap; 4];
                    sizes[i] -= 1;
                    if multiple {
                        sizes[i..].fill(cap - 1);
                        down.set();
                    }
                    reject(
                        &mut z,
                        x,
                        sizes,
                        if i == 1 {
                            QualityCapacity
                        } else {
                            OutputCapacity
                        },
                    );
                    rn.set();
                    retry(&mut z, x, simd);
                }
            }
            for (creation, call_bad) in [(false, true), (true, false), (true, true)] {
                rn.set();
                let mut z = if creation {
                    down.set();
                    ZwtvStream::with_backend(FieldType::Free, simd)
                } else {
                    primed(simd)
                };
                if call_bad {
                    down.set();
                } else {
                    rn.set();
                }
                reject(&mut z, x, [cap; 4], UnsupportedRoundingMode { creation });
                rn.set();
                if !creation {
                    retry(&mut z, x, simd);
                }
            }
            rn.set();
            let mut z = primed(simd);
            *z.emitter.emitted_internal_mut() = u64::MAX;
            reject(&mut z, x, [0; 4], TimelineExhausted);
            z.flushed = true;
            reject(
                &mut z,
                x,
                [0; 4],
                if x.is_some() {
                    AfterFlush
                } else {
                    TimelineExhausted
                },
            );
        }
        rn.set();
        let mut z = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut b = Buffers::new([2; 4]);
        for x in [&[][..], &[0.1][..], &[0.1; 23][..]] {
            assert_eq!(b.call(&mut z, Some(x), 3), Ok(0));
            b.check(0);
        }
        assert_eq!(b.call(&mut z, Some(&[0.1]), 3), Ok(1));
        b.check(1);
        let mut b = Buffers::new([1; 4]);
        assert_eq!(b.call(&mut z, None, 3), Ok(0));
        b.check(0);
        reject(&mut z, None, [1, 1, 1, 0], OutputCapacity);
        down.set();
        reject(
            &mut z,
            None,
            [1; 4],
            UnsupportedRoundingMode { creation: false },
        );
        rn.set();
        assert_eq!(b.call(&mut z, None, 3), Ok(0));
        b.check(0);
        reject(&mut z, Some(&[]), [0; 4], AfterFlush);
    }
}
#[test]
fn t5_mixed() {
    let x = white_noise(60., 4801);
    let reference = run(false, &x, 3, &[], false);
    for end in 0..4 {
        let mut z = ZwtvStream::with_backend(FieldType::Free, false);
        let mut r = Run::default();
        for (chunk, mode) in x
            .chunks(480)
            .enumerate()
            .map(|(i, c)| (c, i % 4))
            .chain(std::iter::once((&[][..], end)))
        {
            let start = r.points.len();
            call(&mut z, (!chunk.is_empty()).then_some(chunk), mode, &mut r);
            for p in &r.points[start..] {
                let target = &reference.points[p.frame.0 as usize];
                assert_eq!(p.frame, target.frame);
                if mode >= 1 {
                    assert_eq!(p.q, target.q);
                }
                if mode >= 2 {
                    assert_eq!(p.h, target.h);
                }
                if mode == 3 {
                    assert_eq!(p, target);
                }
            }
        }
        assert_eq!(r.points.len(), 51);
        assert_eq!(r.calls.last().unwrap().0, 1);
        assert_eq!(z.diagnostics(), reference.calls.last().unwrap().1);
    }
}
fn after_reset(mode: usize, summary: bool, fault: bool) -> Run {
    let mut z = ZwtvStream::new(FieldType::Free);
    let mut first = Run::default();
    call(&mut z, Some(&tone()), mode, &mut first);
    if mode == 3 {
        assert!(first.points.last().unwrap().row != [0; 240]);
    }
    let before = z.diagnostics();
    if summary {
        assert_eq!(z.reset_with_diagnostics(), Ok(before));
    } else {
        z.reset();
    }
    assert_eq!(z.diagnostics().session_id, before.session_id + 1);
    let mut r = Run::default();
    if fault {
        call(&mut z, Some(&[0.01]), mode, &mut r);
        z.emitter.inject_numeric(2, 0, 0, f64::NAN);
    } else {
        call(&mut z, Some(&tone()), mode, &mut r);
    }
    call(&mut z, None, mode, &mut r);
    if fault {
        assert_eq!(r.points[0].q.quality_bits, 3);
    } else {
        assert_eq!(r.points.len(), first.points.len());
        for (a, b) in r.points.iter().zip(first.points) {
            assert_eq!((a.frame, a.h, a.row), (b.frame, b.h, b.row));
        }
    }
    r
}
#[test]
fn t5_reset_sessions() {
    let _guard = FpEnv::guard();
    for summary in [false, true] {
        FpEnv::DEFAULT.set();
        for fault in [false, true] {
            let mut new = after_reset(3, summary, fault);
            let old = after_reset(2, summary, fault);
            for p in &mut new.points {
                p.row = [MARK.to_bits(); 240];
            }
            assert_eq!(new, old);
        }
        FpEnv::DEFAULT.rounding(Rounding::Down).set();
        let mut invalid = ZwtvStream::new(FieldType::Free);
        FpEnv::DEFAULT.set();
        if summary {
            invalid.reset_with_diagnostics().unwrap();
        } else {
            invalid.reset();
        }
        reject(
            &mut invalid,
            None,
            [1; 4],
            StreamUsageError::UnsupportedRoundingMode { creation: true },
        );
    }
}
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
fn stream_specific_loudness(simd: bool, x: &[f64]) -> (Vec<Row>, usize) {
    let _guard = FpEnv::guard();
    FpEnv::DEFAULT.set();
    log::reset_backend();
    let r = run(simd, x, 3, &[], false);
    (
        r.points
            .into_iter()
            .map(|p| p.row.map(f64::from_bits))
            .collect(),
        log::simd_fast_blocks(),
    )
}
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn t8_specific_simd_parity() {
    use crate::numeric_guard::test_env::require_simd_or_skip;
    if !require_simd_or_skip("t8_specific_simd_parity") {
        return;
    }
    let (rtol, atol) = (1e-10, 1e-12);
    let mut simd_blocks = Vec::new();
    for (name, signal) in sharpness_tests::e1_3_signals::end_to_end_signals() {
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

#[test]
fn t9_extreme_rows() {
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

    FpEnv::DEFAULT.set();
    for &simd in fast_path_backends() {
        for (_, x) in &signals {
            let r = run(simd, x, 3, &[], false);
            finite(&r);
        }
        for stage in [2, 3] {
            for band in [0, 10, 20] {
                for value in [
                    crate::numeric_guard::CORE_MAX,
                    crate::numeric_guard::CORE_MAX / 2.,
                ] {
                    let mut e = event(stage, 1540, value);
                    e.band = band;
                    let r = run(simd, &tone(), 3, &[e], false);
                    assert!(r.points.iter().all(|p| p.q.quality_bits == 0));
                    finite(&r);
                }
            }
        }
    }
}
fn finite(r: &Run) {
    assert!(!r.points.is_empty());
    for p in &r.points {
        assert!(p
            .row
            .map(f64::from_bits)
            .iter()
            .all(|v| v.is_finite() && *v >= 0.));
    }
}
