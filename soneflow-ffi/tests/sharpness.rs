//! T11 (WP3 stage C): the C ABI sharpness functions against the Rust API.
//!
//! Synthetic signals only, generated here; no files are read. The C layer
//! only forwards, so every value is compared bitwise with the Rust call it
//! forwards to, and every rejected call must leave the caller's buffers,
//! `*out_written` and the stream diagnostics untouched.

use std::f64::consts::{PI, SQRT_2};

use soneflow::{DiagnosticSnapshotV1, FieldType, FrameQualityV1, StreamFrame, ZwtvStream};
use soneflow_ffi::*;

const FS: f64 = 48_000.0;
const SENTINEL_BITS: u64 = 0x7ff8_dead_beef_0001;
const FIELDS: [(i32, FieldType); 2] = [
    (SNF_FIELD_FREE, FieldType::Free),
    (SNF_FIELD_DIFFUSE, FieldType::Diffuse),
];

fn sentinel() -> f64 {
    f64::from_bits(SENTINEL_BITS)
}

/// The integer signal of `tests/smoke.c`, 48,000 samples.
fn smoke_signal() -> Vec<f64> {
    (0..48_000)
        .map(|i| (i % 480) as f64 / 480.0 * 0.02 - 0.01)
        .collect()
}

/// A 60 dB SPL sine: peak 2e-5 * 10^(60/20) * sqrt(2) Pa.
fn sine(freq: f64, len: usize) -> Vec<f64> {
    let amplitude = 2e-5 * 1000.0 * SQRT_2;
    (0..len)
        .map(|i| amplitude * (2.0 * PI * freq * i as f64 / FS).sin())
        .collect()
}

fn signals() -> Vec<(&'static str, Vec<f64>)> {
    vec![
        ("smoke", smoke_signal()),
        ("sine 1 kHz 1 s", sine(1_000.0, 48_000)),
        ("sine 8 kHz 0.5 s", sine(8_000.0, 24_000)),
        ("zeros 0.5 s", vec![0.0; 24_000]),
    ]
}

fn bytes<T>(values: &[T]) -> &[u8] {
    // SAFETY: the types compared here (f64, SnfStreamFrame, SnfFrameQualityV1,
    // SnfDiagnosticSnapshotV1 and their Rust twins) are plain data without
    // padding, so every byte of the slice is initialised.
    unsafe {
        std::slice::from_raw_parts(values.as_ptr().cast::<u8>(), std::mem::size_of_val(values))
    }
}

fn bits(values: &[f64]) -> Vec<u64> {
    values.iter().map(|v| v.to_bits()).collect()
}

fn snapshot(handle: *const SnfStream) -> SnfDiagnosticSnapshotV1 {
    let mut snapshot = SnfDiagnosticSnapshotV1::default();
    // SAFETY: the tests pass live handles from snf_stream_new.
    let code = unsafe { snf_stream_diagnostics_v1(handle, &mut snapshot, 1, 104) };
    assert_eq!(code, SNF_OK);
    snapshot
}

#[test]
fn batch_matches_rust_bitwise_on_synthetic_signals() {
    for (name, signal) in signals() {
        for (field_type, field) in FIELDS {
            let want_st = soneflow::sharpness_din_st(&signal, FS, field).unwrap();
            let mut st = sentinel();
            // SAFETY: valid signal and one writable double.
            let code = unsafe {
                snf_sharpness_din_st(signal.as_ptr(), signal.len(), FS, field_type, &mut st)
            };
            assert_eq!(code, SNF_OK, "{name} {field_type} st");
            assert_eq!(st.to_bits(), want_st.to_bits(), "{name} {field_type} st");

            let frames = snf_zwtv_out_frames(signal.len());
            let want_tv = soneflow::sharpness_din_tv(&signal, FS, field).unwrap();
            assert_eq!(want_tv.len(), frames, "{name} {field_type}");
            let mut tv = vec![sentinel(); frames];
            // SAFETY: valid signal and `frames` writable doubles.
            let code = unsafe {
                snf_sharpness_din_tv(
                    signal.as_ptr(),
                    signal.len(),
                    FS,
                    field_type,
                    tv.as_mut_ptr(),
                )
            };
            assert_eq!(code, SNF_OK, "{name} {field_type} tv");
            assert_eq!(bits(&tv), bits(&want_tv), "{name} {field_type} tv");

            if name.starts_with("zeros") {
                assert_eq!(st.to_bits(), 0.0f64.to_bits(), "{name} st is +0.0");
                assert!(tv.iter().all(|s| s.to_bits() == 0.0f64.to_bits()));
            } else {
                assert!(st > 0.0, "{name} {field_type}: S = {st}");
            }
        }
    }
}

/// One rejected batch call: `out_s` keeps its sentinel and the code equals
/// the Rust error code (`rust` is `None` for the C-only -1 and -3).
struct BatchCase {
    name: &'static str,
    signal: Vec<f64>,
    fs: f64,
    field_type: i32,
    null_signal: bool,
    null_out: bool,
    want: i32,
}

fn batch_cases() -> Vec<BatchCase> {
    let case = |name, signal, fs, field_type, want| BatchCase {
        name,
        signal,
        fs,
        field_type,
        null_signal: false,
        null_out: false,
        want,
    };
    let mut nan = smoke_signal();
    nan[1_000] = f64::NAN;
    vec![
        case("44.1 kHz", smoke_signal(), 44_100.0, SNF_FIELD_FREE, 3),
        case(
            "too short",
            smoke_signal()[..100].to_vec(),
            FS,
            SNF_FIELD_FREE,
            2,
        ),
        case("NaN sample", nan, FS, SNF_FIELD_FREE, 4),
        case(
            "field_type 7",
            smoke_signal(),
            FS,
            7,
            SNF_ERR_INVALID_FIELD_TYPE,
        ),
        BatchCase {
            null_signal: true,
            ..case(
                "null signal",
                smoke_signal(),
                FS,
                SNF_FIELD_FREE,
                SNF_ERR_NULL_POINTER,
            )
        },
        BatchCase {
            null_out: true,
            ..case(
                "null out_s",
                smoke_signal(),
                FS,
                SNF_FIELD_FREE,
                SNF_ERR_NULL_POINTER,
            )
        },
    ]
}

fn field_of(field_type: i32) -> Option<FieldType> {
    FieldType::try_from(field_type).ok()
}

fn check_batch_case(case: &BatchCase, time_varying: bool) {
    let frames = snf_zwtv_out_frames(case.signal.len()).max(1);
    let mut out = vec![sentinel(); frames];
    let signal = if case.null_signal {
        std::ptr::null()
    } else {
        case.signal.as_ptr()
    };
    let out_s = if case.null_out {
        std::ptr::null_mut()
    } else {
        out.as_mut_ptr()
    };
    // SAFETY: valid or null pointers; `out` holds `frames` doubles.
    let code = unsafe {
        if time_varying {
            snf_sharpness_din_tv(signal, case.signal.len(), case.fs, case.field_type, out_s)
        } else {
            snf_sharpness_din_st(signal, case.signal.len(), case.fs, case.field_type, out_s)
        }
    };
    let label = format!("{} (time_varying = {time_varying})", case.name);
    assert_eq!(code, case.want, "{label}");
    assert!(
        out.iter().all(|v| v.to_bits() == SENTINEL_BITS),
        "{label}: out_s written"
    );
    if case.want > 0 {
        let field = field_of(case.field_type).unwrap();
        let rust = if time_varying {
            soneflow::sharpness_din_tv(&case.signal, case.fs, field).map(|_| ())
        } else {
            soneflow::sharpness_din_st(&case.signal, case.fs, field).map(|_| ())
        };
        assert_eq!(rust.unwrap_err().code(), code, "{label}: Rust code");
    }
}

#[test]
fn batch_errors_match_rust_codes_without_output_writes() {
    for case in batch_cases() {
        check_batch_case(&case, false);
        check_batch_case(&case, true);
    }
    // The stationary numeric fault, as for snf_loudness_zwst in quality_v1.rs.
    check_batch_case(
        &BatchCase {
            name: "f64::MAX signal",
            signal: vec![f64::MAX; 48_000],
            fs: FS,
            field_type: SNF_FIELD_FREE,
            null_signal: false,
            null_out: false,
            want: SNF_ERR_INTERNAL_NUMERIC_FAULT,
        },
        false,
    );
}

/// Compares one C call's output with the Rust call's; returns how many of
/// the frames carry SNF_QUALITY_FAULT_FALLBACK.
fn assert_same_output(
    label: &str,
    c: (&[SnfStreamFrame], &[SnfFrameQualityV1], &[f64]),
    rust: (&[StreamFrame], &[FrameQualityV1], &[f64]),
) -> usize {
    let (frames, quality, sharpness) = c;
    let (want_frames, want_quality, want_sharpness) = rust;
    assert_eq!(frames.len(), want_frames.len(), "{label}");
    for (i, (f, w)) in frames.iter().zip(want_frames).enumerate() {
        assert_eq!(f.n.to_bits(), w.n.to_bits(), "{label} frame {i} n");
        assert_eq!(
            f.n_phon.to_bits(),
            w.n_phon.to_bits(),
            "{label} frame {i} n_phon"
        );
        assert_eq!(f.t_frame_index, w.t_frame_index, "{label} frame {i} t");
        assert_eq!(f.flags, w.flags.bits(), "{label} frame {i} flags");
    }
    assert_eq!(bytes(frames), bytes(want_frames), "{label} frames");
    assert_eq!(bytes(quality), bytes(want_quality), "{label} quality");
    assert_eq!(bits(sharpness), bits(want_sharpness), "{label} sharpness");
    let mut fallback = 0;
    for (q, s) in quality.iter().zip(sharpness) {
        if q.quality_bits & SNF_QUALITY_FAULT_FALLBACK != 0 {
            fallback += 1;
            assert_eq!(s.to_bits(), 0.0f64.to_bits(), "{label}: fallback S is +0.0");
        }
    }
    fallback
}

fn assert_same_snapshot(label: &str, handle: *const SnfStream, rust: &ZwtvStream) {
    let actual = snapshot(handle);
    let wanted: DiagnosticSnapshotV1 = rust.diagnostics();
    assert_eq!(
        bytes(std::slice::from_ref(&actual)),
        bytes(std::slice::from_ref(&wanted)),
        "{label} snapshot"
    );
}

#[test]
fn stream_matches_rust_on_signed_synthetic_chunks() {
    // SAFETY: a live handle, buffers of the stated capacities.
    unsafe {
        let handle = snf_stream_new(SNF_FIELD_FREE);
        assert!(!handle.is_null());
        let mut rust = ZwtvStream::new(FieldType::Free);
        let mut fallback = 0;
        // The last 480 matters: up to the 19 no frame carries a fallback.
        for len in [1, 23, 97, 480, 0, 19, 480] {
            let mut chunk: Vec<_> = (0..len).map(|i| ((i % 31) as f64 - 15.0) * 1e-4).collect();
            if len == 19 {
                chunk[0] = f64::MAX;
            }
            let cap = snf_stream_max_frames(len).max(1);
            let mut frames = vec![SnfStreamFrame::default(); cap];
            let mut quality = vec![SnfFrameQualityV1::default(); cap];
            let mut sharpness = vec![sentinel(); cap];
            let mut want_frames = vec![StreamFrame::default(); cap];
            let mut want_quality = vec![FrameQualityV1::default(); cap];
            let mut want_sharpness = vec![sentinel(); cap];
            let want = rust
                .push_with_sharpness_din(
                    &chunk,
                    &mut want_frames,
                    &mut want_quality,
                    &mut want_sharpness,
                )
                .unwrap();
            let mut written = 99;
            let code = snf_stream_push_with_sharpness_din_v1(
                handle,
                chunk.as_ptr(),
                len,
                frames.as_mut_ptr(),
                cap,
                quality.as_mut_ptr(),
                cap,
                1,
                56,
                sharpness.as_mut_ptr(),
                cap,
                &mut written,
            );
            assert_eq!(code, SNF_OK, "push {len}");
            assert_eq!(written, want, "push {len}");
            fallback += assert_same_output(
                &format!("push {len}"),
                (
                    &frames[..written],
                    &quality[..written],
                    &sharpness[..written],
                ),
                (
                    &want_frames[..want],
                    &want_quality[..want],
                    &want_sharpness[..want],
                ),
            );
            assert_same_snapshot(&format!("push {len}"), handle, &rust);
        }

        let mut frames = [SnfStreamFrame::default(); 1];
        let mut quality = [SnfFrameQualityV1::default(); 1];
        let mut sharpness = [sentinel(); 1];
        let mut want_frames = [StreamFrame::default(); 1];
        let mut want_quality = [FrameQualityV1::default(); 1];
        let mut want_sharpness = [sentinel(); 1];
        let want = rust
            .flush_with_sharpness_din(&mut want_frames, &mut want_quality, &mut want_sharpness)
            .unwrap();
        let mut written = 99;
        let code = snf_stream_flush_with_sharpness_din_v1(
            handle,
            frames.as_mut_ptr(),
            1,
            quality.as_mut_ptr(),
            1,
            1,
            56,
            sharpness.as_mut_ptr(),
            1,
            &mut written,
        );
        assert_eq!(code, SNF_OK, "flush");
        assert_eq!(written, want, "flush");
        fallback += assert_same_output(
            "flush",
            (
                &frames[..written],
                &quality[..written],
                &sharpness[..written],
            ),
            (
                &want_frames[..want],
                &want_quality[..want],
                &want_sharpness[..want],
            ),
        );
        assert_same_snapshot("flush", handle, &rust);
        assert!(fallback >= 1, "no frame carried SNF_QUALITY_FAULT_FALLBACK");
        snf_stream_free(handle);
    }
}

/// Every output of one C stream run: frames, quality records, sharpness.
#[derive(Default)]
struct StreamRun {
    frames: Vec<SnfStreamFrame>,
    quality: Vec<SnfFrameQualityV1>,
    sharpness: Vec<f64>,
}

/// Pushes `signal` in `chunk`-sample chunks through
/// snf_stream_push_with_sharpness_din_v1, then flushes.
fn run_stream(handle: *mut SnfStream, signal: &[f64], chunk: usize) -> StreamRun {
    let cap = snf_stream_max_frames(chunk).max(1);
    let mut frames = vec![SnfStreamFrame::default(); cap];
    let mut quality = vec![SnfFrameQualityV1::default(); cap];
    let mut sharpness = vec![0.0; cap];
    let mut run = StreamRun::default();
    let mut collect = |written: usize,
                       frames: &[SnfStreamFrame],
                       quality: &[SnfFrameQualityV1],
                       sharpness: &[f64]| {
        run.frames.extend_from_slice(&frames[..written]);
        run.quality.extend_from_slice(&quality[..written]);
        run.sharpness.extend_from_slice(&sharpness[..written]);
    };
    for part in signal.chunks(chunk) {
        let mut written = 0;
        // SAFETY: a live handle; buffers hold `cap` elements.
        let code = unsafe {
            snf_stream_push_with_sharpness_din_v1(
                handle,
                part.as_ptr(),
                part.len(),
                frames.as_mut_ptr(),
                cap,
                quality.as_mut_ptr(),
                cap,
                1,
                56,
                sharpness.as_mut_ptr(),
                cap,
                &mut written,
            )
        };
        assert_eq!(code, SNF_OK);
        collect(written, &frames, &quality, &sharpness);
    }
    let mut written = 0;
    // SAFETY: as above.
    let code = unsafe {
        snf_stream_flush_with_sharpness_din_v1(
            handle,
            frames.as_mut_ptr(),
            cap,
            quality.as_mut_ptr(),
            cap,
            1,
            56,
            sharpness.as_mut_ptr(),
            cap,
            &mut written,
        )
    };
    assert_eq!(code, SNF_OK);
    collect(written, &frames, &quality, &sharpness);
    run
}

/// The C-layer T6: the stream (zero initial state, 480-sample chunks, flush)
/// gives the batch time-varying values bit for bit.
#[test]
fn stream_matches_batch_tv_bitwise() {
    let signal = sine(1_000.0, 48_000);
    let handle = snf_stream_new(SNF_FIELD_FREE);
    assert!(!handle.is_null());
    let run = run_stream(handle, &signal, 480);
    // SAFETY: the handle came from snf_stream_new and is freed once.
    unsafe { snf_stream_free(handle) };

    let frames = snf_zwtv_out_frames(signal.len());
    let mut batch = vec![sentinel(); frames];
    // SAFETY: valid signal and `frames` writable doubles.
    let code = unsafe {
        snf_sharpness_din_tv(
            signal.as_ptr(),
            signal.len(),
            FS,
            SNF_FIELD_FREE,
            batch.as_mut_ptr(),
        )
    };
    assert_eq!(code, SNF_OK);
    assert_eq!(run.sharpness.len(), frames);
    assert_eq!(bits(&run.sharpness), bits(&batch));
    assert!(run.sharpness.iter().any(|s| *s > 0.0));
}

/// The arguments of one snf_stream_push_with_sharpness_din_v1 call.
#[derive(Clone, Copy)]
struct PushArgs {
    handle: *mut SnfStream,
    chunk: *const f64,
    chunk_len: usize,
    out: *mut SnfStreamFrame,
    out_cap: usize,
    quality: *mut SnfFrameQualityV1,
    quality_cap: usize,
    version: u32,
    struct_size: usize,
    sharpness: *mut f64,
    sharpness_cap: usize,
    out_written: *mut usize,
}

impl PushArgs {
    /// # Safety
    /// The pointers must satisfy the C function's contract.
    unsafe fn call(self) -> i32 {
        snf_stream_push_with_sharpness_din_v1(
            self.handle,
            self.chunk,
            self.chunk_len,
            self.out,
            self.out_cap,
            self.quality,
            self.quality_cap,
            self.version,
            self.struct_size,
            self.sharpness,
            self.sharpness_cap,
            self.out_written,
        )
    }
}

/// The arguments of one snf_stream_flush_with_sharpness_din_v1 call.
#[derive(Clone, Copy)]
struct FlushArgs {
    handle: *mut SnfStream,
    out: *mut SnfStreamFrame,
    out_cap: usize,
    quality: *mut SnfFrameQualityV1,
    quality_cap: usize,
    version: u32,
    struct_size: usize,
    sharpness: *mut f64,
    sharpness_cap: usize,
    out_written: *mut usize,
}

impl FlushArgs {
    /// # Safety
    /// The pointers must satisfy the C function's contract.
    unsafe fn call(self) -> i32 {
        snf_stream_flush_with_sharpness_din_v1(
            self.handle,
            self.out,
            self.out_cap,
            self.quality,
            self.quality_cap,
            self.version,
            self.struct_size,
            self.sharpness,
            self.sharpness_cap,
            self.out_written,
        )
    }
}

/// Caller buffers pre-filled with sentinels, and their original bytes.
struct Sentinels {
    frames: Vec<SnfStreamFrame>,
    quality: Vec<SnfFrameQualityV1>,
    sharpness: Vec<f64>,
}

impl Sentinels {
    fn new(cap: usize) -> Self {
        Self {
            frames: vec![
                SnfStreamFrame {
                    t_frame_index: 0xdead_beef,
                    n: sentinel(),
                    n_phon: sentinel(),
                    flags: 0xa5a5_a5a5,
                    _reserved: 0x5a5a_5a5a,
                };
                cap
            ],
            quality: vec![
                SnfFrameQualityV1 {
                    version: 777,
                    quality_bits: 0xa5a5_a5a5,
                    t_frame_index: 0xdead_beef,
                    session_id: 0xdead_beef,
                    recovery_generation: 0xdead_beef,
                    first_affected_internal: 0xdead_beef,
                    through_internal: 0xdead_beef,
                    stage_mask: 0xa5a5_a5a5,
                    reason_mask: 0xa5a5_a5a5,
                };
                cap
            ],
            sharpness: vec![sentinel(); cap],
        }
    }

    fn assert_untouched(&self, label: &str) {
        let fresh = Self::new(self.frames.len());
        assert_eq!(
            bytes(&self.frames),
            bytes(&fresh.frames),
            "{label}: frames written"
        );
        assert_eq!(
            bytes(&self.quality),
            bytes(&fresh.quality),
            "{label}: quality written"
        );
        assert_eq!(
            bits(&self.sharpness),
            bits(&fresh.sharpness),
            "{label}: sharpness written"
        );
    }
}

type PushCase = (&'static str, i32, fn(&mut PushArgs));

fn push_case(name: &'static str, want: i32, modify: fn(&mut PushArgs)) -> PushCase {
    (name, want, modify)
}

fn push_cases() -> Vec<PushCase> {
    vec![
        push_case("out_written null", SNF_ERR_NULL_POINTER, |a| {
            a.out_written = std::ptr::null_mut()
        }),
        push_case("handle null", SNF_ERR_NULL_POINTER, |a| {
            a.handle = std::ptr::null_mut()
        }),
        push_case("out null", SNF_ERR_NULL_POINTER, |a| {
            a.out = std::ptr::null_mut()
        }),
        push_case("quality null", SNF_ERR_NULL_POINTER, |a| {
            a.quality = std::ptr::null_mut()
        }),
        push_case("sharpness null", SNF_ERR_NULL_POINTER, |a| {
            a.sharpness = std::ptr::null_mut()
        }),
        push_case("chunk null, chunk_len > 0", SNF_ERR_NULL_POINTER, |a| {
            a.chunk = std::ptr::null()
        }),
        push_case("chunk null, chunk_len == 0", SNF_OK, |a| {
            a.chunk = std::ptr::null();
            a.chunk_len = 0;
        }),
        push_case("sharpness null, version 9", SNF_ERR_NULL_POINTER, |a| {
            a.sharpness = std::ptr::null_mut();
            a.version = 9;
        }),
        push_case("version 2", SNF_ERR_UNSUPPORTED_VERSION, |a| a.version = 2),
        push_case("struct_size 55", SNF_ERR_UNSUPPORTED_VERSION, |a| {
            a.struct_size = 55
        }),
        push_case("sharpness_cap one short", SNF_ERR_INTERNAL, |a| {
            a.sharpness_cap = snf_stream_max_frames(a.chunk_len) - 1
        }),
        push_case("sharpness_cap 0", SNF_ERR_INTERNAL, |a| a.sharpness_cap = 0),
    ]
}

/// Runs one push case on `handle`: the code, `*out_written == 0`, untouched
/// buffers and an unchanged diagnostics snapshot.
fn check_push_case(handle: *mut SnfStream, chunk: &[f64], case: &PushCase) {
    let (name, want, modify) = *case;
    let cap = snf_stream_max_frames(chunk.len());
    let mut buffers = Sentinels::new(cap);
    let mut written = 99_usize;
    let mut args = PushArgs {
        handle,
        chunk: chunk.as_ptr(),
        chunk_len: chunk.len(),
        out: buffers.frames.as_mut_ptr(),
        out_cap: cap,
        quality: buffers.quality.as_mut_ptr(),
        quality_cap: cap,
        version: 1,
        struct_size: 56,
        sharpness: buffers.sharpness.as_mut_ptr(),
        sharpness_cap: cap,
        out_written: &mut written,
    };
    modify(&mut args);
    let before = snapshot(handle);
    // SAFETY: valid or null pointers; buffers hold `cap` elements.
    let code = unsafe { args.call() };
    assert_eq!(code, want, "{name}");
    if !args.out_written.is_null() {
        assert_eq!(written, 0, "{name}: out_written");
    }
    buffers.assert_untouched(name);
    assert_eq!(snapshot(handle), before, "{name}: diagnostics changed");
}

#[test]
fn stream_push_errors_are_atomic() {
    let chunk: Vec<f64> = (0..480).map(|i| ((i % 31) as f64 - 15.0) * 1e-4).collect();
    let signal = smoke_signal();
    let handle = snf_stream_new(SNF_FIELD_FREE);
    assert!(!handle.is_null());
    for case in push_cases() {
        check_push_case(handle, &chunk, &case);
    }
    // After the rejected calls the handle behaves as a fresh one.
    let fresh = snf_stream_new(SNF_FIELD_FREE);
    assert!(!fresh.is_null());
    let after_errors = run_stream(handle, &signal[..9_600], 480);
    let wanted = run_stream(fresh, &signal[..9_600], 480);
    assert!(!wanted.frames.is_empty());
    assert_eq!(bytes(&after_errors.frames), bytes(&wanted.frames));
    assert_eq!(bytes(&after_errors.quality), bytes(&wanted.quality));
    assert_eq!(bits(&after_errors.sharpness), bits(&wanted.sharpness));
    // SAFETY: both handles came from snf_stream_new and are freed once.
    unsafe {
        snf_stream_free(handle);
        snf_stream_free(fresh);
    }
}

/// Runs one flush call with `modify` applied; checks the code, `*out_written
/// == 0`, untouched buffers and an unchanged snapshot.
fn check_flush_case(handle: *mut SnfStream, name: &str, want: i32, modify: fn(&mut FlushArgs)) {
    let mut buffers = Sentinels::new(1);
    let mut written = 99_usize;
    let mut args = FlushArgs {
        handle,
        out: buffers.frames.as_mut_ptr(),
        out_cap: 1,
        quality: buffers.quality.as_mut_ptr(),
        quality_cap: 1,
        version: 1,
        struct_size: 56,
        sharpness: buffers.sharpness.as_mut_ptr(),
        sharpness_cap: 1,
        out_written: &mut written,
    };
    modify(&mut args);
    let before = snapshot(handle);
    // SAFETY: valid or null pointers; buffers hold one element each.
    let code = unsafe { args.call() };
    assert_eq!(code, want, "{name}");
    assert_eq!(written, 0, "{name}: out_written");
    buffers.assert_untouched(name);
    assert_eq!(snapshot(handle), before, "{name}: diagnostics changed");
}

#[test]
fn stream_flush_errors_are_atomic() {
    let handle = snf_stream_new(SNF_FIELD_FREE);
    assert!(!handle.is_null());
    // 4,824 samples of a 1 kHz sine leave an output frame held for flush.
    let signal = sine(1_000.0, 4_824);
    let chunk = &signal[..];
    let cap = snf_stream_max_frames(chunk.len());
    let mut frames = vec![SnfStreamFrame::default(); cap];
    let mut quality = vec![SnfFrameQualityV1::default(); cap];
    let mut sharpness = vec![0.0; cap];
    let mut written = 0;
    // SAFETY: a live handle; buffers hold `cap` elements.
    let code = unsafe {
        snf_stream_push_with_sharpness_din_v1(
            handle,
            chunk.as_ptr(),
            chunk.len(),
            frames.as_mut_ptr(),
            cap,
            quality.as_mut_ptr(),
            cap,
            1,
            56,
            sharpness.as_mut_ptr(),
            cap,
            &mut written,
        )
    };
    assert_eq!(code, SNF_OK);

    check_flush_case(handle, "flush: sharpness null", SNF_ERR_NULL_POINTER, |a| {
        a.sharpness = std::ptr::null_mut()
    });
    check_flush_case(handle, "flush: sharpness_cap 0", SNF_ERR_INTERNAL, |a| {
        a.sharpness_cap = 0
    });

    let mut first = Sentinels::new(1);
    let mut written = 99;
    // SAFETY: a live handle; buffers hold one element each.
    let code = unsafe {
        snf_stream_flush_with_sharpness_din_v1(
            handle,
            first.frames.as_mut_ptr(),
            1,
            first.quality.as_mut_ptr(),
            1,
            1,
            56,
            first.sharpness.as_mut_ptr(),
            1,
            &mut written,
        )
    };
    assert_eq!(code, SNF_OK, "first flush");
    assert_eq!(written, 1, "first flush writes the held frame");
    assert!(first.sharpness[0] > 0.0);

    check_flush_case(handle, "repeated flush", SNF_OK, |_| {});
    check_flush_case(
        handle,
        "repeated flush: sharpness_cap 0",
        SNF_ERR_INTERNAL,
        |a| a.sharpness_cap = 0,
    );

    let after_flush = push_case("push after flush", SNF_ERR_LIFECYCLE, |_| {});
    check_push_case(handle, &signal[..480], &after_flush);
    // SAFETY: the handle came from snf_stream_new and is freed once.
    unsafe { snf_stream_free(handle) };
}
