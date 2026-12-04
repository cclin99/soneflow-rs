/* Self-authored synthetic native consumer. No reference programs or data. */
#include "soneflow.h"
#include <assert.h>
#include <float.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

/* Keep the same compiler flags as smoke.c, including MSVC's default C mode. */
#ifdef _MSC_VER
#define SNF_JOIN_IMPL(a, b) a##b
#define SNF_JOIN(a, b) SNF_JOIN_IMPL(a, b)
#define SNF_STATIC_ASSERT(condition, message) \
    typedef char SNF_JOIN(snf_static_assert_, __LINE__)[(condition) ? 1 : -1]
#define SNF_ALIGNOF(type) __alignof(type)
#else
#define SNF_STATIC_ASSERT(condition, message) _Static_assert(condition, message)
#define SNF_ALIGNOF(type) _Alignof(type)
#endif

SNF_STATIC_ASSERT(sizeof(SnfStreamFrame) == 32, "legacy frame ABI");
SNF_STATIC_ASSERT(sizeof(SnfFrameQualityV1) == 56, "quality ABI");
SNF_STATIC_ASSERT(sizeof(SnfDiagnosticSnapshotV1) == 104, "diagnostic ABI");
SNF_STATIC_ASSERT(SNF_ALIGNOF(SnfStreamFrame) == 8, "frame alignment");
SNF_STATIC_ASSERT(SNF_ALIGNOF(SnfFrameQualityV1) == 8, "quality alignment");
SNF_STATIC_ASSERT(SNF_ALIGNOF(SnfDiagnosticSnapshotV1) == 8, "snapshot alignment");
SNF_STATIC_ASSERT(offsetof(SnfStreamFrame, n) == 8, "legacy n offset");
SNF_STATIC_ASSERT(offsetof(SnfStreamFrame, flags) == 24, "legacy flags offset");
SNF_STATIC_ASSERT(offsetof(SnfFrameQualityV1, t_frame_index) == 8, "quality index offset");
SNF_STATIC_ASSERT(offsetof(SnfFrameQualityV1, reason_mask) == 52, "quality tail offset");
SNF_STATIC_ASSERT(offsetof(SnfDiagnosticSnapshotV1, session_id) == 40, "session offset");
SNF_STATIC_ASSERT(offsetof(SnfDiagnosticSnapshotV1, covered_through_internal) == 96, "snapshot tail");
SNF_STATIC_ASSERT(SNF_STREAM_FLAG_CLAMPED_120DB == 1, "legacy clamp flag");
SNF_STATIC_ASSERT(SNF_STREAM_FLAG_NONFINITE_INPUT == 2, "legacy nonfinite flag");
SNF_STATIC_ASSERT(SNF_STREAM_FLAG_WARMUP == 4, "legacy warmup flag");

static SnfDiagnosticSnapshotV1 peek(SnfStream *stream) {
    SnfDiagnosticSnapshotV1 snapshot;
    memset(&snapshot, 0xa5, sizeof(snapshot));
    assert(snf_stream_diagnostics_v1(stream, &snapshot, 1, sizeof(snapshot)) == 0);
    assert(snapshot.version == 1);
    assert(snapshot.struct_size == sizeof(snapshot));
    assert(snapshot.reserved == 0);
    return snapshot;
}

#define SHARP_LEN 48000
#define SHARP_CHUNK 480
#define SHARP_FRAMES 500 /* snf_zwtv_out_frames(SHARP_LEN) */
#define SHARP_CAP 32

static void check_sharpness(double n, double s) {
    assert(isfinite(s) && s >= 0.0);
    if (n >= 0.1) {
        assert(s > 0.0);
    } else {
        assert(s == 0.0);
    }
}

/* DIN 45692 sharpness through the stream and batch C ABI: rejected calls
 * write nothing, the frames and quality records equal those of
 * snf_stream_push_with_quality_v1, and the stream values equal the batch. */
static void sharpness_smoke(void) {
    static double sig[SHARP_LEN];
    static double s_stream[SHARP_FRAMES], s_batch[SHARP_FRAMES];
    static SnfStreamFrame frames[SHARP_CAP], frames_q[SHARP_CAP], saved_frames[SHARP_CAP];
    static SnfFrameQualityV1 quality[SHARP_CAP], quality_q[SHARP_CAP], saved_quality[SHARP_CAP];
    static double sharp[SHARP_CAP], saved_sharp[SHARP_CAP];
    SnfStream *stream = snf_stream_new(SNF_FIELD_FREE);
    SnfStream *legacy = snf_stream_new(SNF_FIELD_FREE);
    size_t cap = snf_stream_max_frames(SHARP_CHUNK), offset, written, written_q, total = 0, i;
    assert(stream != NULL && legacy != NULL && cap <= SHARP_CAP);
    assert(snf_zwtv_out_frames(SHARP_LEN) == SHARP_FRAMES);
    for (i = 0; i < SHARP_LEN; ++i) sig[i] = (double)(i % 480) / 480.0 * 0.02 - 0.01;

    memset(frames, 0xa5, sizeof(frames));
    memset(quality, 0x5a, sizeof(quality));
    memset(sharp, 0x7f, sizeof(sharp));
    memcpy(saved_frames, frames, sizeof(frames));
    memcpy(saved_quality, quality, sizeof(quality));
    memcpy(saved_sharp, sharp, sizeof(sharp));
    written = 99;
    assert(snf_stream_push_with_sharpness_din_v1(stream, sig, SHARP_CHUNK, frames, cap,
        quality, cap, 1, sizeof(*quality), sharp, 0, &written) == SNF_ERR_INTERNAL);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);
    assert(memcmp(sharp, saved_sharp, sizeof(sharp)) == 0);
    written = 99;
    assert(snf_stream_push_with_sharpness_din_v1(stream, sig, SHARP_CHUNK, frames, cap,
        quality, cap, 1, sizeof(*quality), NULL, cap, &written) == SNF_ERR_NULL_POINTER);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);
    assert(memcmp(sharp, saved_sharp, sizeof(sharp)) == 0);
    written = 99;
    assert(snf_stream_push_with_sharpness_din_v1(stream, sig, SHARP_CHUNK, frames, cap,
        quality, cap, 2, sizeof(*quality), sharp, cap, &written) == SNF_ERR_UNSUPPORTED_VERSION);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);
    assert(memcmp(sharp, saved_sharp, sizeof(sharp)) == 0);

    for (offset = 0; offset < SHARP_LEN; offset += SHARP_CHUNK) {
        assert(snf_stream_push_with_sharpness_din_v1(stream, sig + offset, SHARP_CHUNK,
            frames, cap, quality, cap, 1, sizeof(*quality), sharp, cap, &written) == SNF_OK);
        assert(snf_stream_push_with_quality_v1(legacy, sig + offset, SHARP_CHUNK,
            frames_q, cap, quality_q, cap, 1, sizeof(*quality_q), &written_q) == SNF_OK);
        assert(written == written_q && total + written <= SHARP_FRAMES);
        assert(memcmp(frames, frames_q, written * sizeof(*frames)) == 0);
        assert(memcmp(quality, quality_q, written * sizeof(*quality)) == 0);
        for (i = 0; i < written; ++i) {
            check_sharpness(frames[i].n, sharp[i]);
            s_stream[total + i] = sharp[i];
        }
        total += written;
    }
    assert(snf_stream_flush_with_sharpness_din_v1(stream, frames, cap, quality, cap,
        1, sizeof(*quality), sharp, cap, &written) == SNF_OK);
    assert(snf_stream_flush_with_quality_v1(legacy, frames_q, cap, quality_q, cap,
        1, sizeof(*quality_q), &written_q) == SNF_OK);
    assert(written == written_q && total + written <= SHARP_FRAMES);
    assert(memcmp(frames, frames_q, written * sizeof(*frames)) == 0);
    assert(memcmp(quality, quality_q, written * sizeof(*quality)) == 0);
    for (i = 0; i < written; ++i) {
        check_sharpness(frames[i].n, sharp[i]);
        s_stream[total + i] = sharp[i];
    }
    total += written;
    assert(total == SHARP_FRAMES);

    memcpy(frames, saved_frames, sizeof(frames));
    memcpy(quality, saved_quality, sizeof(quality));
    memcpy(sharp, saved_sharp, sizeof(sharp));
    written = 99;
    assert(snf_stream_flush_with_sharpness_din_v1(stream, frames, cap, quality, cap,
        1, sizeof(*quality), sharp, cap, &written) == SNF_OK);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);
    assert(memcmp(sharp, saved_sharp, sizeof(sharp)) == 0);

    assert(snf_sharpness_din_tv(sig, SHARP_LEN, 48000.0, SNF_FIELD_FREE, s_batch) == SNF_OK);
    assert(memcmp(s_stream, s_batch, sizeof(s_batch)) == 0);
    snf_stream_free(stream);
    snf_stream_free(legacy);
    puts("PASS native C ABI sharpness: stream, batch parity, atomic rejection");
}

int main(void) {
    SnfStream *stream = snf_stream_new(SNF_FIELD_FREE);
    SnfStreamFrame frames[32], saved_frames[32];
    SnfFrameQualityV1 quality[32], saved_quality[32];
    SnfDiagnosticSnapshotV1 before, after, previous;
    double signal[480];
    size_t cap = snf_stream_max_frames(480), written = 99, i;
    int saw_fallback = 0;
    assert(stream != NULL && cap <= 32);
    for (i = 0; i < 480; ++i) signal[i] = ((double)(i % 31) - 15.0) * 1e-4;

    before = peek(stream);
    memset(frames, 0xa5, sizeof(frames));
    memset(quality, 0x5a, sizeof(quality));
    memcpy(saved_frames, frames, sizeof(frames));
    memcpy(saved_quality, quality, sizeof(quality));
    assert(snf_stream_push_with_quality_v1(stream, signal, 480, frames, cap,
        quality, 0, 1, sizeof(*quality), &written) == SNF_ERR_INTERNAL);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);
    after = peek(stream);
    assert(memcmp(&before, &after, sizeof(before)) == 0);
    assert(snf_stream_push_with_quality_v1(stream, signal, 480, frames, cap,
        quality, cap, 2, sizeof(*quality), &written) == SNF_ERR_UNSUPPORTED_VERSION);
    assert(written == 0);
    assert(memcmp(frames, saved_frames, sizeof(frames)) == 0);
    assert(memcmp(quality, saved_quality, sizeof(quality)) == 0);

    assert(snf_stream_push_with_quality_v1(stream, signal, 480, frames, cap,
        quality, cap, 1, sizeof(*quality), &written) == SNF_OK);
    assert(written > 0 && written <= cap);
    for (i = 0; i < written; ++i) {
        assert(isfinite(frames[i].n) && frames[i].n >= 0.0);
        assert(frames[i]._reserved == 0);
        assert(quality[i].version == 1 && quality[i].quality_bits == 0);
        assert(quality[i].t_frame_index == frames[i].t_frame_index);
        assert(quality[i].stage_mask == 0 && quality[i].reason_mask == 0);
    }
    before = peek(stream);
    previous = before;
    assert(snf_stream_reset_with_diagnostics_v1(stream, &previous, 1, 103)
        == SNF_ERR_UNSUPPORTED_VERSION);
    assert(memcmp(&previous, &before, sizeof(before)) == 0);
    after = peek(stream);
    assert(memcmp(&after, &before, sizeof(before)) == 0);
    assert(snf_stream_reset_with_diagnostics_v1(stream, &previous, 1, sizeof(previous)) == 0);
    assert(memcmp(&previous, &before, sizeof(before)) == 0);
    after = peek(stream);
    assert(after.session_id == before.session_id + 1);

    for (i = 0; i < 480; ++i) signal[i] = DBL_MAX;
    assert(snf_stream_push_with_quality_v1(stream, signal, 480, frames, cap,
        quality, cap, 1, sizeof(*quality), &written) == 0);
    for (i = 0; i < written; ++i) {
        assert(isfinite(frames[i].n) && isfinite(frames[i].n_phon));
        assert((frames[i].flags & SNF_STREAM_FLAG_NONFINITE_INPUT) == 0);
        if (quality[i].quality_bits & SNF_QUALITY_FAULT_FALLBACK) {
            saw_fallback = 1;
            assert(frames[i].n == 0.0 && frames[i].n_phon == 0.0);
        }
    }
    assert(saw_fallback);
    before = peek(stream);
    assert(before.status_bits & SNF_DIAGNOSTIC_HAS_INCIDENT);
    assert(before.incident_count > 0 && before.reason_mask != 0);
    after = peek(stream);
    assert(memcmp(&before, &after, sizeof(before)) == 0);
    assert(snf_stream_ack_diagnostics_v1(stream, before.sequence + 1) == SNF_ERR_STALE_SEQUENCE);
    after = peek(stream);
    assert(memcmp(&before, &after, sizeof(before)) == 0);
    assert(snf_stream_flush_with_quality_v1(stream, frames, cap, quality, cap,
        1, sizeof(*quality), &written) == 0);
    snf_stream_free(stream);
    sharpness_smoke();
    puts("PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback");
    return 0;
}
