use super::diagnostics::FrameQualityV1;
use super::frame::StreamFrame;

/// The caller's output buffers for one public call, and how many frames are
/// already written to them.
pub(super) struct FrameSink<'a> {
    pub(super) out: &'a mut [StreamFrame],
    pub(super) quality: Option<&'a mut [FrameQualityV1]>,
    /// One sharpness value per frame (`*_with_sharpness_din` only).
    pub(super) sharpness: Option<&'a mut [f64]>,
    pub(super) written: usize,
}

/// The unwritten tails of the three buffers.
pub(super) type SinkRest<'s> = (
    &'s mut [StreamFrame],
    Option<&'s mut [FrameQualityV1]>,
    Option<&'s mut [f64]>,
);

impl FrameSink<'_> {
    /// The unwritten tails of the three buffers.
    #[inline(always)]
    pub(super) fn rest(&mut self) -> SinkRest<'_> {
        let written = self.written;
        (
            &mut self.out[written..],
            self.quality.as_deref_mut().map(|q| &mut q[written..]),
            self.sharpness.as_deref_mut().map(|s| &mut s[written..]),
        )
    }
}

pub(super) fn write_specific(dst: &mut [f64; 240], src: &[f64; 240], record: FrameQualityV1) {
    let _ = (dst, src, record);
    todo!()
}
