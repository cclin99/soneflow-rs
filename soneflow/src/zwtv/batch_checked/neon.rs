//! NEON kernels of the batch stages (aarch64), the twins of `avx2.rs`: the
//! levels of a group of four filter-bank bands (checked path, fast path,
//! cold replay), and a group of four bands of the nonlinear decay stage as an
//! `NlUnit` (`Avx2Group`'s twin). The control flow is that of `avx2.rs`; the
//! floating-point environment goes through `numeric_guard`'s `UnitEnv`
//! (`capture_unit_env`, `read_unit_env`, `restore_unit_env`) where `avx2.rs`
//! reads and restores MXCSR.

use super::nl_unit::{run_unit, NlGroupJob, NlHooks, NlUnit};
use super::shared::{unit_qualified, Fault};
use crate::numeric_guard::{DomainFault, UnitEnv};
use crate::zwtv::grid::DEC_FACTOR;
use crate::zwtv::nonlinear_decay::{NlConsts, NlGroupState, NlInit};
use crate::zwtv::third_octave_levels::{intensity_to_db, F64x4, TolGroupState};

#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_checked(
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<(), (usize, usize, DomainFault)> {
    // SAFETY: this function's own target features are enabled.
    let mut state = unsafe { TolGroupState::new(group) };
    for (i, &sample) in signal.iter().enumerate() {
        // SAFETY: as above.
        let value = unsafe { state.advance_checked(sample) }
            .map_err(|(lane, r)| (i, group * 4 + lane, r))?;
        if i % DEC_FACTOR == 0 {
            let lanes = value.to_array();
            for lane in 0..4 {
                let level = intensity_to_db(lanes[lane]);
                if !level.is_finite() {
                    return Err((i, group * 4 + lane, DomainFault::NonFinite));
                }
                out[lane * n + i / DEC_FACTOR] = level;
            }
        }
    }
    Ok(())
}

#[cold]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_cold_replay(
    entry_env: UnitEnv,
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<(), (usize, usize, DomainFault)> {
    #[cfg(test)]
    super::test_counters::record_simd_cold_replay();
    crate::numeric_guard::restore_unit_env(entry_env);
    levels_checked(signal, group, out, n)
}

#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_fast(
    entry_env: UnitEnv,
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<(), (usize, usize, DomainFault)> {
    #[cfg(test)]
    super::test_counters::record_simd_fast_block();
    // SAFETY: this function's own target features are enabled.
    let mut state = unsafe { TolGroupState::new(group) };
    let mut nonfinite_acc = 0u64;
    {
        let (r0, rest) = out.split_at_mut(n);
        let (r1, rest) = rest.split_at_mut(n);
        let (r2, r3) = rest.split_at_mut(n);
        for (chunk, ((s0, s1), (s2, s3))) in signal.chunks(DEC_FACTOR).zip(
            r0.iter_mut()
                .zip(r1.iter_mut())
                .zip(r2.iter_mut().zip(r3.iter_mut())),
        ) {
            if let Some((&first, tail)) = chunk.split_first() {
                // SAFETY: as above.
                let value = unsafe { state.advance(first) };
                let lanes = value.to_array();
                let l0 = intensity_to_db(lanes[0]);
                let l1 = intensity_to_db(lanes[1]);
                let l2 = intensity_to_db(lanes[2]);
                let l3 = intensity_to_db(lanes[3]);
                nonfinite_acc |= crate::numeric_guard::nonfinite_mask_bit(l0)
                    | crate::numeric_guard::nonfinite_mask_bit(l1)
                    | crate::numeric_guard::nonfinite_mask_bit(l2)
                    | crate::numeric_guard::nonfinite_mask_bit(l3);
                *s0 = l0;
                *s1 = l1;
                *s2 = l2;
                *s3 = l3;
                for &sample in tail {
                    // SAFETY: as above.
                    let _ = unsafe { state.advance(sample) };
                }
            }
        }
    }
    // SAFETY: as above.
    if (nonfinite_acc as i64) < 0 || unsafe { state.validate_numeric() }.is_err() {
        return levels_cold_replay(entry_env, signal, group, out, n);
    }
    Ok(())
}

/// A group's state and position at a hook, for a replay from there.
#[cfg(test)]
struct BatchTolNeonSnapshot {
    state: TolGroupState,
    start_sample: usize,
    phase: usize,
    emission_idx: usize,
}

#[cfg(test)]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_checked_with_hooks(
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
    hooks: &[super::batch_hooks::BatchHookEvent],
    ctx: &super::batch_hooks::StageHookContext,
) -> Result<(), (usize, usize, DomainFault)> {
    // SAFETY: this function's own target features are enabled.
    let mut state = unsafe { TolGroupState::new(group) };
    let mut h_idx = 0usize;
    for (i, &sample) in signal.iter().enumerate() {
        while h_idx < hooks.len() && hooks[h_idx].sample == i {
            let ev = hooks[h_idx];
            state.inject_raw_bits(ev.band - group * 4, ev.field, ev.raw_u64);
            ctx.record_executed_write();
            h_idx += 1;
        }
        // SAFETY: as above.
        let value = unsafe { state.advance_checked(sample) }
            .map_err(|(lane, r)| (i, group * 4 + lane, r))?;
        if i % DEC_FACTOR == 0 {
            let lanes = value.to_array();
            for lane in 0..4 {
                let level = intensity_to_db(lanes[lane]);
                if !level.is_finite() {
                    return Err((i, group * 4 + lane, DomainFault::NonFinite));
                }
                out[lane * n + i / DEC_FACTOR] = level;
            }
        }
    }
    Ok(())
}

/// `avx2.rs`'s `levels_checked_from_snapshot`, with the snapshot passed whole.
#[cfg(test)]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_checked_from_snapshot(
    snap: BatchTolNeonSnapshot,
    signal_slice: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<TolGroupState, (usize, usize, DomainFault)> {
    let BatchTolNeonSnapshot {
        mut state,
        start_sample,
        mut phase,
        mut emission_idx,
    } = snap;
    for (offset, &sample) in signal_slice.iter().enumerate() {
        let i = start_sample + offset;
        // SAFETY: this function's own target features are enabled.
        let value = unsafe { state.advance_checked(sample) }
            .map_err(|(lane, r)| (i, group * 4 + lane, r))?;
        if phase == 0 {
            let lanes = value.to_array();
            for lane in 0..4 {
                let level = intensity_to_db(lanes[lane]);
                if !level.is_finite() {
                    return Err((i, group * 4 + lane, DomainFault::NonFinite));
                }
                out[lane * n + emission_idx] = level;
            }
            emission_idx += 1;
        }
        phase += 1;
        if phase == DEC_FACTOR {
            phase = 0;
        }
    }
    Ok(state)
}

#[cfg(test)]
#[cold]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_cold_replay_from_snapshot(
    entry_env: UnitEnv,
    snap: BatchTolNeonSnapshot,
    signal_slice: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<TolGroupState, (usize, usize, DomainFault)> {
    #[cfg(test)]
    super::test_counters::record_simd_cold_replay();
    crate::numeric_guard::restore_unit_env(entry_env);
    levels_checked_from_snapshot(snap, signal_slice, group, out, n)
}

#[cfg(test)]
#[cold]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_cold_replay_reconstruct(
    entry_env: UnitEnv,
    signal_slice: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
) -> Result<TolGroupState, (usize, usize, DomainFault)> {
    #[cfg(test)]
    super::test_counters::record_simd_cold_replay();
    crate::numeric_guard::restore_unit_env(entry_env);
    let fresh = BatchTolNeonSnapshot {
        // SAFETY: this function's own target features are enabled.
        state: unsafe { TolGroupState::new(group) },
        start_sample: 0,
        phase: 0,
        emission_idx: 0,
    };
    levels_checked_from_snapshot(fresh, signal_slice, group, out, n)
}

#[cfg(test)]
#[inline(never)]
#[target_feature(enable = "neon")]
fn levels_fast_with_hooks(
    entry_env: UnitEnv,
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
    hooks: &[super::batch_hooks::BatchHookEvent],
    ctx: &super::batch_hooks::StageHookContext,
) -> Result<(), (usize, usize, DomainFault)> {
    // SAFETY: this function's own target features are enabled.
    let mut state = unsafe { TolGroupState::new(group) };
    let mut pos = 0usize;
    let mut phase = 0usize;
    let mut emission_idx = 0usize;
    let mut h_idx = 0usize;
    let mut due_tol = false;
    let mut block_entry_env = entry_env;

    while pos < signal.len() {
        let mut hook_snap: Option<BatchTolNeonSnapshot> = None;
        if h_idx < hooks.len() && hooks[h_idx].sample == pos {
            while h_idx < hooks.len() && hooks[h_idx].sample == pos {
                let ev = hooks[h_idx];
                state.inject_raw_bits(ev.band - group * 4, ev.field, ev.raw_u64);
                ctx.record_executed_write();
                h_idx += 1;
            }
            // Due rule c: a hook wrote TOL state.
            due_tol = true;
            ctx.record_due(1, group * 4, pos, due_tol);
            // Post-hook snapshot preserves all 36 numeric values, all 36 construction coeff bits,
            // phase, and original sample / emission indices.
            hook_snap = Some(BatchTolNeonSnapshot {
                // SAFETY: as above.
                state: unsafe { state.copy_exact() },
                start_sample: pos,
                phase,
                emission_idx,
            });
            // Capture the block entry environment once per hook-delimited block.
            block_entry_env = crate::numeric_guard::read_unit_env().unwrap_or(entry_env);
        }

        let end = hooks.get(h_idx).map_or(signal.len(), |h| h.sample);
        assert!(end > pos && end <= signal.len());
        let block = &signal[pos..end];

        if due_tol {
            // SAFETY: as above.
            if unsafe { state.validate_numeric() }.is_err() {
                assert!(
                    hooks.get(h_idx).is_none_or(|h| h.sample >= end),
                    "STOP CONDITION: batch NEON TOL hook fell inside entry-due replay interval [{}..{})",
                    pos,
                    end
                );
                let snap = hook_snap.expect("due_tol entry fault must have snapshot");
                state = levels_checked_from_snapshot(snap, block, group, out, n)?;
                pos = end;
                phase = pos % DEC_FACTOR;
                emission_idx = pos.div_ceil(DEC_FACTOR);
                due_tol = true;
                continue;
            }
            due_tol = false;
        }

        #[cfg(test)]
        super::test_counters::record_simd_fast_block();
        let mut nonfinite_acc = 0u64;
        let mut work_phase = phase;
        let mut work_emission = emission_idx;
        for &sample in block {
            // SAFETY: as above.
            let value = unsafe { state.advance(sample) };
            if work_phase == 0 {
                let lanes = value.to_array();
                let l0 = intensity_to_db(lanes[0]);
                let l1 = intensity_to_db(lanes[1]);
                let l2 = intensity_to_db(lanes[2]);
                let l3 = intensity_to_db(lanes[3]);
                nonfinite_acc |= crate::numeric_guard::nonfinite_mask_bit(l0)
                    | crate::numeric_guard::nonfinite_mask_bit(l1)
                    | crate::numeric_guard::nonfinite_mask_bit(l2)
                    | crate::numeric_guard::nonfinite_mask_bit(l3);
                out[work_emission] = l0;
                out[n + work_emission] = l1;
                out[2 * n + work_emission] = l2;
                out[3 * n + work_emission] = l3;
                work_emission += 1;
            }
            work_phase += 1;
            if work_phase == DEC_FACTOR {
                work_phase = 0;
            }
        }

        // SAFETY: as above.
        if (nonfinite_acc as i64) < 0 || unsafe { state.validate_numeric() }.is_err() {
            assert!(
                hooks.get(h_idx).is_none_or(|h| h.sample >= end),
                "STOP CONDITION: batch NEON TOL hook fell inside cold replay interval [{}..{})",
                pos,
                end
            );
            state = if let Some(snap) = hook_snap {
                levels_cold_replay_from_snapshot(block_entry_env, snap, block, group, out, n)?
            } else {
                assert_eq!(
                    pos, 0,
                    "unhooked batch NEON TOL block must start at sample 0"
                );
                levels_cold_replay_reconstruct(block_entry_env, block, group, out, n)?
            };
            pos = end;
            phase = pos % DEC_FACTOR;
            emission_idx = pos.div_ceil(DEC_FACTOR);
            due_tol = true;
        } else {
            pos = end;
            phase = work_phase;
            emission_idx = work_emission;
        }
    }
    Ok(())
}

/// The levels of the four bands of `group` (rows `4 * group..4 * group + 4`
/// of the band-major output, `n` frames each): the fast path when the unit's
/// environment qualifies, with a cold replay on a fault, otherwise the
/// checked path (terms: see `crate::numeric_guard`).
///
/// # Safety
/// Caller must ensure NEON is available.
#[target_feature(enable = "neon")]
pub(super) unsafe fn levels(
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
    #[cfg(test)] hook_ctx: &super::batch_hooks::StageHookContext,
) -> Result<(), (usize, usize, DomainFault)> {
    let entry_env = crate::numeric_guard::capture_unit_env();
    #[cfg(test)]
    let group_hooks = hook_ctx.for_range(group * 4, group * 4 + 4);
    if let Some(entry_env) = entry_env {
        #[cfg(test)]
        super::test_counters::record_simd(true);
        #[cfg(test)]
        if !group_hooks.is_empty() {
            return levels_fast_with_hooks(
                entry_env,
                signal,
                group,
                out,
                n,
                &group_hooks,
                hook_ctx,
            );
        }
        levels_fast(entry_env, signal, group, out, n)
    } else {
        #[cfg(test)]
        super::test_counters::record_simd(false);
        #[cfg(test)]
        if !group_hooks.is_empty() {
            return levels_checked_with_hooks(signal, group, out, n, &group_hooks, hook_ctx);
        }
        levels_checked(signal, group, out, n)
    }
}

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
