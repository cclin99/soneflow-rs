//! DIN 45692 sharpness of one frame of specific loudness (acum).
use crate::tables_sharpness::SHARPNESS_DIN_W;

/// DIN 45692 sharpness of one frame: `Some(0.0)` when `n < 0.1`, otherwise
/// the weighted sum of `n_specific` over `n`, or `None` when that is not
/// finite.
pub(crate) fn sharpness_din(n: f64, n_specific: &[f64; 240]) -> Option<f64> {
    // PLACEHOLDER (red commit): the weighted sum replaces this in the green
    // commit.
    let _ = (n, n_specific, SHARPNESS_DIN_W);
    None
}

#[cfg(test)]
mod tests {
    use super::sharpness_din;
    use crate::core::bark_axis::bark_axis;
    use crate::tables_sharpness::SHARPNESS_DIN_W;

    /// T1: at and below 15.8 Bark `g = 1`, so the weight is
    /// `((0.11 * 0.1) * 1.0) * z`: no `exp`, the same bits on every platform.
    #[test]
    fn t1_weights_up_to_15_8_bark_equal_k_times_z_bitwise() {
        let z = bark_axis();
        for (i, (&w, &zi)) in SHARPNESS_DIN_W.iter().zip(&z).enumerate().take(158) {
            let want = ((0.11 * 0.1) * 1.0) * zi;
            assert_eq!(
                w.to_bits(),
                want.to_bits(),
                "i={i}: table {w:e}, want {want:e}"
            );
        }
    }

    /// T1: above 15.8 Bark the table agrees with a run-time `f64::exp`
    /// recomputation to 1e-15 (the generator's libm may differ in the last
    /// bit) and is above the `g = 1` weight.
    #[test]
    fn t1_weights_above_15_8_bark_match_runtime_exp() {
        let z = bark_axis();
        for (i, (&w, &zi)) in SHARPNESS_DIN_W.iter().zip(&z).enumerate().skip(158) {
            let g = 0.15 * (0.42 * (zi - 15.8)).exp() + 0.85;
            let want = ((0.11 * 0.1) * g) * zi;
            let rel = ((w - want) / want).abs();
            assert!(
                rel <= 1e-15,
                "i={i}: table {w:e}, want {want:e}, rel {rel:e}"
            );
            assert!(w > (0.11 * 0.1) * zi, "i={i}: {w:e} not above k*z");
        }
    }

    /// T1: exactly 82 Bark points lie above 15.8 Bark, from i = 158
    /// (`bark_axis()[157]` is 15.799999999999999).
    #[test]
    fn t1_exactly_82_bark_points_lie_above_15_8() {
        let above: Vec<usize> = bark_axis()
            .iter()
            .enumerate()
            .filter(|&(_, &z)| z > 15.8)
            .map(|(i, _)| i)
            .collect();
        assert_eq!(above.len(), 82);
        assert_eq!(above[0], 158);
        assert_eq!(above[81], 239);
    }

    /// T4: an ordinary frame gives a finite sharpness.
    #[test]
    fn t4_core_ordinary_frame_returns_some() {
        let s = sharpness_din(2.0, &[0.5; 240]);
        assert!(s.is_some_and(|s| s.is_finite() && s > 0.0), "{s:?}");
    }

    /// T4: `n = 0.1` with every value at 1e306 overflows the quotient.
    #[test]
    fn t4_core_overflow_returns_none() {
        assert_eq!(sharpness_din(0.1, &[1e306; 240]), None);
    }

    /// T4: `n = NaN` is not below 0.1, so it reaches the quotient.
    #[test]
    fn t4_core_nan_total_returns_none() {
        assert_eq!(sharpness_din(f64::NAN, &[0.5; 240]), None);
    }
}
