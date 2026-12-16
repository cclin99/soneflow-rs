use super::{
    batch_hooks, fast_path_backends, levels_with_backend, test_counters, FpEnv, ParMode,
    SoneflowError, Stage,
};
use crate::zwtv::third_octave_levels::third_octave_levels_with_mode_and_backend;
use crate::NumericFaultReason::{self, NegativeDomain, NonFinite};
use batch_hooks::{BatchDueRecord, BatchHookEvent};
use std::sync::Arc;

type Levels = Result<(Vec<f64>, usize), SoneflowError>;

fn signal(n: usize) -> Vec<f64> {
    (0..n)
        .map(|i| {
            let t = std::f64::consts::TAU * i as f64 / 48_000.0;
            0.02 * (440.0 * t).sin() + 0.01 * (1760.0 * t).cos() + 0.005 * (6400.0 * t).sin()
        })
        .collect()
}

fn event(sample: usize, band: usize, field: usize, value: f64) -> BatchHookEvent {
    BatchHookEvent {
        public_call_id: 0,
        stage: 1,
        sample,
        band,
        field,
        raw_u64: value.to_bits(),
    }
}

fn fault(index: usize, band: usize, reason: NumericFaultReason) -> SoneflowError {
    SoneflowError::InternalNumericFault {
        stage: Stage::Filter,
        reason,
        index,
        band: Some(band),
    }
}

#[track_caller]
fn compare(a: &(Vec<f64>, usize), b: &(Vec<f64>, usize), simd: bool, n: usize) {
    assert_eq!((a.1, a.0.len()), (b.1, b.0.len()));
    for (i, (x, y)) in a.0.iter().zip(&b.0).enumerate() {
        assert_eq!(
            x.to_bits(),
            y.to_bits(),
            "simd={simd} len={n} band={} frame={}",
            i / a.1,
            i % a.1
        );
    }
}

// None leaves the thread schedule uninstalled. Some(&[]) exercises an empty schedule.
#[track_caller]
fn run(
    x: &[f64],
    simd: bool,
    env: FpEnv,
    fast: bool,
    schedule: Option<&[BatchHookEvent]>,
    writes: usize,
) -> Levels {
    let _restore = FpEnv::guard();
    let sink = Arc::new(test_counters::Sink::default());
    let prev = test_counters::attach_thread(Some(sink.clone()));
    if let Some(events) = schedule {
        batch_hooks::install_thread_schedule(events.to_vec());
        batch_hooks::begin_due_log();
    }
    env.set();
    let result = levels_with_backend(x, ParMode::Sequential, simd);
    test_counters::attach_thread(prev);
    if let Some(events) = schedule {
        let count = batch_hooks::executed_writes();
        let due = batch_hooks::take_due_log();
        batch_hooks::clear_thread_schedule();
        assert_eq!(count, writes, "simd={simd} env={env:?} {events:?}");
        // Sequential dispatch visits units in order. All writes at one
        // sample in a unit share a single due record.
        let mut expected = Vec::new();
        if fast {
            let width = if simd { 4 } else { 1 };
            for e in &events[..writes] {
                expected.push(BatchDueRecord {
                    public_call_id: 0,
                    stage: 1,
                    band: e.band / width * width,
                    index: e.sample,
                    due: true,
                });
            }
            expected.sort_by_key(|r| (r.band, r.index));
            expected.dedup();
        }
        assert_eq!(due, expected, "simd={simd} env={env:?} {events:?}");
    }
    let c = sink.snapshot();
    let counts = [
        c.scalar_qualified,
        c.scalar_unqualified,
        c.simd_qualified,
        c.simd_unqualified,
    ];
    let mut expected = [0; 4];
    expected[2 * usize::from(simd) + usize::from(!fast)] = if simd { 7 } else { 28 };
    assert_eq!(counts, expected, "simd={simd} env={env:?}");
    result
}

#[test]
fn t3_unhooked_levels_match_independent_filter_bank() {
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    let x = signal(4848);
    for &simd in fast_path_backends() {
        for n in (1..=97).chain(4800..=4848) {
            for (env, fast) in [
                (FpEnv::DEFAULT, true),
                (FpEnv::DEFAULT.checked_twin(), false),
            ] {
                env.set();
                let expected =
                    third_octave_levels_with_mode_and_backend(&x[..n], ParMode::Sequential, simd);
                let actual = run(&x[..n], simd, env, fast, None, 0).unwrap();
                compare(&actual, &expected, simd, n);
            }
        }
    }
}

#[track_caller]
fn pair(
    x: &[f64],
    events: &[BatchHookEvent],
    writes: usize,
    error: Option<SoneflowError>,
    overflow: bool,
) {
    for &simd in fast_path_backends() {
        for env in [FpEnv::DEFAULT, FpEnv::FLUSH] {
            // checked_twin unmasks overflow on x86. Actual overflows need
            // a masked, unqualified environment and normal inputs.
            let checked = if overflow {
                if env == FpEnv::FLUSH {
                    continue;
                }
                FpEnv::UNQUALIFIED_NO_FLUSH
            } else {
                env.checked_twin()
            };
            let a = run(x, simd, env, true, Some(events), writes);
            let b = run(x, simd, checked, false, Some(events), writes);
            if let Some(ref expected) = error {
                for result in [&a, &b] {
                    assert_eq!(
                        result.as_ref().err(),
                        Some(expected),
                        "len={} simd={simd} env={env:?} {events:?}",
                        x.len()
                    );
                }
            } else {
                let (a, b) = (a.unwrap(), b.unwrap());
                compare(&a, &b, simd, x.len());
                if events.is_empty() {
                    compare(
                        &a,
                        &run(x, simd, env, true, None, 0).unwrap(),
                        simd,
                        x.len(),
                    );
                    compare(
                        &b,
                        &run(x, simd, checked, false, None, 0).unwrap(),
                        simd,
                        x.len(),
                    );
                }
            }
        }
    }
}

const LENGTHS: [usize; 8] = [1, 17, 24, 47, 48, 49, 240, 4800];
const BANDS: [usize; 5] = [0, 3, 4, 26, 27];
const NEG_TINY: f64 = f64::from_bits(0x8000_0000_0000_0001);

fn positions(n: usize) -> Vec<usize> {
    let mut at = vec![0, 1, 23, 24, 25, 47, 48, n - 1];
    at.retain(|&i| i < n);
    at.sort_unstable();
    at.dedup();
    at
}

#[test]
fn t2_hooked_finite_blocks_and_empty_schedule() {
    for n in LENGTHS {
        let x = signal(n);
        pair(&x, &[], 0, None, false);
        for field in 0..9 {
            for value in [-0.0, 0.001, NEG_TINY] {
                if field >= 6 && value.to_bits() == NEG_TINY.to_bits() {
                    continue;
                }
                let mut events = Vec::new();
                for i in positions(n) {
                    for band in BANDS {
                        events.push(event(i, band, field, value));
                    }
                }
                pair(&x, &events, events.len(), None, false);
            }
        }
    }
    let x = signal(240);
    pair(
        &x,
        &[
            event(1, 3, 0, 0.125),
            event(1, 3, 8, 0.25),
            event(25, 3, 6, 0.5),
            event(47, 3, 7, 0.25),
        ],
        4,
        None,
        false,
    );
}

#[test]
fn t2_hooked_entry_faults() {
    for n in LENGTHS {
        let x = signal(n);
        for (j, i) in positions(n).into_iter().enumerate() {
            for (k, band) in BANDS.into_iter().enumerate() {
                // Rotate fields across the boundary positions. Use single
                // faults so another lane cannot mask the expected error.
                for (field, value, reason) in [
                    ((j + k) % 9, f64::NAN, NonFinite),
                    (6 + (j + k) % 3, NEG_TINY, NegativeDomain),
                ] {
                    pair(
                        &x,
                        &[event(i, band, field, value)],
                        1,
                        Some(fault(i, band, reason)),
                        false,
                    );
                }
            }
        }
    }
    let x = signal(49);
    pair(
        &x,
        &[event(24, 3, 0, f64::NAN), event(24, 0, 6, NEG_TINY)],
        2,
        Some(fault(24, 0, NegativeDomain)),
        false,
    );
}

#[test]
fn t2_hooked_overflow_replay() {
    let mut x = signal(240);
    for band in 0..4 {
        pair(
            &x,
            &[event(24, band, 8, 1.5e299)],
            1,
            Some(fault(24, band, NonFinite)),
            true,
        );
    }
    pair(
        &x,
        &[event(24, 3, 8, 1.5e299), event(24, 0, 8, 1.5e299)],
        2,
        Some(fault(24, 0, NonFinite)),
        true,
    );
    pair(
        &x,
        &[event(1, 4, 0, 0.125), event(25, 4, 0, 1e155)],
        2,
        Some(fault(25, 4, NonFinite)),
        true,
    );
    x[100] = f64::MAX;
    pair(
        &x,
        &[event(200, 0, 0, 0.5)],
        0,
        Some(fault(100, 0, NonFinite)),
        true,
    );
}
