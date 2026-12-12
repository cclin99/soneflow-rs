mod common;

use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicU64, Ordering};

struct Counting;
static ALLOCS: AtomicU64 = AtomicU64::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        unsafe { System.alloc(layout) }
    }
    unsafe fn dealloc(&self, pointer: *mut u8, layout: Layout) {
        unsafe { System.dealloc(pointer, layout) }
    }
}

#[global_allocator]
static ALLOCATOR: Counting = Counting;

#[test]
fn push_and_flush_do_not_allocate() {
    let signal = common::synth_signal();
    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut out = vec![soneflow::StreamFrame::default(); 64];
    let before = ALLOCS.load(Ordering::Relaxed);
    for chunk in signal.chunks(480) {
        stream.push(chunk, &mut out);
    }
    stream.flush(&mut out);
    stream.reset();
    assert_eq!(ALLOCS.load(Ordering::Relaxed), before);

    // WP3 T8: the sharpness calls do not allocate either. The stream and
    // the three buffers are built before counting.
    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut out = vec![soneflow::StreamFrame::default(); 64];
    let mut quality = vec![soneflow::FrameQualityV1::default(); 64];
    let mut sharpness = vec![0.0; 64];
    let before = ALLOCS.load(Ordering::Relaxed);
    for chunk in signal.chunks(480) {
        stream
            .push_with_sharpness_din(chunk, &mut out, &mut quality, &mut sharpness)
            .unwrap();
    }
    stream
        .flush_with_sharpness_din(&mut out, &mut quality, &mut sharpness)
        .unwrap();
    stream.reset();
    assert_eq!(ALLOCS.load(Ordering::Relaxed), before);

    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut rows = [[0.; 240]; 7];
    let mut h = [0.; 7];
    let mut input = [0.01; 480];
    let start = ALLOCS.load(Ordering::Relaxed);
    let first = stream
        .push_with_specific_loudness(&input, &mut out, &mut quality, &mut h, &mut rows)
        .unwrap();
    assert!(first > 0);

    input.fill(0.01);
    for _ in 0..130 {
        assert_eq!(
            stream.push_with_specific_loudness(&input, &mut out, &mut quality, &mut h, &mut rows),
            Ok(5)
        );
    }
    assert_eq!(quality[4].quality_bits, 0);
    assert_eq!(
        stream.push_with_specific_loudness(&[0.01], &mut out, &mut quality, &mut h, &mut rows),
        Ok(0)
    );
    assert_eq!(
        stream.flush_with_specific_loudness(&mut out, &mut quality, &mut h, &mut rows),
        Ok(1)
    );
    assert_eq!(ALLOCS.load(Ordering::Relaxed), start);
}
