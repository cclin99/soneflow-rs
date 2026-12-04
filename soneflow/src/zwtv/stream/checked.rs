use super::emitter::FrameEmitter;
use super::push_hooks::PushHooks;
use super::sink::FrameSink;
use super::tol_stage::TolKernel;
use super::FrameFlags;
use crate::numeric_guard::DomainFault;
use crate::zwtv::grid::DEC_FACTOR;

impl super::ZwtvStream {
    /// The whole call through the checked per-sample controller on `kernel`, split at
    /// hook samples.
    pub(super) fn push_checked<H: PushHooks>(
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

    pub(super) fn filter_fault(
        &mut self,
        band: usize,
        reason: DomainFault,
        transaction: &mut bool,
    ) {
        filter_fault_on_kernel(
            &self.tol.kernel,
            &mut self.emitter,
            self.consumed_samples,
            band,
            reason,
            transaction,
        );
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
pub(super) fn push_checked_range_on_kernel(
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
            let (out, quality, sharpness) = sink.rest();
            sink.written += emitter.on_levels(
                levels,
                *consumed_samples,
                &mut transaction,
                out,
                quality,
                sharpness,
            );
            if transaction && !was_fault {
                kernel.reset();
            }
        }
        *sample_phase = (*sample_phase + 1) % DEC_FACTOR;
        *consumed_samples += 1;
    }
}
