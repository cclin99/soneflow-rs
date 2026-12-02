//! The floating-point environment of the batch workers (WP4a T10, T11).
//!
//! Every stage call runs in a one-thread Rayon pool, so the counts are exact,
//! and the environment is set inside that worker thread (in its start
//! handler and again inside `install`), never inherited from the test thread.
use super::levels::levels_with_backend;
use super::nonlinear::nonlinear_with_backend;
use super::test_counters::{self, TolDispatchCounts};
use super::{temporal, validate_slopes_chunks};
use crate::error::SoneflowError;
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};
use crate::zwtv::nonlinear_decay::NlInit;
use crate::zwtv::par::ParMode;
use std::hint::black_box;
use std::sync::Arc;

/// Internal frames of the NL input; the slopes stage runs `N_TIME / 4` tasks.
const N_TIME: usize = 200;

/// The output bits of the four stages: levels, NL, total loudness, specific
/// loudness, temporal weighting.
type StageBits = [Vec<u64>; 5];

fn bits(x: &[f64]) -> Vec<u64> {
    x.iter().map(|v| v.to_bits()).collect()
}

/// A 1 kHz burst, then silence long enough for the high bands of the filter
/// bank to decay into the subnormal range.
fn burst_then_silence() -> Vec<f64> {
    (0..4_800)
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

/// NL input: ordinary values, then a tail of subnormal ones (zero under FZ).
fn core_with_subnormal_tail() -> Vec<f64> {
    (0..21 * N_TIME)
        .map(|i| {
            if i % N_TIME < N_TIME / 2 {
                0.25 + ((i % 13) as f64) * 0.05
            } else {
                f64::from_bits(1 + (i % 7) as u64)
            }
        })
        .collect()
}

/// The four checked stages on this thread: levels of `signal`; NL of `core`
/// (validated), then slopes and temporal weighting of its result.
#[inline(never)]
fn run_stages(signal: &[f64], core: &[f64], avx2: bool) -> Result<StageBits, SoneflowError> {
    let (levels, _) = levels_with_backend(black_box(signal), ParMode::Rayon, avx2)?;
    let nl = nonlinear_with_backend(
        black_box(core),
        N_TIME,
        ParMode::Rayon,
        NlInit::Zero,
        true,
        avx2,
    )?;
    let mut loud = Vec::new();
    let mut spec = Vec::new();
    let mut unq = crate::zwtv::slopes::slopes_into_d0(&nl, N_TIME, &mut loud, &mut spec);
    validate_slopes_chunks(&loud, &spec, &mut unq)?;
    let tw = temporal(&loud)?;
    Ok([
        bits(&levels),
        bits(&nl),
        bits(&loud),
        bits(&spec),
        bits(&tw),
    ])
}

/// `run_stages` in a one-thread pool whose worker sets `env` itself.
fn run_in_worker(
    env: FpEnv,
    signal: &[f64],
    core: &[f64],
    avx2: bool,
) -> (StageBits, TolDispatchCounts) {
    let sink = Arc::new(test_counters::Sink::default());
    let worker_sink = Arc::clone(&sink);
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .start_handler(move |_| {
            env.set();
            test_counters::attach_thread(Some(Arc::clone(&worker_sink)));
        })
        .build()
        .unwrap();
    let res = pool.install(|| {
        env.set();
        let res = run_stages(signal, core, avx2);
        FpEnv::DEFAULT.set();
        res
    });
    let out = res.unwrap_or_else(|e| panic!("worker {env:#x} avx2={avx2}: {e:?}"));
    (out, sink.snapshot())
}

/// Every unit of the four stages took the qualified path with all its frames
/// fast (`qualified`), or none did (counts as in `order1`, `order2` and
/// `order6`).
fn assert_paths(c: &TolDispatchCounts, avx2: bool, qualified: bool, label: &str) {
    let (q, u) = (usize::from(qualified), usize::from(!qualified));
    if avx2 {
        assert_eq!(
            (c.avx2_qualified, c.avx2_unqualified),
            (7 * q, 7 * u),
            "levels {label}"
        );
        assert_eq!(c.avx2_fast_blocks, 7 * q, "levels fast blocks {label}");
        assert_eq!(
            (c.nl_avx2_qualified, c.nl_avx2_unqualified),
            (5 * q, 5 * u),
            "NL groups {label}"
        );
        assert_eq!(
            c.nl_avx2_fast_frames,
            5 * N_TIME * q,
            "NL fast frames {label}"
        );
        assert_eq!(
            (c.nl_scalar_qualified, c.nl_scalar_unqualified),
            (q, u),
            "NL tail band {label}"
        );
        assert_eq!(
            c.nl_scalar_fast_frames,
            N_TIME * q,
            "NL tail frames {label}"
        );
    } else {
        assert_eq!(
            (c.scalar_qualified, c.scalar_unqualified),
            (28 * q, 28 * u),
            "levels {label}"
        );
        assert_eq!(c.scalar_fast_blocks, 28 * q, "levels fast blocks {label}");
        assert_eq!(
            (c.nl_scalar_qualified, c.nl_scalar_unqualified),
            (21 * q, 21 * u),
            "NL bands {label}"
        );
        assert_eq!(
            c.nl_scalar_fast_frames,
            21 * N_TIME * q,
            "NL fast frames {label}"
        );
    }
    let tasks = N_TIME / 4;
    assert_eq!(
        (c.slopes_qualified, c.slopes_unqualified),
        (tasks * q, tasks * u),
        "slopes {label}"
    );
    assert_eq!(
        c.slopes_unqual_validated,
        tasks * u,
        "slopes validated {label}"
    );
    assert_eq!((c.tw_qualified, c.tw_unqualified), (q, u), "TW {label}");
    assert_eq!(c.tw_fast_frames, N_TIME * q, "TW fast frames {label}");
}

/// T10: qualification is decided per unit, from the worker's own environment.
/// A worker that sets an unqualified environment runs every unit of the four
/// stages checked; where that environment cannot change a finite result
/// (aarch64 DN; an enabled trap that never fires) the output bits equal those
/// of a qualified worker. Directed rounding changes the results, so there
/// only the paths are checked. The qualified worker's counts come last.
#[test]
fn worker_environment_decides_each_batch_unit() {
    let _restore = FpEnv::guard();
    let signal = burst_then_silence();
    let core = core_with_subnormal_tail();
    for &avx2 in fast_path_backends() {
        let (qualified_out, qualified_counts) = run_in_worker(FpEnv::DEFAULT, &signal, &core, avx2);
        let mut unqualified = vec![
            (FpEnv::DEFAULT.rounding(Rounding::Down), false),
            (FpEnv::DEFAULT.rounding(Rounding::Up), false),
            (FpEnv::DEFAULT.rounding(Rounding::TowardZero), false),
        ];
        #[cfg(target_arch = "aarch64")]
        unqualified.push((FpEnv::UNQUALIFIED_NO_FLUSH, true));
        if let Some(trap) = FpEnv::DEFAULT.trap_enabled() {
            unqualified.push((trap, true));
        }
        for (env, same_bits) in unqualified {
            let (out, counts) = run_in_worker(env, &signal, &core, avx2);
            let label = format!("worker {env:#x}, avx2={avx2}");
            assert_paths(&counts, avx2, false, &label);
            if same_bits {
                assert!(out == qualified_out, "{label}: output bits differ");
            }
        }
        assert_paths(
            &qualified_counts,
            avx2,
            true,
            &format!("worker {:#x}, avx2={avx2}", FpEnv::DEFAULT),
        );
    }
}

/// T11: a worker with flushing on (aarch64 FZ; x86_64 FTZ and DAZ) qualifies:
/// all four stages take the fast path, with the bits of the checked path in
/// the same environment (`checked_twin`). The signal decays into the
/// subnormal range and the NL input ends in subnormals, so flushing acts.
#[test]
fn flushing_worker_takes_every_batch_fast_path_bit_exactly() {
    let _restore = FpEnv::guard();
    let signal = burst_then_silence();
    let core = core_with_subnormal_tail();
    for &avx2 in fast_path_backends() {
        let twin = FpEnv::FLUSH.checked_twin();
        let (fast_out, fast_counts) = run_in_worker(FpEnv::FLUSH, &signal, &core, avx2);
        let (checked_out, checked_counts) = run_in_worker(twin, &signal, &core, avx2);
        assert_paths(
            &checked_counts,
            avx2,
            false,
            &format!("twin {twin:#x}, avx2={avx2}"),
        );
        for (stage, (fast, checked)) in fast_out.iter().zip(&checked_out).enumerate() {
            assert!(fast == checked, "stage {stage} bits differ (avx2={avx2})");
        }
        assert_paths(
            &fast_counts,
            avx2,
            true,
            &format!("worker {:#x}, avx2={avx2}", FpEnv::FLUSH),
        );
    }
}
