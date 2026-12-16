//! Four-band third-octave levels. Group is private and constructed only
//! under AVX2 + FMA or NEON. State stays local to feature-enabled code.
use super::shared::Fault;
use super::tol_unit::{run_unit, TolUnit};
#[cfg(test)]
use super::{batch_hooks, tol_unit::Hooks};
use crate::numeric_guard::{nonfinite_mask_bit, DomainFault, UnitEnv};
use crate::zwtv::grid::DEC_FACTOR;
use crate::zwtv::third_octave_levels::{intensity_to_db, store4, TolGroupState};
use std::ops::Range;

struct Group<'a> {
    signal: &'a [f64],
    group: usize,
    out: &'a mut [f64],
    n: usize,
}

// Keep this loop in the feature-enabled caller. Outlining it as an
// inline function causes an AVX2 state spill in the per-sample loop
// on rustc 1.99.1. Accept only local bindings, evaluated once.
macro_rules! advance_aligned {
    ($unit:ident, $state:ident, $block:ident) => {{
        let unit = &mut $unit;
        let state = &mut $state;
        let block = $block;
        let signal = unit.signal;
        let n = unit.n;
        let first = block.start.div_ceil(DEC_FACTOR);
        let samples = if block.start == 0 && block.end == signal.len() {
            signal
        } else {
            &signal[block]
        };

        let out = &mut *unit.out;
        let mut nonfinite = 0u64;
        let (r0, rest) = out.split_at_mut(n);
        let (r1, rest) = rest.split_at_mut(n);
        let (r2, r3) = rest.split_at_mut(n);
        let (r0, r1, r2, r3) = if first == 0 {
            (r0, r1, r2, r3)
        } else {
            (
                &mut r0[first..],
                &mut r1[first..],
                &mut r2[first..],
                &mut r3[first..],
            )
        };
        for (chunk, ((s0, s1), (s2, s3))) in samples.chunks(DEC_FACTOR).zip(
            r0.iter_mut()
                .zip(r1.iter_mut())
                .zip(r2.iter_mut().zip(r3.iter_mut())),
        ) {
            if let Some((&head, tail)) = chunk.split_first() {
                // SAFETY: the kernel features are enabled here.
                let value = unsafe { state.advance(head) };
                #[cfg(target_arch = "x86_64")]
                let lanes = {
                    let mut lanes = [0.0; 4];
                    // SAFETY: lanes has room for four unaligned doubles.
                    unsafe { std::arch::x86_64::_mm256_storeu_pd(lanes.as_mut_ptr(), value) };
                    lanes
                };
                #[cfg(target_arch = "aarch64")]
                let lanes = store4(value);
                let l0 = intensity_to_db(lanes[0]);
                let l1 = intensity_to_db(lanes[1]);
                let l2 = intensity_to_db(lanes[2]);
                let l3 = intensity_to_db(lanes[3]);
                nonfinite |= nonfinite_mask_bit(l0)
                    | nonfinite_mask_bit(l1)
                    | nonfinite_mask_bit(l2)
                    | nonfinite_mask_bit(l3);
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
        (nonfinite as i64) >= 0
    }};
}

/// # Safety
/// Caller has verified AVX2 and FMA on x86-64 or NEON on aarch64.
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
pub(super) unsafe fn levels(
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
    #[cfg(test)] ctx: &batch_hooks::StageHookContext,
) -> Result<(), Fault> {
    let entry = crate::numeric_guard::capture_unit_env();
    #[cfg(test)]
    let mut hooks = Hooks::new(ctx, group * 4, 4, entry.is_some());
    if let Some(env) = entry {
        // SAFETY: this function has the same target features.
        return unsafe {
            levels_fast(
                env,
                signal,
                group,
                out,
                n,
                #[cfg(test)]
                hooks,
            )
        };
    }
    let mut unit = Group {
        signal,
        group,
        out,
        n,
    };
    // SAFETY: this function has the required features.
    let mut state = unsafe { TolGroupState::new(group) };
    run_unit!(unit, state, hooks, None, |block| {
        advance_aligned!(unit, state, block)
    })
}

#[inline(never)]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn levels_fast(
    env: UnitEnv,
    signal: &[f64],
    group: usize,
    out: &mut [f64],
    n: usize,
    #[cfg(test)] mut hooks: Hooks<'_>,
) -> Result<(), Fault> {
    // SAFETY: this function has the required features.
    let mut state = unsafe { TolGroupState::new(group) };
    let mut unit = Group {
        signal,
        group,
        out,
        n,
    };
    run_unit!(unit, state, hooks, Some(env), |block| {
        advance_aligned!(unit, state, block)
    })
}

impl Group<'_> {
    #[inline(always)]
    fn valid(&self, state: &TolGroupState) -> bool {
        // SAFETY: Group construction requires the kernel features.
        unsafe { state.validate_numeric() }.is_ok()
    }
    #[inline(always)]
    fn silent(&self, state: &mut TolGroupState, block: Range<usize>) {
        // SAFETY: Group construction requires the kernel features.
        unsafe { advance_silent(state, &self.signal[block]) }
    }
}

impl TolUnit for Group<'_> {
    type State = TolGroupState;
    fn checked(
        &mut self,
        state: Option<&mut TolGroupState>,
        block: Range<usize>,
    ) -> Result<(), Fault> {
        // SAFETY: Group construction requires the kernel features.
        unsafe { advance_checked(self, state, block) }
    }
    #[cfg(test)]
    fn inject(&self, state: &mut TolGroupState, e: &batch_hooks::BatchHookEvent) {
        state.inject_raw_bits(e.band - self.group * 4, e.field, e.raw_u64);
    }
    #[cfg(test)]
    fn save(&self, state: &TolGroupState, dest: &mut Option<TolGroupState>) {
        // SAFETY: Group construction requires the kernel features.
        unsafe { save_state(state, dest) }
    }
    #[cfg(test)]
    fn restore(&self, state: &mut TolGroupState, saved: Option<&TolGroupState>) {
        // SAFETY: Group construction requires the kernel features.
        unsafe { restore_state(self.group, state, saved) }
    }
}

#[cfg(test)]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn save_state(state: &TolGroupState, dest: &mut Option<TolGroupState>) {
    // SAFETY: kernel features are enabled, copy directly into the snapshot.
    *dest = Some(unsafe { state.copy_exact() });
}

#[cfg(test)]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn restore_state(group: usize, state: &mut TolGroupState, saved: Option<&TolGroupState>) {
    // SAFETY: both constructors run under the kernel features.
    *state = unsafe {
        match saved {
            Some(s) => s.copy_exact(),
            None => TolGroupState::new(group),
        }
    };
}

#[inline]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn advance_silent(state: &mut TolGroupState, samples: &[f64]) {
    for &sample in samples {
        // SAFETY: this function has the required features.
        let _ = unsafe { state.advance(sample) };
    }
}

#[inline(never)]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn advance_checked(
    unit: &mut Group<'_>,
    state: Option<&mut TolGroupState>,
    block: Range<usize>,
) -> Result<(), Fault> {
    let mut fresh;
    let state = match state {
        Some(s) => s,
        None => {
            // SAFETY: this function has the required features.
            fresh = unsafe { TolGroupState::new(unit.group) };
            &mut fresh
        }
    };
    let first = unit.group * 4;
    for i in block {
        // SAFETY: this function has the required features.
        let value = unsafe { state.advance_checked(unit.signal[i]) }
            .map_err(|(lane, r)| (i, first + lane, r))?;
        if i % DEC_FACTOR == 0 {
            for (lane, v) in store4(value).into_iter().enumerate() {
                let level = intensity_to_db(v);
                if !level.is_finite() {
                    return Err((i, first + lane, DomainFault::NonFinite));
                }
                unit.out[lane * unit.n + i / DEC_FACTOR] = level;
            }
        }
    }
    Ok(())
}
