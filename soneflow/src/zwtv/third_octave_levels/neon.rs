//! NEON filter-bank kernel (aarch64): 28 bands as 7 groups of four lanes,
//! each group held as two `float64x2_t` ([`F64x4`]).
//!
//! Operation for operation the AVX2 kernel (`avx2.rs`): the same products,
//! sums and fused multiply-adds in the same order, so every lane rounds as
//! the AVX2 lane does. The checks read raw bits with integer operations
//! (`numeric_guard::lanes_valid`) before any value is used, as in `avx2.rs`.

#[cfg(any(test, feature = "internals"))]
use super::coeffs::intensity_to_db;
use super::coeffs::{feedback_coeffs, smoothing_coeff};
use crate::tables::TOB_GAIN;
#[cfg(any(test, feature = "internals"))]
use crate::zwtv::grid::DEC_FACTOR;
#[cfg(any(test, feature = "internals"))]
use crate::zwtv::par::ParMode;
use crate::zwtv::simd_common::merge_fault;
use std::arch::aarch64::*;

/// Four f64 lanes as two NEON registers, lanes 0-1 in `.0` and 2-3 in `.1`:
/// the NEON twin of one AVX2 `__m256d`. Each method is the AVX2 intrinsic
/// named in its documentation, applied to both halves.
#[derive(Clone, Copy)]
pub(crate) struct F64x4(float64x2_t, float64x2_t);

/// A lane mask (all ones or all zeros per lane) from a comparison of two
/// [`F64x4`], lanes as in `F64x4`.
#[derive(Clone, Copy)]
pub(crate) struct Mask4(uint64x2_t, uint64x2_t);

impl F64x4 {
    /// `_mm256_set1_pd`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn splat(value: f64) -> Self {
        Self(vdupq_n_f64(value), vdupq_n_f64(value))
    }

    /// `_mm256_setzero_pd`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn zero() -> Self {
        Self::splat(0.0)
    }

    /// `_mm256_loadu_pd` from an array, lane 0 first.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn from_array(values: [f64; 4]) -> Self {
        // SAFETY: each load reads two initialized f64 of `values` (0-1, then 2-3).
        unsafe { Self(vld1q_f64(values.as_ptr()), vld1q_f64(values[2..].as_ptr())) }
    }

    /// `_mm256_storeu_pd` into an array, lane 0 first.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn to_array(self) -> [f64; 4] {
        let mut out = [0.0; 4];
        // SAFETY: each store writes two f64 of `out` (0-1, then 2-3).
        unsafe {
            vst1q_f64(out.as_mut_ptr(), self.0);
            vst1q_f64(out[2..].as_mut_ptr(), self.1);
        }
        out
    }

    /// `_mm256_add_pd`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn add(self, b: Self) -> Self {
        Self(vaddq_f64(self.0, b.0), vaddq_f64(self.1, b.1))
    }

    /// `_mm256_sub_pd`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn sub(self, b: Self) -> Self {
        Self(vsubq_f64(self.0, b.0), vsubq_f64(self.1, b.1))
    }

    /// `_mm256_mul_pd`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn mul(self, b: Self) -> Self {
        Self(vmulq_f64(self.0, b.0), vmulq_f64(self.1, b.1))
    }

    /// `_mm256_fmadd_pd(a, b, c)`: `a * b + c` with one rounding. NEON puts
    /// the addend first: `vfmaq_f64(c, a, b)`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn fmadd(a: Self, b: Self, c: Self) -> Self {
        Self(vfmaq_f64(c.0, a.0, b.0), vfmaq_f64(c.1, a.1, b.1))
    }

    /// `_mm256_fnmadd_pd(a, b, c)`: `c - a * b` with one rounding. NEON puts
    /// the minuend first: `vfmsq_f64(c, a, b)`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn fnmadd(a: Self, b: Self, c: Self) -> Self {
        Self(vfmsq_f64(c.0, a.0, b.0), vfmsq_f64(c.1, a.1, b.1))
    }

    /// `_mm256_andnot_pd(_mm256_set1_pd(-0.0), self)`: the sign bit cleared,
    /// on the bits (no floating-point operation).
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn abs_bits(self) -> Self {
        let sign = vdupq_n_u64(1 << 63);
        Self(
            vreinterpretq_f64_u64(vbicq_u64(vreinterpretq_u64_f64(self.0), sign)),
            vreinterpretq_f64_u64(vbicq_u64(vreinterpretq_u64_f64(self.1), sign)),
        )
    }

    /// `_mm256_cmp_pd(self, b, _CMP_GT_OQ)`; false where a lane is NaN.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn gt(self, b: Self) -> Mask4 {
        Mask4(vcgtq_f64(self.0, b.0), vcgtq_f64(self.1, b.1))
    }

    /// `_mm256_cmp_pd(self, b, _CMP_GE_OQ)`; false where a lane is NaN.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn ge(self, b: Self) -> Mask4 {
        Mask4(vcgeq_f64(self.0, b.0), vcgeq_f64(self.1, b.1))
    }

    /// `_mm256_cmp_pd(self, b, _CMP_LE_OQ)`; false where a lane is NaN.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn le(self, b: Self) -> Mask4 {
        Mask4(vcleq_f64(self.0, b.0), vcleq_f64(self.1, b.1))
    }

    /// `_mm256_cmp_pd(self, b, _CMP_LT_OQ)`; false where a lane is NaN.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn lt(self, b: Self) -> Mask4 {
        Mask4(vcltq_f64(self.0, b.0), vcltq_f64(self.1, b.1))
    }

    /// `_mm256_blendv_pd(if_false, if_true, mask)`: `if_true` where `mask` is
    /// set. NEON puts the mask first and `if_true` before `if_false`.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn select(mask: Mask4, if_true: Self, if_false: Self) -> Self {
        Self(
            vbslq_f64(mask.0, if_true.0, if_false.0),
            vbslq_f64(mask.1, if_true.1, if_false.1),
        )
    }

    /// `numeric_guard::lanes_valid` on the four lanes: the exact all-lane
    /// success test on the raw bits, integer operations only. `upper` must be
    /// positive and finite; every caller in the product code passes one of
    /// the fixed positive finite product bounds, and the function does not
    /// assert this.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn lanes_valid(self, nonnegative: bool, upper: f64) -> bool {
        // SAFETY: this function requires NEON; callers pass one of the fixed
        // positive finite product bounds.
        unsafe { crate::numeric_guard::lanes_valid(self.0, self.1, nonnegative, upper) }
    }

    /// The raw bits of the four lanes, lane 0 first.
    #[cfg(test)]
    pub(crate) fn to_bits(self) -> [u64; 4] {
        // SAFETY: `float64x2_t` and `[u64; 2]` are both 16-byte plain bit
        // containers, lane 0 first.
        let (lo, hi) = unsafe {
            (
                std::mem::transmute::<float64x2_t, [u64; 2]>(self.0),
                std::mem::transmute::<float64x2_t, [u64; 2]>(self.1),
            )
        };
        [lo[0], lo[1], hi[0], hi[1]]
    }

    /// Four lanes from raw bits, lane 0 first.
    #[cfg(test)]
    pub(crate) fn from_bits(bits: [u64; 4]) -> Self {
        // SAFETY: as in `to_bits`.
        unsafe {
            Self(
                std::mem::transmute::<[u64; 2], float64x2_t>([bits[0], bits[1]]),
                std::mem::transmute::<[u64; 2], float64x2_t>([bits[2], bits[3]]),
            )
        }
    }
}

impl Mask4 {
    /// `_mm256_and_pd` of two masks.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn and(self, b: Self) -> Self {
        Self(vandq_u64(self.0, b.0), vandq_u64(self.1, b.1))
    }

    /// `_mm256_andnot_pd(self, b)`: `b` where `self` is clear.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) fn andnot(self, b: Self) -> Self {
        Self(vbicq_u64(b.0, self.0), vbicq_u64(b.1, self.1))
    }
}

/// Filter and smoother state of one four-lane group (bands `4v..4v+4`).
pub(crate) struct TolGroupState {
    gain: F64x4,
    sb0: F64x4,
    sa1: F64x4,
    a1: [F64x4; 3],
    a2: [F64x4; 3],
    z0: [F64x4; 3],
    z1: [F64x4; 3],
    sm: [F64x4; 3],
}

#[target_feature(enable = "neon")]
fn check_lanes(
    value: F64x4,
    nonnegative: bool,
) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
    if value.lanes_valid(nonnegative, f64::MAX) {
        return Ok(());
    }
    check_lanes_slow(value, nonnegative)
}

#[cold]
#[inline(never)]
#[target_feature(enable = "neon")]
fn check_lanes_slow(
    value: F64x4,
    nonnegative: bool,
) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
    use crate::numeric_guard::{classify_nonnegative_bounded, DomainFault};
    let lanes = value.to_array();
    for (lane, v) in lanes.into_iter().enumerate() {
        if !v.is_finite() {
            return Err((lane, DomainFault::NonFinite));
        }
        if nonnegative {
            classify_nonnegative_bounded(v, f64::MAX).map_err(|e| (lane, e))?;
        }
    }
    Ok(())
}

impl TolGroupState {
    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn numeric_reason_mask(&self) -> u32 {
        use crate::numeric_guard::{classify_nonnegative_bounded, DomainFault};
        let mut mask = 0;
        for (value, nonnegative) in self
            .z0
            .iter()
            .chain(&self.z1)
            .map(|v| (v, false))
            .chain(self.sm.iter().map(|v| (v, true)))
        {
            let lanes = value.to_array();
            for v in lanes {
                if !v.is_finite() {
                    mask |= DomainFault::NonFinite.reason_mask();
                } else if nonnegative {
                    if let Err(e) = classify_nonnegative_bounded(v, f64::MAX) {
                        mask |= e.reason_mask();
                    }
                }
            }
        }
        mask
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn validate_numeric(
        &self,
    ) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
        let mut fault = None;
        for &value in self.z0.iter().chain(&self.z1) {
            merge_fault(&mut fault, check_lanes(value, false));
        }
        for &value in &self.sm {
            merge_fault(&mut fault, check_lanes(value, true));
        }
        fault.map_or(Ok(()), Err)
    }

    /// `advance` with every persistent and intermediate vector checked; the
    /// state is validated first, so no comparison sees a NaN from it.
    ///
    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn advance_checked(
        &mut self,
        sample: f64,
    ) -> Result<F64x4, (usize, crate::numeric_guard::DomainFault)> {
        // SAFETY: this function requires NEON.
        unsafe {
            self.validate_numeric()?;
        }
        let xs = F64x4::splat(sample);
        let mut y = xs.mul(self.gain);
        let mut fault = None;
        merge_fault(&mut fault, check_lanes(y, false));
        let b1s = [2.0, 0.0, -2.0];
        let b2s = [1.0, -1.0, 1.0];
        for section in 0..3 {
            let xin = y;
            y = xin.add(self.z0[section]);
            let b1v = F64x4::splat(b1s[section]);
            let t = F64x4::fmadd(b1v, xin, self.z1[section]);
            self.z0[section] = F64x4::fnmadd(self.a1[section], y, t);
            let b2v = F64x4::splat(b2s[section]);
            self.z1[section] = F64x4::fnmadd(self.a2[section], y, b2v.mul(xin));
            for value in [y, self.z0[section], self.z1[section]] {
                merge_fault(&mut fault, check_lanes(value, false));
            }
        }
        y = y.mul(y);
        merge_fault(&mut fault, check_lanes(y, true));
        for stage in &mut self.sm {
            *stage = F64x4::fmadd(self.sb0, y, self.sa1.mul(*stage));
            merge_fault(&mut fault, check_lanes(*stage, true));
            y = *stage;
        }
        fault.map_or(Ok(y), Err)
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn new(v: usize) -> Self {
        let mut g = [0.0; 4];
        let mut b0s = [0.0; 4];
        let mut a1s = [0.0; 4];
        let mut a1c = [[0.0; 4]; 3];
        let mut a2c = [[0.0; 4]; 3];
        for lane in 0..4 {
            let band = 4 * v + lane;
            g[lane] = TOB_GAIN[band];
            let (b0, smooth_a1) = smoothing_coeff(band);
            b0s[lane] = b0;
            a1s[lane] = smooth_a1;
            for section in 0..3 {
                (a1c[section][lane], a2c[section][lane]) = feedback_coeffs(band, section);
            }
        }
        let mut a1 = [F64x4::zero(); 3];
        let mut a2 = [F64x4::zero(); 3];
        for section in 0..3 {
            a1[section] = F64x4::from_array(a1c[section]);
            a2[section] = F64x4::from_array(a2c[section]);
        }
        Self {
            gain: F64x4::from_array(g),
            sb0: F64x4::from_array(b0s),
            sa1: F64x4::from_array(a1s),
            a1,
            a2,
            z0: [F64x4::zero(); 3],
            z1: [F64x4::zero(); 3],
            sm: [F64x4::zero(); 3],
        }
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn reset(&mut self) {
        self.z0 = [F64x4::zero(); 3];
        self.z1 = [F64x4::zero(); 3];
        self.sm = [F64x4::zero(); 3];
    }

    /// Bit-exact duplicate of creation coefficients and numeric vectors without extra FP arithmetic.
    ///
    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn copy_exact(&self) -> Self {
        Self {
            gain: self.gain,
            sb0: self.sb0,
            sa1: self.sa1,
            a1: self.a1,
            a2: self.a2,
            z0: self.z0,
            z1: self.z1,
            sm: self.sm,
        }
    }

    /// Synchronize only the 9 numeric vectors (`z0`, `z1`, `sm`) by lane bits;
    /// creation coefficients (`gain`, `sb0`, `sa1`, `a1`, `a2`) are never modified.
    ///
    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn sync_numeric_from(&mut self, src: &Self) {
        self.z0 = src.z0;
        self.z1 = src.z1;
        self.sm = src.sm;
    }

    #[cfg(test)]
    pub(crate) fn coeff_bits(&self) -> [u64; 36] {
        let mut out = [0u64; 36];
        let vecs = [
            self.gain, self.sb0, self.sa1, self.a1[0], self.a1[1], self.a1[2], self.a2[0],
            self.a2[1], self.a2[2],
        ];
        for (i, v) in vecs.into_iter().enumerate() {
            out[i * 4..i * 4 + 4].copy_from_slice(&v.to_bits());
        }
        out
    }

    #[cfg(test)]
    pub(crate) fn inject_nan_for_test(&mut self) {
        let mut lanes = self.z0[0].to_bits();
        lanes[0] = f64::NAN.to_bits();
        self.z0[0] = F64x4::from_bits(lanes);
    }

    #[cfg(test)]
    pub(crate) fn inject_raw_bits(&mut self, lane: usize, field: usize, bits: u64) {
        assert!(
            lane < 4 && field < 9,
            "TOL NEON lane/field out of range: lane={lane} field={field}"
        );
        let target = if field < 6 {
            if field.is_multiple_of(2) {
                &mut self.z0[field / 2]
            } else {
                &mut self.z1[field / 2]
            }
        } else {
            &mut self.sm[field - 6]
        };
        let mut values = target.to_bits();
        values[lane] = bits;
        *target = F64x4::from_bits(values);
    }

    #[cfg(test)]
    pub(crate) fn numeric_bits(&self) -> [u64; 36] {
        let mut out = [0u64; 36];
        // Same per-band order as scalar: for lane in 0..4: z0[0..3]/z1[0..3], then sm[0..3].
        let z0 = self.z0.map(F64x4::to_bits);
        let z1 = self.z1.map(F64x4::to_bits);
        let sm = self.sm.map(F64x4::to_bits);
        let mut idx = 0;
        for lane in 0..4 {
            for (a, b) in z0.iter().zip(&z1) {
                out[idx] = a[lane];
                out[idx + 1] = b[lane];
                idx += 2;
            }
            for s in &sm {
                out[idx] = s[lane];
                idx += 1;
            }
        }
        out
    }

    /// One persistent field as four lanes, lane 0 first; field numbers as in
    /// `inject_raw_bits`.
    #[cfg(test)]
    pub(crate) fn field_lanes(&self, field: usize) -> [f64; 4] {
        let bits = self.numeric_bits();
        std::array::from_fn(|lane| f64::from_bits(bits[lane * 9 + field]))
    }

    /// Write one persistent field from four lanes, lane 0 first; field
    /// numbers as in `inject_raw_bits`.
    #[cfg(test)]
    pub(crate) fn set_field_lanes(&mut self, field: usize, values: [f64; 4]) {
        for (lane, value) in values.into_iter().enumerate() {
            self.inject_raw_bits(lane, field, value.to_bits());
        }
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn advance(&mut self, sample: f64) -> F64x4 {
        let xs = F64x4::splat(sample);
        let mut y = xs.mul(self.gain);
        // `TOB_B[section][1..3]`; `TOB_B[section][0] == 1` is folded into the add.
        let b1s = [2.0, 0.0, -2.0];
        let b2s = [1.0, -1.0, 1.0];
        for section in 0..3 {
            let xin = y;
            y = xin.add(self.z0[section]);
            let b1v = F64x4::splat(b1s[section]);
            let t = F64x4::fmadd(b1v, xin, self.z1[section]);
            self.z0[section] = F64x4::fnmadd(self.a1[section], y, t);
            let b2v = F64x4::splat(b2s[section]);
            self.z1[section] = F64x4::fnmadd(self.a2[section], y, b2v.mul(xin));
        }
        y = y.mul(y);
        for stage_state in &mut self.sm {
            *stage_state = F64x4::fmadd(self.sb0, y, self.sa1.mul(*stage_state));
            y = *stage_state;
        }
        y
    }
}

/// The four lanes of a group's output, lane 0 first: the NEON twin of
/// `avx2::store4`.
#[inline]
#[target_feature(enable = "neon")]
pub(crate) fn store4(value: F64x4) -> [f64; 4] {
    value.to_array()
}

/// # Safety
/// Caller must ensure NEON is available.
#[target_feature(enable = "neon")]
#[cfg(any(test, feature = "internals"))]
unsafe fn tol_group_neon(sig: &[f64], v: usize, out_group: &mut [f64], n_time: usize) {
    debug_assert_eq!(out_group.len(), 4 * n_time);
    // SAFETY: this function requires NEON.
    let mut state = unsafe { TolGroupState::new(v) };

    let mut frame = 0usize;
    for (i, &sample) in sig.iter().enumerate() {
        // SAFETY: as above.
        let y = unsafe { state.advance(sample) };
        if i % DEC_FACTOR == 0 {
            let lanes = store4(y);
            for lane in 0..4 {
                out_group[lane * n_time + frame] = intensity_to_db(lanes[lane]);
            }
            frame += 1;
        }
    }
}

/// NEON filter bank: 28 bands as 7 independent four-lane groups, with the
/// contract of `third_octave_levels_avx2`.
///
/// # Safety
/// Caller must ensure NEON is available before calling.
#[cfg(any(test, feature = "internals"))]
pub unsafe fn third_octave_levels_neon(sig: &[f64], mode: ParMode) -> (Vec<f64>, usize) {
    crate::zwtv::simd_common::tol_levels_shell(sig, mode, |v, group, n_time| {
        // SAFETY: the caller guarantees NEON.
        unsafe { tol_group_neon(sig, v, group, n_time) };
    })
}

/// The four lanes of a vector, lane 0 first.
#[cfg(test)]
pub(super) fn lanes(value: F64x4) -> [f64; 4] {
    value.to_bits().map(f64::from_bits)
}

/// `check_lanes` on four lanes given as an array, lane 0 first.
///
/// # Safety
/// Caller must ensure NEON is available.
#[cfg(test)]
#[target_feature(enable = "neon")]
pub(super) unsafe fn check_lanes_of(
    values: [f64; 4],
    nonnegative: bool,
) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
    check_lanes(F64x4::from_array(values), nonnegative)
}
