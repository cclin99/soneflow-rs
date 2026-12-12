use std::time::Duration;

use criterion::{black_box, criterion_group, criterion_main, BenchmarkId, Criterion, Throughput};
use soneflow::{loudness_zwtv, simd, FieldType, StreamFrame, ZwtvStream};

const FS: f64 = 48_000.0;
const BENCH_SECS: usize = 10;
const SIGNAL_LEN: usize = 48_000 * BENCH_SECS;

fn bench_signal() -> Vec<f64> {
    (0..SIGNAL_LEN)
        .map(|i| {
            let t = i as f64 / FS;
            0.25 * (2.0 * std::f64::consts::PI * 440.0 * t).sin()
                + 0.10 * (2.0 * std::f64::consts::PI * 1_760.0 * t).sin()
                + 0.04 * (2.0 * std::f64::consts::PI * 6_400.0 * t).sin()
        })
        .collect()
}

/// The backend the automatic dispatch picks: `avx2`, `neon`, or, with
/// neither (e.g. riscv64), `auto_scalar_fallback`.
fn auto_dispatch_label() -> &'static str {
    if simd::avx2_available() {
        "avx2"
    } else if simd::neon_available() {
        "neon"
    } else {
        "auto_scalar_fallback"
    }
}

fn thread_suffix() -> String {
    format!("t{}", rayon::current_num_threads())
}

fn bench_zwtv_pipeline(c: &mut Criterion) {
    let signal = bench_signal();
    let mut group = c.benchmark_group(format!("zwtv_10s_{}", thread_suffix()));
    group.sample_size(10);
    group.measurement_time(Duration::from_secs(6));
    group.throughput(Throughput::Elements(signal.len() as u64));

    group.bench_function(BenchmarkId::new("scalar", signal.len()), |b| {
        simd::set_force_scalar(true);
        b.iter(|| {
            let result = loudness_zwtv(black_box(signal.as_slice()), FS, FieldType::Free)
                .expect("benchmark signal is a valid 48 kHz ZWTV input");
            black_box(result);
        });
        simd::set_force_scalar(false);
    });

    group.bench_function(BenchmarkId::new(auto_dispatch_label(), signal.len()), |b| {
        simd::set_force_scalar(false);
        b.iter(|| {
            let result = loudness_zwtv(black_box(signal.as_slice()), FS, FieldType::Free)
                .expect("benchmark signal is a valid 48 kHz ZWTV input");
            black_box(result);
        });
    });

    simd::set_force_scalar(false);
    group.finish();
}

fn bench_stream_push(c: &mut Criterion) {
    let signal = bench_signal();
    let mut group = c.benchmark_group("stream_push_10s_480chunk");
    group.sample_size(10);
    group.measurement_time(Duration::from_secs(6));
    group.bench_function("scalar", |b| {
        simd::set_force_scalar(true);
        b.iter(|| {
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            for chunk in signal.chunks(480) {
                black_box(stream.push(black_box(chunk), &mut out));
            }
            black_box(stream.flush(&mut out))
        })
    });
    simd::set_force_scalar(false);
    group.bench_function(auto_dispatch_label(), |b| {
        b.iter(|| {
            simd::set_force_scalar(false);
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            for chunk in signal.chunks(480) {
                black_box(stream.push(black_box(chunk), &mut out));
            }
            black_box(stream.flush(&mut out))
        })
    });
    group.finish();
}

fn bench_stream_push_quality(c: &mut Criterion) {
    let signal = bench_signal();
    let mut group = c.benchmark_group("stream_push_quality_10s_480chunk");
    group.sample_size(10);
    group.measurement_time(Duration::from_secs(6));
    group.bench_function("scalar", |b| {
        simd::set_force_scalar(true);
        b.iter(|| {
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_quality(black_box(chunk), &mut out, &mut quality)
                    .expect("benchmark chunk is a valid quality push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_quality(&mut out, &mut quality)
                    .expect("benchmark flush is a valid quality flush"),
            )
        })
    });
    simd::set_force_scalar(false);
    group.bench_function(auto_dispatch_label(), |b| {
        b.iter(|| {
            simd::set_force_scalar(false);
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_quality(black_box(chunk), &mut out, &mut quality)
                    .expect("benchmark chunk is a valid quality push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_quality(&mut out, &mut quality)
                    .expect("benchmark flush is a valid quality flush"),
            )
        })
    });
    group.finish();
}

fn bench_stream_push_sharpness(c: &mut Criterion) {
    let signal = bench_signal();
    let mut group = c.benchmark_group("stream_push_sharpness_10s_480chunk");
    group.sample_size(10);
    group.measurement_time(Duration::from_secs(6));
    group.bench_function("scalar", |b| {
        simd::set_force_scalar(true);
        b.iter(|| {
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            let mut sharpness = [0.0f64; 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_sharpness_din(
                        black_box(chunk),
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                    )
                    .expect("benchmark chunk is a valid sharpness push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_sharpness_din(&mut out, &mut quality, &mut sharpness)
                    .expect("benchmark flush is a valid sharpness flush"),
            )
        })
    });
    simd::set_force_scalar(false);
    group.bench_function(auto_dispatch_label(), |b| {
        b.iter(|| {
            simd::set_force_scalar(false);
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            let mut sharpness = [0.0f64; 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_sharpness_din(
                        black_box(chunk),
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                    )
                    .expect("benchmark chunk is a valid sharpness push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_sharpness_din(&mut out, &mut quality, &mut sharpness)
                    .expect("benchmark flush is a valid sharpness flush"),
            )
        })
    });
    group.finish();
}

fn bench_stream_push_specific(c: &mut Criterion) {
    let signal = bench_signal();
    let mut group = c.benchmark_group("stream_push_specific_10s_480chunk");
    group.sample_size(10);
    group.measurement_time(Duration::from_secs(6));
    group.bench_function("scalar", |b| {
        simd::set_force_scalar(true);
        let mut n_specific = vec![[0.; 240]; ZwtvStream::max_frames_for_chunk(480)];
        b.iter(|| {
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            let mut sharpness = [0.0f64; 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_specific_loudness(
                        black_box(chunk),
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                        &mut n_specific,
                    )
                    .expect("benchmark chunk is a valid specific loudness push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_specific_loudness(
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                        &mut n_specific,
                    )
                    .expect("benchmark flush is a valid specific loudness flush"),
            );
            black_box(&n_specific);
        })
    });
    simd::set_force_scalar(false);
    group.bench_function(auto_dispatch_label(), |b| {
        let mut n_specific = vec![[0.; 240]; ZwtvStream::max_frames_for_chunk(480)];
        b.iter(|| {
            simd::set_force_scalar(false);
            let mut stream = ZwtvStream::new(FieldType::Free);
            let mut out = [StreamFrame::default(); 64];
            let mut quality = [soneflow::FrameQualityV1::default(); 64];
            let mut sharpness = [0.0f64; 64];
            for chunk in signal.chunks(480) {
                let written = stream
                    .push_with_specific_loudness(
                        black_box(chunk),
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                        &mut n_specific,
                    )
                    .expect("benchmark chunk is a valid specific loudness push");
                black_box(written);
            }
            black_box(
                stream
                    .flush_with_specific_loudness(
                        &mut out,
                        &mut quality,
                        &mut sharpness,
                        &mut n_specific,
                    )
                    .expect("benchmark flush is a valid specific loudness flush"),
            );
            black_box(&n_specific);
        })
    });
    group.finish();
}

criterion_group!(
    benches,
    bench_zwtv_pipeline,
    bench_stream_push,
    bench_stream_push_quality,
    bench_stream_push_sharpness,
    bench_stream_push_specific
);
criterion_main!(benches);
