//! Shared by the stages: the fault coordinate and band dispatch.
use crate::numeric_guard::DomainFault;
use crate::zwtv::par::ParMode;
use rayon::prelude::*;

pub(super) type Fault = (usize, usize, DomainFault);

/// What every band worker of one stage call shares.
#[derive(Clone, Copy)]
pub(super) struct StageCtx {
    /// The caller's floating-point environment (MXCSR on x86_64, FPCR on
    /// aarch64) qualified when the stage started.
    pub(super) qualified: bool,
    /// The input was validated before the stage (per-frame input checks skipped).
    pub(super) validated: bool,
    /// Run the target's SIMD kernels.
    #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
    pub(super) simd: bool,
}

/// The current unit qualifies for the unchecked path (see `crate::numeric_guard`).
pub(super) use crate::numeric_guard::unit_qualified;

pub(super) fn dispatch<F>(out: &mut [f64], chunk: usize, mode: ParMode, f: F) -> Result<(), Fault>
where
    F: Fn(usize, &mut [f64]) -> Result<(), Fault> + Sync,
{
    if out.is_empty() {
        return Ok(());
    }
    let results: Vec<_> = match mode {
        ParMode::Rayon => out
            .par_chunks_mut(chunk)
            .enumerate()
            .map(|(i, part)| f(i, part))
            .collect(),
        ParMode::Sequential => out
            .chunks_mut(chunk)
            .enumerate()
            .map(|(i, part)| f(i, part))
            .collect(),
    };
    results
        .into_iter()
        .filter_map(Result::err)
        .min_by_key(|e| (e.0, e.1))
        .map_or(Ok(()), Err)
}
