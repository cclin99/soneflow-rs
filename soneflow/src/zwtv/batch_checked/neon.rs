//! NEON kernels of the batch stages (aarch64): a group of four bands of the
//! nonlinear decay stage as an `NlUnit`, the twin of `avx2.rs`'s
//! `Avx2Group`. The batch levels stage stays scalar on aarch64 in this step.

use super::nl_unit::{run_unit, NlGroupJob, NlHooks, NlUnit};
use super::shared::{unit_qualified, Fault};
use crate::zwtv::nonlinear_decay::{NlConsts, NlGroupState, NlInit};
use crate::zwtv::third_octave_levels::F64x4;

/// Core values of four bands at frame `t`, lane 0 first.
#[target_feature(enable = "neon")]
#[inline]
fn load(core: &[f64], n: usize, band: usize, t: usize) -> F64x4 {
    F64x4::from_array([
        core[band * n + t],
        core[(band + 1) * n + t],
        core[(band + 2) * n + t],
        core[(band + 3) * n + t],
    ])
}

/// Core values of frame `t` and of the next frame (zero after the last), four lanes.
#[target_feature(enable = "neon")]
#[inline]
fn load_frame(core: &[f64], n: usize, band: usize, t: usize) -> (F64x4, F64x4) {
    let row = load(core, n, band, t);
    let next = if t + 1 < n {
        load(core, n, band, t + 1)
    } else {
        F64x4::zero()
    };
    (row, next)
}

/// Write the four lanes of frame `t` to the band-major output.
#[target_feature(enable = "neon")]
#[inline]
fn store_frame(out: &mut [f64], n: usize, t: usize, value: F64x4) {
    let lanes = value.to_array();
    for lane in 0..4 {
        out[lane * n + t] = lanes[lane];
    }
}

#[cold]
#[inline(never)]
#[target_feature(enable = "neon")]
fn nonlinear_entry_fallback(
    state: &mut NlGroupState,
    row: F64x4,
    next: F64x4,
    c: &NlConsts,
    t: usize,
    band: usize,
) -> Result<F64x4, Fault> {
    // D0 entry failure: no speculation occurred, no FPSR restore; delegate frame `t` to R.
    // SAFETY: this function's own target features are enabled.
    unsafe { state.advance_frame_checked(row, next, c) }.map_err(|(lane, r)| (t, band + lane, r))
}

/// Unchecked steps of frames `start..n`; the slices and constants are taken
/// out of `unit` first so the loop keeps them in registers.
#[target_feature(enable = "neon")]
fn advance_group<F: Fn()>(unit: &mut NeonGroup<'_>, start: usize, each: F) {
    let NeonGroup {
        state,
        c,
        core,
        out,
        n,
        band,
    } = unit;
    let (core, n, band) = (*core, *n, *band);
    for t in start..n {
        each();
        let (row, next) = load_frame(core, n, band, t);
        // SAFETY: this function's own target features are enabled.
        let value = unsafe { state.advance_frame(row, next, c) };
        store_frame(out, n, t, value);
    }
}

/// A group of four bands starting at `band`, read from the band-major core.
/// Built only by [`nonlinear`], which requires NEON; every `unsafe` call
/// below relies on that.
struct NeonGroup<'a> {
    state: NlGroupState,
    c: NlConsts,
    core: &'a [f64],
    out: &'a mut [f64],
    n: usize,
    band: usize,
}

impl NlUnit for NeonGroup<'_> {
    fn frames(&self) -> usize {
        self.n
    }
    fn is_entry_valid(&self) -> bool {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe { self.state.is_entry_valid() }
    }
    fn inputs_ok(&self, t: usize) -> bool {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            NlGroupState::core_lanes_valid(row) && NlGroupState::core_lanes_valid(next)
        }
    }
    fn advance(&mut self, t: usize) {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            let value = self.state.advance_frame(row, next, &self.c);
            store_frame(self.out, self.n, t, value);
        }
    }
    fn advance_from<F: Fn()>(&mut self, start: usize, each: F) {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe { advance_group(self, start, each) };
    }
    fn advance_checked(&mut self, t: usize) -> Result<(), Fault> {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            let value = self
                .state
                .advance_frame_checked(row, next, &self.c)
                .map_err(|(lane, r)| (t, self.band + lane, r))?;
            store_frame(self.out, self.n, t, value);
        }
        Ok(())
    }
    fn entry_fallback(&mut self, t: usize) -> Result<(), Fault> {
        // SAFETY: NEON is available (see `NeonGroup`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            let value =
                nonlinear_entry_fallback(&mut self.state, row, next, &self.c, t, self.band)?;
            store_frame(self.out, self.n, t, value);
        }
        Ok(())
    }
    #[cfg(test)]
    fn inject(&mut self, band: usize, field: usize, raw: u64) {
        self.state.inject_raw_bits(band - self.band, field, raw);
    }
}

/// One group of four bands of the NL stage (terms: see `crate::numeric_guard`).
///
/// # Safety
/// Caller must ensure NEON is available.
#[target_feature(enable = "neon")]
pub(super) unsafe fn nonlinear<H: NlHooks>(
    job: NlGroupJob<'_>,
    out: &mut [f64],
    hooks: H,
) -> Result<(), Fault> {
    let NlGroupJob {
        core,
        n,
        band,
        b,
        init,
        ctx,
    } = job;
    // Read the worker FPCR once before seed and frame computation.
    let qualified = ctx.qualified && unit_qualified();
    hooks.on_unit(qualified);
    let last_row = load(core, n, band, n - 1);
    // SAFETY: this function's own target features are enabled.
    let (c, state) = unsafe {
        let c = NlConsts::new(b);
        let state = NlGroupState::seed(init, last_row, &c);
        (c, state)
    };
    let mut unit = NeonGroup {
        state,
        c,
        core,
        out,
        n,
        band,
    };
    // Due rule d: NL state seeded from input (`MosqitoTail`) is due before first use.
    let due = matches!(init, NlInit::MosqitoTail);
    run_unit(&mut unit, qualified, ctx.validated, due, hooks)
}
