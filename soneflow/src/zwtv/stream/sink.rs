use super::diagnostics::FrameQualityV1;
use super::frame::StreamFrame;

/// The caller's output buffers for one public call, and how many frames are
/// already written to them.
pub(super) struct FrameSink<'a> {
    pub(super) out: &'a mut [StreamFrame],
    pub(super) quality: Option<&'a mut [FrameQualityV1]>,
    pub(super) written: usize,
}

impl FrameSink<'_> {
    /// The unwritten tails of both buffers.
    #[inline(always)]
    pub(super) fn rest(&mut self) -> (&mut [StreamFrame], Option<&mut [FrameQualityV1]>) {
        let written = self.written;
        (
            &mut self.out[written..],
            self.quality.as_deref_mut().map(|q| &mut q[written..]),
        )
    }
}
