//! Helpers shared by the SIMD kernels of every target (AVX2 on x86_64, NEON
//! on aarch64): plain Rust on the lane results, no intrinsics.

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
