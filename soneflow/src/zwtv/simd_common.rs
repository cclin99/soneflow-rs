//! Helpers shared by the SIMD kernels of every target (AVX2 on x86_64, NEON
//! on aarch64): plain Rust on the lane results and the outer shells that
//! split the work into four-lane groups, no intrinsics.

/// Keep the fault of the lowest lane: `first` holds the fault found so far,
/// `result` is the check of one more vector.
pub(crate) fn merge_fault(
    first: &mut Option<(usize, crate::numeric_guard::DomainFault)>,
    result: Result<(), (usize, crate::numeric_guard::DomainFault)>,
) {
    if let Err(fault) = result {
        if first.is_none_or(|old| fault.0 < old.0) {
            *first = Some(fault);
        }
    }
}

/// The outer shell of both SIMD filter banks (`third_octave_levels_avx2`,
/// `third_octave_levels_neon`): the `(28, n_time)` output,
/// split into the seven four-band groups that `group(v, rows, n_time)` fills
/// (rows `4v..4v+4`), sequentially or in parallel per `mode`.
#[cfg(any(
    all(target_arch = "x86_64", any(test, feature = "internals")),
    all(target_arch = "aarch64", feature = "internals")
))]
pub(crate) fn tol_levels_shell<G>(
    sig: &[f64],
    mode: crate::zwtv::par::ParMode,
    group: G,
) -> (Vec<f64>, usize)
where
    G: Fn(usize, &mut [f64], usize) + Sync,
{
    let n_time = sig.len().div_ceil(crate::zwtv::grid::DEC_FACTOR);
    let mut out = vec![0.0; crate::tables::N_TOB_BANDS * n_time];
    if n_time == 0 {
        return (out, 0);
    }

    crate::zwtv::par::chunks_dispatch(&mut out, 4 * n_time, mode, |v, rows| {
        group(v, rows, n_time);
    });

    (out, n_time)
}
