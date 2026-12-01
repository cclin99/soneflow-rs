//! Causal, allocation-free time-varying loudness for real-time use.
//!
//! [`ZwtvStream`] wires `tol_stage` (filter bank and decimation) to `emitter`
//! (everything after it, with `nl_stage` inside) under a `denormal` guard.
//! `frame` holds the frozen output ABI, `reference` an offline twin used by
//! the tests. `checked` holds the checked controller, `fast_x86` the speculative
//! x86 path, `sink` the output buffers, and `push_hooks` the push observation points.

mod checked;
mod denormal;
mod diagnostics;
mod emitter;
#[cfg(target_arch = "x86_64")]
mod fast_x86;
mod frame;
mod nl_stage;
mod push_hooks;
#[cfg(feature = "internals")]
mod reference;
mod sink;
mod tol_stage;

pub use diagnostics::{DiagnosticSnapshotV1, FrameQualityV1};
pub use frame::{FrameFlags, StreamFrame, N_WARMUP_FRAMES};
#[cfg(feature = "internals")]
pub use reference::zwtv_reference_zerostate;

use crate::error::StreamUsageError;
use crate::numeric_guard::{read_rounding_environment, RoundingEnvironment};
use crate::types::FieldType;
use crate::zwtv::grid::{DEC_FACTOR, OUT_DECIM};
use denormal::DenormalGuard;
use emitter::FrameEmitter;
#[cfg(all(test, target_arch = "x86_64"))]
use push_hooks::Due;
#[cfg(test)]
use push_hooks::DueSlot;
use push_hooks::{NoPushHooks, PushHooks};
use sink::FrameSink;
#[cfg(all(test, target_arch = "x86_64"))]
use tol_stage::SpecEmission;
#[cfg(test)]
use tol_stage::TolKernel;
use tol_stage::TolStage;

#[cfg(test)]
mod test_stream_hooks;

/// Test-only stream hook scheduler.
/// Completely absent from default product builds (`#[cfg(test)]`).
#[cfg(test)]
pub mod stream_hooks;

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

    /// Return pending flags observed after the most recent output frame.
    /// Before flush the value is provisional and will be attached to the next
    /// output frame. Only after flush does it represent undelivered tail events.
    pub const fn residual_flags(&self) -> FrameFlags {
        self.emitter.pending()
    }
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
