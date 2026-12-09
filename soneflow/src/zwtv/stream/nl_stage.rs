//! Frame-by-frame nonlinear decay of the 21 core bands, scalar or the
//! target's SIMD kernel (five four-lane groups plus a scalar tail band).
//! Always starts from zero state.

#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
use crate::zwtv::nonlinear_decay::{load4, write4, NlConsts, NlGroupState};
use crate::zwtv::nonlinear_decay::{nl_coeffs, NlBandState};

pub(super) enum NlStage {
    Scalar {
        states: [NlBandState; 21],
        b: [f64; 6],
    },
    /// The target's SIMD kernel. Built only where its CPU features are
    /// available (`NlStage::new`); the `unsafe` calls below rely on that.
    #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
    Simd {
        groups: Box<[NlGroupState; 5]>,
        consts: NlConsts,
        tail: NlBandState,
        b: [f64; 6],
    },
}

impl NlStage {
    pub(super) fn numeric_reason_mask(&self) -> u32 {
        match self {
            Self::Scalar { states, .. } => states
                .iter()
                .fold(0, |mask, s| mask | s.numeric_reason_mask()),
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd { groups, tail, .. } => {
                groups.iter().fold(tail.numeric_reason_mask(), |mask, s| {
                    // SAFETY: the kernel's CPU features are available (see `Simd`).
                    mask | unsafe { s.numeric_reason_mask() }
                })
            }
        }
    }
    #[cfg(test)]
    pub(super) fn inject_numeric(&mut self, band: usize, field: usize, value: f64) {
        match self {
            Self::Scalar { states, .. } => states[band].inject_numeric(field, value),
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd { groups, tail, .. } => {
                if band == 20 {
                    tail.inject_numeric(field, value)
                } else {
                    // SAFETY: the kernel's CPU features are available (see `Simd`).
                    unsafe { groups[band / 4].inject_numeric(field, band % 4, value) }
                }
            }
        }
    }
    pub(super) fn validate_numeric(
        &self,
    ) -> Result<(), (usize, crate::numeric_guard::DomainFault)> {
        match self {
            Self::Scalar { states, .. } => {
                for (band, state) in states.iter().enumerate() {
                    state.validate_numeric().map_err(|e| (band, e))?;
                }
            }
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd { groups, tail, .. } => {
                for (group, state) in groups.iter().enumerate() {
                    // SAFETY: the kernel's CPU features are available (see `Simd`).
                    unsafe { state.validate_numeric() }
                        .map_err(|(lane, e)| (group * 4 + lane, e))?;
                }
                tail.validate_numeric().map_err(|e| (20, e))?;
            }
        }
        Ok(())
    }

    /// Pure integer D0 entry predicate for all 21 bands (5 SIMD groups + scalar tail or 21 scalar).
    /// Bit-exact equivalent to `self.validate_numeric().is_ok()`.
    #[inline]
    pub(super) fn is_entry_valid(&self) -> bool {
        match self {
            Self::Scalar { states, .. } => states.iter().all(NlBandState::is_entry_valid),
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd { groups, tail, .. } => {
                groups.iter().all(|g| {
                    // SAFETY: the kernel's CPU features are available (see `Simd`).
                    unsafe { g.is_entry_valid() }
                }) && tail.is_entry_valid()
            }
        }
    }

    pub(super) fn advance_checked(
        &mut self,
        held: &[f64; 21],
        next: &[f64; 21],
    ) -> Result<[f64; 21], (usize, crate::numeric_guard::DomainFault)> {
        let mut out = [0.0; 21];
        match self {
            Self::Scalar { states, b } => {
                for band in 0..21 {
                    out[band] = states[band]
                        .advance_frame_checked(held[band], next[band], b)
                        .map_err(|e| (band, e))?;
                }
            }
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd {
                groups,
                consts,
                tail,
                b,
            } => {
                // SAFETY: the kernel's CPU features are available (see `Simd`).
                unsafe {
                    for (group, state) in groups.iter_mut().enumerate() {
                        let band = group * 4;
                        let (row, next_row) = (load4(&held[band..]), load4(&next[band..]));
                        let value = state
                            .advance_frame_checked(row, next_row, consts)
                            .map_err(|(lane, e)| (band + lane, e))?;
                        write4(value, &mut out[band..]);
                    }
                }
                out[20] = tail
                    .advance_frame_checked(held[20], next[20], b)
                    .map_err(|e| (20, e))?;
            }
        }
        Ok(out)
    }

    pub(super) fn new(simd: bool) -> Self {
        let b = nl_coeffs();
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        let _ = simd;
        #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
        if simd {
            // SAFETY: callers pass `simd` only where the kernel's CPU
            // features are available.
            return unsafe {
                Self::Simd {
                    groups: Box::new(std::array::from_fn(|_| NlGroupState::zero())),
                    consts: NlConsts::new(b),
                    tail: NlBandState::default(),
                    b,
                }
            };
        }
        Self::Scalar {
            states: [NlBandState::default(); 21],
            b,
        }
    }

    pub(super) fn reset(&mut self) {
        match self {
            Self::Scalar { states, .. } => states.fill(NlBandState::default()),
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd { groups, tail, .. } => {
                groups.iter_mut().for_each(|state| {
                    // SAFETY: the kernel's CPU features are available (see `Simd`).
                    *state = unsafe { NlGroupState::zero() }
                });
                *tail = NlBandState::default();
            }
        }
    }

    /// Decay output of frame `held`, interpolating towards `next`.
    pub(super) fn advance(&mut self, held: &[f64; 21], next: &[f64; 21]) -> [f64; 21] {
        let mut out = [0.0; 21];
        match self {
            Self::Scalar { states, b } => {
                for band in 0..21 {
                    out[band] = states[band].advance_frame(held[band], next[band], b);
                }
            }
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            Self::Simd {
                groups,
                consts,
                tail,
                b,
            } => {
                // SAFETY: the kernel's CPU features are available (see `Simd`).
                unsafe { advance_simd(groups, consts, tail, b, held, next, &mut out) }
            }
        }
        out
    }
}

/// # Safety
/// Caller must ensure the SIMD kernel's CPU features are available.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[cfg_attr(target_arch = "x86_64", target_feature(enable = "avx2,fma"))]
#[cfg_attr(target_arch = "aarch64", target_feature(enable = "neon"))]
unsafe fn advance_simd(
    groups: &mut [NlGroupState; 5],
    consts: &NlConsts,
    tail: &mut NlBandState,
    b: &[f64; 6],
    held: &[f64; 21],
    next: &[f64; 21],
    out: &mut [f64; 21],
) {
    for (group, state) in groups.iter_mut().enumerate() {
        let band = group * 4;
        let row = load4(&held[band..]);
        let next_row = load4(&next[band..]);
        // SAFETY: this function's own target features are enabled.
        let value = unsafe { state.advance_frame(row, next_row, consts) };
        write4(value, &mut out[band..]);
    }
    out[20] = tail.advance_frame(held[20], next[20], b);
}
