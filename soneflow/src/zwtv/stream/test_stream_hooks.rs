use crate::numeric_guard::test_env::FpEnv;
use std::cell::RefCell;

#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub(super) struct StreamTolCounts {
    pub env_fallbacks: usize,
    pub entry_due_passed: usize,
    pub entry_due_replays: usize,
    pub spec_blocks: usize,
    pub swaps: usize,
    pub cold_replays: usize,
    pub downstream_restarts: usize,
}

#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub(super) struct StreamD0Counts {
    pub d0_on_levels: usize,
    pub d0_due_checks: usize,
    pub d0_due_fallbacks: usize,
    pub d0_calculate: usize,
    pub checked_calculate: usize,
}

thread_local! {
    static COUNTS: RefCell<StreamTolCounts> = const { RefCell::new(StreamTolCounts {
        env_fallbacks: 0,
        entry_due_passed: 0,
        entry_due_replays: 0,
        spec_blocks: 0,
        swaps: 0,
        cold_replays: 0,
        downstream_restarts: 0,
    }) };
    static D0_COUNTS: RefCell<StreamD0Counts> = const { RefCell::new(StreamD0Counts {
        d0_on_levels: 0,
        d0_due_checks: 0,
        d0_due_fallbacks: 0,
        d0_calculate: 0,
        checked_calculate: 0,
    }) };
    static REPLAY_ENVS: RefCell<Vec<FpEnv>> = const { RefCell::new(Vec::new()) };
}

pub(super) fn reset() {
    COUNTS.with(|c| *c.borrow_mut() = StreamTolCounts::default());
    D0_COUNTS.with(|c| *c.borrow_mut() = StreamD0Counts::default());
}

pub(super) fn snapshot() -> StreamTolCounts {
    COUNTS.with(|c| *c.borrow())
}

pub(super) fn snapshot_d0() -> StreamD0Counts {
    D0_COUNTS.with(|c| *c.borrow())
}

/// The environments recorded at the start of each cold replay since the last
/// call, oldest first.
pub(super) fn take_replay_envs() -> Vec<FpEnv> {
    REPLAY_ENVS.with(|r| std::mem::take(&mut *r.borrow_mut()))
}

/// Record the live environment of a cold replay, after the block-entry
/// environment was restored and before the checked path's first
/// floating-point operation.
#[inline]
pub(super) fn record_replay_entry_env() {
    let env = FpEnv::read();
    REPLAY_ENVS.with(|r| r.borrow_mut().push(env));
}

#[inline]
pub(super) fn record_env_fallback() {
    COUNTS.with(|c| c.borrow_mut().env_fallbacks += 1);
}

#[inline]
pub(super) fn record_entry_due_passed() {
    COUNTS.with(|c| c.borrow_mut().entry_due_passed += 1);
}

#[inline]
pub(super) fn record_entry_due_replay() {
    COUNTS.with(|c| c.borrow_mut().entry_due_replays += 1);
}

#[inline]
pub(super) fn record_spec_block() {
    COUNTS.with(|c| c.borrow_mut().spec_blocks += 1);
}

#[inline]
pub(super) fn record_swap() {
    COUNTS.with(|c| c.borrow_mut().swaps += 1);
}

#[inline]
pub(super) fn record_cold_replay() {
    COUNTS.with(|c| c.borrow_mut().cold_replays += 1);
}

#[inline]
pub(super) fn record_downstream_restart() {
    COUNTS.with(|c| c.borrow_mut().downstream_restarts += 1);
}

#[inline]
pub(super) fn record_d0_on_levels() {
    D0_COUNTS.with(|c| c.borrow_mut().d0_on_levels += 1);
}

#[inline]
pub(super) fn record_d0_due_check() {
    D0_COUNTS.with(|c| c.borrow_mut().d0_due_checks += 1);
}

#[inline]
pub(super) fn record_d0_due_fallback() {
    D0_COUNTS.with(|c| c.borrow_mut().d0_due_fallbacks += 1);
}

#[inline]
pub(super) fn record_d0_calculate() {
    D0_COUNTS.with(|c| c.borrow_mut().d0_calculate += 1);
}

#[inline]
pub(super) fn record_checked_calculate() {
    D0_COUNTS.with(|c| c.borrow_mut().checked_calculate += 1);
}
