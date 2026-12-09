//! NEON nonlinear-decay kernel (aarch64): 21 bands as five four-lane groups
//! ([`F64x4`]) plus a scalar tail band.
//!
//! Operation for operation the AVX2 kernel (`avx2.rs`): the same products,
//! sums, fused multiply-adds, comparisons and selections in the same order.
//! The checks read raw bits with integer operations before any comparison
//! sees the values, as in `avx2.rs`.

use super::params::{NlInit, NL_EPS, NL_SUBSTEPS};
#[cfg(any(test, feature = "internals"))]
use crate::zwtv::par::ParMode;
use crate::zwtv::third_octave_levels::F64x4;

/// NEON nonlinear temporal decay, with the contract of `nl_loudness_avx2`.
///
/// # Safety
/// Caller must ensure NEON is available.
#[cfg(any(test, feature = "internals"))]
pub unsafe fn nl_loudness_neon(
    core: &[f64],
    n_time: usize,
    mode: ParMode,
    init: NlInit,
) -> Vec<f64> {
    super::scalar::nl_groups_shell(core, n_time, mode, init, |group, band, b| {
        // SAFETY: the caller guarantees NEON.
        unsafe { nl_loudness_process4(core, group, n_time, band, b, init) };
    })
}

#[inline]
#[target_feature(enable = "neon")]
#[cfg(any(test, feature = "internals"))]
fn nl_loudness_load4(core: &[f64], n_time: usize, band: usize, t: usize) -> F64x4 {
    F64x4::from_array([
        core[band * n_time + t],
        core[(band + 1) * n_time + t],
        core[(band + 2) * n_time + t],
        core[(band + 3) * n_time + t],
    ])
}

/// The four lanes `src[0..4]`, lane 0 first: the 4-lane load the stream
/// stage uses for every SIMD kernel (`avx2::load4` on x86_64).
#[inline]
#[target_feature(enable = "neon")]
pub(crate) fn load4(src: &[f64]) -> F64x4 {
    F64x4::from_array([src[0], src[1], src[2], src[3]])
}

/// Write the four lanes to `dst[0..4]`, lane 0 first (`avx2::write4` on
/// x86_64).
#[inline]
#[target_feature(enable = "neon")]
pub(crate) fn write4(value: F64x4, dst: &mut [f64]) {
    dst[..4].copy_from_slice(&value.to_array());
}

/// Broadcast network constants, see [`super::nl_coeffs`].
pub(crate) struct NlConsts {
    b0: F64x4,
    b1: F64x4,
    b2: F64x4,
    b3: F64x4,
    b4: F64x4,
    b5: F64x4,
    inv_iter: F64x4,
    eps: F64x4,
}

impl NlConsts {
    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn new(b: [f64; 6]) -> Self {
        Self {
            b0: F64x4::splat(b[0]),
            b1: F64x4::splat(b[1]),
            b2: F64x4::splat(b[2]),
            b3: F64x4::splat(b[3]),
            b4: F64x4::splat(b[4]),
            b5: F64x4::splat(b[5]),
            inv_iter: F64x4::splat(1.0 / NL_SUBSTEPS as f64),
            eps: F64x4::splat(NL_EPS),
        }
    }
}

/// Capacitor voltages of four bands; lane-wise twin of `NlBandState`.
pub(crate) struct NlGroupState {
    prev_uo: F64x4,
    prev_u2: F64x4,
}

#[target_feature(enable = "neon")]
fn check_core_lanes(value: F64x4) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
    if value.lanes_valid(true, crate::numeric_guard::CORE_MAX) {
        return Ok(());
    }
    use crate::numeric_guard::{classify_nonnegative_bounded, CORE_MAX};
    let lanes = value.to_array();
    for (lane, v) in lanes.into_iter().enumerate() {
        classify_nonnegative_bounded(v, CORE_MAX).map_err(|e| (lane, e))?;
    }
    Ok(())
}

impl NlGroupState {
    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn numeric_reason_mask(&self) -> u32 {
        use crate::numeric_guard::{classify_nonnegative_bounded, CORE_MAX};
        let mut mask = 0;
        for value in [self.prev_uo, self.prev_u2] {
            let lanes = value.to_array();
            for v in lanes {
                if let Err(e) = classify_nonnegative_bounded(v, CORE_MAX) {
                    mask |= e.reason_mask();
                }
            }
        }
        mask
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[cfg(test)]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn inject_numeric(&mut self, field: usize, lane: usize, value: f64) {
        let vector = match field {
            0 => &mut self.prev_uo,
            1 => &mut self.prev_u2,
            _ => panic!("test field"),
        };
        let mut values = vector.to_array();
        values[lane] = value;
        *vector = F64x4::from_array(values);
    }

    #[cfg(test)]
    pub(crate) fn inject_raw_bits(&mut self, lane: usize, field: usize, bits: u64) {
        assert!(
            lane < 4 && field < 2,
            "NL NEON lane/field out of range: lane={lane} field={field}"
        );
        let target = match field {
            0 => &mut self.prev_uo,
            1 => &mut self.prev_u2,
            _ => unreachable!(),
        };
        let mut values = target.to_bits();
        values[lane] = bits;
        *target = F64x4::from_bits(values);
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn validate_numeric(
        &self,
    ) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
        let a = check_core_lanes(self.prev_uo).err();
        let b = check_core_lanes(self.prev_u2).err();
        a.into_iter()
            .chain(b)
            .min_by_key(|x| x.0)
            .map_or(Ok(()), Err)
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn is_entry_valid(&self) -> bool {
        use crate::numeric_guard::CORE_MAX;
        self.prev_uo.lanes_valid(true, CORE_MAX) && self.prev_u2.lanes_valid(true, CORE_MAX)
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn core_lanes_valid(v: F64x4) -> bool {
        v.lanes_valid(true, crate::numeric_guard::CORE_MAX)
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn advance_frame_checked(
        &mut self,
        row: F64x4,
        next: F64x4,
        c: &NlConsts,
    ) -> Result<F64x4, (usize, crate::numeric_guard::DomainFault)> {
        // SAFETY: this function requires NEON.
        unsafe {
            self.validate_numeric()?;
        }
        check_core_lanes(row)?;
        check_core_lanes(next)?;
        let delta = next.sub(row).mul(c.inv_iter);
        let mut out0 = F64x4::zero();
        for k in 0..NL_SUBSTEPS {
            let ui = F64x4::fmadd(delta, F64x4::splat(k as f64), row);
            // A valid interpolation may be a tiny negative subnormal. Only
            // selected persistent states have the nonnegative invariant.
            let uo = self.next_uo(ui, c);
            let u2 = self.next_u2(ui, uo, c);
            self.prev_uo = uo;
            self.prev_u2 = u2;
            let fault = check_core_lanes(uo)
                .err()
                .into_iter()
                .chain(check_core_lanes(u2).err())
                .min_by_key(|x| x.0);
            if let Some(fault) = fault {
                return Err(fault);
            }
            if k == 0 {
                out0 = uo;
            }
            self.prev_uo = uo;
            self.prev_u2 = u2;
        }
        Ok(out0)
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn zero() -> Self {
        Self {
            prev_uo: F64x4::zero(),
            prev_u2: F64x4::zero(),
        }
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn seed(init: NlInit, last_row: F64x4, c: &NlConsts) -> Self {
        match init {
            // SAFETY: this function requires NEON.
            NlInit::Zero => unsafe { Self::zero() },
            // SAFETY: as above.
            NlInit::MosqitoTail => unsafe { Self::mosqito_seed(last_row, c) },
        }
    }

    /// # Safety
    /// Caller must ensure NEON is available.
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn mosqito_seed(last_row: F64x4, c: &NlConsts) -> Self {
        let last_delta = F64x4::zero().sub(last_row).mul(c.inv_iter);
        Self {
            prev_uo: F64x4::fmadd(last_delta, F64x4::splat((NL_SUBSTEPS - 1) as f64), last_row),
            prev_u2: F64x4::zero(),
        }
    }

    /// Lane-wise `NlBandState::advance_frame`.
    ///
    /// # Safety
    /// Caller must ensure NEON is available.
    #[inline]
    #[target_feature(enable = "neon")]
    pub(crate) unsafe fn advance_frame(&mut self, row: F64x4, next: F64x4, c: &NlConsts) -> F64x4 {
        let delta = next.sub(row).mul(c.inv_iter);
        let mut out0 = F64x4::zero();
        for k in 0..NL_SUBSTEPS {
            let ui = F64x4::fmadd(delta, F64x4::splat(k as f64), row);
            let uo = self.next_uo(ui, c);
            let u2 = self.next_u2(ui, uo, c);
            if k == 0 {
                out0 = uo;
            }
            self.prev_uo = uo;
            self.prev_u2 = u2;
        }
        out0
    }

    /// Lane-wise `NlBandState::next_uo`.
    #[inline]
    #[target_feature(enable = "neon")]
    fn next_uo(&self, ui: F64x4, c: &NlConsts) -> F64x4 {
        let coupled = F64x4::fnmadd(self.prev_u2, c.b3, self.prev_uo.mul(c.b2));
        let take_coupled = self.prev_uo.gt(self.prev_u2).and(coupled.ge(ui));
        let uo = F64x4::select(take_coupled, coupled, ui);
        let single = self.prev_uo.mul(c.b4);
        let take_single = self.prev_uo.le(self.prev_u2).and(single.ge(ui));
        F64x4::select(take_single, single, uo)
    }

    /// Lane-wise `NlBandState::next_u2`.
    #[inline]
    #[target_feature(enable = "neon")]
    fn next_u2(&self, ui: F64x4, uo: F64x4, c: &NlConsts) -> F64x4 {
        let coupled = F64x4::fnmadd(self.prev_u2, c.b1, self.prev_uo.mul(c.b0));
        let take_coupled = ui
            .lt(self.prev_uo)
            .and(self.prev_uo.gt(self.prev_u2))
            .and(coupled.le(uo));
        let u2 = F64x4::select(take_coupled, coupled, uo);
        let charging = F64x4::fmadd(self.prev_u2.sub(ui), c.b5, ui);
        let diff_abs = ui.sub(self.prev_uo).abs_bits();
        let level_and_not_above = diff_abs.lt(c.eps).and(uo.le(self.prev_u2));
        let take_charging = level_and_not_above.andnot(ui.ge(self.prev_uo));
        F64x4::select(take_charging, charging, u2)
    }
}

/// # Safety
/// Caller must ensure NEON is available.
#[target_feature(enable = "neon")]
#[cfg(any(test, feature = "internals"))]
unsafe fn nl_loudness_process4(
    core: &[f64],
    out_group: &mut [f64],
    n_time: usize,
    band: usize,
    b: [f64; 6],
    init: NlInit,
) {
    debug_assert_eq!(out_group.len(), 4 * n_time);
    // SAFETY: this function requires NEON.
    let c = unsafe { NlConsts::new(b) };
    let last = n_time - 1;
    let last_row = nl_loudness_load4(core, n_time, band, last);
    // SAFETY: as above.
    let mut state = unsafe { NlGroupState::seed(init, last_row, &c) };

    for t in 0..n_time {
        let row = nl_loudness_load4(core, n_time, band, t);
        let next = if t + 1 < n_time {
            nl_loudness_load4(core, n_time, band, t + 1)
        } else {
            F64x4::zero()
        };
        // SAFETY: as above.
        let uo = unsafe { state.advance_frame(row, next, &c) };
        let lanes = uo.to_array();
        for lane in 0..4 {
            out_group[lane * n_time + t] = lanes[lane];
        }
    }
}

/// The four lanes of a vector, lane 0 first.
#[cfg(test)]
pub(super) fn lanes(value: F64x4) -> [f64; 4] {
    value.to_bits().map(f64::from_bits)
}

/// A vector from four lanes, lane 0 first.
#[cfg(test)]
pub(super) fn from_lanes(values: [f64; 4]) -> F64x4 {
    F64x4::from_bits(values.map(f64::to_bits))
}
