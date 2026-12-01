use super::checked::push_checked_range_on_kernel;
use super::emitter::{DownstreamDue, FrameEmitter};
use super::push_hooks::{Due, PushHooks};
use super::sink::FrameSink;
#[cfg(test)]
use super::test_stream_hooks;
use super::tol_stage;
use super::tol_stage::{SpecEmission, TolKernel, STREAM_BLOCK_LEN, STREAM_MAX_EMISSIONS};
use super::FrameFlags;

impl super::ZwtvStream {
    /// Qualified (D0) path: blocks of up to `STREAM_BLOCK_LEN` samples, each computed
    /// speculatively on `shadow` and swapped in when it passes (terms: see
    /// `crate::numeric_guard`).
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    pub(super) fn push_speculative<H: PushHooks>(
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

/// Bounds of one speculative block within the call, and the MXCSR read at its entry.
#[cfg(target_arch = "x86_64")]
#[derive(Clone, Copy)]
struct BlockSpan {
    pos: usize,
    end: usize,
    entry_mxcsr: u32,
}
