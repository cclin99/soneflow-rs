//! Fault coordinates outside group 0 and lane 0, the fast path's per-lane
//! non-finite detection, and the path counters of the nonlinear decay stage
//! (WP4b G3b, the 26 gaps of the E1.11 mutation run).
//!
//! Every test goes through `levels_with_backend` or `nonlinear_with_backend`
//! with no hook scheduled, so the product kernels run as they do outside the
//! tests; each one runs the scalar backend and, where the CPU has it, the
//! SIMD backend (AVX2 on x86_64, NEON on aarch64), and the scalar backend's
//! result is the expected one.
//!
//! The filter-bank tests marked *out of range* drive a band to the f64 limits
//! (sample amplitudes near 1e150, levels near 3080 dB): physically
//! meaningless, they check the defensive contract that any finite sample is
//! accepted and an overflow is reported with its exact coordinate instead of
//! reaching the output. The 120 dB limit does not apply here: it sits in
//! `core/main_loudness`, after this stage.
use super::levels::levels_with_backend;
use super::nonlinear::nonlinear_with_backend;
use super::test_counters::{self, Sink, TolDispatchCounts};
use crate::error::{NumericFaultReason as Reason, NumericFaultStage as Stage, SoneflowError};
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv};
use crate::tables::TOB_GAIN;
use crate::zwtv::nonlinear_decay::NlInit;
use crate::zwtv::par::ParMode;
use crate::zwtv::third_octave_levels::{intensity_to_db, TolBandState};
use std::sync::Arc;

/// `third_octave_levels/coeffs.rs:8` (private there).
const REF_INTENSITY: f64 = 4e-10;
/// `zwtv/grid.rs` `DEC_FACTOR`: one level every 24 samples.
const DEC: usize = 24;
/// Bands of the nonlinear decay stage: five SIMD groups of four and the scalar band 20.
const NL_BANDS: usize = 21;

/// The smallest intensity whose level overflows: `intensity_to_db` divides
/// the intensity by `REF_INTENSITY`, which is infinite above
/// `f64::MAX * REF_INTENSITY` (about 7.19e298).
fn level_overflow_intensity() -> f64 {
    f64::MAX * REF_INTENSITY
}

fn fault(stage: Stage, reason: Reason, index: usize, band: usize) -> SoneflowError {
    SoneflowError::InternalNumericFault {
        stage,
        reason,
        index,
        band: Some(band),
    }
}

/// Attaches a fresh sink to this thread; the previous one comes back on drop,
/// also while unwinding.
struct Attached {
    sink: Arc<Sink>,
    previous: Option<Option<Arc<Sink>>>,
}

impl Attached {
    fn new(sink: Arc<Sink>) -> Self {
        let previous = test_counters::attach_thread(Some(Arc::clone(&sink)));
        Self {
            sink,
            previous: Some(previous),
        }
    }
}

impl Drop for Attached {
    fn drop(&mut self) {
        if let Some(previous) = self.previous.take() {
            test_counters::attach_thread(previous);
        }
    }
}

/// The levels stage on this thread (sequential) under `env`, and its counters.
fn run_levels(
    signal: &[f64],
    env: FpEnv,
    use_simd: bool,
) -> (Result<(), SoneflowError>, TolDispatchCounts) {
    let _restore = FpEnv::guard();
    env.set();
    let attached = Attached::new(Arc::new(Sink::default()));
    let result = levels_with_backend(signal, ParMode::Sequential, use_simd).map(|_| ());
    (result, attached.sink.snapshot())
}

/// The NL stage on this thread (sequential) under `env`, and its counters.
fn run_nl(
    core: &[f64],
    n: usize,
    init: NlInit,
    validated: bool,
    env: FpEnv,
    use_simd: bool,
) -> (Result<Vec<f64>, SoneflowError>, TolDispatchCounts) {
    let _restore = FpEnv::guard();
    env.set();
    let attached = Attached::new(Arc::new(Sink::default()));
    let result = nonlinear_with_backend(core, n, ParMode::Sequential, init, validated, use_simd);
    (result, attached.sink.snapshot())
}

/// A valid NL core of `n` frames (every value in [0.25, 0.85]).
fn valid_core(n: usize) -> Vec<f64> {
    (0..NL_BANDS * n)
        .map(|i| 0.25 + ((i % 13) as f64) * 0.05)
        .collect()
}

/// Out of range, defensive (#14, #15, #17: `levels_checked`'s
/// `advance_checked` error coordinate `group * 4 + lane`).
///
/// Two samples `[0, x]`: at sample 1 every band's filter output is `x * gain`
/// (zero state, `b0 = 1` in each section), and only band 27, the largest
/// `TOB_GAIN`, gets `|y| > sqrt(f64::MAX)`, so its `y * y` overflows and the
/// checked filter fails there. Sample 1 is not a level sample (`1 % 24 != 0`).
/// Band 27 is group 6, lane 3: 6 * 4 + 3 = 27, where the mutants give 21
/// (`+` to `-`), 72 (`+` to `*`) and 4 (`*` to `/`). Both routes into the
/// checked path run: the cold replay after the fast path (qualified
/// environment) and the checked path itself (unqualified, round-to-nearest
/// environments, so that the overflow still rounds to infinity).
#[test]
fn out_of_range_tol_filter_fault_reports_band_27_of_group_6() {
    let root_max = f64::MAX.sqrt();
    let x = 1.2 * root_max / TOB_GAIN[27];
    assert!(x * TOB_GAIN[27] > root_max);
    assert!(TOB_GAIN[..27].iter().all(|&g| x * g < root_max));
    let signal = [0.0, x];
    let expected = Err(fault(Stage::Filter, Reason::NonFinite, 1, 27));
    for &use_simd in fast_path_backends() {
        let (result, c) = run_levels(&signal, FpEnv::DEFAULT, use_simd);
        assert_eq!(result, expected, "qualified, simd={use_simd}");
        if use_simd {
            assert_eq!((c.simd_fast_blocks, c.simd_cold_replays), (7, 1), "{c:?}");
        } else {
            assert_eq!(
                (c.scalar_fast_blocks, c.scalar_cold_replays),
                (28, 1),
                "{c:?}"
            );
        }
        for env in [FpEnv::UNQUALIFIED_FLUSH, FpEnv::UNQUALIFIED_NO_FLUSH] {
            let (result, c) = run_levels(&signal, env, use_simd);
            assert_eq!(result, expected, "{env:#06x}, simd={use_simd}");
            if use_simd {
                assert_eq!((c.simd_unqualified, c.simd_fast_blocks), (7, 0), "{c:?}");
            } else {
                assert_eq!(
                    (c.scalar_unqualified, c.scalar_fast_blocks),
                    (28, 0),
                    "{c:?}"
                );
            }
        }
    }
}

/// Out of range, defensive (#22 to #25: the coordinate of `levels_checked`'s
/// non-finite level branch; also #35).
///
/// One sample `[x]` at level sample 0: every band's intensity is
/// `sb0^3 * (x * gain)^2` (three smoothers from zero, `sb0 = 1 - exp(-1/32)`
/// for the bands at or above 1 kHz, `smoothing_coeff` in
/// `third_octave_levels/coeffs.rs`). `x` puts band 27 at 1.7 times the level
/// overflow intensity while its filter output squared stays below
/// `f64::MAX`, so the state is valid and only the level is infinite; band 26,
/// the next gain (ratio 0.5818, squared 0.3385), is at 0.58 times. The loop
/// over `TolBandState` below proves this for all 28 bands. Coordinate 27 as
/// above; the mutants give 21, 72, 13 (`*` to `+`) and 4.
#[test]
fn out_of_range_tol_level_overflow_reports_band_27_of_group_6() {
    let sb0 = 1.0 - (-1.0 / (48_000.0 * (2.0 / 3000.0_f64))).exp();
    let x = (1.7 * level_overflow_intensity() / sb0.powi(3)).sqrt() / TOB_GAIN[27];
    for band in 0..28 {
        let intensity = TolBandState::new(band)
            .advance_checked(x)
            .unwrap_or_else(|e| panic!("band {band}: state must stay valid: {e:?}"));
        assert_eq!(
            !intensity_to_db(intensity).is_finite(),
            band == 27,
            "band {band}: intensity {intensity:e}"
        );
    }
    let signal = [x];
    let expected = Err(fault(Stage::Filter, Reason::NonFinite, 0, 27));
    for &use_simd in fast_path_backends() {
        let (result, c) = run_levels(&signal, FpEnv::DEFAULT, use_simd);
        assert_eq!(result, expected, "qualified, simd={use_simd}");
        if use_simd {
            assert_eq!((c.simd_fast_blocks, c.simd_cold_replays), (7, 1), "{c:?}");
        } else {
            assert_eq!(
                (c.scalar_fast_blocks, c.scalar_cold_replays),
                (28, 1),
                "{c:?}"
            );
        }
        for env in [FpEnv::UNQUALIFIED_FLUSH, FpEnv::UNQUALIFIED_NO_FLUSH] {
            let (result, c) = run_levels(&signal, env, use_simd);
            assert_eq!(result, expected, "{env:#06x}, simd={use_simd}");
            if use_simd {
                assert_eq!((c.simd_unqualified, c.simd_fast_blocks), (7, 0), "{c:?}");
            } else {
                assert_eq!(
                    (c.scalar_unqualified, c.scalar_fast_blocks),
                    (28, 0),
                    "{c:?}"
                );
            }
        }
    }
}

/// Level samples before the trigger of the fast-path signals.
const TRIGGER_FRAME: usize = 40;
/// Envelope exponent per sample: `ln 2 / 48`, so the intensities double from
/// one level sample to the next (24 samples).
const GROWTH: f64 = std::f64::consts::LN_2 / 48.0;
/// Intensity at level sample `TRIGGER_FRAME`, in units of
/// `level_overflow_intensity()`, of band 20 + k for a tone of amplitude
/// `sqrt(level_overflow_intensity()) / TOB_GAIN[20 + k]` at its own centre
/// frequency under the envelope (scalar `TolBandState`, measured once).
const UNIT_TONE_RESPONSE: [f64; 4] = [9.3202e6, 3.2863e6, 1.1007e6, 3.5501e5];
/// Each tone is scaled to put its band at this many times the overflow
/// intensity at the trigger, so half of it one level sample earlier.
const TONE_TARGET: f64 = std::f64::consts::SQRT_2;

/// `center_frequency` in `third_octave_levels/coeffs.rs` (public only with
/// the `internals` feature).
fn centre_frequency(band: usize) -> f64 {
    10.0_f64.powf((band as f64 - 16.0) / 10.0) * 1000.0
}

/// Tones at the centres of `bands` (all in 20..=23, group 5) under a rising
/// exponential envelope that is 1 at the last sample, `24 * TRIGGER_FRAME + 1`
/// samples, so the last sample is a level sample.
fn rising_tones(bands: &[usize]) -> Vec<f64> {
    let len = DEC * TRIGGER_FRAME + 1;
    let tones: Vec<(f64, f64)> = bands
        .iter()
        .map(|&b| {
            let c = (TONE_TARGET / UNIT_TONE_RESPONSE[b - 20]).sqrt();
            let amplitude = c * level_overflow_intensity().sqrt() / TOB_GAIN[b];
            (
                std::f64::consts::TAU * centre_frequency(b) / 48_000.0,
                amplitude,
            )
        })
        .collect();
    (0..len)
        .map(|i| {
            let envelope = (GROWTH * (i as f64 - (len - 1) as f64)).exp();
            let sum: f64 = tones.iter().map(|&(w, a)| a * (w * i as f64).sin()).sum();
            envelope * sum
        })
        .collect()
}

/// Out of range, defensive (#35 to #40: the fast path's
/// `nonfinite_acc |= f(l0) | f(l1) | f(l2) | f(l3)`, with `f` the
/// non-finite bit 63).
///
/// `&` and `^` bind tighter than `|`. With `&` at line 92 the bit survives
/// only if lanes 0 and 1 both overflow, at line 93 lanes 1 and 2, at line 94
/// lanes 2 and 3: lane 1 alone escapes lines 92 and 93, lane 3 alone line 94.
/// With `^` two overflowing lanes cancel: lanes 0+1 escape line 92, 1+2
/// line 93, 2+3 line 94. Each case overflows exactly those lanes of group 5
/// (bands 20 to 23) at the last level sample only, with every state valid,
/// so the fast path can only fall back to the cold replay through the
/// accumulator; the accumulator spans the whole signal, so every earlier
/// level of every band must be finite, which the loop over `TolBandState`
/// and the scalar run of the signal without its last sample prove.
#[test]
fn out_of_range_tol_fast_path_detects_one_lane_or_one_lane_pair() {
    let trigger = DEC * TRIGGER_FRAME;
    for targets in [&[21][..], &[23], &[20, 21], &[21, 22], &[22, 23]] {
        let signal = rising_tones(targets);
        for band in 0..28 {
            let mut state = TolBandState::new(band);
            for (i, &sample) in signal.iter().enumerate() {
                let intensity = state.advance_checked(sample).unwrap_or_else(|e| {
                    panic!("{targets:?} band {band} sample {i}: state must stay valid: {e:?}")
                });
                if i % DEC == 0 {
                    let overflows = !intensity_to_db(intensity).is_finite();
                    let expected = i == trigger && targets.contains(&band);
                    assert_eq!(overflows, expected, "{targets:?} band {band} sample {i}");
                }
            }
        }
        let (prefix, _) = run_levels(&signal[..trigger], FpEnv::DEFAULT, false);
        assert_eq!(prefix, Ok(()), "{targets:?}: the levels before the trigger");
        let expected = Err(fault(Stage::Filter, Reason::NonFinite, trigger, targets[0]));
        for &use_simd in fast_path_backends() {
            let (result, c) = run_levels(&signal, FpEnv::DEFAULT, use_simd);
            assert_eq!(result, expected, "{targets:?}, simd={use_simd}");
            if use_simd {
                assert_eq!(c.simd_fast_blocks, 7, "{targets:?}: {c:?}");
                assert_eq!(c.simd_cold_replays, 1, "{targets:?}: {c:?}");
            } else {
                assert_eq!(c.scalar_fast_blocks, 28, "{targets:?}: {c:?}");
                assert_eq!(c.scalar_cold_replays, targets.len(), "{targets:?}: {c:?}");
            }
        }
    }
}

/// #47, #48: the coordinate `band + lane` of the NL entry fallback.
///
/// `MosqitoTail` seeds each band from its last frame; a last frame of 13
/// times the smallest subnormal seeds a negative state (as in `tests.rs`
/// `order6` section 3, there in band 0). Here it is band 11: group 8, lane 3,
/// 8 + 3 = 11, where the mutants give 5 (`-`) and 24 (`*`). The seed is due
/// before frame 0, so frame 0 goes through the entry fallback and fails
/// there, with and without the per-frame input checks.
#[test]
fn nl_entry_fallback_fault_reports_lane_3_of_group_8() {
    let n = 4;
    let mut core = vec![0.0; NL_BANDS * n];
    core[11 * n + n - 1] = f64::from_bits(13);
    let expected = Err(fault(Stage::Nonlinear, Reason::NegativeDomain, 0, 11));
    for &use_simd in fast_path_backends() {
        for validated in [true, false] {
            let (result, c) = run_nl(
                &core,
                n,
                NlInit::MosqitoTail,
                validated,
                FpEnv::DEFAULT,
                use_simd,
            );
            assert_eq!(result, expected, "simd={use_simd} validated={validated}");
            if use_simd {
                assert_eq!(c.nl_simd_entry_fallbacks, 1, "{c:?}");
                assert_eq!(c.nl_scalar_entry_fallbacks, 0, "{c:?}");
            } else {
                assert_eq!(c.nl_scalar_entry_fallbacks, 1, "{c:?}");
            }
        }
    }
}

/// #59, #60: the coordinate `band + lane` of the checked NL frame.
///
/// An unqualified environment sends every frame through the checked
/// controller. Frame `k` checks its own core values and those of frame
/// `k + 1`, so a bad frame `t > 0` of band 11 fails at frame `t - 1`, and a
/// bad frame 0 at frame 0. Band 11 is group 8, lane 3; the mutants give 5
/// and 24.
#[test]
fn nl_checked_frame_fault_reports_lane_3_of_group_8() {
    let n = 16;
    for (bad_frame, index) in [(5, 4), (0, 0)] {
        let mut core = valid_core(n);
        core[11 * n + bad_frame] = f64::NAN;
        let expected = Err(fault(Stage::Nonlinear, Reason::NonFinite, index, 11));
        for &use_simd in fast_path_backends() {
            for env in [FpEnv::UNQUALIFIED_FLUSH, FpEnv::UNQUALIFIED_NO_FLUSH] {
                for validated in [true, false] {
                    let (result, c) = run_nl(&core, n, NlInit::Zero, validated, env, use_simd);
                    assert_eq!(
                        result, expected,
                        "frame {bad_frame}, {env:#06x}, simd={use_simd}, validated={validated}"
                    );
                    if use_simd {
                        assert_eq!((c.nl_simd_unqualified, c.nl_simd_fast_frames), (5, 0));
                        assert_eq!(c.nl_scalar_unqualified, 1, "{c:?}");
                    } else {
                        assert_eq!((c.nl_scalar_unqualified, c.nl_scalar_fast_frames), (21, 0));
                    }
                }
            }
        }
    }
}

/// #52, #72, #79: a valid `MosqitoTail` seed passes the entry check, so no
/// unit takes the entry fallback and every frame is a fast frame (the
/// output is the same either way; only the path counters see it).
#[test]
fn nl_mosqito_tail_valid_seed_takes_no_entry_fallback() {
    let n = 64;
    let core = valid_core(n);
    for &use_simd in fast_path_backends() {
        for validated in [true, false] {
            let (result, c) = run_nl(
                &core,
                n,
                NlInit::MosqitoTail,
                validated,
                FpEnv::DEFAULT,
                use_simd,
            );
            assert!(result.is_ok(), "simd={use_simd}: {result:?}");
            let ctx = format!("simd={use_simd} validated={validated}: {c:?}");
            if use_simd {
                assert_eq!(c.nl_simd_qualified, 5, "{ctx}");
                assert_eq!(c.nl_simd_entry_fallbacks, 0, "{ctx}");
                assert_eq!(c.nl_simd_fast_frames, 5 * n, "{ctx}");
                assert_eq!(c.nl_scalar_entry_fallbacks, 0, "{ctx}");
                assert_eq!(c.nl_scalar_fast_frames, n, "{ctx}");
            } else {
                assert_eq!(c.nl_scalar_qualified, 21, "{ctx}");
                assert_eq!(c.nl_scalar_entry_fallbacks, 0, "{ctx}");
                assert_eq!(c.nl_scalar_fast_frames, 21 * n, "{ctx}");
            }
        }
    }
}

/// #54, #75, #79: an unvalidated but valid core passes the per-frame input
/// check, so every frame of every unit is a fast frame.
#[test]
fn nl_unvalidated_valid_core_takes_the_fast_path_every_frame() {
    let n = 64;
    let core = valid_core(n);
    for &use_simd in fast_path_backends() {
        let (result, c) = run_nl(&core, n, NlInit::Zero, false, FpEnv::DEFAULT, use_simd);
        assert!(result.is_ok(), "simd={use_simd}: {result:?}");
        if use_simd {
            assert_eq!(c.nl_simd_qualified, 5, "{c:?}");
            assert_eq!(c.nl_simd_fast_frames, 5 * n, "{c:?}");
            assert_eq!(c.nl_simd_entry_fallbacks, 0, "{c:?}");
            assert_eq!(c.nl_scalar_fast_frames, n, "{c:?}");
            assert_eq!(c.nl_scalar_entry_fallbacks, 0, "{c:?}");
        } else {
            assert_eq!(c.nl_scalar_fast_frames, 21 * n, "{c:?}");
            assert_eq!(c.nl_scalar_entry_fallbacks, 0, "{c:?}");
        }
    }
}

/// #53, #74 (the input check passes a bad input), #55 (`row && next`
/// checked as `row || next`): `NlInit::Zero`, so no seed is due and only the
/// per-frame input check can stop a bad core value; unvalidated core. One
/// isolated bad frame of band 11 (NaN, above `CORE_MAX`, negative): frame
/// `t - 1` sees it as `next`, frame `t` as `row`, so both checks must reject
/// it, and the entry fallback reports it at `t - 1` (`t = 0`: at 0).
#[test]
fn nl_unvalidated_core_rejects_one_bad_frame_of_band_11() {
    let n = 16;
    for (value, reason) in [
        (f64::NAN, Reason::NonFinite),
        (1e307, Reason::AboveValidDomain),
        (-1.0, Reason::NegativeDomain),
    ] {
        for (bad_frame, index) in [(5, 4), (0, 0)] {
            let mut core = valid_core(n);
            core[11 * n + bad_frame] = value;
            let expected = Err(fault(Stage::Nonlinear, reason, index, 11));
            for &use_simd in fast_path_backends() {
                let (result, c) = run_nl(&core, n, NlInit::Zero, false, FpEnv::DEFAULT, use_simd);
                assert_eq!(
                    result, expected,
                    "{value:e} at frame {bad_frame}, simd={use_simd}"
                );
                if use_simd {
                    assert_eq!(c.nl_simd_entry_fallbacks, 1, "{c:?}");
                } else {
                    assert_eq!(c.nl_scalar_entry_fallbacks, 1, "{c:?}");
                }
            }
        }
    }
}

/// #63: the NL unit qualifies only if the caller's environment (read once by
/// `nonlinear_with_backend`) and the worker's both do (`&&`, not `||`).
///
/// A one-thread pool cannot tell the two apart (the caller is the worker),
/// so as in `tests.rs` `order1` section 3 two workers run: both start in
/// the qualified `DEFAULT` environment with `sink_other`; inside `install`
/// the calling worker switches to an unqualified environment and
/// `sink_caller` for the call only. Whatever the other (qualified) worker
/// steals must still run checked. Retried until it has stolen a unit of the
/// backend (`n` large enough that a unit outlasts the wake-up of the idle
/// worker); never stealing fails the test.
#[test]
fn nl_unqualified_caller_keeps_stolen_units_checked() {
    let _restore = FpEnv::guard();
    let n = 4096;
    let core = valid_core(n);
    for &use_simd in fast_path_backends() {
        let (simd_units, scalar_units) = if use_simd { (5, 1) } else { (0, 21) };
        let sink_other = Arc::new(Sink::default());
        let sink_caller = Arc::new(Sink::default());
        let for_workers = Arc::clone(&sink_other);
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(2)
            .start_handler(move |_| {
                FpEnv::DEFAULT.set();
                test_counters::attach_thread(Some(Arc::clone(&for_workers)));
            })
            .build()
            .unwrap();
        let mut stolen = false;
        let mut calls = 0;
        for _ in 0..64 {
            let result = pool.install(|| {
                let _env = FpEnv::guard();
                let _attached = Attached::new(Arc::clone(&sink_caller));
                FpEnv::UNQUALIFIED_NO_FLUSH.set();
                nonlinear_with_backend(&core, n, ParMode::Rayon, NlInit::Zero, true, use_simd)
            });
            calls += 1;
            assert!(result.is_ok(), "simd={use_simd}: {result:?}");
            let other = sink_other.snapshot();
            let caller = sink_caller.snapshot();
            let ctx = format!("simd={use_simd} calls={calls}: other {other:?} caller {caller:?}");
            assert_eq!(other.nl_simd_qualified, 0, "{ctx}");
            assert_eq!(other.nl_scalar_qualified, 0, "{ctx}");
            assert_eq!(caller.nl_simd_qualified, 0, "{ctx}");
            assert_eq!(caller.nl_scalar_qualified, 0, "{ctx}");
            assert_eq!(
                other.nl_simd_unqualified + caller.nl_simd_unqualified,
                simd_units * calls,
                "{ctx}"
            );
            assert_eq!(
                other.nl_scalar_unqualified + caller.nl_scalar_unqualified,
                scalar_units * calls,
                "{ctx}"
            );
            let other_units = if use_simd {
                other.nl_simd_unqualified
            } else {
                other.nl_scalar_unqualified
            };
            if other_units > 0 {
                stolen = true;
                break;
            }
        }
        assert!(
            stolen,
            "simd={use_simd}: the qualified worker stole no unit in {calls} calls"
        );
    }
}
