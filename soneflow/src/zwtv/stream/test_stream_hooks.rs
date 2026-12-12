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

/// One output frame written with its sharpness (WP3 T9): the unweighted
/// total of the same internal frame, `Σ 0.1·N'ᵢ` of its 240 values summed in
/// order, the `n` written to the frame, the sharpness written, and the 240
/// values themselves (WP4b E1.3, the stream's SIMD against scalar specific
/// loudness).
#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) struct SharpnessRecord {
    pub total: f64,
    pub tenth_sum: f64,
    pub n_visible: f64,
    pub s: f64,
    pub spec: [f64; 240],
}

/// The stream's `calc_slopes_into` calls (WP3 T7b) and sharpness records
/// (T9). Kept apart from `StreamTolCounts` and `StreamD0Counts`, which
/// existing tests compare as whole structs.
struct SharpnessLog {
    spec_calcs: usize,
    pending_total: Option<f64>,
    records: Vec<SharpnessRecord>,
}

thread_local! {
    static SHARPNESS_LOG: RefCell<SharpnessLog> = const { RefCell::new(SharpnessLog {
        spec_calcs: 0,
        pending_total: None,
        records: Vec::new(),
    }) };
}

pub(super) fn reset_sharpness() {
    SHARPNESS_LOG.with(|l| {
        let mut log = l.borrow_mut();
        log.spec_calcs = 0;
        log.pending_total = None;
        log.records.clear();
    });
}

/// How many times the stream called `calc_slopes_into` since the last reset.
pub(super) fn spec_calcs() -> usize {
    SHARPNESS_LOG.with(|l| l.borrow().spec_calcs)
}

/// The sharpness records since the last call, oldest first.
pub(super) fn take_sharpness_records() -> Vec<SharpnessRecord> {
    SHARPNESS_LOG.with(|l| std::mem::take(&mut l.borrow_mut().records))
}

/// The stream computed the 240 values of an internal frame, with total
/// `total`; the next sharpness write of the same emission pairs with it.
#[inline]
pub(super) fn record_spec_calc(total: f64) {
    SHARPNESS_LOG.with(|l| {
        let mut log = l.borrow_mut();
        log.spec_calcs += 1;
        log.pending_total = Some(total);
    });
}

/// The stream wrote sharpness `s` for an output frame with `n_visible`; a
/// record is kept only when this frame's 240 values were computed (a total
/// is pending), so a tainted or failed frame adds none.
#[inline]
pub(super) fn record_sharpness_write(n_visible: f64, spec: &[f64; 240], s: f64) {
    SHARPNESS_LOG.with(|l| {
        let mut log = l.borrow_mut();
        if let Some(total) = log.pending_total.take() {
            let tenth_sum = spec.iter().fold(0.0, |sum, &v| sum + 0.1 * v);
            log.records.push(SharpnessRecord {
                total,
                tenth_sum,
                n_visible,
                s,
                spec: *spec,
            });
        }
    });
}

/// How many fast-path blocks the stream ran on a SIMD backend (WP4b E1.5).
/// Kept apart from `StreamTolCounts` and `StreamD0Counts`, which existing
/// tests compare as whole structs.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
struct BackendLog {
    simd_fast_blocks: usize,
}

#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
thread_local! {
    static BACKEND_LOG: RefCell<BackendLog> = const { RefCell::new(BackendLog {
        simd_fast_blocks: 0,
    }) };
}

#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(super) fn reset_backend() {
    BACKEND_LOG.with(|l| l.borrow_mut().simd_fast_blocks = 0);
}

/// SIMD fast-path blocks since the last `reset_backend`.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
pub(super) fn simd_fast_blocks() -> usize {
    BACKEND_LOG.with(|l| l.borrow().simd_fast_blocks)
}

/// The stream ran one filter-bank fast-path block on a SIMD backend.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[inline]
pub(super) fn record_simd_fast_block() {
    BACKEND_LOG.with(|l| l.borrow_mut().simd_fast_blocks += 1);
}

#[derive(Default)]
pub(super) struct Trace {
    pub ticks: Vec<(u64, u64, bool, bool)>,
    pub calculations: Vec<(u64, u64, [f64; 240])>,
}
thread_local! { static TRACE:RefCell<Option<Trace>>=const { RefCell::new(None) }; }
pub(super) fn start_trace() {
    TRACE.with(|t| *t.borrow_mut() = Some(Trace::default()));
    reset_sharpness();
}
pub(super) fn take_trace() -> Trace {
    TRACE.with(|t| t.borrow_mut().take().unwrap())
}
pub(super) fn tick(session: u64, index: u64, reached: bool, ok: bool) {
    TRACE.with(|t| {
        if let Some(log) = t.borrow_mut().as_mut() {
            log.ticks.push((session, index, reached, ok));
        }
    });
}
pub(super) fn calculated(session: u64, index: u64, row: &[f64; 240]) {
    TRACE.with(|t| {
        if let Some(log) = t.borrow_mut().as_mut() {
            log.calculations.push((session, index, *row));
        }
    });
}
