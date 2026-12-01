use std::cell::RefCell;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct StreamHookEvent {
    pub public_call_id: u64,
    pub sample: usize,
    pub stage: u32,
    pub band: usize,
    pub field: usize,
    pub raw_u64: u64,
}

#[cfg(target_arch = "x86_64")]
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct DueSnapshot {
    pub tol: bool,
    pub held: bool,
    pub nl: bool,
    pub tw: bool,
}

struct SchedulerState {
    schedule: Vec<StreamHookEvent>,
    next_call_id: u64,
    active_call_id: u64,
    executed_writes: usize,
    #[cfg(target_arch = "x86_64")]
    due_log: Option<Vec<(u64, usize, DueSnapshot)>>,
}

impl SchedulerState {
    const fn empty() -> Self {
        Self {
            schedule: Vec::new(),
            next_call_id: 0,
            active_call_id: 0,
            executed_writes: 0,
            #[cfg(target_arch = "x86_64")]
            due_log: None,
        }
    }
}

thread_local! {
    static SCHED: RefCell<SchedulerState> = const { RefCell::new(SchedulerState::empty()) };
}

/// Install a schedule of `(public_call_id, s, stage, band, field, raw_u64)` writes.
/// Stable sort preserves exact schedule order for multiple writes at the same `(call_id, s)`.
#[cfg(target_arch = "x86_64")]
pub fn install_schedule(mut events: Vec<StreamHookEvent>) {
    events.sort_by_key(|e| (e.public_call_id, e.sample));
    SCHED.with(|s| {
        let mut st = s.borrow_mut();
        st.schedule = events;
        st.next_call_id = 0;
        st.active_call_id = 0;
        st.executed_writes = 0;
    });
}

#[cfg(target_arch = "x86_64")]
pub fn clear_schedule() {
    SCHED.with(|s| {
        let mut st = s.borrow_mut();
        st.schedule.clear();
        st.next_call_id = 0;
        st.active_call_id = 0;
        st.executed_writes = 0;
        st.due_log = None;
    });
}

#[cfg(target_arch = "x86_64")]
pub fn executed_writes() -> usize {
    SCHED.with(|s| s.borrow().executed_writes)
}

#[cfg(target_arch = "x86_64")]
pub fn begin_due_log() {
    SCHED.with(|s| s.borrow_mut().due_log = Some(Vec::new()));
}

#[cfg(target_arch = "x86_64")]
pub fn take_due_log() -> Vec<(u64, usize, DueSnapshot)> {
    SCHED.with(|s| s.borrow_mut().due_log.take().unwrap_or_default())
}

#[cfg(target_arch = "x86_64")]
pub(super) fn record_due(call_id: u64, sample: usize, due: DueSnapshot) {
    SCHED.with(|s| {
        if let Some(log) = s.borrow_mut().due_log.as_mut() {
            log.push((call_id, sample, due));
        }
    });
}

pub(super) fn record_executed_write() {
    SCHED.with(|s| s.borrow_mut().executed_writes += 1);
}

pub(super) fn begin_public_call() {
    SCHED.with(|s| {
        let mut st = s.borrow_mut();
        st.active_call_id = st.next_call_id;
        st.next_call_id += 1;
    });
}

pub(super) fn assert_no_hooks_for_active_call() {
    SCHED.with(|s| {
        let st = s.borrow();
        if st.schedule.is_empty() {
            return;
        }
        let cid = st.active_call_id;
        if let Some(ev) = st.schedule.iter().find(|e| e.public_call_id == cid) {
            panic!(
                "invalid stream hook on flush/zero-len call_id={cid}: sample={} (must satisfy 0 <= s < N)",
                ev.sample
            );
        }
    });
}

pub(super) struct HookCursor {
    call_id: u64,
    events: Vec<StreamHookEvent>,
    idx: usize,
}

impl HookCursor {
    pub(super) fn for_call(chunk_len: usize) -> Self {
        SCHED.with(|s| {
            let st = s.borrow();
            let call_id = st.active_call_id;
            if st.schedule.is_empty() {
                return Self {
                    call_id,
                    events: Vec::new(),
                    idx: 0,
                };
            }
            let mut events = Vec::new();
            for &ev in &st.schedule {
                if ev.public_call_id == call_id {
                    assert!(
                        ev.sample < chunk_len,
                        "invalid stream hook coordinate: call_id={call_id} s={} for chunk len N={chunk_len} (must satisfy 0 <= s < N)",
                        ev.sample
                    );
                    events.push(ev);
                }
            }
            Self {
                call_id,
                events,
                idx: 0,
            }
        })
    }

    #[inline]
    pub(super) fn call_id(&self) -> u64 {
        self.call_id
    }

    #[inline]
    pub(super) fn peek_sample(&self) -> Option<usize> {
        self.events.get(self.idx).map(|e| e.sample)
    }

    pub(super) fn drain_at(&mut self, sample: usize) -> &[StreamHookEvent] {
        let start = self.idx;
        while self.idx < self.events.len() && self.events[self.idx].sample == sample {
            self.idx += 1;
        }
        &self.events[start..self.idx]
    }

    #[inline]
    pub(super) fn is_exhausted(&self) -> bool {
        self.idx == self.events.len()
    }
}

impl super::PushHooks for HookCursor {
    fn next_sample(&self) -> Option<usize> {
        self.peek_sample()
    }
    fn apply_at(
        &mut self,
        pos: usize,
        kernel: &mut super::TolKernel,
        sample_phase: usize,
        emitter: &mut super::FrameEmitter,
        consumed_samples: u64,
        due: super::DueSlot<'_>,
    ) {
        super::apply_stream_hooks_at_boundary(
            self,
            pos,
            kernel,
            sample_phase,
            emitter,
            consumed_samples,
            due,
        );
    }
    #[cfg(target_arch = "x86_64")]
    fn check_none_inside(&self, pos: usize, end: usize, what: &str) {
        assert!(
            self.peek_sample().is_none_or(|s| s >= end),
            "STOP CONDITION: hook at {:?} fell inside {what} interval [{}..{})",
            self.peek_sample(),
            pos,
            end
        );
    }
    fn on_env_fallback(&self) {
        super::test_stream_hooks::record_env_fallback();
    }
    #[cfg(target_arch = "x86_64")]
    fn on_entry_due_replay(&self) {
        super::test_stream_hooks::record_entry_due_replay();
    }
    #[cfg(target_arch = "x86_64")]
    fn on_entry_due_passed(&self) {
        super::test_stream_hooks::record_entry_due_passed();
    }
    #[cfg(target_arch = "x86_64")]
    fn on_spec_block(&self) {
        super::test_stream_hooks::record_spec_block();
    }
    #[cfg(target_arch = "x86_64")]
    fn on_swap(&self) {
        super::test_stream_hooks::record_swap();
    }
    #[cfg(target_arch = "x86_64")]
    fn on_downstream_restart(&self) {
        super::test_stream_hooks::record_downstream_restart();
    }
    fn finish(&self) {
        debug_assert!(
            self.is_exhausted(),
            "unconsumed stream hooks remained after push"
        );
    }
}
