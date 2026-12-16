//! AVX2 nonlinear decay for a group of four bands.
use super::nl_unit::{run_unit, NlHooks, NlUnit};
use super::shared::{unit_qualified, Fault, StageCtx};
use crate::zwtv::nonlinear_decay::{NlConsts, NlGroupState, NlInit};
use std::arch::x86_64::*;

#[target_feature(enable = "avx2,fma")]
#[inline]
unsafe fn load(core: &[f64], n: usize, band: usize, t: usize) -> __m256d {
    _mm256_set_pd(
        core[(band + 3) * n + t],
        core[(band + 2) * n + t],
        core[(band + 1) * n + t],
        core[band * n + t],
    )
}

/// Core values of frame `t` and of the next frame (zero after the last), four lanes.
#[target_feature(enable = "avx2,fma")]
#[inline]
unsafe fn load_frame(core: &[f64], n: usize, band: usize, t: usize) -> (__m256d, __m256d) {
    // SAFETY: this function's own target features are enabled.
    let row = unsafe { load(core, n, band, t) };
    let next = if t + 1 < n {
        // SAFETY: as above.
        unsafe { load(core, n, band, t + 1) }
    } else {
        _mm256_setzero_pd()
    };
    (row, next)
}

/// Write the four lanes of frame `t` to the band-major output.
#[target_feature(enable = "avx2,fma")]
#[inline]
unsafe fn store_frame(out: &mut [f64], n: usize, t: usize, value: __m256d) {
    let mut lanes = [0.0; 4];
    // SAFETY: `lanes` holds four f64; unaligned store.
    unsafe { _mm256_storeu_pd(lanes.as_mut_ptr(), value) };
    for lane in 0..4 {
        out[lane * n + t] = lanes[lane];
    }
}

#[cold]
#[inline(never)]
#[target_feature(enable = "avx2,fma")]
unsafe fn nonlinear_entry_fallback(
    state: &mut NlGroupState,
    row: __m256d,
    next: __m256d,
    c: &NlConsts,
    t: usize,
    band: usize,
) -> Result<__m256d, Fault> {
    // D0 entry failure: no speculation occurred, no MXCSR restore; delegate frame `t` to R.
    // SAFETY: this function's own target features are enabled.
    unsafe { state.advance_frame_checked(row, next, c) }.map_err(|(lane, r)| (t, band + lane, r))
}

/// Unchecked steps of frames `start..n`; the slices and constants are
/// arguments so the loop keeps them in registers.
#[target_feature(enable = "avx2,fma")]
#[allow(clippy::too_many_arguments)]
unsafe fn advance_group<F: Fn()>(
    state: &mut NlGroupState,
    core: &[f64],
    out: &mut [f64],
    n: usize,
    band: usize,
    c: &NlConsts,
    start: usize,
    each: F,
) {
    for t in start..n {
        each();
        // SAFETY: this function's own target features are enabled.
        let (row, next) = unsafe { load_frame(core, n, band, t) };
        // SAFETY: as above.
        let value = unsafe { state.advance_frame(row, next, c) };
        // SAFETY: as above.
        unsafe { store_frame(out, n, t, value) };
    }
}

/// A group of four bands starting at `band`, read from the band-major core.
/// Built only by [`nonlinear`], which requires AVX2 and FMA; every `unsafe`
/// call below relies on that.
struct Avx2Group<'a> {
    state: NlGroupState,
    c: NlConsts,
    core: &'a [f64],
    out: &'a mut [f64],
    n: usize,
    band: usize,
}

impl NlUnit for Avx2Group<'_> {
    fn frames(&self) -> usize {
        self.n
    }
    fn is_entry_valid(&self) -> bool {
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
        unsafe { self.state.is_entry_valid() }
    }
    fn inputs_ok(&self, t: usize) -> bool {
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            NlGroupState::core_lanes_valid(row) && NlGroupState::core_lanes_valid(next)
        }
    }
    fn advance(&mut self, t: usize) {
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
        unsafe {
            let (row, next) = load_frame(self.core, self.n, self.band, t);
            let value = self.state.advance_frame(row, next, &self.c);
            store_frame(self.out, self.n, t, value);
        }
    }
    fn advance_from<F: Fn()>(&mut self, start: usize, each: F) {
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
        unsafe {
            advance_group(
                &mut self.state,
                self.core,
                self.out,
                self.n,
                self.band,
                &self.c,
                start,
                each,
            );
        }
    }
    fn advance_checked(&mut self, t: usize) -> Result<(), Fault> {
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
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
        // SAFETY: AVX2 and FMA are available (see `Avx2Group`).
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
#[target_feature(enable = "avx2,fma")]
#[allow(clippy::too_many_arguments)]
pub(super) unsafe fn nonlinear<H: NlHooks>(
    core: &[f64],
    out: &mut [f64],
    n: usize,
    band: usize,
    b: [f64; 6],
    init: NlInit,
    ctx: StageCtx,
    hooks: H,
) -> Result<(), Fault> {
    // Read the worker MXCSR once before seed and frame computation.
    let qualified = ctx.qualified && unit_qualified();
    hooks.on_unit(qualified);
    // SAFETY: this function's own target features are enabled.
    let (c, state) = unsafe {
        let c = NlConsts::new(b);
        let state = NlGroupState::seed(init, load(core, n, band, n - 1), &c);
        (c, state)
    };
    let mut unit = Avx2Group {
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
