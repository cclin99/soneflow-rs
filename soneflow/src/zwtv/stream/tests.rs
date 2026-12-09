use super::*;
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};

fn run(stream: &mut ZwtvStream, signal: &[f64]) -> Vec<StreamFrame> {
    let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
    let mut frames = Vec::new();
    for chunk in signal.chunks(480) {
        let k = stream.push(chunk, &mut out);
        frames.extend_from_slice(&out[..k]);
    }
    let k = stream.flush(&mut out);
    frames.extend_from_slice(&out[..k]);
    frames
}

#[test]
fn reset_matches_a_new_stream_on_every_backend() {
    let signal: Vec<f64> = (0..9_600)
        .map(|i| (i as f64 * 0.13).sin() * 0.05 * f64::from(i % 2400 < 1200))
        .collect();
    let backends = [false, crate::simd::use_avx2() || crate::simd::use_neon()];
    for simd in backends {
        let fresh = run(
            &mut ZwtvStream::with_backend(FieldType::Free, simd),
            &signal,
        );
        let mut reused = ZwtvStream::with_backend(FieldType::Free, simd);
        run(&mut reused, &signal[..5_000]);
        reused.reset();
        assert_eq!(run(&mut reused, &signal), fresh, "simd={simd}");
        assert_eq!(ZwtvStream::latency_samples(), 24);
    }
}

/// The product hooks and the test cursor with nothing scheduled take the
/// same paths: same frames, same quality records.
#[test]
fn product_hooks_match_an_empty_hook_schedule() {
    let mut signal: Vec<f64> = (0..9_600).map(|i| (i as f64 * 0.07).sin() * 0.2).collect();
    signal[3_001] = f64::NAN;
    let backends = [false, crate::simd::use_avx2() || crate::simd::use_neon()];
    let cap = ZwtvStream::max_frames_for_chunk(480);
    for simd in backends {
        let mut product = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut hooked = ZwtvStream::with_backend(FieldType::Free, simd);
        for chunk in signal.chunks(480) {
            let (mut out_a, mut out_b) = (
                vec![StreamFrame::default(); cap],
                vec![StreamFrame::default(); cap],
            );
            let (mut q_a, mut q_b) = (
                vec![FrameQualityV1::default(); cap],
                vec![FrameQualityV1::default(); cap],
            );
            let k_a = product.push_impl(chunk, &mut out_a, Some(&mut q_a), NoPushHooks);
            let cursor = stream_hooks::HookCursor::for_call(chunk.len());
            let k_b = hooked.push_impl(chunk, &mut out_b, Some(&mut q_b), cursor);
            assert_eq!(k_a, k_b, "simd={simd}");
            assert_eq!(&out_a[..k_a], &out_b[..k_b], "simd={simd}");
            assert_eq!(&q_a[..k_a], &q_b[..k_b], "simd={simd}");
        }
    }
}

/// A signal with sound and silence for the backend counter tests (E1.5).
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
fn backend_counter_signal() -> Vec<f64> {
    (0..9_600)
        .map(|i| (i as f64 * 0.13).sin() * 0.05 * f64::from(i % 2400 < 1200))
        .collect()
}

/// E1.5: a stream from the public constructor, which picks the backend from
/// `crate::simd::use_*`, runs its fast-path blocks on the SIMD backend. No
/// `--lib` test calls `set_force_scalar`, so the automatic choice here is the
/// CPU's SIMD backend.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn automatic_stream_backend_runs_simd_fast_blocks() {
    use crate::numeric_guard::test_env::require_simd_or_skip;
    if !require_simd_or_skip("automatic_stream_backend_runs_simd_fast_blocks") {
        return;
    }
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    test_stream_hooks::reset();
    test_stream_hooks::reset_backend();
    run(
        &mut ZwtvStream::new(FieldType::Free),
        &backend_counter_signal(),
    );
    assert!(test_stream_hooks::snapshot().spec_blocks > 0);
    assert!(
        test_stream_hooks::simd_fast_blocks() > 0,
        "the automatic stream backend ran no SIMD fast-path block"
    );
}

/// E1.5, reverse check: the scalar backend, the one `ZwtvStream::new` picks
/// when `crate::simd::use_*` is false (`set_force_scalar(true)`, proven by
/// the `simd_dispatch` and `stream_scalar` integration tests), runs fast-path
/// blocks but no SIMD block.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn scalar_stream_backend_runs_no_simd_fast_block() {
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    test_stream_hooks::reset();
    test_stream_hooks::reset_backend();
    run(
        &mut ZwtvStream::with_backend(FieldType::Free, false),
        &backend_counter_signal(),
    );
    assert!(test_stream_hooks::snapshot().spec_blocks > 0);
    assert_eq!(test_stream_hooks::simd_fast_blocks(), 0);
}

#[test]
fn order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch() {
    assert_eq!(std::mem::size_of::<SpecEmission>(), 240);
    assert_eq!(std::mem::align_of::<SpecEmission>(), 8);

    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    let sig_norm: Vec<f64> = (0..1000)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let mut sig_fault = sig_norm.clone();
    sig_fault[500] = f64::MAX;

    for &simd in backends {
        FpEnv::DEFAULT.set();
        let mut s = ZwtvStream::with_backend(FieldType::Free, simd);
        let (k_ptr0, k_align) = s.tol.kernel_ptr_and_align();
        let (s_ptr0, s_align) = s.tol.shadow_ptr_and_align();
        // The SIMD state vectors: 32-byte AVX2 vectors on x86_64, 16-byte
        // NEON vectors on aarch64.
        let simd_align = if cfg!(target_arch = "aarch64") {
            16
        } else {
            32
        };
        let expected_align = if simd { simd_align } else { 8 };
        assert_eq!(k_align, expected_align, "simd={simd}");
        assert_eq!(s_align, expected_align, "simd={simd}");
        assert_eq!(k_ptr0 % expected_align, 0, "kernel misaligned simd={simd}");
        assert_eq!(s_ptr0 % expected_align, 0, "shadow misaligned simd={simd}");
        assert_ne!(k_ptr0, s_ptr0, "kernel and shadow must not alias");

        let coeffs0 = s.tol.kernel_coeff_bits();
        assert_eq!(s.tol.shadow_coeff_bits(), coeffs0);
        assert_eq!(s.tol.kernel_numeric_bits(), [0u64; 252]);
        assert_eq!(s.tol.shadow_numeric_bits(), [0u64; 252]);

        // 1. Normal 1000-sample push -> 3 blocks (480 + 480 + 40), 3 swaps, 0 cold replays
        let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(1000)];
        let mut qual = vec![FrameQualityV1::default(); out.len()];
        test_stream_hooks::reset();
        let w = s.push_with_quality(&sig_norm, &mut out, &mut qual).unwrap();
        assert!(w > 0);
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.spec_blocks, 3, "simd={simd}");
        assert_eq!(c.swaps, 3, "simd={simd}");
        assert_eq!(c.cold_replays, 0, "simd={simd}");
        assert_eq!(c.env_fallbacks, 0, "simd={simd}");
        // Odd number of swaps (3) swaps the two Box addresses without allocating
        let (k_ptr1, _) = s.tol.kernel_ptr_and_align();
        let (s_ptr1, _) = s.tol.shadow_ptr_and_align();
        assert_eq!(k_ptr1, s_ptr0);
        assert_eq!(s_ptr1, k_ptr0);
        assert_eq!(s.tol.kernel_coeff_bits(), coeffs0);
        assert_eq!(s.tol.shadow_coeff_bits(), coeffs0);

        // 2. Reset zeros BOTH kernel and shadow without changing coeffs or allocating
        s.reset();
        assert_eq!(s.tol.kernel_numeric_bits(), [0u64; 252]);
        assert_eq!(s.tol.shadow_numeric_bits(), [0u64; 252]);
        assert_eq!(s.tol.kernel_coeff_bits(), coeffs0);
        assert_eq!(s.tol.shadow_coeff_bits(), coeffs0);

        // 3. TOL fault in middle block (sample 500 -> block [480, 960)) triggers 1 cold replay (no swap on block 1)
        let (k_before, _) = s.tol.kernel_ptr_and_align();
        let (s_before, _) = s.tol.shadow_ptr_and_align();
        test_stream_hooks::reset();
        let _ = s
            .push_with_quality(&sig_fault, &mut out, &mut qual)
            .unwrap();
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.spec_blocks, 3, "simd={simd}");
        assert_eq!(c.swaps, 2, "block 0 and block 2 swap; block 1 cold-replays");
        assert_eq!(c.cold_replays, 1, "block 1 cold-replays");
        // Even number of swaps (2) returns handles to original pointers
        assert_eq!(s.tol.kernel_ptr_and_align().0, k_before);
        assert_eq!(s.tol.shadow_ptr_and_align().0, s_before);
        assert_eq!(s.tol.kernel_coeff_bits(), coeffs0);
        assert_eq!(s.tol.shadow_coeff_bits(), coeffs0);
        assert_eq!(s.diagnostics().incident_count, 1);

        // 4. Non-RN creation -> legacy push runs entire call on R fallback (0 spec_blocks)
        FpEnv::DEFAULT.rounding(Rounding::TowardZero).set();
        let mut s_nonrn = ZwtvStream::with_backend(FieldType::Free, simd);
        FpEnv::DEFAULT.set();
        test_stream_hooks::reset();
        let _ = s_nonrn.push(&sig_norm[..480], &mut out);
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.env_fallbacks, 1, "non-RN creation must fall back to R");
        assert_eq!(c.spec_blocks, 0);
        assert_eq!(c.swaps, 0);

        // 5. Caller non-RN (RZ) or unmasked exception (0x1b80) -> legacy push falls back to R
        FpEnv::DEFAULT.set();
        let mut s_env = ZwtvStream::with_backend(FieldType::Free, simd);
        let bad_envs = [
            Some(FpEnv::DEFAULT.rounding(Rounding::TowardZero)),
            Some(FpEnv::DEFAULT.rounding(Rounding::Down)),
            Some(FpEnv::DEFAULT.rounding(Rounding::Up)),
            FpEnv::DEFAULT.trap_enabled(),
        ];
        for bad_csr in bad_envs.into_iter().flatten() {
            test_stream_hooks::reset();
            bad_csr.set();
            let _ = s_env.push(&sig_norm[..120], &mut out);
            let after = FpEnv::read();
            FpEnv::DEFAULT.set();
            assert_eq!(after, bad_csr, "DenormalGuard must restore caller MXCSR");
            let c = test_stream_hooks::snapshot();
            assert_eq!(c.env_fallbacks, 1, "bad_csr={bad_csr:#06x}");
            assert_eq!(c.spec_blocks, 0, "bad_csr={bad_csr:#06x}");
        }

        // 6. Empty push: 0 spec_blocks, 0 env_fallbacks, 0 swaps
        test_stream_hooks::reset();
        assert_eq!(s_env.push_with_quality(&[], &mut out, &mut qual), Ok(0));
        assert_eq!(
            test_stream_hooks::snapshot(),
            test_stream_hooks::StreamTolCounts::default()
        );
    }
}

#[test]
fn order4_downstream_restart_flush_and_due_ab() {
    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    let core_free: Vec<f64> = (0..400)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 4000.0 / 48000.0).sin() * 4e149)
        .collect();
    let core_diff: Vec<f64> = (0..400)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 6300.0 / 48000.0).sin() * 4e149)
        .collect();
    let mut core_nf = core_free.clone();
    core_nf[167] = f64::NAN;
    core_nf[168] = f64::INFINITY;
    core_nf[169] = f64::NEG_INFINITY;

    let run_chunks = |simd: bool, field: FieldType, sig: &[f64], chunks: &[usize]| {
        FpEnv::DEFAULT.set();
        let mut s = ZwtvStream::with_backend(field, simd);
        let mut frames = Vec::new();
        let mut quals = Vec::new();
        let mut pos = 0;
        for &clen in chunks {
            let end = (pos + clen).min(sig.len());
            let part = &sig[pos..end];
            let cap = ZwtvStream::max_frames_for_chunk(part.len());
            let mut out = vec![StreamFrame::default(); cap];
            let mut q = vec![FrameQualityV1::default(); cap];
            let w = s.push_with_quality(part, &mut out, &mut q).unwrap();
            frames.extend_from_slice(&out[..w]);
            quals.extend_from_slice(&q[..w]);
            pos = end;
        }
        let tol_before_flush = s.tol.kernel_numeric_bits();
        let shadow_before_flush = s.tol.shadow_numeric_bits();
        let phase_before_flush = s.tol.sample_phase;
        let consumed_before_flush = s.consumed_samples;
        let mut fout = [StreamFrame::default(); 2];
        let mut fq = [FrameQualityV1::default(); 2];
        let fw = s.flush_with_quality(&mut fout, &mut fq).unwrap();
        frames.extend_from_slice(&fout[..fw]);
        quals.extend_from_slice(&fq[..fw]);
        (
            frames,
            quals,
            s.diagnostics(),
            s.residual_flags(),
            tol_before_flush,
            shadow_before_flush,
            phase_before_flush,
            consumed_before_flush,
        )
    };

    for &simd in backends {
        // 1. All six downstream Core NonFinite cases (plus guaranteed-finite-suffix
        // first/diffuse/interleaved shapes that stay below TOL overflow through block end so
        // they exercise the speculative downstream restart path directly) must match
        // 1-sample chunking bit-for-bit.
        #[allow(clippy::type_complexity)]
        let cases: Vec<(&str, FieldType, &[f64], Vec<usize>, bool)> = vec![
            (
                "pos_first",
                FieldType::Free,
                &core_free[..168 + 49],
                vec![168, 49],
                false,
            ),
            (
                "pos_first_restart",
                FieldType::Free,
                &core_free[..168 + 25],
                vec![168, 25],
                true,
            ),
            (
                "pos_mid",
                FieldType::Free,
                &core_free[..144 + 49],
                vec![144, 49],
                true,
            ),
            (
                "pos_last",
                FieldType::Free,
                &core_free[..120 + 49],
                vec![120, 49],
                true,
            ),
            (
                "last_tail",
                FieldType::Free,
                &core_free[..120 + 60],
                vec![120, 60],
                true,
            ),
            (
                "diffuse",
                FieldType::Diffuse,
                &core_diff[..],
                vec![400],
                false,
            ),
            (
                "diffuse_restart",
                FieldType::Diffuse,
                &core_diff[..144 + 49],
                vec![144, 49],
                true,
            ),
            (
                "interleaved_nonfinite",
                FieldType::Free,
                &core_nf[..],
                vec![400],
                false,
            ),
            (
                "interleaved_nonfinite_restart",
                FieldType::Free,
                &core_nf[..144 + 49],
                vec![144, 49],
                true,
            ),
        ];
        for (tag, field, sig, chunks, must_restart_spec) in cases {
            let single_chunks = vec![1usize; sig.len()];
            let ref1 = run_chunks(simd, field, sig, &single_chunks);
            test_stream_hooks::reset();
            let cand = run_chunks(simd, field, sig, &chunks);
            let cnt = test_stream_hooks::snapshot();
            if must_restart_spec {
                assert!(
                    cnt.downstream_restarts > 0,
                    "expected speculative downstream_restarts > 0 on {tag} simd={simd}, got {cnt:?}"
                );
            } else {
                assert!(
                    cnt.downstream_restarts > 0 || cnt.cold_replays > 0,
                    "expected downstream restart or cold replay on {tag} simd={simd}, got {cnt:?}"
                );
            }
            assert_eq!(cand.0, ref1.0, "frames mismatch on {tag} simd={simd}");
            assert_eq!(cand.1, ref1.1, "quality mismatch on {tag} simd={simd}");
            assert_eq!(cand.2, ref1.2, "diagnostics mismatch on {tag} simd={simd}");
            assert_eq!(cand.3, ref1.3, "residual mismatch on {tag} simd={simd}");
            assert_eq!(
                cand.4, ref1.4,
                "tol kernel bits mismatch on {tag} simd={simd}"
            );
            assert_eq!(cand.6, ref1.6, "phase mismatch on {tag} simd={simd}");
            assert_eq!(cand.7, ref1.7, "consumed mismatch on {tag} simd={simd}");
            if tag == "pos_last" {
                // Fault occurred on the very last sample (168): BOTH kernel and shadow must be all-zero
                assert_eq!(
                    cand.4, [0u64; 252],
                    "pos_last kernel not zeroed simd={simd}"
                );
                assert_eq!(
                    cand.5, [0u64; 252],
                    "pos_last shadow not zeroed simd={simd}"
                );
                assert_eq!(cand.6, 1, "pos_last phase must be 1 simd={simd}");
            }
            if tag == "last_tail" {
                // 11 tail samples [169, 180) advance from zeroed TOL -> non-zero kernel at call return
                assert_ne!(
                    cand.4, [0u64; 252],
                    "last_tail must advance tail after reset"
                );
            }
        }

        // 2. Due rules a & b (public call entry + cold replay end)
        FpEnv::DEFAULT.set();
        let mut s = ZwtvStream::with_backend(FieldType::Free, simd);
        let sig_1000: Vec<f64> = (0..1000)
            .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
            .collect();
        let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(1000)];
        let mut q = vec![FrameQualityV1::default(); out.len()];

        // 3 clean blocks -> rule a checks TOL ONCE at block 0, skips blocks 1 and 2
        test_stream_hooks::reset();
        s.push_with_quality(&sig_1000, &mut out, &mut q).unwrap();
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.spec_blocks, 3, "simd={simd}");
        assert_eq!(c.entry_due_passed, 1, "rule a: only block 0 checks due.tol");
        assert_eq!(c.entry_due_replays, 0);

        // Second public call -> rule a re-arms due.tol
        test_stream_hooks::reset();
        s.push_with_quality(&sig_1000[..480], &mut out, &mut q)
            .unwrap();
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.entry_due_passed, 1, "rule a re-armed on next public call");

        // Cold replay in block 1 -> rule b re-arms due.tol for block 2 (2 entry checks total: block 0 + block 2)
        s.reset();
        let mut sig_mid_fault = sig_1000.clone();
        sig_mid_fault[500] = f64::MAX;
        test_stream_hooks::reset();
        s.push_with_quality(&sig_mid_fault, &mut out, &mut q)
            .unwrap();
        let c = test_stream_hooks::snapshot();
        assert_eq!(c.cold_replays, 1, "simd={simd}");
        assert_eq!(
            c.entry_due_passed, 2,
            "rule a (block 0) + rule b after cold replay (block 2)"
        );

        // Poisoned TOL injected before multi-block push: block 0 triggers entry_due_replays (rule a)
        // without speculating, then rule b re-arms due.tol for block 1 (entry_due_passed == 1).
        s.reset();
        match &mut s.tol.kernel {
            TolKernel::Scalar(st) => st[0].inject_nan_for_test(),
            #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
            TolKernel::Simd(gr) => gr[0].inject_nan_for_test(),
        }
        test_stream_hooks::reset();
        s.push_with_quality(&sig_1000, &mut out, &mut q).unwrap();
        let c = test_stream_hooks::snapshot();
        assert_eq!(
            c.entry_due_replays, 1,
            "block 0 routed directly to R on due.tol failure"
        );
        assert_eq!(
            c.entry_due_passed, 1,
            "rule b re-arms due.tol for block 1 (block 2 skips)"
        );
        assert_eq!(c.spec_blocks, 2, "blocks 1 and 2 speculate");
        assert_eq!(s.diagnostics().incident_count, 1);

        // 3. Flush stays R checked across all 4 rounding modes & non-RN creation; already-flushed early return
        // does NOT run TOL validation even when TOL is poisoned; quality rejection precedence is preserved.
        for rm_csr in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.rounding(Rounding::Down),
            FpEnv::DEFAULT.rounding(Rounding::Up),
            FpEnv::DEFAULT.rounding(Rounding::TowardZero),
        ] {
            rm_csr.set();
            let mut sf = ZwtvStream::with_backend(FieldType::Free, simd);
            let mut fout = [StreamFrame::default(); 4];
            let mut fq = [FrameQualityV1::default(); 4];
            let _ = sf.push(&sig_1000[..48], &mut fout);
            if rm_csr != FpEnv::DEFAULT {
                // quality flush rejects OutputCapacity -> QualityCapacity -> UnsupportedRoundingMode { creation: true }
                assert_eq!(
                    sf.flush_with_quality(&mut [], &mut fq),
                    Err(StreamUsageError::OutputCapacity)
                );
                assert_eq!(
                    sf.flush_with_quality(&mut fout, &mut []),
                    Err(StreamUsageError::QualityCapacity)
                );
                assert_eq!(
                    sf.flush_with_quality(&mut fout, &mut fq),
                    Err(StreamUsageError::UnsupportedRoundingMode { creation: true })
                );
            }
            test_stream_hooks::reset();
            rm_csr.set();
            let fw = sf.flush(&mut fout);
            let after = FpEnv::read();
            assert_eq!(after, rm_csr, "flush must restore caller MXCSR");
            assert_eq!(
                test_stream_hooks::snapshot(),
                test_stream_hooks::StreamTolCounts::default(),
                "flush must not enter speculative TOL path"
            );
            assert!(fw <= 1);
            // Second flush after already-flushed returns 0 without new incident even when TOL is poisoned!
            let inc_before = sf.diagnostics().incident_count;
            match &mut sf.tol.kernel {
                TolKernel::Scalar(st) => st[0].inject_nan_for_test(),
                #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
                TolKernel::Simd(gr) => gr[0].inject_nan_for_test(),
            }
            let fw2 = sf.flush(&mut fout);
            assert_eq!(fw2, 0);
            assert_eq!(sf.diagnostics().incident_count, inc_before);
            if rm_csr == FpEnv::DEFAULT {
                assert_eq!(sf.flush_with_quality(&mut fout, &mut fq), Ok(0));
                assert_eq!(sf.diagnostics().incident_count, inc_before);
            }
        }
        FpEnv::DEFAULT.set();
    }
}

#[test]
fn ac2_d1_catches_post_last_emission_tol_fault() {
    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    for &simd in backends {
        FpEnv::DEFAULT.set();
        // 1. len=24, overflow at sample 23 (after last emission at sample 0)
        let mut s1 = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut sig1 = vec![0.01f64; 24];
        sig1[23] = f64::MAX;
        let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(504)];
        let mut q = vec![FrameQualityV1::default(); out.len()];
        s1.push_with_quality(&sig1, &mut out, &mut q).unwrap();
        let d1 = s1.diagnostics();
        assert_eq!(d1.incident_count, 1, "simd={simd}");
        assert_eq!(d1.first_stage, 1, "simd={simd}");
        assert_eq!(d1.first_detection_sample, 23, "simd={simd}");

        // 2. len=504 (2 blocks [0,480) + [480,504)), overflow at sample 479
        let mut s2 = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut sig2 = vec![0.01f64; 504];
        sig2[479] = f64::MAX;
        s2.push_with_quality(&sig2, &mut out, &mut q).unwrap();
        let d2 = s2.diagnostics();
        assert_eq!(d2.incident_count, 1, "simd={simd}");
        assert_eq!(d2.first_stage, 1, "simd={simd}");
        assert_eq!(d2.first_detection_sample, 479, "simd={simd}");

        // 3. No-emission block starting at phase=1: push(1) + push(10 with fault at sample 6)
        let mut s3 = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut sig3 = [0.01f64; 11];
        sig3[6] = f64::MAX;
        s3.push_with_quality(&sig3[..1], &mut out, &mut q).unwrap();
        s3.push_with_quality(&sig3[1..], &mut out, &mut q).unwrap();
        let d3 = s3.diagnostics();
        assert_eq!(d3.incident_count, 1, "simd={simd}");
        assert_eq!(d3.first_stage, 1, "simd={simd}");
        assert_eq!(d3.first_detection_sample, 6, "simd={simd}");
    }
}

#[test]
fn ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame() {
    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    let core_free: Vec<f64> = (0..169)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 4000.0 / 48000.0).sin() * 4e149)
        .collect();
    let core_diff: Vec<f64> = (0..169)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 6300.0 / 48000.0).sin() * 4e149)
        .collect();

    for &simd in backends {
        for (field, base) in [
            (FieldType::Free, &core_free),
            (FieldType::Diffuse, &core_diff),
        ] {
            FpEnv::DEFAULT.set();
            let mut sig = vec![0.01f64; 260];
            sig[..169].copy_from_slice(base);
            sig[250] = f64::NAN;
            let mut s = ZwtvStream::with_backend(field, simd);
            let cap = ZwtvStream::max_frames_for_chunk(260);
            let mut out = vec![StreamFrame::default(); cap];
            let mut q = vec![FrameQualityV1::default(); cap];
            let w = s.push_with_quality(&sig, &mut out, &mut q).unwrap();
            assert_eq!(
                w, 3,
                "expected 3 public frames (0, 1, 2) for {field:?} simd={simd}"
            );
            // Frame 2 is emitted at sample 216, strictly BEFORE the NaN at sample 250!
            assert!(
                !out[2].flags.contains(FrameFlags::NONFINITE_INPUT),
                "trailing NaN at 250 leaked onto frame 2 (sample 216): {:?}",
                out[2].flags
            );
            // NaN at sample 250 must remain pending in residual_flags() until the next frame.
            assert!(s.residual_flags().contains(FrameFlags::NONFINITE_INPUT));
        }
    }
}

#[test]
fn order5_stream_hooks_and_due_rule_c() {
    use stream_hooks::{DueSnapshot, StreamHookEvent};

    let _restore = FpEnv::guard();
    let backends = fast_path_backends();
    let calm: Vec<f64> = (0..120)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();

    for &simd in backends {
        FpEnv::DEFAULT.set();
        let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(240)];
        let mut q = vec![FrameQualityV1::default(); out.len()];

        // 1. Due rule c sets ONLY the written stage's due flag after block 0 clears all four.
        //    Block 0 = [0, 25) has emissions at 0 and 24 -> clears tol, held, nl, tw!
        //    Hook at s=25 writes NL only -> due must be {tol: false, held: false, nl: true, tw: false}.
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 0,
            sample: 25,
            stage: 3,
            band: 0,
            field: 0,
            raw_u64: 0x7ff8_0000_1111_2222,
        }]);
        stream_hooks::begin_due_log();
        let mut s = ZwtvStream::with_backend(FieldType::Free, simd);
        s.push_with_quality(&calm[..40], &mut out, &mut q).unwrap();
        let dlog = stream_hooks::take_due_log();
        assert_eq!(
            dlog,
            vec![(
                0,
                25,
                DueSnapshot {
                    tol: false,
                    held: false,
                    nl: true,
                    tw: false,
                }
            )],
            "rule c must set ONLY nl due flag (simd={simd})"
        );
        // No emission in [25, 40) -> NL must NOT have faulted early!
        assert_eq!(
            s.diagnostics().incident_count,
            0,
            "NL hook must not validate before next emission (simd={simd})"
        );
        s.flush_with_quality(&mut out, &mut q).unwrap();
        assert_eq!(s.diagnostics().incident_count, 1);
        assert_eq!(s.diagnostics().first_stage, 3);
        stream_hooks::clear_schedule();

        // 2. TOL hook at s=25 sets ONLY tol due flag; negative min subnormal sm is caught at s=25!
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 0,
            sample: 25,
            stage: 1,
            band: 13,
            field: 7,
            raw_u64: 0x8000_0000_0000_0001,
        }]);
        stream_hooks::begin_due_log();
        let mut s2 = ZwtvStream::with_backend(FieldType::Free, simd);
        s2.push_with_quality(&calm[..72], &mut out, &mut q).unwrap();
        assert_eq!(
            stream_hooks::take_due_log(),
            vec![(
                0,
                25,
                DueSnapshot {
                    tol: true,
                    held: false,
                    nl: false,
                    tw: false,
                }
            )]
        );
        assert_eq!(s2.diagnostics().incident_count, 1);
        assert_eq!(s2.diagnostics().first_stage, 1);
        assert_eq!(s2.diagnostics().first_band, 13);
        assert_eq!(s2.diagnostics().first_detection_sample, 25);
        stream_hooks::clear_schedule();

        // 3. No-emission block [1, 10) after Call 0 [0, 1): due.{held,nl,tw} stay true!
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 1,
            sample: 5,
            stage: 1,
            band: 0,
            field: 0,
            raw_u64: 0.25_f64.to_bits(),
        }]);
        stream_hooks::begin_due_log();
        let mut s3 = ZwtvStream::with_backend(FieldType::Free, simd);
        s3.push_with_quality(&calm[..1], &mut out, &mut q).unwrap();
        s3.push_with_quality(&calm[1..10], &mut out, &mut q)
            .unwrap();
        // In Call 1 [1, 6), zero emissions occurred -> held/nl/tw remain true at s=5!
        assert_eq!(
            stream_hooks::take_due_log(),
            vec![(
                1,
                5,
                DueSnapshot {
                    tol: true,
                    held: true,
                    nl: true,
                    tw: true,
                }
            )]
        );
        stream_hooks::clear_schedule();

        // 4. Usage-rejected call MUST NOT execute hooks!
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 0,
            sample: 0,
            stage: 1,
            band: 0,
            field: 0,
            raw_u64: 0x7ff8_0000_0000_0001,
        }]);
        let mut s4 = ZwtvStream::with_backend(FieldType::Free, simd);
        let err = s4.push_with_quality(&calm[..24], &mut [], &mut q);
        assert_eq!(err, Err(StreamUsageError::OutputCapacity));
        assert_eq!(
            stream_hooks::executed_writes(),
            0,
            "usage-rejected call must execute 0 hooks"
        );
        assert_eq!(s4.tol.kernel_numeric_bits(), [0u64; 252]);
        stream_hooks::clear_schedule();

        // 5. Invalid coordinate s = N MUST be rejected (not clamped to N - 1)!
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 0,
            sample: 24,
            stage: 1,
            band: 0,
            field: 0,
            raw_u64: 0x7ff8_0000_0000_0001,
        }]);
        let caught = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut s5 = ZwtvStream::with_backend(FieldType::Free, simd);
            let mut o5 = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(24)];
            let mut q5 = vec![FrameQualityV1::default(); o5.len()];
            let _ = s5.push_with_quality(&calm[..24], &mut o5, &mut q5);
        }));
        stream_hooks::clear_schedule();
        assert!(
            caught.is_err(),
            "s = N must panic/reject, never clamp to N-1"
        );

        // Also s = 0 on empty chunk (N = 0) MUST be rejected!
        stream_hooks::install_schedule(vec![StreamHookEvent {
            public_call_id: 0,
            sample: 0,
            stage: 1,
            band: 0,
            field: 0,
            raw_u64: 0,
        }]);
        let caught_empty = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut s6 = ZwtvStream::with_backend(FieldType::Free, simd);
            let mut o6 = vec![StreamFrame::default(); 2];
            let mut q6 = vec![FrameQualityV1::default(); 2];
            let _ = s6.push_with_quality(&[], &mut o6, &mut q6);
        }));
        stream_hooks::clear_schedule();
        assert!(caught_empty.is_err(), "s = 0 on N = 0 must panic/reject");
    }
}

#[test]
fn order6_stream_d0_dispatch_due_flush_and_levels_dedup() {
    let calm: Vec<f64> = (0..480)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let backends = fast_path_backends();
    for &simd in backends {
        let mut s = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut out = vec![StreamFrame::default(); ZwtvStream::max_frames_for_chunk(480)];
        let mut qual = vec![FrameQualityV1::default(); out.len()];
        test_stream_hooks::reset();
        let w = s.push_with_quality(&calm, &mut out, &mut qual).unwrap();
        assert!(w > 0);
        let c = test_stream_hooks::snapshot_d0();
        assert_eq!(
            c.d0_on_levels, 20,
            "RED: qualified 480-sample push must execute D0 on_levels for all 20 emissions (simd={simd})"
        );
        assert_eq!(
            c.d0_due_checks, 1,
            "RED: due check must run only once on first emission of push (simd={simd})"
        );
        assert_eq!(
            c.d0_calculate, 19,
            "RED: D0 calculate must run for 19 emissions (first emission holds slot) (simd={simd})"
        );
        assert_eq!(
            c.checked_calculate, 0,
            "RED: qualified push must not use checked calculate (simd={simd})"
        );

        // Flush MUST stay on R checked path (never D0)!
        test_stream_hooks::reset();
        let mut fout = [StreamFrame::default(); 2];
        let mut fqual = [FrameQualityV1::default(); 2];
        let _ = s.flush_with_quality(&mut fout, &mut fqual).unwrap();
        let cf = test_stream_hooks::snapshot_d0();
        assert_eq!(cf.d0_on_levels, 0, "flush must never enter D0 on_levels");
        assert_eq!(cf.d0_calculate, 0, "flush must never enter D0 calculate");
        assert_eq!(
            cf.checked_calculate, 1,
            "flush must use R checked calculate for final held slot"
        );

        // No-emission block MUST NOT check downstream stages prematurely!
        let mut s_noem = ZwtvStream::with_backend(FieldType::Free, simd);
        let mut o_ne = [StreamFrame::default(); 2];
        assert_eq!(s_noem.push(&calm[..1], &mut o_ne), 0); // phase becomes 1, held_core = Some
        s_noem.emitter.inject_numeric(3, 0, 0, f64::NAN);
        test_stream_hooks::reset();
        assert_eq!(s_noem.push(&calm[1..10], &mut o_ne), 0); // no emission in samples [1..10)
        let c_ne = test_stream_hooks::snapshot_d0();
        assert_eq!(c_ne.d0_on_levels, 0);
        assert_eq!(c_ne.d0_due_checks, 0);
        assert_eq!(s_noem.diagnostics().incident_count, 0);
        // Next push crosses sample 24 emission -> catches injected NL via D0 due fallback!
        test_stream_hooks::reset();
        let _ = s_noem.push(&calm[10..25], &mut o_ne);
        let c_hit = test_stream_hooks::snapshot_d0();
        assert_eq!(c_hit.d0_due_checks, 1);
        assert_eq!(c_hit.d0_due_fallbacks, 1);
        assert_eq!(s_noem.diagnostics().incident_count, 1);

        // Non-RN creation legacy push MUST stay on R checked path (never D0)!
        let saved_csr = FpEnv::read();
        let mut s_nonrn = {
            saved_csr.rounding(Rounding::TowardZero).set();
            let stream = ZwtvStream::with_backend(FieldType::Free, simd);
            saved_csr.set();
            stream
        };
        test_stream_hooks::reset();
        let _ = s_nonrn.push(&calm, &mut out);
        let c_nr_d0 = test_stream_hooks::snapshot_d0();
        let c_nr_tol = test_stream_hooks::snapshot();
        assert_eq!(
            c_nr_d0.d0_on_levels, 0,
            "non-RN creation must never enter D0"
        );
        assert_eq!(c_nr_d0.d0_calculate, 0);
        assert_eq!(c_nr_d0.checked_calculate, 19);
        assert_eq!(c_nr_tol.env_fallbacks, 1);

        // Unqualified caller (RZ) on RN-created stream legacy push MUST stay on R checked path!
        let mut s_unq = ZwtvStream::with_backend(FieldType::Free, simd);
        test_stream_hooks::reset();
        saved_csr.rounding(Rounding::TowardZero).set();
        let _ = s_unq.push(&calm, &mut out);
        saved_csr.set();
        let c_uq_d0 = test_stream_hooks::snapshot_d0();
        let c_uq_tol = test_stream_hooks::snapshot();
        assert_eq!(
            c_uq_d0.d0_on_levels, 0,
            "unqualified push must never enter D0"
        );
        assert_eq!(c_uq_d0.d0_calculate, 0);
        assert_eq!(c_uq_d0.checked_calculate, 19);
        assert_eq!(c_uq_tol.env_fallbacks, 1);
    }
}
