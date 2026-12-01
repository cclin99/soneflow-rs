#[cfg(target_arch = "x86_64")]
use super::emitter::DownstreamDue;
use super::emitter::FrameEmitter;
use super::tol_stage::TolKernel;

/// Entry-validation due flags, local to one public call (rules a–c: see `crate::numeric_guard`).
#[cfg(target_arch = "x86_64")]
#[derive(Clone, Copy)]
pub(super) struct Due {
    pub(super) tol: bool,
    pub(super) downstream: DownstreamDue,
}

#[cfg(target_arch = "x86_64")]
impl Due {
    pub(super) const fn all_true() -> Self {
        Self {
            tol: true,
            downstream: DownstreamDue::ALL,
        }
    }
}

#[cfg(target_arch = "x86_64")]
pub(super) type DueSlot<'a> = Option<&'a mut Due>;
#[cfg(not(target_arch = "x86_64"))]
pub(super) type DueSlot<'a> = Option<&'a mut ()>;

/// Observation points of one public push call. The product passes
/// [`NoPushHooks`], whose methods are empty and inlined, so the product build
/// carries no test state; unit tests pass the hook cursor, which writes
/// scheduled state at block boundaries and counts the paths taken.
pub(super) trait PushHooks {
    /// Sample index within this call where the next scheduled hook fires.
    fn next_sample(&self) -> Option<usize>;
    /// Apply the hooks scheduled at `pos`, setting the matching due flags.
    fn apply_at(
        &mut self,
        pos: usize,
        kernel: &mut TolKernel,
        sample_phase: usize,
        emitter: &mut FrameEmitter,
        consumed_samples: u64,
        due: DueSlot<'_>,
    );
    /// A replay over `[pos..end)` must not straddle a scheduled hook.
    #[cfg(target_arch = "x86_64")]
    fn check_none_inside(&self, pos: usize, end: usize, what: &str);
    fn on_env_fallback(&self);
    #[cfg(target_arch = "x86_64")]
    fn on_entry_due_replay(&self);
    #[cfg(target_arch = "x86_64")]
    fn on_entry_due_passed(&self);
    #[cfg(target_arch = "x86_64")]
    fn on_spec_block(&self);
    #[cfg(target_arch = "x86_64")]
    fn on_swap(&self);
    #[cfg(target_arch = "x86_64")]
    fn on_downstream_restart(&self);
    /// End of the call: every scheduled hook was applied.
    fn finish(&self);
}

/// Product hooks: nothing scheduled, nothing recorded. Passed by value: a
/// `&mut` to it would still be a pointer argument.
pub(super) struct NoPushHooks;

impl PushHooks for NoPushHooks {
    #[inline(always)]
    fn next_sample(&self) -> Option<usize> {
        None
    }
    #[inline(always)]
    fn apply_at(
        &mut self,
        _: usize,
        _: &mut TolKernel,
        _: usize,
        _: &mut FrameEmitter,
        _: u64,
        _: DueSlot<'_>,
    ) {
    }
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn check_none_inside(&self, _: usize, _: usize, _: &str) {}
    #[inline(always)]
    fn on_env_fallback(&self) {}
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn on_entry_due_replay(&self) {}
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn on_entry_due_passed(&self) {}
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn on_spec_block(&self) {}
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn on_swap(&self) {}
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn on_downstream_restart(&self) {}
    #[inline(always)]
    fn finish(&self) {}
}
