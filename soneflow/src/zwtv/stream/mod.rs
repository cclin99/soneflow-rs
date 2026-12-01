//! Causal, allocation-free time-varying loudness for real-time use.
//!
//! [`ZwtvStream`] wires `tol_stage` (filter bank and decimation) to `emitter`
//! (everything after it, with `nl_stage` inside) under a `denormal` guard.
//! `frame` holds the frozen output ABI, `reference` an offline twin used by
//! the tests.

mod denormal;
mod diagnostics;
mod emitter;
mod frame;
mod nl_stage;
#[cfg(feature = "internals")]
mod reference;
mod tol_stage;

pub use diagnostics::{DiagnosticSnapshotV1, FrameQualityV1};
pub use frame::{FrameFlags, StreamFrame, N_WARMUP_FRAMES};
#[cfg(feature = "internals")]
pub use reference::zwtv_reference_zerostate;

use crate::error::StreamUsageError;
use crate::numeric_guard::{read_rounding_environment, DomainFault, RoundingEnvironment};
use crate::types::FieldType;
use crate::zwtv::grid::{DEC_FACTOR, OUT_DECIM};
use denormal::DenormalGuard;
#[cfg(target_arch = "x86_64")]
use emitter::DownstreamDue;
use emitter::FrameEmitter;
#[cfg(target_arch = "x86_64")]
use tol_stage::{SpecEmission, STREAM_BLOCK_LEN, STREAM_MAX_EMISSIONS};
use tol_stage::{TolKernel, TolStage};

#[cfg(test)]
mod test_stream_hooks;

/// Test-only stream hook scheduler.
/// Completely absent from default product builds (`#[cfg(test)]`).
#[cfg(test)]
pub mod stream_hooks;

/// Entry-validation due flags, local to one public call (rules a–c: see `crate::numeric_guard`).
#[cfg(target_arch = "x86_64")]
#[derive(Clone, Copy)]
struct Due {
    tol: bool,
    downstream: DownstreamDue,
}

#[cfg(target_arch = "x86_64")]
impl Due {
    const fn all_true() -> Self {
        Self {
            tol: true,
            downstream: DownstreamDue::ALL,
        }
    }
}

/// The caller's output buffers for one public call, and how many frames are
/// already written to them.
struct FrameSink<'a> {
    out: &'a mut [StreamFrame],
    quality: Option<&'a mut [FrameQualityV1]>,
    written: usize,
}

impl FrameSink<'_> {
    /// The unwritten tails of both buffers.
    #[inline(always)]
    fn rest(&mut self) -> (&mut [StreamFrame], Option<&mut [FrameQualityV1]>) {
        let written = self.written;
        (
            &mut self.out[written..],
            self.quality.as_deref_mut().map(|q| &mut q[written..]),
        )
    }
}

/// Stateful 48 kHz ISO 532-1 time-varying loudness processor.
///
/// Push and flush allocate no memory and never enter Rayon. Output latency is
/// one 24-sample internal frame.
///
/// Numerical validity requires round-to-nearest ties-to-even at construction
/// and processing. Checked quality APIs verify that environment on supported
/// targets. Legacy callers must inspect sticky diagnostics: finite fallback
/// values are not valid loudness measurements, statistics, or AGC inputs.
///
/// # Examples
///
/// Push chunks of any size, flush at the end; the frames are the batch
/// result, bit for bit:
///
/// ```
/// use soneflow::{loudness_zwtv, FieldType, FrameFlags, StreamFrame, ZwtvStream};
///
/// let signal: Vec<f64> = (0..9_600).map(|i| 0.02 * (i as f64 * 0.13).sin()).collect();
/// let mut stream = ZwtvStream::new(FieldType::Free);
/// let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
/// let mut frames = Vec::new();
/// for chunk in signal.chunks(480) {
///     let written = stream.push(chunk, &mut out);
///     frames.extend_from_slice(&out[..written]);
/// }
/// let written = stream.flush(&mut out);
/// frames.extend_from_slice(&out[..written]);
///
/// let batch = loudness_zwtv(&signal, 48_000.0, FieldType::Free)?;
/// assert_eq!(frames.len(), batch.n.len());
/// assert!(frames.iter().zip(&batch.n).all(|(f, n)| f.n.to_bits() == n.to_bits()));
/// assert!(frames[0].flags.contains(FrameFlags::WARMUP)); // the first 580 frames
///
/// stream.reset(); // start a new time line, as a new stream would
/// # Ok::<(), soneflow::SoneflowError>(())
/// ```
///
/// With per-frame quality records and the diagnostic snapshot:
///
/// ```
/// use soneflow::{FieldType, FrameQualityV1, StreamFrame, ZwtvStream};
///
/// let mut stream = ZwtvStream::new(FieldType::Free);
/// let chunk = [0.0; 480];
/// let capacity = ZwtvStream::max_frames_for_chunk(chunk.len());
/// let mut out = vec![StreamFrame::default(); capacity];
/// let mut quality = vec![FrameQualityV1::default(); capacity];
/// let written = stream.push_with_quality(&chunk, &mut out, &mut quality)?;
/// assert!(quality[..written].iter().all(|q| q.quality_bits == 0)); // no fault
///
/// let snapshot = stream.diagnostics();
/// assert_eq!(snapshot.incident_count, 0);
/// stream.ack_diagnostics(snapshot.sequence)?;
/// # Ok::<(), soneflow::StreamUsageError>(())
/// ```
///
/// # Panics
///
/// The legacy `push`, `flush` and `reset` panic on usage errors (see each
/// method). `push_with_quality`, `flush_with_quality` and
/// `reset_with_diagnostics` return the same conditions as
/// [`StreamUsageError`](crate::StreamUsageError) instead.
pub struct ZwtvStream {
    tol: TolStage,
    emitter: FrameEmitter,
    flushed: bool,
    consumed_samples: u64,
    creation_environment: RoundingEnvironment,
}

impl ZwtvStream {
    /// Creates a stream.
    ///
    /// Two details depend on how the compiler built this crate, not on the
    /// source: with the scalar backend, construction may or may not leave the
    /// inexact (PE) status flag set in MXCSR; and a scalar stream created
    /// under a rounding mode other than round-to-nearest may or may not carry
    /// filter coefficients rounded in that mode, which then shows in the
    /// output of the legacy `push`/`flush`. `push_with_quality` and
    /// `flush_with_quality` reject streams created under such a rounding mode
    /// in either case.
    pub fn new(field: FieldType) -> Self {
        Self::with_backend(field, crate::simd::use_avx2())
    }

    fn with_backend(field: FieldType, avx2: bool) -> Self {
        let creation_environment = read_rounding_environment();
        crate::core::main_loudness::warm_mp1_table(creation_environment);
        Self {
            tol: TolStage::new(avx2),
            emitter: FrameEmitter::new(
                field,
                avx2,
                creation_environment != RoundingEnvironment::KnownRn,
            ),
            flushed: false,
            consumed_samples: 0,
            creation_environment,
        }
    }

    /// Begin a new time/session epoch, as `reset_with_diagnostics` without
    /// returning the old snapshot.
    ///
    /// # Panics
    ///
    /// If the session identity is exhausted
    /// ([`StreamUsageError::SessionExhausted`](crate::StreamUsageError::SessionExhausted)).
    pub fn reset(&mut self) {
        self.reset_with_diagnostics()
            .expect("session identity exhausted");
    }

    /// Return the old diagnostic snapshot and begin a new time/session epoch.
    /// Session exhaustion is atomic. This does not repair invalid creation
    /// coefficients or change the caller's floating-point environment.
    pub fn reset_with_diagnostics(&mut self) -> Result<DiagnosticSnapshotV1, StreamUsageError> {
        let before = self
            .emitter
            .diagnostics
            .reset_with_diagnostics()
            .map_err(map_diagnostic_error)?;
        self.tol.reset();
        self.emitter.reset();
        self.flushed = false;
        self.consumed_samples = 0;
        Ok(before)
    }

    /// Peek a bounded conservative coverage union without consuming it.
    pub fn diagnostics(&self) -> DiagnosticSnapshotV1 {
        self.emitter.diagnostics.snapshot()
    }

    /// Acknowledge sticky history at this sequence; active recovery and
    /// undelivered per-frame quality remain intact.
    pub fn ack_diagnostics(&mut self, sequence: u64) -> Result<(), StreamUsageError> {
        self.emitter
            .diagnostics
            .acknowledge(sequence)
            .map_err(map_diagnostic_error)
    }

    /// Output latency in input samples (one internal frame).
    pub const fn latency_samples() -> usize {
        DEC_FACTOR
    }

    /// Output capacity a `push` of `chunk_len` samples needs.
    pub const fn max_frames_for_chunk(chunk_len: usize) -> usize {
        chunk_len / (DEC_FACTOR * OUT_DECIM) + 2
    }

    /// Process `chunk` and write the finished frames to `out`; returns how many
    /// were written.
    ///
    /// # Panics
    ///
    /// - after `flush` without a `reset` in between;
    /// - if the chunk would run past the end of the stream timeline;
    /// - if `out` is shorter than [`max_frames_for_chunk`](Self::max_frames_for_chunk)`(chunk.len())`.
    ///
    /// `push_with_quality` returns these as errors instead.
    pub fn push(&mut self, chunk: &[f64], out: &mut [StreamFrame]) -> usize {
        #[cfg(test)]
        stream_hooks::begin_public_call();
        assert!(!self.flushed, "push after flush requires reset");
        self.check_timeline(chunk.len())
            .expect("stream timeline exhausted");
        assert!(out.len() >= Self::max_frames_for_chunk(chunk.len()));
        self.push_impl(chunk, out, None, push_hooks(chunk.len()))
    }

    /// Process with one quality record per output frame. Quality bits 1 and 2
    /// mean fault fallback and recovery respectively; neither is measurement
    /// validity. Both buffers require max_frames_for_chunk capacity. All usage
    /// checks precede mutation, including zero-length chunks.
    pub fn push_with_quality(
        &mut self,
        chunk: &[f64],
        out: &mut [StreamFrame],
        quality: &mut [FrameQualityV1],
    ) -> Result<usize, StreamUsageError> {
        #[cfg(test)]
        stream_hooks::begin_public_call();
        if self.flushed {
            return Err(StreamUsageError::AfterFlush);
        }
        self.check_timeline(chunk.len())?;
        let required = Self::max_frames_for_chunk(chunk.len());
        if out.len() < required {
            return Err(StreamUsageError::OutputCapacity);
        }
        if quality.len() < required {
            return Err(StreamUsageError::QualityCapacity);
        }
        self.check_environment()?;
        Ok(self.push_impl(chunk, out, Some(quality), push_hooks(chunk.len())))
    }

    fn check_timeline(&self, len: usize) -> Result<(), StreamUsageError> {
        let samples = u64::try_from(len).map_err(|_| StreamUsageError::TimelineExhausted)?;
        self.consumed_samples
            .checked_add(samples)
            .ok_or(StreamUsageError::TimelineExhausted)?;
        let slots = samples / DEC_FACTOR as u64 + u64::from(samples % DEC_FACTOR as u64 != 0);
        if !self.emitter.timeline_fits(slots) {
            return Err(StreamUsageError::TimelineExhausted);
        }
        Ok(())
    }

    fn check_environment(&self) -> Result<(), StreamUsageError> {
        for (environment, creation) in [
            (self.creation_environment, true),
            (read_rounding_environment(), false),
        ] {
            match environment {
                RoundingEnvironment::KnownRn => {}
                RoundingEnvironment::NonRn => {
                    return Err(StreamUsageError::UnsupportedRoundingMode { creation })
                }
                RoundingEnvironment::Unknown => {
                    return Err(StreamUsageError::UnsupportedEnvironment { creation })
                }
            }
        }
        Ok(())
    }

    fn push_impl<H: PushHooks>(
        &mut self,
        chunk: &[f64],
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
        mut hooks: H,
    ) -> usize {
        let _guard = DenormalGuard::new();
        if chunk.is_empty() {
            return 0;
        }
        let mut sink = FrameSink {
            out,
            quality,
            written: 0,
        };
        // A stream created outside round-to-nearest runs the whole call checked (R) on
        // kernel. Otherwise the first block's MXCSR read inside DenormalGuard also checks
        // qualification.
        let entry_mxcsr = if self.creation_environment == RoundingEnvironment::KnownRn {
            crate::numeric_guard::read_unit_mxcsr()
                .filter(|&m| crate::numeric_guard::is_mxcsr_qualified(m))
        } else {
            None
        };
        match entry_mxcsr {
            #[cfg(target_arch = "x86_64")]
            Some(mxcsr) => self.push_speculative(chunk, &mut sink, mxcsr, &mut hooks),
            #[cfg(not(target_arch = "x86_64"))]
            Some(_) => self.push_checked(chunk, &mut sink, &mut hooks),
            None => {
                hooks.on_env_fallback();
                self.push_checked(chunk, &mut sink, &mut hooks);
            }
        }
        sink.written
    }

    /// The whole call through the checked per-sample controller on `kernel`, split at
    /// hook samples.
    fn push_checked<H: PushHooks>(
        &mut self,
        chunk: &[f64],
        sink: &mut FrameSink<'_>,
        hooks: &mut H,
    ) {
        let mut pos = 0usize;
        while pos < chunk.len() {
            if hooks.next_sample() == Some(pos) {
                hooks.apply_at(
                    pos,
                    &mut self.tol.kernel,
                    self.tol.sample_phase,
                    &mut self.emitter,
                    self.consumed_samples,
                    None,
                );
            }
            let end = hooks.next_sample().unwrap_or(chunk.len());
            debug_assert!(end > pos && end <= chunk.len());
            push_checked_range_on_kernel(
                &mut self.tol.kernel,
                &mut self.tol.sample_phase,
                &mut self.emitter,
                &mut self.consumed_samples,
                &chunk[pos..end],
                sink,
            );
            pos = end;
        }
        hooks.finish();
    }

    /// Qualified (D0) path: blocks of up to `STREAM_BLOCK_LEN` samples, each computed
    /// speculatively on `shadow` and swapped in when it passes (terms: see
    /// `crate::numeric_guard`).
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn push_speculative<H: PushHooks>(
        &mut self,
        chunk: &[f64],
        sink: &mut FrameSink<'_>,
        mut block_entry_mxcsr: u32,
        hooks: &mut H,
    ) {
        // Due rule a: all due flags start true at every public push entry.
        let mut due = Due::all_true();
        let mut pos = 0usize;
        let mut have_block_mxcsr = true;
        let mut emissions = [SpecEmission::ZERO; STREAM_MAX_EMISSIONS];

        while pos < chunk.len() {
            if hooks.next_sample() == Some(pos) {
                hooks.apply_at(
                    pos,
                    &mut self.tol.kernel,
                    self.tol.sample_phase,
                    &mut self.emitter,
                    self.consumed_samples,
                    Some(&mut due),
                );
            }
            let end = (pos + STREAM_BLOCK_LEN)
                .min(chunk.len())
                .min(hooks.next_sample().unwrap_or(chunk.len()));
            if !have_block_mxcsr {
                block_entry_mxcsr = crate::numeric_guard::read_unit_mxcsr().unwrap_or(0);
            }
            have_block_mxcsr = false;
            let block = BlockSpan {
                pos,
                end,
                entry_mxcsr: block_entry_mxcsr,
            };
            pos = self.push_block(chunk, block, &mut due, &mut emissions, sink, hooks);
        }
        hooks.finish();
    }

    /// One block `chunk[block.pos..block.end]`; returns where the next block starts.
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn push_block<H: PushHooks>(
        &mut self,
        chunk: &[f64],
        block: BlockSpan,
        due: &mut Due,
        emissions: &mut [SpecEmission; STREAM_MAX_EMISSIONS],
        sink: &mut FrameSink<'_>,
        hooks: &mut H,
    ) -> usize {
        let BlockSpan {
            pos,
            end,
            entry_mxcsr,
        } = block;
        let samples = &chunk[pos..end];

        // When due.tol is true, validate kernel before
        // reading raw PCM, modifying pending, or touching shadow.
        if due.tol {
            if self.tol.kernel.validate_numeric().is_err() {
                hooks.on_entry_due_replay();
                hooks.check_none_inside(pos, end, "entry-due replay");
                push_checked_range_on_kernel(
                    &mut self.tol.kernel,
                    &mut self.tol.sample_phase,
                    &mut self.emitter,
                    &mut self.consumed_samples,
                    samples,
                    sink,
                );
                // Due rule b: cold path end sets all due flags true.
                *due = Due::all_true();
                return end;
            }
            hooks.on_entry_due_passed();
            due.tol = false;
        }

        let entry_ordinal = self.consumed_samples;
        hooks.on_spec_block();
        let outcome = tol_stage::advance_block_spec(
            &self.tol.kernel,
            &mut self.tol.shadow,
            samples,
            self.tol.sample_phase,
            entry_ordinal,
            emissions,
        );

        if !outcome.ok {
            // D1/D2 failure: do NOT swap; restore block entry MXCSR and replay R checked
            // directly on kernel. Cold-path rule: shadow is NOT passed.
            hooks.check_none_inside(pos, end, "cold replay");
            push_cold_replay_with_mxcsr_restore(
                entry_mxcsr,
                &mut self.tol.kernel,
                &mut self.tol.sample_phase,
                &mut self.emitter,
                &mut self.consumed_samples,
                samples,
                sink,
            );
            // Due rule b: cold replay end sets all due flags true.
            *due = Due::all_true();
            return end;
        }

        // D1/D2 passed: swap kernel <-> shadow and install tail phase.
        std::mem::swap(&mut self.tol.kernel, &mut self.tol.shadow);
        self.tol.sample_phase = outcome.end_phase;
        hooks.on_swap();

        let delivered = &emissions[..outcome.emission_count];
        match self.deliver_emissions(delivered, &mut due.downstream, sink, hooks) {
            Some(restart_ordinal) => {
                // All-zero reset TOL does not require TOL entry validation .
                due.tol = false;
                pos + (restart_ordinal - entry_ordinal) as usize
            }
            None => {
                if outcome.trailing_nonfinite {
                    self.emitter.raise(FrameFlags::NONFINITE_INPUT);
                }
                self.consumed_samples = entry_ordinal + samples.len() as u64;
                end
            }
        }
    }

    /// Deliver a block's buffered emissions in order. A downstream fault
    /// discards the rest and resets both TOL kernels; the returned ordinal
    /// (the sample after the faulting emission) is where the next block starts.
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    fn deliver_emissions<H: PushHooks>(
        &mut self,
        emissions: &[SpecEmission],
        due: &mut DownstreamDue,
        sink: &mut FrameSink<'_>,
        hooks: &mut H,
    ) -> Option<u64> {
        for emission in emissions {
            if emission.nonfinite_since_prev {
                self.emitter.raise(FrameFlags::NONFINITE_INPUT);
            }
            let (out, quality) = sink.rest();
            let emitted = self.emitter.on_levels_d0(
                emission.levels,
                emission.sample_ordinal,
                *due,
                out,
                quality,
            );
            *due = DownstreamDue::NONE;
            sink.written += emitted.written;
            if emitted.transaction {
                // Downstream fault -> discard all subsequent
                // speculative TOL/emission/nonfinite records, zero BOTH kernel and shadow,
                // set phase = (0 + 1) % DEC_FACTOR = 1, consumed = e.ordinal + 1,
                // and restart a new block from the next sample.
                self.tol.kernel.reset();
                self.tol.shadow.reset();
                self.tol.sample_phase = 1;
                self.consumed_samples = emission.sample_ordinal + 1;
                hooks.on_downstream_restart();
                return Some(emission.sample_ordinal + 1);
            }
        }
        None
    }

    /// Finish the held slot (see `flush_with_quality`); returns the number of
    /// frames written to `out`.
    ///
    /// # Panics
    ///
    /// - if `out` is empty;
    /// - if the stream timeline is exhausted.
    ///
    /// `flush_with_quality` returns these as errors instead.
    pub fn flush(&mut self, out: &mut [StreamFrame]) -> usize {
        #[cfg(test)]
        stream_hooks::begin_public_call();
        assert!(!out.is_empty());
        self.check_timeline(0).expect("stream timeline exhausted");
        self.flush_impl(out, None)
    }

    /// Finish the existing held slot without inventing input samples. The
    /// artificial successor does not advance the 2320-clean-tick recovery.
    /// Both output buffers require at least one slot, even after prior flush.
    pub fn flush_with_quality(
        &mut self,
        out: &mut [StreamFrame],
        quality: &mut [FrameQualityV1],
    ) -> Result<usize, StreamUsageError> {
        #[cfg(test)]
        stream_hooks::begin_public_call();
        self.check_timeline(0)?;
        if out.is_empty() {
            return Err(StreamUsageError::OutputCapacity);
        }
        if quality.is_empty() {
            return Err(StreamUsageError::QualityCapacity);
        }
        self.check_environment()?;
        Ok(self.flush_impl(out, Some(quality)))
    }

    fn flush_impl(
        &mut self,
        out: &mut [StreamFrame],
        quality: Option<&mut [FrameQualityV1]>,
    ) -> usize {
        let _guard = DenormalGuard::new();
        #[cfg(test)]
        stream_hooks::assert_no_hooks_for_active_call();
        if self.flushed {
            return 0;
        }
        self.flushed = true;
        let mut transaction = false;
        if let Err((band, reason)) = self.tol.validate_numeric() {
            self.filter_fault(band, reason, &mut transaction);
        }
        let written = self
            .emitter
            .finish(self.consumed_samples, &mut transaction, out, quality);
        if transaction {
            self.tol.reset_numeric();
        }
        written
    }

    fn filter_fault(&mut self, band: usize, reason: DomainFault, transaction: &mut bool) {
        filter_fault_on_kernel(
            &self.tol.kernel,
            &mut self.emitter,
            self.consumed_samples,
            band,
            reason,
            transaction,
        );
    }

    /// Return pending flags observed after the most recent output frame.
    /// Before flush the value is provisional and will be attached to the next
    /// output frame. Only after flush does it represent undelivered tail events.
    pub const fn residual_flags(&self) -> FrameFlags {
        self.emitter.pending()
    }
}

fn filter_fault_on_kernel(
    kernel: &TolKernel,
    emitter: &mut FrameEmitter,
    consumed_samples: u64,
    band: usize,
    reason: DomainFault,
    transaction: &mut bool,
) {
    let reasons = kernel.numeric_reason_mask();
    emitter.fault(consumed_samples, (1, band, reason), transaction);
    emitter.diagnostics.merge_incident_masks(1, reasons);
}

/// Cold/fallback R per-sample checked controller operating strictly on `kernel` alone.
/// Never receives `&mut ZwtvStream`, `&mut TolStage`, or any reference to `shadow`.
#[cold]
#[inline(never)]
#[allow(clippy::too_many_arguments)]
fn push_checked_range_on_kernel(
    kernel: &mut TolKernel,
    sample_phase: &mut usize,
    emitter: &mut FrameEmitter,
    consumed_samples: &mut u64,
    sub: &[f64],
    sink: &mut FrameSink<'_>,
) {
    for &raw in sub {
        let sample = if raw.is_finite() {
            raw
        } else {
            emitter.raise(FrameFlags::NONFINITE_INPUT);
            0.0
        };
        let mut transaction = false;
        if let Err((band, reason)) = kernel.validate_numeric() {
            filter_fault_on_kernel(
                kernel,
                emitter,
                *consumed_samples,
                band,
                reason,
                &mut transaction,
            );
            kernel.reset();
        }
        let emitting = *sample_phase == 0;
        let levels = match kernel.advance_sample_checked(sample, emitting) {
            Ok(value) => value,
            Err((band, reason)) => {
                filter_fault_on_kernel(
                    kernel,
                    emitter,
                    *consumed_samples,
                    band,
                    reason,
                    &mut transaction,
                );
                kernel.reset();
                emitting.then_some([0.0; 28])
            }
        };
        if let Some(levels) = levels {
            let was_fault = transaction;
            let (out, quality) = sink.rest();
            sink.written +=
                emitter.on_levels(levels, *consumed_samples, &mut transaction, out, quality);
            if transaction && !was_fault {
                kernel.reset();
            }
        }
        *sample_phase = (*sample_phase + 1) % DEC_FACTOR;
        *consumed_samples += 1;
    }
}

/// Cold replay after D1/D2 failure: restores block-entry MXCSR before the first FP op of replay,
/// then runs R's checked controller on `kernel`. Never receives `shadow`.
#[cfg(target_arch = "x86_64")]
#[cold]
#[inline(never)]
#[allow(clippy::too_many_arguments)]
fn push_cold_replay_with_mxcsr_restore(
    entry_mxcsr: u32,
    kernel: &mut TolKernel,
    sample_phase: &mut usize,
    emitter: &mut FrameEmitter,
    consumed_samples: &mut u64,
    sub: &[f64],
    sink: &mut FrameSink<'_>,
) {
    #[cfg(test)]
    test_stream_hooks::record_cold_replay();
    crate::numeric_guard::restore_mxcsr(entry_mxcsr);
    push_checked_range_on_kernel(kernel, sample_phase, emitter, consumed_samples, sub, sink);
}

fn map_diagnostic_error(error: diagnostics::DiagnosticError) -> StreamUsageError {
    match error {
        diagnostics::DiagnosticError::StaleSequence => StreamUsageError::StaleSequence,
        diagnostics::DiagnosticError::CounterSaturated => StreamUsageError::CounterSaturated,
        diagnostics::DiagnosticError::SessionExhausted => StreamUsageError::SessionExhausted,
    }
}

#[cfg(test)]
#[allow(clippy::too_many_arguments)]
fn apply_stream_hooks_at_boundary(
    cursor: &mut stream_hooks::HookCursor,
    sample: usize,
    kernel: &mut TolKernel,
    sample_phase: usize,
    emitter: &mut FrameEmitter,
    consumed_samples: u64,
    #[cfg(target_arch = "x86_64")] mut due: Option<&mut Due>,
    #[cfg(not(target_arch = "x86_64"))] _due: Option<&mut ()>,
) {
    let call_id = cursor.call_id();
    let _ = (call_id, sample_phase, consumed_samples);
    for &ev in cursor.drain_at(sample) {
        match ev.stage {
            1 => {
                kernel.inject_raw_bits(ev.band, ev.field, ev.raw_u64);
                #[cfg(target_arch = "x86_64")]
                if let Some(d) = due.as_deref_mut() {
                    d.tol = true;
                }
            }
            2 => {
                emitter.inject_numeric(2, ev.band, ev.field, f64::from_bits(ev.raw_u64));
                #[cfg(target_arch = "x86_64")]
                if let Some(d) = due.as_deref_mut() {
                    d.downstream.held = true;
                }
            }
            3 => {
                emitter.inject_numeric(3, ev.band, ev.field, f64::from_bits(ev.raw_u64));
                #[cfg(target_arch = "x86_64")]
                if let Some(d) = due.as_deref_mut() {
                    d.downstream.nl = true;
                }
            }
            5 => {
                emitter.inject_numeric(5, ev.band, ev.field, f64::from_bits(ev.raw_u64));
                #[cfg(target_arch = "x86_64")]
                if let Some(d) = due.as_deref_mut() {
                    d.downstream.tw = true;
                }
            }
            other => panic!("unsupported stream hook stage: {other}"),
        }
        stream_hooks::record_executed_write();
    }
    #[cfg(target_arch = "x86_64")]
    if let Some(d) = due.as_deref() {
        stream_hooks::record_due(
            call_id,
            sample,
            stream_hooks::DueSnapshot {
                tol: d.tol,
                held: d.downstream.held,
                nl: d.downstream.nl,
                tw: d.downstream.tw,
            },
        );
    }
}

/// Bounds of one speculative block within the call, and the MXCSR read at its entry.
#[cfg(target_arch = "x86_64")]
#[derive(Clone, Copy)]
struct BlockSpan {
    pos: usize,
    end: usize,
    entry_mxcsr: u32,
}

#[cfg(target_arch = "x86_64")]
type DueSlot<'a> = Option<&'a mut Due>;
#[cfg(not(target_arch = "x86_64"))]
type DueSlot<'a> = Option<&'a mut ()>;

/// Observation points of one public push call. The product passes
/// [`NoPushHooks`], whose methods are empty and inlined, so the product build
/// carries no test state; unit tests pass the hook cursor, which writes
/// scheduled state at block boundaries and counts the paths taken.
trait PushHooks {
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
struct NoPushHooks;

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

/// Hooks for one public push call: the scheduled cursor in unit tests, none in the product.
#[cfg(test)]
fn push_hooks(chunk_len: usize) -> stream_hooks::HookCursor {
    stream_hooks::HookCursor::for_call(chunk_len)
}

#[cfg(not(test))]
#[inline(always)]
fn push_hooks(_chunk_len: usize) -> NoPushHooks {
    NoPushHooks
}

#[cfg(test)]
mod containment_tests;

#[cfg(test)]
#[cfg_attr(
    target_arch = "x86_64",
    expect(
        clippy::undocumented_unsafe_blocks,
        reason = "unsafe blocks from 0.1.0 without SAFETY comments; remove once documented"
    )
)]
mod tests;
