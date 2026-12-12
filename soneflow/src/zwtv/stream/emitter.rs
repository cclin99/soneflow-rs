//! Held lookahead, checked DSP emission, and per-frame diagnostic coverage.
use super::diagnostics::{DiagnosticState, FrameQualityV1, Incident};
use super::frame::{FrameFlags, StreamFrame, N_WARMUP_FRAMES};
use super::nl_stage::NlStage;
use crate::core::calc_slopes::{calc_slopes_into, calc_slopes_n_only};
use crate::core::main_loudness::main_loudness_clamped;
use crate::core::sharpness::sharpness_din;
use crate::numeric_guard::{
    classify_nonnegative_bounded, validate_core, DomainFault, TW_INPUT_MAX,
};
use crate::sone2phon::sone2phon;
use crate::types::FieldType;
use crate::zwtv::grid::OUT_DECIM;
use crate::zwtv::temporal_weighting::TwState;

/// Due flags of the emitter's persistent states: held core slot, NL and TW
/// (due rules: see `crate::numeric_guard`).
#[derive(Clone, Copy)]
pub(super) struct DownstreamDue {
    pub(super) held: bool,
    pub(super) nl: bool,
    pub(super) tw: bool,
}

impl DownstreamDue {
    pub(super) const ALL: Self = Self {
        held: true,
        nl: true,
        tw: true,
    };
    pub(super) const NONE: Self = Self {
        held: false,
        nl: false,
        tw: false,
    };

    #[inline(always)]
    fn any(self) -> bool {
        self.held || self.nl || self.tw
    }
}

/// What one D0 emission did: frames written, and whether a fault opened a
/// transaction (the caller then restarts TOL after this sample).
pub(super) struct D0Emit {
    pub(super) written: usize,
    pub(super) transaction: bool,
}

#[derive(Clone, Copy)]
struct CoreSlot {
    values: [f64; 21],
    tainted: bool,
}

pub(super) struct FrameEmitter {
    field: FieldType,
    nl: NlStage,
    tw: TwState,
    held_core: Option<CoreSlot>,
    emitted_internal: u64,
    pending: FrameFlags,
    pub(super) diagnostics: DiagnosticState,
    /// The 240 specific-loudness values of the last internal frame computed
    /// for a sharpness call. Only an output frame of a sharpness call writes
    /// it, and only the same emission reads it back (see `frame_sharpness`),
    /// so it carries nothing from frame to frame and `reset` leaves it.
    spec: [f64; 240],
}

pub(super) type Fault = (u32, usize, DomainFault);

fn core_reason_mask(core: &[f64; 21]) -> u32 {
    core.iter()
        .filter_map(|&value| {
            classify_nonnegative_bounded(value, crate::numeric_guard::CORE_MAX).err()
        })
        .fold(0, |mask, error| mask | error.reason_mask())
}

impl FrameEmitter {
    #[cfg(test)]
    pub(super) fn inject_numeric(&mut self, stage: u32, band: usize, field: usize, value: f64) {
        match stage {
            2 => {
                self.held_core
                    .as_mut()
                    .expect("test requires held slot")
                    .values[band] = value
            }
            3 => self.nl.inject_numeric(band, field, value),
            5 => self.tw.inject_numeric(field, value),
            _ => panic!("test stage"),
        }
    }
    /// The internal frame counter, for tests that exhaust the timeline.
    #[cfg(test)]
    pub(super) fn emitted_internal_mut(&mut self) -> &mut u64 {
        &mut self.emitted_internal
    }
    pub(super) fn new(field: FieldType, simd: bool, creation_invalid: bool) -> Self {
        Self {
            field,
            nl: NlStage::new(simd),
            tw: TwState::new(),
            held_core: None,
            emitted_internal: 0,
            pending: FrameFlags::default(),
            diagnostics: DiagnosticState::new(creation_invalid),
            spec: [0.0; 240],
        }
    }

    pub(super) fn reset(&mut self) {
        self.nl.reset();
        self.tw.reset();
        self.held_core = None;
        self.emitted_internal = 0;
        self.pending = FrameFlags::default();
    }

    pub(super) fn timeline_fits(&self, new_slots: u64) -> bool {
        self.emitted_internal
            .checked_add(new_slots)
            .and_then(|v| v.checked_add(u64::from(self.held_core.is_some())))
            .is_some()
    }

    pub(super) fn raise(&mut self, flag: FrameFlags) {
        self.pending.insert(flag);
    }
    pub(super) const fn pending(&self) -> FrameFlags {
        self.pending
    }

    pub(super) fn fault(
        &mut self,
        sample: u64,
        (stage, band, reason): Fault,
        transaction: &mut bool,
    ) {
        let (observed_stages, observed_reasons) = self.numeric_masks();
        let stages = observed_stages | (1 << (stage - 1));
        let reasons = observed_reasons | reason.reason_mask();
        let (stage, band, _) = self
            .validate_numeric()
            .err()
            .filter(|&(s, b, _)| (s, b) < (stage, band))
            .unwrap_or((stage, band, reason));
        if *transaction {
            self.diagnostics.merge_incident_masks(stages, reasons);
        } else {
            self.diagnostics.record_incident(Incident {
                sample,
                first_internal: self.emitted_internal,
                stage,
                reason: reasons,
                band: band as u32,
            });
            *transaction = true;
            self.diagnostics.merge_incident_masks(stages, reasons);
        }
        self.nl.reset();
        self.tw.reset();
        if let Some(held) = &mut self.held_core {
            held.values = [0.0; 21];
            held.tainted = true;
        }
    }

    pub(super) fn validate_numeric(&self) -> Result<(), Fault> {
        if let Some(held) = &self.held_core {
            validate_core(&held.values).map_err(|(b, e)| (2, b, e))?;
        }
        self.nl.validate_numeric().map_err(|(b, e)| (3, b, e))?;
        self.tw.validate_numeric().map_err(|e| (5, usize::MAX, e))
    }

    fn numeric_masks(&self) -> (u32, u32) {
        let core = self
            .held_core
            .as_ref()
            .map_or(0, |held| core_reason_mask(&held.values));
        let nl = self.nl.numeric_reason_mask();
        let tw = self.tw.numeric_reason_mask();
        let stages = if core != 0 { 1 << 1 } else { 0 }
            | if nl != 0 { 1 << 2 } else { 0 }
            | if tw != 0 { 1 << 4 } else { 0 };
        (stages, core | nl | tw)
    }

    pub(super) fn on_levels(
        &mut self,
        levels: [f64; 28],
        sample: u64,
        transaction: &mut bool,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        sharpness: Option<&mut [f64]>,
    ) -> usize {
        let mut current = CoreSlot {
            values: [0.0; 21],
            tainted: *transaction,
        };
        if !*transaction {
            if let Some(band) = levels.iter().position(|x| !x.is_finite()) {
                self.fault(sample, (2, band, DomainFault::NonFinite), transaction);
                current.tainted = true;
            } else {
                let (core, clamped) = main_loudness_clamped(&levels, self.field);
                if clamped {
                    self.raise(FrameFlags::CLAMPED_120DB);
                }
                match validate_core(&core) {
                    Ok(()) => current.values = core,
                    Err((band, e)) => {
                        let reasons = core_reason_mask(&core);
                        self.fault(sample, (2, band, e), transaction);
                        self.diagnostics.merge_incident_masks(1 << 1, reasons);
                        current.tainted = true;
                    }
                }
            }
        }
        if let Err(fault) = self.validate_numeric() {
            self.fault(sample, fault, transaction);
            current.tainted = true;
            current.values = [0.0; 21];
        }
        let written = match self.held_core.take() {
            Some(held) => self.emit(
                held,
                &mut current,
                true,
                sample,
                transaction,
                out,
                quality,
                sharpness,
            ),
            None => 0,
        };
        self.held_core = Some(current);
        written
    }

    #[inline]
    fn is_held_entry_valid(&self) -> bool {
        use crate::numeric_guard::{is_nonnegative_bounded, CORE_MAX};
        self.held_core.as_ref().is_none_or(|held| {
            held.values
                .iter()
                .all(|&v| is_nonnegative_bounded(v, CORE_MAX))
        })
    }

    #[cold]
    #[inline(never)]
    fn on_levels_due_fallback(
        &mut self,
        sample: u64,
        current: &mut CoreSlot,
        transaction: &mut bool,
    ) {
        #[cfg(test)]
        super::test_stream_hooks::record_d0_due_fallback();
        // D0 entry failure: no speculation occurred, no MXCSR restore; delegate to R's
        // exact `validate_numeric()` + `fault()` so coordinate, reason, masks, and reset match R.
        if let Err(fault) = self.validate_numeric() {
            self.fault(sample, fault, transaction);
            current.tainted = true;
            current.values = [0.0; 21];
        }
    }

    /// Qualified (D0) `push` / `push_with_quality` emission path (terms: see `crate::numeric_guard`).
    /// - Deduplicates `levels` non-finite rescan (proven finite by the TOL stage's D2 check on the
    ///   exact same bits).
    /// - Retains `main_loudness_clamped` and its `validate_core(&core)` output check.
    /// - Checks the states `due` marks (`held`, `nl`, `tw`) ONLY after `main_loudness`
    ///   validation. The caller clears `due` after the call.
    /// - Omits NL/TW substeps, NL `validate_core`, stream total bound, and the extra `sone2phon`
    ///   finiteness check inside `calculate_d0`; retains public output `sone2phon` in `emit_d0`.
    /// - Never called by `flush`, `flush_with_quality`, unqualified calls, or cold replay.
    pub(super) fn on_levels_d0(
        &mut self,
        levels: [f64; 28],
        sample: u64,
        due: DownstreamDue,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        sharpness: Option<&mut [f64]>,
    ) -> D0Emit {
        #[cfg(test)]
        super::test_stream_hooks::record_d0_on_levels();
        let mut transaction = false;
        let mut current = self.d0_core_slot(&levels, sample, &mut transaction);
        if due.any() && !transaction {
            self.check_due_d0(sample, due, &mut current, &mut transaction);
        }
        let written = match self.held_core.take() {
            Some(held) => self.emit_d0(
                held,
                &mut current,
                sample,
                &mut transaction,
                out,
                quality,
                sharpness,
            ),
            None => 0,
        };
        self.held_core = Some(current);
        D0Emit {
            written,
            transaction,
        }
    }

    /// Core loudness of `levels` (120 dB clamp, output check) as the next slot.
    #[inline(always)]
    fn d0_core_slot(
        &mut self,
        levels: &[f64; 28],
        sample: u64,
        transaction: &mut bool,
    ) -> CoreSlot {
        let mut current = CoreSlot {
            values: [0.0; 21],
            tainted: false,
        };
        let (core, clamped) = main_loudness_clamped(levels, self.field);
        if clamped {
            self.raise(FrameFlags::CLAMPED_120DB);
        }
        match validate_core(&core) {
            Ok(()) => current.values = core,
            Err((band, e)) => {
                let reasons = core_reason_mask(&core);
                self.fault(sample, (2, band, e), transaction);
                self.diagnostics.merge_incident_masks(1 << 1, reasons);
                current.tainted = true;
            }
        }
        current
    }

    /// Validate the persistent states `due` marks; any failure takes the checked fallback.
    #[inline(always)]
    fn check_due_d0(
        &mut self,
        sample: u64,
        due: DownstreamDue,
        current: &mut CoreSlot,
        transaction: &mut bool,
    ) {
        #[cfg(test)]
        super::test_stream_hooks::record_d0_due_check();
        let held_ok = !due.held || self.is_held_entry_valid();
        let nl_ok = !due.nl || self.nl.is_entry_valid();
        let tw_ok = !due.tw || self.tw.is_entry_valid();
        if !(held_ok && nl_ok && tw_ok) {
            self.on_levels_due_fallback(sample, current, transaction);
        }
    }

    pub(super) fn finish(
        &mut self,
        sample: u64,
        transaction: &mut bool,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        sharpness: Option<&mut [f64]>,
    ) -> usize {
        if let Err(fault) = self.validate_numeric() {
            self.fault(sample, fault, transaction);
        }
        let mut next = CoreSlot {
            values: [0.0; 21],
            tainted: false,
        };
        match self.held_core.take() {
            Some(held) => self.emit(
                held,
                &mut next,
                false,
                sample,
                transaction,
                out,
                quality,
                sharpness,
            ),
            None => 0,
        }
    }

    /// Whether the internal frame about to be emitted needs its 240 values:
    /// a sharpness call writes it as an output frame.
    #[inline(always)]
    fn wants_spec(&self, sharpness: bool) -> bool {
        sharpness && self.emitted_internal.is_multiple_of(OUT_DECIM as u64)
    }

    /// Total loudness of `nl` (`calc_slopes_n_only`); with `with_spec`, also
    /// its 240 specific-loudness values into `self.spec` (`calc_slopes_into`,
    /// the same total bits).
    #[inline(always)]
    fn slopes(&mut self, nl: &[f64; 21], with_spec: bool) -> f64 {
        if with_spec {
            self.slopes_with_spec(nl)
        } else {
            calc_slopes_n_only(nl)
        }
    }

    #[inline]
    fn slopes_with_spec(&mut self, nl: &[f64; 21]) -> f64 {
        let total = calc_slopes_into(nl, &mut self.spec);
        #[cfg(test)]
        {
            super::test_stream_hooks::record_spec_calc(total);
            super::test_stream_hooks::calculated(
                self.diagnostics.snapshot().session_id,
                self.emitted_internal,
                &self.spec,
            );
        }
        total
    }

    /// DIN 45692 sharpness of the output frame just written with `n_visible`
    /// (its `StreamFrame.n`). Below 0.1 sone, which covers tainted, failed
    /// and fault-fallback frames (`n_visible = 0`), the core returns 0
    /// without reading `self.spec`; otherwise this frame computed `self.spec`
    /// in this emission.
    #[inline]
    fn frame_sharpness(&self, n_visible: f64) -> f64 {
        // `None` (a quotient that is not finite) is unreachable by inference,
        // so it writes 0.0 without touching diagnostics or quality records:
        // the last step of the temporal weighting is `y_fast = bf.0 * total
        // + bf.1 * y_fast` with non-negative state, so `n >= 0.47 * bf.0 *
        // total ~= 0.00278 * total` (`bf.0 = 1 - exp(-1/168)`,
        // `zwtv/temporal_weighting.rs`, `advance`), and the numerator is at
        // most `max(w_i) * Σ N'_i`. If `Σ 0.1 * N'_i <= k * total`, then
        // `S <= 5290 * k` whatever the magnitude (WP3 T9 checks both
        // premises).
        let s = sharpness_din(n_visible, &self.spec).unwrap_or(0.0);
        #[cfg(test)]
        super::test_stream_hooks::record_sharpness_write(n_visible, &self.spec, s);
        s
    }

    #[inline]
    fn calculate_d0(&mut self, held: &[f64; 21], next: &[f64; 21], with_spec: bool) -> f64 {
        #[cfg(test)]
        super::test_stream_hooks::record_d0_calculate();
        let nl = self.nl.advance(held, next);
        let total = self.slopes(&nl, with_spec);
        self.tw.advance(total)
    }

    #[allow(clippy::too_many_arguments)]
    fn emit_d0(
        &mut self,
        held: CoreSlot,
        next: &mut CoreSlot,
        sample: u64,
        transaction: &mut bool,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        sharpness: Option<&mut [f64]>,
    ) -> usize {
        let _ = sample;
        let tainted = held.tainted || next.tainted;
        let with_spec = self.wants_spec(sharpness.is_some());
        let n = if tainted {
            0.0
        } else {
            self.calculate_d0(&held.values, &next.values, with_spec)
        };
        #[cfg(test)]
        super::test_stream_hooks::tick(
            self.diagnostics.snapshot().session_id,
            self.emitted_internal,
            !tainted,
            !tainted,
        );
        let internal = self.emitted_internal;
        self.emitted_internal += 1;
        let through = internal + 1;
        self.diagnostics
            .emission_quality(internal, through, !*transaction, tainted);
        if !internal.is_multiple_of(OUT_DECIM as u64) {
            return 0;
        }
        let index = internal / OUT_DECIM as u64;
        let mut flags = self.pending.take();
        if index < N_WARMUP_FRAMES {
            flags.insert(FrameFlags::WARMUP);
        }
        let record = self.diagnostics.take_frame_quality(
            index,
            internal.saturating_sub(OUT_DECIM as u64 - 1),
            through,
        );
        let fallback = record.quality_bits & super::diagnostics::FAULT_FALLBACK != 0;
        let n_visible = if fallback { 0.0 } else { n };
        out[0] = StreamFrame {
            t_frame_index: index,
            n: n_visible,
            n_phon: if fallback { 0.0 } else { sone2phon(n) },
            flags,
            _reserved: 0,
        };
        if let Some(quality) = quality {
            quality[0] = record;
        }
        if let Some(sharpness) = sharpness {
            sharpness[0] = self.frame_sharpness(n_visible);
        }
        1
    }

    fn calculate(
        &mut self,
        held: &[f64; 21],
        next: &[f64; 21],
        with_spec: bool,
    ) -> Result<f64, Fault> {
        #[cfg(test)]
        super::test_stream_hooks::record_checked_calculate();
        let nl = self
            .nl
            .advance_checked(held, next)
            .map_err(|(b, e)| (3, b, e))?;
        validate_core(&nl).map_err(|(b, e)| (3, b, e))?;
        let total = self.slopes(&nl, with_spec);
        classify_nonnegative_bounded(total, TW_INPUT_MAX).map_err(|e| (4, usize::MAX, e))?;
        let n = self
            .tw
            .advance_checked(total)
            .map_err(|e| (5, usize::MAX, e))?;
        if !sone2phon(n).is_finite() {
            return Err((6, usize::MAX, DomainFault::NonFinite));
        }
        Ok(n)
    }

    #[allow(clippy::too_many_arguments)]
    fn emit(
        &mut self,
        held: CoreSlot,
        next: &mut CoreSlot,
        real_successor: bool,
        sample: u64,
        transaction: &mut bool,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        sharpness: Option<&mut [f64]>,
    ) -> usize {
        let mut tainted = held.tainted || next.tainted;
        #[cfg(test)]
        let mut reached = !tainted;
        let with_spec = self.wants_spec(sharpness.is_some());
        let n = if tainted {
            0.0
        } else {
            match self.calculate(&held.values, &next.values, with_spec) {
                Ok(n) => n,
                Err(fault) => {
                    #[cfg(test)]
                    {
                        reached = fault.0 >= 4;
                    }
                    self.fault(sample, fault, transaction);
                    next.values = [0.0; 21];
                    next.tainted = true;
                    tainted = true;
                    0.0
                }
            }
        };
        #[cfg(test)]
        super::test_stream_hooks::tick(
            self.diagnostics.snapshot().session_id,
            self.emitted_internal,
            reached,
            !tainted,
        );
        let internal = self.emitted_internal;
        self.emitted_internal += 1;
        let through = internal + u64::from(real_successor);
        self.diagnostics.emission_quality(
            internal,
            through,
            real_successor && !*transaction,
            tainted,
        );
        if !internal.is_multiple_of(OUT_DECIM as u64) {
            return 0;
        }
        let index = internal / OUT_DECIM as u64;
        let mut flags = self.pending.take();
        if index < N_WARMUP_FRAMES {
            flags.insert(FrameFlags::WARMUP);
        }
        let record = self.diagnostics.take_frame_quality(
            index,
            internal.saturating_sub(OUT_DECIM as u64 - 1),
            through,
        );
        // Visibility covers the complete decimation interval. A fault in an
        // earlier, hidden tick still requires a placeholder here. This output
        // decision must not feed back into contributor taint or clean ticks.
        let fallback = record.quality_bits & super::diagnostics::FAULT_FALLBACK != 0;
        let n_visible = if fallback { 0.0 } else { n };
        out[0] = StreamFrame {
            t_frame_index: index,
            n: n_visible,
            n_phon: if fallback { 0.0 } else { sone2phon(n) },
            flags,
            _reserved: 0,
        };
        if let Some(quality) = quality {
            quality[0] = record;
        }
        if let Some(sharpness) = sharpness {
            sharpness[0] = self.frame_sharpness(n_visible);
        }
        1
    }
}

#[cfg(test)]
impl FrameEmitter {
    pub(super) fn held_bits(&self) -> Option<([u64; 21], bool)> {
        self.held_core
            .map(|h| (h.values.map(f64::to_bits), h.tainted))
    }
}
