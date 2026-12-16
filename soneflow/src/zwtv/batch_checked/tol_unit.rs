//! One block driver for checked and qualified third-octave units.
//! The caller owns the state. In particular, the ordinary cold path gets
//! only the inputs needed to rebuild it, never the hot state address.
use super::shared::Fault;
#[cfg(test)]
use super::{
    batch_hooks::{BatchHookEvent, StageHookContext},
    test_counters,
};
use crate::numeric_guard::{restore_unit_env, UnitEnv};
use std::ops::Range;

pub(super) trait TolUnit {
    type State;
    // None reconstructs from zero after a product cold replay.
    fn checked(
        &mut self,
        state: Option<&mut Self::State>,
        block: Range<usize>,
    ) -> Result<(), Fault>;
    #[cfg(test)]
    fn inject(&self, state: &mut Self::State, event: &BatchHookEvent);
    #[cfg(test)]
    fn save(&self, state: &Self::State, dest: &mut Option<Self::State>);
    #[cfg(test)]
    fn restore(&self, state: &mut Self::State, saved: Option<&Self::State>);
}

#[cfg(test)]
pub(super) struct Hooks<'a> {
    ctx: &'a StageHookContext,
    events: std::vec::IntoIter<BatchHookEvent>,
    band: usize,
    simd: bool,
}

#[cfg(test)]
impl<'a> Hooks<'a> {
    pub(super) fn new(ctx: &'a StageHookContext, band: usize, width: usize, fast: bool) -> Self {
        let simd = width == 4;
        if simd {
            test_counters::record_simd(fast)
        } else {
            test_counters::record_scalar(fast)
        }
        Self {
            ctx,
            events: ctx.for_range(band, band + width).into_iter(),
            band,
            simd,
        }
    }

    pub(super) fn begin<U: TolUnit>(
        &mut self,
        u: &U,
        state: &mut U::State,
        pos: usize,
        fast: bool,
        snapshot: &mut Option<U::State>,
    ) {
        let mut wrote = false;
        while self
            .events
            .as_slice()
            .first()
            .is_some_and(|e| e.sample == pos)
        {
            u.inject(state, &self.events.next().unwrap());
            self.ctx.record_executed_write();
            wrote = true;
        }
        if fast && wrote {
            self.ctx.record_due(1, self.band, pos, true);
            u.save(state, snapshot);
        }
    }

    pub(super) fn end(&self, pos: usize, samples: usize) -> usize {
        let end = self.events.as_slice().first().map_or(samples, |e| e.sample);
        assert!(pos < end && end <= samples);
        end
    }

    pub(super) fn fast_block(&self) {
        if self.simd {
            test_counters::record_simd_fast_block()
        } else {
            test_counters::record_scalar_fast_block()
        }
    }

    pub(super) fn replay(&self) {
        if self.simd {
            test_counters::record_simd_cold_replay()
        } else {
            test_counters::record_scalar_cold_replay()
        }
    }
}

// Expand inside the backend entry so the aligned loop retains its target
// features. An empty schedule is a single block beginning at phase zero.
macro_rules! run_unit {
    ($unit:ident,$state:ident,$hooks:ident,$env:expr,|$block:ident| $advance:block) => {{
        use super::tol_unit::{self, TolUnit};
        let entry: Option<crate::numeric_guard::UnitEnv> = $env;
        let samples = $unit.signal.len();
        let mut pos: usize = 0;
        loop {
            #[cfg(test)]
            let mut snapshot = None;
            #[cfg(test)]
            $hooks.begin(&$unit, &mut $state, pos, entry.is_some(), &mut snapshot);
            #[cfg(test)]
            let end = $hooks.end(pos, samples);
            #[cfg(not(test))]
            let end = samples;
            if let Some(env) = entry {
                #[cfg(test)]
                let env = if snapshot.is_some() {
                    crate::numeric_guard::read_unit_env().unwrap_or(env)
                } else {
                    env
                };
                #[cfg(test)]
                let invalid = snapshot.is_some() && !$unit.valid(&$state);
                #[cfg(not(test))]
                let invalid = false;
                if invalid {
                    // Entry failure: the injected state is still intact.
                    $unit.checked(Some(&mut $state), pos..end)?;
                } else {
                    #[cfg(test)]
                    $hooks.fast_block();
                    let aligned = pos.next_multiple_of(DEC_FACTOR).min(end);
                    $unit.silent(&mut $state, pos..aligned);
                    let $block = aligned..end;
                    let finite = $advance;
                    if !finite || !$unit.valid(&$state) {
                        #[cfg(test)]
                        $hooks.replay();
                        tol_unit::cold_replay(
                            &mut $unit,
                            env,
                            pos..end,
                            #[cfg(test)]
                            &mut $state,
                            #[cfg(test)]
                            snapshot.as_ref(),
                        )?;
                    }
                }
            } else {
                $unit.checked(Some(&mut $state), pos..end)?;
            }
            if end == samples {
                break;
            }
            pos = end;
        }
        Ok(())
    }};
}
pub(super) use run_unit;

#[cold]
#[inline(never)]
pub(super) fn cold_replay<U: TolUnit>(
    unit: &mut U,
    env: UnitEnv,
    block: Range<usize>,
    #[cfg(test)] state: &mut U::State,
    #[cfg(test)] snapshot: Option<&U::State>,
) -> Result<(), Fault> {
    restore_unit_env(env);
    replay_checked(
        unit,
        block,
        #[cfg(test)]
        state,
        #[cfg(test)]
        snapshot,
    )
}

// No floating-point work may move ahead of the environment restore.
#[inline(never)]
fn replay_checked<U: TolUnit>(
    unit: &mut U,
    block: Range<usize>,
    #[cfg(test)] state: &mut U::State,
    #[cfg(test)] snapshot: Option<&U::State>,
) -> Result<(), Fault> {
    #[cfg(not(test))]
    let start = None;
    #[cfg(test)]
    let start = {
        assert!(snapshot.is_some() || block.start == 0);
        unit.restore(state, snapshot);
        Some(state)
    };
    unit.checked(start, block)
}
