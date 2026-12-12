use super::diagnostics::{FrameQualityV1, FAULT_FALLBACK};
use super::frame::StreamFrame;
use crate::error::StreamUsageError;

pub(super) struct SharpnessOutputs<'a> {
    pub values: &'a mut [f64],
    pub specific: Option<&'a mut [[f64; 240]]>,
}

pub(super) struct Outputs<'a> {
    pub out: &'a mut [StreamFrame],
    pub quality: Option<&'a mut [FrameQualityV1]>,
    pub sharpness: Option<SharpnessOutputs<'a>>,
}
impl<'a> Outputs<'a> {
    pub(super) fn checked(
        out: &'a mut [StreamFrame],
        quality: &'a mut [FrameQualityV1],
        values: &'a mut [f64],
        specific: Option<&'a mut [[f64; 240]]>,
        required: usize,
    ) -> Result<Self, StreamUsageError> {
        if out.len() < required {
            return Err(StreamUsageError::OutputCapacity);
        }
        if quality.len() < required {
            return Err(StreamUsageError::QualityCapacity);
        }
        if values.len() < required {
            return Err(StreamUsageError::OutputCapacity);
        }
        if specific.as_ref().is_some_and(|rows| rows.len() < required) {
            return Err(StreamUsageError::OutputCapacity);
        }
        Ok(Self {
            out,
            quality: Some(quality),
            sharpness: Some(SharpnessOutputs { values, specific }),
        })
    }
}

pub(super) struct FrameSink<'a> {
    pub outputs: Outputs<'a>,
    pub written: usize,
}

impl FrameSink<'_> {
    /// Replays and restarts can only access unwritten slots.
    #[inline(always)]
    pub(super) fn rest(&mut self) -> Outputs<'_> {
        let n = self.written;
        let b = &mut self.outputs;
        Outputs {
            out: &mut b.out[n..],
            quality: b.quality.as_deref_mut().map(|q| &mut q[n..]),
            sharpness: b.sharpness.as_mut().map(|s| SharpnessOutputs {
                values: &mut s.values[n..],
                specific: s.specific.as_deref_mut().map(|rows| &mut rows[n..]),
            }),
        }
    }
}

/// Pending faults can invalidate even a successful calculation on this tick.
#[inline]
pub(super) fn write_specific(dst: &mut [f64; 240], src: &[f64; 240], record: FrameQualityV1) {
    if record.quality_bits & FAULT_FALLBACK != 0 {
        dst.fill(0.0);
    } else {
        *dst = *src;
    }
}
