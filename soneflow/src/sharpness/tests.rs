//! T2 (closed forms and properties), T3 (the 0.1 sone breakpoint) and T4
//! (errors and their order) of the batch sharpness methods.

use crate::core::bark_axis::bark_axis;
use crate::error::SharpnessInputError;
use crate::tables_sharpness::SHARPNESS_DIN_W;
use crate::types::{LoudnessStationary, LoudnessTimeVarying};
use SharpnessInputError::{Negative, NonFinite, Overflow, Shape};

fn st(n: f64, n_specific: Vec<f64>) -> LoudnessStationary {
    LoudnessStationary {
        n,
        n_specific,
        bark_axis: bark_axis(),
    }
}

/// A time-varying result from per-frame totals and per-frame columns of
/// specific loudness, laid out row-major `(240, frames)` as in `types.rs`.
fn tv(n: Vec<f64>, columns: &[Vec<f64>]) -> LoudnessTimeVarying {
    let frames = n.len();
    assert_eq!(columns.len(), frames);
    let mut n_specific = vec![0.0; 240 * frames];
    for (j, column) in columns.iter().enumerate() {
        assert_eq!(column.len(), 240);
        for (i, &value) in column.iter().enumerate() {
            n_specific[i * frames + j] = value;
        }
    }
    tv_raw(n, n_specific)
}

fn tv_raw(n: Vec<f64>, n_specific: Vec<f64>) -> LoudnessTimeVarying {
    LoudnessTimeVarying {
        time_axis: (0..n.len()).map(|j| j as f64 * 0.002).collect(),
        n,
        n_specific,
        bark_axis: bark_axis(),
    }
}

/// The defined formula, written out: `Σ w_i · N'_i` from i = 0 in order,
/// accumulator from 0.0, one division.
fn formula(n: f64, n_specific: &[f64]) -> f64 {
    let mut sum = 0.0;
    for (w, v) in SHARPNESS_DIN_W.iter().zip(n_specific) {
        sum += w * v;
    }
    sum / n
}

fn ramp(seed: usize) -> Vec<f64> {
    (0..240)
        .map(|i| 0.05 + ((i * 7 + seed * 13) % 29) as f64 * 0.04)
        .collect()
}

// ---------------------------------------------------------------- T2

/// T2: with specific loudness only up to 15.8 Bark (g = 1) and `n = Σ
/// 0.1·N'_i`, S is `0.11 · Σ z_i N'_i / Σ N'_i`.
#[test]
fn t2_below_15_8_bark_matches_closed_form() {
    let z = bark_axis();
    let mut n_specific = ramp(3);
    n_specific[158..].fill(0.0);
    let mut n = 0.0;
    for &v in &n_specific {
        n += 0.1 * v;
    }
    let (mut zn, mut sum_n) = (0.0, 0.0);
    for (&zi, &v) in z.iter().zip(&n_specific) {
        zn += zi * v;
        sum_n += v;
    }
    let want = 0.11 * zn / sum_n;
    let got = st(n, n_specific).sharpness_din().unwrap();
    let rel = ((got - want) / want).abs();
    assert!(
        rel <= 1e-13,
        "S = {got:e}, closed form {want:e}, rel {rel:e}"
    );
}

/// T2: a single nonzero point gives `(w_i · v) / n` bit for bit.
#[test]
fn t2_single_point_equals_weight_times_value_over_n_bitwise() {
    let (n, v) = (1.7, 3.3);
    for i in [0, 1, 100, 157, 158, 200, 239] {
        let mut n_specific = vec![0.0; 240];
        n_specific[i] = v;
        let got = st(n, n_specific).sharpness_din().unwrap();
        let want = (SHARPNESS_DIN_W[i] * v) / n;
        assert_eq!(got.to_bits(), want.to_bits(), "i={i}: {got:e} vs {want:e}");
    }
}

/// T2: uniform specific loudness against an expectation computed here from
/// the DIN 45692 weighting with a run-time `exp`, independent of the table.
#[test]
fn t2_uniform_specific_loudness_matches_independent_exp() {
    let (n, c) = (4.0, 0.8);
    let mut want = 0.0;
    for i in 0..240 {
        let z = 0.1 + (24.0 - 0.1) * i as f64 / 239.0;
        let g = if z > 15.8 {
            0.15 * (0.42 * (z - 15.8)).exp() + 0.85
        } else {
            1.0
        };
        want += 0.11 * 0.1 * g * z * c;
    }
    want /= n;
    let got = st(n, vec![c; 240]).sharpness_din().unwrap();
    let rel = ((got - want) / want).abs();
    assert!(rel <= 1e-12, "S = {got:e}, want {want:e}, rel {rel:e}");
}

/// T2: each frame of a time-varying result equals its column taken alone as
/// a stationary result, bit for bit (guards the row-major indexing).
#[test]
fn t2_time_varying_frames_match_stationary_columns_bitwise() {
    let n = vec![0.7, 2.5, 11.0];
    let columns = [ramp(0), ramp(1), ramp(2)];
    assert_ne!(columns[0], columns[1]);
    let got = tv(n.clone(), &columns).sharpness_din().unwrap();
    assert_eq!(got.len(), 3);
    for (j, column) in columns.iter().enumerate() {
        let want = st(n[j], column.clone()).sharpness_din().unwrap();
        assert_eq!(got[j].to_bits(), want.to_bits(), "frame {j}");
    }
}

// ---------------------------------------------------------------- T3

const BELOW_0_1: [f64; 3] = [0.0, -0.0, 0.09999999999999999];

/// T3: `N = 0`, `N = -0.0` and the float just below 0.1 give `+0.0`.
#[test]
fn t3_total_below_0_1_gives_positive_zero() {
    assert_eq!(BELOW_0_1[2], 0.1f64.next_down());
    for n in BELOW_0_1 {
        let s = st(n, vec![0.5; 240]).sharpness_din().unwrap();
        assert_eq!(s.to_bits(), 0, "stationary n={n:e}: {s:e}");
    }
    let columns = vec![vec![0.5; 240]; 3];
    let s = tv(BELOW_0_1.to_vec(), &columns).sharpness_din().unwrap();
    for (j, s) in s.iter().enumerate() {
        assert_eq!(s.to_bits(), 0, "time-varying frame {j}: {s:e}");
    }
}

/// T3: `N = 0.1` and the float just above follow the formula and are not 0.
#[test]
fn t3_total_at_and_above_0_1_follows_formula() {
    let at_and_above = [0.1, 0.1f64.next_up()];
    let column = ramp(5);
    for n in at_and_above {
        let s = st(n, column.clone()).sharpness_din().unwrap();
        let want = formula(n, &column);
        assert!(s != 0.0, "stationary n={n:e}");
        assert_eq!(s.to_bits(), want.to_bits(), "stationary n={n:e}");
    }
    let columns = vec![column.clone(); 2];
    let s = tv(at_and_above.to_vec(), &columns).sharpness_din().unwrap();
    for (j, (&s, n)) in s.iter().zip(at_and_above).enumerate() {
        assert!(s != 0.0, "time-varying frame {j}");
        assert_eq!(s.to_bits(), formula(n, &column).to_bits(), "frame {j}");
    }
}

/// T3: below 0.1 sone, even 1e306 everywhere gives 0 and no `Overflow`.
#[test]
fn t3_total_below_0_1_with_huge_specific_loudness_gives_zero() {
    for n in BELOW_0_1 {
        assert_eq!(st(n, vec![1e306; 240]).sharpness_din(), Ok(0.0), "n={n:e}");
    }
    let columns = vec![vec![1e306; 240]; 3];
    let s = tv(BELOW_0_1.to_vec(), &columns).sharpness_din().unwrap();
    assert!(s.iter().all(|s| s.to_bits() == 0), "{s:?}");
}

// ---------------------------------------------------------------- T4

const NON_FINITE: [f64; 3] = [f64::NAN, f64::INFINITY, f64::NEG_INFINITY];
const NEGATIVE: [f64; 3] = [-1.0, -f64::MIN_POSITIVE, -f64::MAX];

#[test]
fn t4_stationary_with_239_values_is_shape() {
    for len in [239, 241, 0] {
        assert_eq!(
            st(1.0, vec![0.5; len]).sharpness_din(),
            Err(Shape {
                frames: 1,
                n_specific_len: len
            })
        );
    }
}

#[test]
fn t4_time_varying_length_mismatch_is_shape() {
    for len in [479, 481, 240] {
        assert_eq!(
            tv_raw(vec![1.0, 1.0], vec![0.5; len]).sharpness_din(),
            Err(Shape {
                frames: 2,
                n_specific_len: len
            })
        );
    }
}

#[test]
fn t4_zero_frames_with_nonempty_specific_is_shape() {
    assert_eq!(
        tv_raw(vec![], vec![0.5; 240]).sharpness_din(),
        Err(Shape {
            frames: 0,
            n_specific_len: 240
        })
    );
}

#[test]
fn t4_zero_frames_with_empty_specific_is_empty() {
    assert_eq!(tv_raw(vec![], vec![]).sharpness_din(), Ok(vec![]));
}

/// NaN, +inf and -inf in `n` and in the specific loudness, stationary and
/// time-varying (bad value in the second frame).
#[test]
fn t4_non_finite_values_are_reported_with_their_position() {
    for bad in NON_FINITE {
        assert_eq!(
            st(bad, vec![0.5; 240]).sharpness_din(),
            Err(NonFinite {
                frame: 0,
                bark: None
            }),
            "n={bad}"
        );
        let mut column = vec![0.5; 240];
        column[5] = bad;
        assert_eq!(
            st(1.0, column.clone()).sharpness_din(),
            Err(NonFinite {
                frame: 0,
                bark: Some(5)
            }),
            "N'[5]={bad}"
        );
        let good = vec![0.5; 240];
        assert_eq!(
            tv(vec![1.0, bad], &[good.clone(), good.clone()]).sharpness_din(),
            Err(NonFinite {
                frame: 1,
                bark: None
            }),
            "n[1]={bad}"
        );
        assert_eq!(
            tv(vec![1.0, 1.0], &[good, column]).sharpness_din(),
            Err(NonFinite {
                frame: 1,
                bark: Some(5)
            }),
            "frame 1 N'[5]={bad}"
        );
    }
}

#[test]
fn t4_negative_values_are_reported_with_their_position() {
    for bad in NEGATIVE {
        assert_eq!(
            st(bad, vec![0.5; 240]).sharpness_din(),
            Err(Negative {
                frame: 0,
                bark: None
            }),
            "n={bad}"
        );
        let mut column = vec![0.5; 240];
        column[239] = bad;
        assert_eq!(
            st(1.0, column.clone()).sharpness_din(),
            Err(Negative {
                frame: 0,
                bark: Some(239)
            }),
            "N'[239]={bad}"
        );
        let good = vec![0.5; 240];
        assert_eq!(
            tv(vec![1.0, bad], &[good.clone(), good.clone()]).sharpness_din(),
            Err(Negative {
                frame: 1,
                bark: None
            }),
            "n[1]={bad}"
        );
        assert_eq!(
            tv(vec![1.0, 1.0], &[good, column]).sharpness_din(),
            Err(Negative {
                frame: 1,
                bark: Some(239)
            }),
            "frame 1 N'[239]={bad}"
        );
    }
}

#[test]
fn t4_negative_zero_is_not_an_error() {
    let mut column = vec![0.5; 240];
    column[0] = -0.0;
    column[200] = -0.0;
    assert_eq!(
        st(-0.0, column.clone()).sharpness_din().map(f64::to_bits),
        Ok(0)
    );
    let s = st(1.0, column.clone()).sharpness_din().unwrap();
    assert_eq!(s.to_bits(), formula(1.0, &column).to_bits());
    let s = tv(vec![-0.0, 1.0], &[column.clone(), column]).sharpness_din();
    assert!(s.is_ok(), "{s:?}");
}

#[test]
fn t4_negative_infinity_is_non_finite_not_negative() {
    assert_eq!(
        st(f64::NEG_INFINITY, vec![0.5; 240]).sharpness_din(),
        Err(NonFinite {
            frame: 0,
            bark: None
        })
    );
    let mut column = vec![0.5; 240];
    column[42] = f64::NEG_INFINITY;
    assert_eq!(
        st(1.0, column).sharpness_din(),
        Err(NonFinite {
            frame: 0,
            bark: Some(42)
        })
    );
}

/// T4 order: frame 0 would overflow, frame 1 has a NaN: validation of every
/// frame comes first, so the NaN is reported.
#[test]
fn t4_later_non_finite_precedes_earlier_overflow() {
    let mut nan_column = vec![0.5; 240];
    nan_column[3] = f64::NAN;
    let result = tv(vec![0.1, 1.0], &[vec![1e306; 240], nan_column]).sharpness_din();
    assert_eq!(
        result,
        Err(NonFinite {
            frame: 1,
            bark: Some(3)
        })
    );
}

/// T4 order: in one frame `n` is checked before the specific loudness.
#[test]
fn t4_total_is_checked_before_specific_loudness() {
    let mut column = vec![0.5; 240];
    column[0] = -1.0;
    assert_eq!(
        st(f64::NAN, column.clone()).sharpness_din(),
        Err(NonFinite {
            frame: 0,
            bark: None
        })
    );
    column[0] = f64::NAN;
    assert_eq!(
        st(-1.0, column.clone()).sharpness_din(),
        Err(Negative {
            frame: 0,
            bark: None
        })
    );
    let good = vec![0.5; 240];
    assert_eq!(
        tv(vec![1.0, -1.0], &[good, column]).sharpness_din(),
        Err(Negative {
            frame: 1,
            bark: None
        })
    );
}

/// T4 order: of two bad points in one frame, the smaller Bark index wins,
/// whatever the kind of each.
#[test]
fn t4_two_bad_points_report_the_smaller_bark() {
    let mut column = vec![0.5; 240];
    column[10] = -1.0;
    column[200] = f64::NAN;
    assert_eq!(
        st(1.0, column.clone()).sharpness_din(),
        Err(Negative {
            frame: 0,
            bark: Some(10)
        })
    );
    column[10] = f64::INFINITY;
    column[200] = -1.0;
    assert_eq!(
        st(1.0, column.clone()).sharpness_din(),
        Err(NonFinite {
            frame: 0,
            bark: Some(10)
        })
    );
    let good = vec![0.5; 240];
    assert_eq!(
        tv(vec![1.0, 1.0], &[good, column]).sharpness_din(),
        Err(NonFinite {
            frame: 1,
            bark: Some(10)
        })
    );
}

/// T4: `N = 0.1` with 1e306 at all 240 points overflows the quotient.
#[test]
fn t4_overflow_at_0_1_with_1e306_everywhere() {
    assert_eq!(
        st(0.1, vec![1e306; 240]).sharpness_din(),
        Err(Overflow { frame: 0 })
    );
    let result = tv(vec![1.0, 0.1], &[vec![0.5; 240], vec![1e306; 240]]).sharpness_din();
    assert_eq!(result, Err(Overflow { frame: 1 }));
}

// ---------------------------------------------------------------- numeric_fault

/// The mapping of `numeric_fault` (`SharpnessInputError` of the signal
/// functions to `InternalNumericFault` at stage `Output`), one call per
/// variant, field by field.
#[test]
fn numeric_fault_maps_every_variant_to_internal_numeric_fault_at_output() {
    use super::numeric_fault;
    use crate::error::{NumericFaultReason, NumericFaultStage, SoneflowError};
    let cases = [
        (
            Overflow { frame: 7 },
            NumericFaultReason::AboveValidDomain,
            7,
            None,
        ),
        (
            NonFinite {
                frame: 3,
                bark: Some(12),
            },
            NumericFaultReason::NonFinite,
            3,
            Some(12),
        ),
        (
            Negative {
                frame: 5,
                bark: None,
            },
            NumericFaultReason::NegativeDomain,
            5,
            None,
        ),
        (
            Shape {
                frames: 2,
                n_specific_len: 7,
            },
            NumericFaultReason::AboveValidDomain,
            0,
            None,
        ),
    ];
    for (error, reason, index, band) in cases {
        match numeric_fault(error) {
            SoneflowError::InternalNumericFault {
                stage,
                reason: got_reason,
                index: got_index,
                band: got_band,
            } => {
                assert_eq!(stage, NumericFaultStage::Output, "{error:?}");
                assert_eq!(got_reason, reason, "{error:?}");
                assert_eq!(got_index, index, "{error:?}");
                assert_eq!(got_band, band, "{error:?}");
            }
            other => panic!("{error:?} mapped to {other:?}"),
        }
    }
}
