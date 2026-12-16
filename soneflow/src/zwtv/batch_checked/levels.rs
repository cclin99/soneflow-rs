//! Scalar third-octave levels and backend dispatch.
use super::shared::dispatch;
use super::shared::Fault;
use super::tol_unit::{run_unit, TolUnit};
#[cfg(test)]
use super::{batch_hooks, tol_unit::Hooks};
use crate::batch_guard;
use crate::error::{NumericFaultStage as Stage, SoneflowError};
use crate::numeric_guard::{DomainFault, UnitEnv};
use crate::zwtv::grid::DEC_FACTOR;
use crate::zwtv::par::ParMode;
use crate::zwtv::third_octave_levels::{intensity_to_db, TolBandState};
use std::ops::Range;

struct ScalarBand<'a> {
    signal: &'a [f64],
    band: usize,
    row: &'a mut [f64],
}

impl TolUnit for ScalarBand<'_> {
    type State = TolBandState;
    #[inline(never)]
    fn checked(
        &mut self,
        state: Option<&mut TolBandState>,
        block: Range<usize>,
    ) -> Result<(), Fault> {
        let mut fresh;
        let state = match state {
            Some(state) => state,
            None => {
                fresh = self.fresh();
                &mut fresh
            }
        };
        for i in block {
            let value = state
                .advance_checked(self.signal[i])
                .map_err(|r| (i, self.band, r))?;
            if i % DEC_FACTOR == 0 {
                let level = intensity_to_db(value);
                if !level.is_finite() {
                    return Err((i, self.band, DomainFault::NonFinite));
                }
                self.row[i / DEC_FACTOR] = level;
            }
        }
        Ok(())
    }

    #[cfg(test)]
    fn save(&self, state: &TolBandState, dest: &mut Option<TolBandState>) {
        *dest = Some(state.copy_exact());
    }
    #[cfg(test)]
    fn restore(&self, state: &mut TolBandState, saved: Option<&TolBandState>) {
        *state = saved.map_or_else(|| self.fresh(), TolBandState::copy_exact);
    }

    #[cfg(test)]
    fn inject(&self, state: &mut TolBandState, e: &batch_hooks::BatchHookEvent) {
        state.inject_raw_bits(e.field, e.raw_u64);
    }
}

impl ScalarBand<'_> {
    fn fresh(&self) -> TolBandState {
        TolBandState::new(self.band)
    }

    #[inline(always)]
    fn valid(&self, state: &TolBandState) -> bool {
        state.validate_numeric().is_ok()
    }

    #[inline(always)]
    fn silent(&self, state: &mut TolBandState, block: Range<usize>) {
        for &sample in &self.signal[block] {
            state.advance(sample);
        }
    }

    #[inline]
    fn aligned(&mut self, state: &mut TolBandState, block: Range<usize>) -> bool {
        let first = block.start / DEC_FACTOR;
        let mut nonfinite = 0u64;
        for (slot, chunk) in self.row[first..]
            .iter_mut()
            .zip(self.signal[block].chunks(DEC_FACTOR))
        {
            if let Some((&head, tail)) = chunk.split_first() {
                let level = intensity_to_db(state.advance(head));
                nonfinite |= crate::numeric_guard::nonfinite_mask_bit(level);
                *slot = level;
                for &sample in tail {
                    state.advance(sample);
                }
            }
        }
        (nonfinite as i64) >= 0
    }
}

#[inline(never)]
fn levels_scalar_fast(
    env: UnitEnv,
    signal: &[f64],
    band: usize,
    row: &mut [f64],
    #[cfg(test)] mut hooks: Hooks<'_>,
) -> Result<(), Fault> {
    let mut unit = ScalarBand { signal, band, row };
    let mut state = unit.fresh();
    run_unit!(unit, state, hooks, Some(env), |block| {
        unit.aligned(&mut state, block)
    })
}

fn levels_scalar(
    signal: &[f64],
    band: usize,
    row: &mut [f64],
    #[cfg(test)] ctx: &batch_hooks::StageHookContext,
) -> Result<(), Fault> {
    let entry = crate::numeric_guard::capture_unit_env();
    #[cfg(test)]
    let mut hooks = Hooks::new(ctx, band, 1, entry.is_some());
    if let Some(env) = entry {
        return levels_scalar_fast(
            env,
            signal,
            band,
            row,
            #[cfg(test)]
            hooks,
        );
    }
    let mut unit = ScalarBand { signal, band, row };
    let mut state = unit.fresh();
    run_unit!(unit, state, hooks, None, |block| {
        unit.aligned(&mut state, block)
    })
}

pub(super) fn levels_with_backend(
    signal: &[f64],
    mode: ParMode,
    use_simd: bool,
) -> Result<(Vec<f64>, usize), SoneflowError> {
    #[cfg(test)]
    let hook_ctx = batch_hooks::snapshot_stage(1, signal.len());
    let n = signal.len().div_ceil(DEC_FACTOR);
    let mut out = vec![0.0; 28 * n];
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    let _ = use_simd;
    #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
    if use_simd {
        // SAFETY: callers pass `use_simd` only where the kernel's CPU
        // features (AVX2 and FMA, or NEON) are available.
        dispatch(&mut out, 4 * n, mode, |g, part| unsafe {
            super::levels_simd::levels(
                signal,
                g,
                part,
                n,
                #[cfg(test)]
                &hook_ctx,
            )
        })
        .map_err(|(i, b, r)| batch_guard::fault(Stage::Filter, r, i, Some(b)))?;
        return Ok((out, n));
    }
    dispatch(&mut out, n, mode, |band, row| {
        levels_scalar(
            signal,
            band,
            row,
            #[cfg(test)]
            &hook_ctx,
        )
    })
    .map_err(|(i, b, r)| batch_guard::fault(Stage::Filter, r, i, Some(b)))?;
    Ok((out, n))
}

pub(crate) fn levels(signal: &[f64], mode: ParMode) -> Result<(Vec<f64>, usize), SoneflowError> {
    levels_with_backend(signal, mode, crate::simd::use_simd())
}
