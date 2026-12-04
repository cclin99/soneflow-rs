//! DIN 45692 sharpness (acum) of loudness results and of signals.
//!
//! Every frame uses the same rule: `S = 0` when `N < 0.1` sone, otherwise
//! `S = (Σ w_i · N'_i) / N` over the 240 specific-loudness values, with the
//! DIN 45692 weights at the fixed Bark positions 0.1, 0.2, …, 24 Bark
//! (`crate::core::sharpness`). `bark_axis` of a result is not read.

use crate::core::sharpness::sharpness_din as frame_quotient;
use crate::error::{NumericFaultReason, NumericFaultStage, SharpnessInputError, SoneflowError};
use crate::types::{FieldType, LoudnessStationary, LoudnessTimeVarying};
use crate::zwst::loudness_zwst;
use crate::zwtv::loudness_zwtv;

/// Specific-loudness values per frame (0.1 Bark steps).
const N_BARK: usize = 240;

impl LoudnessStationary {
    /// DIN 45692 sharpness of this result, in acum.
    ///
    /// `S = (Σ w_i · N'_i) / N` over the 240 values of `n_specific`, with
    /// the DIN 45692 weights at the fixed Bark positions 0.1, 0.2, …, 24
    /// Bark; `bark_axis` is not read. When `n < 0.1` sone, `S = 0.0`.
    ///
    /// # Errors
    ///
    /// The input is checked before anything is computed, in this order
    /// (see [`SharpnessInputError`]): `Shape` unless `n_specific` has 240
    /// values; `NonFinite` or `Negative` for `n`, then for `n_specific` in
    /// Bark order; `Overflow` when the quotient is not finite.
    ///
    /// # Examples
    ///
    /// ```
    /// use soneflow::{loudness_zwst, FieldType};
    /// use std::f64::consts::{PI, SQRT_2};
    ///
    /// let tone = |f: f64| -> Vec<f64> {
    ///     let amplitude = 2e-5 * 1000.0 * SQRT_2; // 60 dB SPL sine peak, Pa
    ///     (0..24_000)
    ///         .map(|i| amplitude * (2.0 * PI * f * i as f64 / 48_000.0).sin())
    ///         .collect()
    /// };
    /// let low = loudness_zwst(&tone(1_000.0), 48_000.0, FieldType::Free)?.sharpness_din()?;
    /// let high = loudness_zwst(&tone(8_000.0), 48_000.0, FieldType::Free)?.sharpness_din()?;
    /// assert!(low > 0.5 && low < 2.0, "S = {low} acum");
    /// assert!(high > low);
    /// # Ok::<(), Box<dyn std::error::Error>>(())
    /// ```
    pub fn sharpness_din(&self) -> Result<f64, SharpnessInputError> {
        let n_specific = &self.n_specific;
        if n_specific.len() != N_BARK {
            return Err(SharpnessInputError::Shape {
                frames: 1,
                n_specific_len: n_specific.len(),
            });
        }
        validate_frame(0, self.n, |bark| n_specific[bark])?;
        frame_sharpness(0, self.n, &std::array::from_fn(|bark| n_specific[bark]))
    }
}

impl LoudnessTimeVarying {
    /// DIN 45692 sharpness of every frame of this result, in acum; one value
    /// per element of `n`.
    ///
    /// Frame `j` uses `n[j]` and the specific loudness `n_specific[i *
    /// frames + j]`, i = 0..=239 (row-major `(240, frames)`), with the same
    /// rule as [`LoudnessStationary::sharpness_din`]: `S = 0.0` when
    /// `n[j] < 0.1` sone. `bark_axis` and `time_axis` are not read. An empty
    /// result (no frames, empty `n_specific`) gives an empty vector.
    ///
    /// The values peak at onsets. This is a property of the model, not an
    /// error: the specific loudness in the numerator is not weighted over
    /// time, while the total loudness `n` in the denominator is, so `n` lags
    /// behind a rising sound.
    ///
    /// # Errors
    ///
    /// The whole input is checked before anything is computed, and the first
    /// error is returned (see [`SharpnessInputError`]): `Shape` unless
    /// `n_specific.len() == 240 * n.len()`; then frame by frame, `NonFinite`
    /// or `Negative` for `n[j]`, then for the specific loudness in Bark order;
    /// then frame by frame, `Overflow` when the quotient is not finite. A
    /// `NonFinite` or `Negative` value in a later frame is therefore reported
    /// before an `Overflow` in an earlier one. No partial result is returned.
    ///
    /// # Examples
    ///
    /// ```
    /// use soneflow::{loudness_zwtv, FieldType};
    /// use std::f64::consts::{PI, SQRT_2};
    ///
    /// let amplitude = 2e-5 * 1000.0 * SQRT_2; // 60 dB SPL sine peak, Pa
    /// let signal: Vec<f64> = (0..24_000)
    ///     .map(|i| amplitude * (2.0 * PI * 1_000.0 * i as f64 / 48_000.0).sin())
    ///     .collect();
    /// let loudness = loudness_zwtv(&signal, 48_000.0, FieldType::Free)?;
    /// let sharpness = loudness.sharpness_din()?;
    /// assert_eq!(sharpness.len(), loudness.n.len());
    /// assert!(sharpness.iter().all(|s| s.is_finite() && *s >= 0.0));
    /// assert!(*sharpness.last().unwrap() > 0.0);
    /// # Ok::<(), Box<dyn std::error::Error>>(())
    /// ```
    pub fn sharpness_din(&self) -> Result<Vec<f64>, SharpnessInputError> {
        let (n, n_specific) = (&self.n, &self.n_specific);
        let frames = n.len();
        if frames.checked_mul(N_BARK) != Some(n_specific.len()) {
            return Err(SharpnessInputError::Shape {
                frames,
                n_specific_len: n_specific.len(),
            });
        }
        // Row-major (240, frames): point i of frame j is n_specific[i * frames + j].
        let point = |j: usize, bark: usize| n_specific[bark * frames + j];
        for (j, &n_j) in n.iter().enumerate() {
            validate_frame(j, n_j, |bark| point(j, bark))?;
        }
        n.iter()
            .enumerate()
            .map(|(j, &n_j)| frame_sharpness(j, n_j, &std::array::from_fn(|bark| point(j, bark))))
            .collect()
    }
}

/// DIN 45692 sharpness, in acum, of a 48 kHz pressure signal in Pa:
/// [`loudness_zwst`] followed by [`LoudnessStationary::sharpness_din`], so
/// the two give the same bits.
///
/// `S = 0.0` when the total loudness is below 0.1 sone.
///
/// # Errors
///
/// The errors of [`loudness_zwst`]. A [`SharpnessInputError`] of the second
/// step would be returned as `SoneflowError::InternalNumericFault` at stage
/// `Output`; it cannot occur, because the loudness result of a successful
/// call is finite, non-negative and has 240 values.
///
/// # Examples
///
/// ```
/// use soneflow::{loudness_zwst, sharpness_din_st, FieldType};
/// use std::f64::consts::{PI, SQRT_2};
///
/// let amplitude = 2e-5 * 1000.0 * SQRT_2; // 60 dB SPL sine peak, Pa
/// let signal: Vec<f64> = (0..24_000)
///     .map(|i| amplitude * (2.0 * PI * 4_000.0 * i as f64 / 48_000.0).sin())
///     .collect();
/// let s = sharpness_din_st(&signal, 48_000.0, FieldType::Free)?;
/// let from_loudness = loudness_zwst(&signal, 48_000.0, FieldType::Free)?.sharpness_din()?;
/// assert_eq!(s.to_bits(), from_loudness.to_bits());
/// assert!(s > 0.0);
/// # Ok::<(), Box<dyn std::error::Error>>(())
/// ```
pub fn sharpness_din_st(signal: &[f64], fs: f64, field: FieldType) -> Result<f64, SoneflowError> {
    loudness_zwst(signal, fs, field)?
        .sharpness_din()
        .map_err(numeric_fault)
}

/// DIN 45692 sharpness over time, in acum, of a 48 kHz pressure signal in Pa:
/// [`loudness_zwtv`] followed by [`LoudnessTimeVarying::sharpness_din`], so
/// the two give the same bits.
///
/// The result has [`zwtv_out_frames`](crate::zwtv_out_frames)`(signal.len())`
/// values on the 2 ms output grid of `loudness_zwtv`, with the nonlinear decay
/// started from zero state (`NlInit::Zero`). For `NlInit::MosqitoTail` use
/// `ZwtvProcessor::new().process_with(signal, fs, field,
/// NlInit::MosqitoTail)?.sharpness_din()`. A frame whose total loudness is
/// below 0.1 sone has `S = 0.0`; the values peak at onsets (see
/// [`LoudnessTimeVarying::sharpness_din`]).
///
/// # Errors
///
/// The errors of [`loudness_zwtv`]. A [`SharpnessInputError`] of the second
/// step would be returned as `SoneflowError::InternalNumericFault` at stage
/// `Output`; it cannot occur, because the loudness result of a successful
/// call is finite, non-negative and has 240 values per frame.
///
/// # Examples
///
/// ```
/// use soneflow::{sharpness_din_tv, zwtv_out_frames, FieldType};
/// use std::f64::consts::{PI, SQRT_2};
///
/// let amplitude = 2e-5 * 1000.0 * SQRT_2; // 60 dB SPL sine peak, Pa
/// let signal: Vec<f64> = (0..24_000)
///     .map(|i| amplitude * (2.0 * PI * 4_000.0 * i as f64 / 48_000.0).sin())
///     .collect();
/// let s = sharpness_din_tv(&signal, 48_000.0, FieldType::Free)?;
/// assert_eq!(s.len(), zwtv_out_frames(signal.len()));
/// assert!(*s.last().unwrap() > 0.0);
/// # Ok::<(), soneflow::SoneflowError>(())
/// ```
pub fn sharpness_din_tv(
    signal: &[f64],
    fs: f64,
    field: FieldType,
) -> Result<Vec<f64>, SoneflowError> {
    loudness_zwtv(signal, fs, field)?
        .sharpness_din()
        .map_err(numeric_fault)
}

/// Checks `n` (`bark: None`), then the 240 values `point(0..240)` in Bark
/// order: NaN or infinite is `NonFinite`, otherwise below zero is `Negative`
/// (`-0.0` is not).
fn validate_frame(
    frame: usize,
    n: f64,
    point: impl Fn(usize) -> f64,
) -> Result<(), SharpnessInputError> {
    check_value(frame, None, n)?;
    (0..N_BARK).try_for_each(|bark| check_value(frame, Some(bark), point(bark)))
}

fn check_value(frame: usize, bark: Option<usize>, value: f64) -> Result<(), SharpnessInputError> {
    if !value.is_finite() {
        Err(SharpnessInputError::NonFinite { frame, bark })
    } else if value < 0.0 {
        Err(SharpnessInputError::Negative { frame, bark })
    } else {
        Ok(())
    }
}

/// Sharpness of one validated frame (`crate::core::sharpness`); a quotient
/// that is not finite is `Overflow { frame }`.
fn frame_sharpness(
    frame: usize,
    n: f64,
    n_specific: &[f64; N_BARK],
) -> Result<f64, SharpnessInputError> {
    frame_quotient(n, n_specific).ok_or(SharpnessInputError::Overflow { frame })
}

/// Maps a `SharpnessInputError` of `sharpness_din_st` / `sharpness_din_tv`
/// to `SoneflowError::InternalNumericFault` at stage `Output`.
///
/// Unreachable by inference, so no test drives it; each arm says why:
/// - `Shape`: the batch loudness functions build `n_specific` with 240
///   values per frame by construction.
/// - `NonFinite`, `Negative`: every value of a successful batch loudness
///   result has passed `batch_guard` (finite, non-negative, bounded).
/// - `Overflow`: `batch_guard` bounds every specific-loudness value by
///   `CORE_MAX` (1e306), and the values a finite signal reaches are many
///   orders of magnitude below that, so the weighted sum (at most
///   `max(w) * 240 * N'_max`, `max(w) ~= 1.4644`) stays finite. The divisor
///   is `n >= 0.1` (a smaller `n` gives 0 without dividing). A time-varying
///   frame also has the temporal-weighting lower bound `n >= 0.47 * bf.0 *
///   N_inst ~= 0.00278 * N_inst`, where `N_inst` is the unweighted total of
///   the same frame and `bf.0 = 1 - exp(-1/168) ~= 0.005935`
///   (`zwtv/temporal_weighting.rs`, `advance`): the quotient stays within a
///   factor of about 1 / 0.00278 of the unweighted (instantaneous) sharpness.
fn numeric_fault(error: SharpnessInputError) -> SoneflowError {
    let (reason, index, band) = match error {
        SharpnessInputError::Overflow { frame } => {
            (NumericFaultReason::AboveValidDomain, frame, None)
        }
        SharpnessInputError::NonFinite { frame, bark } => {
            (NumericFaultReason::NonFinite, frame, bark)
        }
        SharpnessInputError::Negative { frame, bark } => {
            (NumericFaultReason::NegativeDomain, frame, bark)
        }
        SharpnessInputError::Shape { .. } => (NumericFaultReason::AboveValidDomain, 0, None),
    };
    SoneflowError::InternalNumericFault {
        stage: NumericFaultStage::Output,
        reason,
        index,
        band,
    }
}

#[cfg(test)]
mod tests;
