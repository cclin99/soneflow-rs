#![cfg_attr(
    target_arch = "x86_64",
    expect(
        clippy::undocumented_unsafe_blocks,
        reason = "unsafe blocks from 0.1.0 without SAFETY comments; remove once documented"
    )
)]
use super::levels::levels_with_backend;
use super::nl_unit::{CtxNlHooks, NoNlHooks};
use super::nonlinear::nl_band;
use super::nonlinear::nonlinear_with_backend;
use super::shared::StageCtx;
use super::temporal::{temporal_with, CtxTwHooks, NoTwHooks};
use super::*;
use crate::error::{NumericFaultStage as Stage, SoneflowError};
use crate::numeric_guard::test_env::{fast_path_backends, FpEnv, Rounding};
use crate::zwtv::nonlinear_decay::{nl_coeffs, NlInit};
use crate::zwtv::par::ParMode;

/// Caller MXCSR qualified, core not validated (the per-frame checks run).
const UNVALIDATED: StageCtx = StageCtx {
    qualified: true,
    validated: false,
    #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
    simd: false,
};
fn bits(x: &[f64]) -> Vec<u64> {
    x.iter().map(|v| v.to_bits()).collect()
}

/// The product hooks and the test hooks with nothing scheduled take the same
/// path in the temporal weighting stage: same output bits.
#[test]
fn product_tw_hooks_match_an_empty_hook_schedule() {
    let mut values: Vec<f64> = (0..997).map(|i| ((i * 13) % 29) as f64 * 0.5).collect();
    values[400] = -1.0; // out of range: the entry fallback reports it
    let hook_ctx = batch_hooks::StageHookContext::empty();
    let product = temporal_with(&values[..400], NoTwHooks).unwrap();
    let hooked = temporal_with(&values[..400], CtxTwHooks::new(&hook_ctx)).unwrap();
    assert_eq!(bits(&product), bits(&hooked));
    let product = temporal_with(&values, NoTwHooks).unwrap_err();
    let hooked = temporal_with(&values, CtxTwHooks::new(&hook_ctx)).unwrap_err();
    assert_eq!(format!("{product:?}"), format!("{hooked:?}"));
}

/// The product hooks and the test hooks with nothing scheduled take the same
/// path in both NL units: same output bits.
#[test]
fn product_nl_hooks_match_an_empty_hook_schedule() {
    const N: usize = 64;
    let core: Vec<f64> = (0..21 * N)
        .map(|i| ((i * 37) % 101) as f64 * 0.01)
        .collect();
    let b = nl_coeffs();
    let hook_ctx = batch_hooks::StageHookContext::empty();
    for init in [NlInit::Zero, NlInit::MosqitoTail] {
        for validated in [false, true] {
            let ctx = StageCtx {
                qualified: true,
                validated,
                #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
                simd: false,
            };
            for band in 0..21 {
                let row = &core[band * N..(band + 1) * N];
                let (mut product, mut hooked) = (vec![0.0; N], vec![0.0; N]);
                nl_band(row, &mut product, &b, init, band, ctx, NoNlHooks).unwrap();
                let hooks = CtxNlHooks::new(&hook_ctx, band, 1, false);
                nl_band(row, &mut hooked, &b, init, band, ctx, hooks).unwrap();
                assert_eq!(bits(&product), bits(&hooked), "scalar band {band}");
            }
            #[cfg(target_arch = "x86_64")]
            if crate::simd::use_avx2() {
                for band in (0..20).step_by(4) {
                    let (mut product, mut hooked) = (vec![0.0; 4 * N], vec![0.0; 4 * N]);
                    let hooks = CtxNlHooks::new(&hook_ctx, band, 4, true);
                    // SAFETY: AVX2 and FMA checked just above.
                    unsafe {
                        avx2::nonlinear(&core, &mut product, N, band, b, init, ctx, NoNlHooks)
                            .unwrap();
                        avx2::nonlinear(&core, &mut hooked, N, band, b, init, ctx, hooks).unwrap();
                    }
                    assert_eq!(bits(&product), bits(&hooked), "avx2 group {band}");
                }
            }
        }
    }
}

#[test]
fn c4_temporal_lengths_bits_and_first_error_index() {
    for len in [0, 1, 2, 17, 100] {
        let values: Vec<_> = (0..len).map(|i| (i % 7) as f64 * 0.1).collect();
        assert_eq!(
            bits(&temporal(&values).unwrap()),
            bits(&crate::zwtv::temporal_weighting::temporal_weighting(
                &values
            ))
        );
        for index in 0..len {
            let mut bad = values.clone();
            bad[index] = f64::NAN;
            assert!(
                matches!(temporal(&bad),Err(SoneflowError::InternalNumericFault {stage:Stage::TemporalWeighting,index:i,band:None,..}) if i==index)
            );
        }
    }
}

#[test]
fn slope_faults_use_internal_time_then_band() {
    let mut total = [0.0; 12];
    let mut specific = [0.0; 720];
    total[8] = f64::NAN;
    specific[240 + 7] = f64::NAN;
    assert!(matches!(
        validate_slopes(&total, &specific),
        Err(SoneflowError::InternalNumericFault {
            index: 4,
            band: Some(7),
            ..
        })
    ));
    total[4] = f64::INFINITY;
    assert!(matches!(
        validate_slopes(&total, &specific),
        Err(SoneflowError::InternalNumericFault {
            index: 4,
            band: Some(7),
            ..
        })
    ));
    total[2] = f64::INFINITY;
    assert!(matches!(
        validate_slopes(&total, &specific),
        Err(SoneflowError::InternalNumericFault {
            index: 2,
            band: None,
            ..
        })
    ));
}

#[test]
fn checked_stages_preserve_normal_backend_bits() {
    let signal: Vec<_> = (0..4800)
        .map(|i| ((i % 71) as f64 - 35.0) * 0.0001)
        .collect();
    for mode in [ParMode::Sequential, ParMode::Rayon] {
        let expected =
            crate::zwtv::third_octave_levels::third_octave_levels_with_mode(&signal, mode);
        let actual = levels(&signal, mode).unwrap();
        assert_eq!(expected.1, actual.1);
        assert_eq!(bits(&expected.0), bits(&actual.0));
        let n = 120;
        let core: Vec<_> = (0..21 * n).map(|i| (i % 17) as f64 * 0.1).collect();
        for init in [NlInit::Zero, NlInit::MosqitoTail] {
            let expected = crate::zwtv::nonlinear_decay::nl_loudness_with(&core, n, mode, init);
            assert_eq!(
                bits(&expected),
                bits(&nonlinear(&core, n, mode, init).unwrap())
            );
        }
    }
    let total = [0.0, 0.1, 1.0, 0.0, 2.0, 0.5];
    assert_eq!(
        bits(&crate::zwtv::temporal_weighting::temporal_weighting(&total)),
        bits(&temporal(&total).unwrap())
    );
}

/// Inputs of the backend counter tests (E1.5): a 4800-sample tone for the
/// filter bank and a 64-frame core for the nonlinear decay.
fn backend_counter_inputs() -> (Vec<f64>, Vec<f64>, usize) {
    const N: usize = 64;
    let signal = (0..4800)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let core = (0..21 * N)
        .map(|i| ((i * 37) % 101) as f64 * 0.01)
        .collect();
    (signal, core, N)
}

/// E1.5: the automatic batch entries `levels` and `nonlinear_validated_core`,
/// which pick the backend from `crate::simd::use_*`, run their units on the
/// SIMD backend. Sequential, so every unit runs on this thread and is counted
/// in its sink. No `--lib` test calls `set_force_scalar`, so the automatic
/// choice here is the CPU's SIMD backend.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn automatic_batch_backend_runs_simd_units() {
    use crate::numeric_guard::test_env::require_simd_or_skip;
    use std::sync::Arc;
    if !require_simd_or_skip("automatic_batch_backend_runs_simd_units") {
        return;
    }
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    let (signal, core, n) = backend_counter_inputs();
    let sink = Arc::new(test_counters::Sink::default());
    let previous = test_counters::attach_thread(Some(Arc::clone(&sink)));
    let levels_ok = levels(&signal, ParMode::Sequential).is_ok();
    let nl_ok = nonlinear_validated_core(&core, n, ParMode::Sequential, NlInit::Zero).is_ok();
    test_counters::attach_thread(previous);
    assert!(levels_ok && nl_ok);
    let c = sink.snapshot();
    assert!(c.simd_qualified > 0, "levels ran no SIMD unit: {c:?}");
    assert!(c.nl_simd_qualified > 0, "nonlinear ran no SIMD unit: {c:?}");
}

/// E1.5, reverse check: the scalar backend, the one the automatic entries
/// pick when `crate::simd::use_*` is false (`set_force_scalar(true)`, proven
/// by the `simd_dispatch` and `stream_scalar` integration tests), runs its
/// units with every SIMD counter at zero.
#[test]
fn scalar_batch_backend_runs_no_simd_unit() {
    use std::sync::Arc;
    let _restore = FpEnv::guard();
    FpEnv::DEFAULT.set();
    let (signal, core, n) = backend_counter_inputs();
    let sink = Arc::new(test_counters::Sink::default());
    let previous = test_counters::attach_thread(Some(Arc::clone(&sink)));
    let levels_ok = levels_with_backend(&signal, ParMode::Sequential, false).is_ok();
    let nl_ok =
        nonlinear_with_backend(&core, n, ParMode::Sequential, NlInit::Zero, true, false).is_ok();
    test_counters::attach_thread(previous);
    assert!(levels_ok && nl_ok);
    let c = sink.snapshot();
    assert!(c.scalar_qualified > 0 && c.nl_scalar_qualified > 0, "{c:?}");
    assert_eq!(
        (
            c.simd_qualified,
            c.simd_unqualified,
            c.simd_fast_blocks,
            c.simd_cold_replays
        ),
        (0, 0, 0, 0),
        "{c:?}"
    );
    assert_eq!(
        (
            c.nl_simd_qualified,
            c.nl_simd_unqualified,
            c.nl_simd_fast_frames,
            c.nl_simd_entry_fallbacks
        ),
        (0, 0, 0, 0),
        "{c:?}"
    );
}

#[test]
fn order1_mxcsr_qualification_predicate_exhaustive() {
    for rc in [0x0000u32, 0x2000, 0x4000, 0x6000] {
        for ftz_daz in [0x0000u32, 0x0040, 0x8000, 0x8040] {
            for masks in 0u32..64 {
                for sticky in [0x00u32, 0x01, 0x20, 0x3f] {
                    let word = rc | ftz_daz | (masks << 7) | sticky;
                    let expected =
                        rc == 0 && masks == 0x3f && (ftz_daz == 0x0000 || ftz_daz == 0x8040);
                    assert_eq!(
                        crate::numeric_guard::is_mxcsr_qualified(word),
                        expected,
                        "word={word:#06x}"
                    );
                }
            }
        }
    }
}

#[test]
fn order1_batch_tol_dispatch_counters_and_precedence() {
    use crate::{FieldType, NlInit, ZwtvProcessor};
    use std::sync::Arc;

    let _restore = FpEnv::guard();

    let sig: Vec<f64> = (0..4800)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();

    let backends = fast_path_backends();

    for &use_simd in backends {
        let expected_units = if use_simd { 7 } else { 28 };

        // 1. Qualified workers: RN(0,0) and RN(1,1), with and without sticky IE=1
        for wcsr in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.sticky_invalid(),
            FpEnv::FLUSH,
            FpEnv::FLUSH.sticky_invalid(),
        ] {
            let sink = Arc::new(test_counters::Sink::default());
            let s_worker = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&s_worker)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| levels_with_backend(&sig, ParMode::Rayon, use_simd));
            assert!(res.is_ok(), "qualified worker {wcsr:#06x} failed: {res:?}");
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_qualified, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.simd_unqualified, 0, "wcsr={wcsr:#06x}");
            } else {
                assert_eq!(c.scalar_qualified, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.scalar_unqualified, 0, "wcsr={wcsr:#06x}");
            }
        }

        // 2. Unqualified workers: RZ, RD, RU, FTZ=1/DAZ=0, FTZ=0/DAZ=1, OM unmasked (0x1b80)
        let unqualified = [
            Some(FpEnv::DEFAULT.rounding(Rounding::TowardZero)),
            Some(FpEnv::DEFAULT.rounding(Rounding::Down)),
            Some(FpEnv::DEFAULT.rounding(Rounding::Up)),
            Some(FpEnv::UNQUALIFIED_FLUSH),
            Some(FpEnv::UNQUALIFIED_NO_FLUSH),
            FpEnv::DEFAULT.trap_enabled(),
        ];
        for wcsr in unqualified.into_iter().flatten() {
            let sink = Arc::new(test_counters::Sink::default());
            let s_worker = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&s_worker)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| levels_with_backend(&sig, ParMode::Rayon, use_simd));
            assert!(
                res.is_ok(),
                "unqualified worker {wcsr:#06x} failed: {res:?}"
            );
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_qualified, 0, "wcsr={wcsr:#06x}");
                assert_eq!(c.simd_unqualified, expected_units, "wcsr={wcsr:#06x}");
            } else {
                assert_eq!(c.scalar_qualified, 0, "wcsr={wcsr:#06x}");
                assert_eq!(c.scalar_unqualified, expected_units, "wcsr={wcsr:#06x}");
            }
        }

        // 3. Mixed worker pool (2 threads: thread 0 qualified 0x1f80, thread 1 unqualified 0x9f80).
        // Bind each worker thread to its own Sink, guarantee both workers execute units,
        // and assert worker 0 runs fast path exclusively while worker 1 runs R's checked loop.
        {
            let sink_q = Arc::new(test_counters::Sink::default());
            let sink_u = Arc::new(test_counters::Sink::default());
            let sq = Arc::clone(&sink_q);
            let su = Arc::clone(&sink_u);
            let tid = std::sync::atomic::AtomicUsize::new(0);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(2)
                .start_handler(move |_| {
                    let id = tid.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                    if id == 0 {
                        FpEnv::DEFAULT.set();
                        test_counters::attach_thread(Some(Arc::clone(&sq)));
                    } else {
                        FpEnv::UNQUALIFIED_FLUSH.set();
                        test_counters::attach_thread(Some(Arc::clone(&su)));
                    }
                })
                .build()
                .unwrap();

            let mut calls = 0usize;
            let (mut q_ran, mut u_ran) = (0usize, 0usize);
            for _ in 0..64 {
                let res = pool.install(|| levels_with_backend(&sig, ParMode::Rayon, use_simd));
                assert!(res.is_ok(), "mixed worker pool failed: {res:?}");
                calls += 1;
                let cq = sink_q.snapshot();
                let cu = sink_u.snapshot();
                let (q_qual, q_unqual, q_fast, u_qual, u_unqual, u_fast) = if use_simd {
                    (
                        cq.simd_qualified,
                        cq.simd_unqualified,
                        cq.simd_fast_blocks,
                        cu.simd_qualified,
                        cu.simd_unqualified,
                        cu.simd_fast_blocks,
                    )
                } else {
                    (
                        cq.scalar_qualified,
                        cq.scalar_unqualified,
                        cq.scalar_fast_blocks,
                        cu.scalar_qualified,
                        cu.scalar_unqualified,
                        cu.scalar_fast_blocks,
                    )
                };
                assert_eq!(
                    q_unqual, 0,
                    "qualified worker (0x1f80) must never fall back to R (simd={use_simd})"
                );
                assert_eq!(
                    q_fast, q_qual,
                    "qualified worker (0x1f80) must execute fast path for every unit (simd={use_simd})"
                );
                assert_eq!(
                    u_qual, 0,
                    "unqualified worker (0x9f80) must never take fast path (simd={use_simd})"
                );
                assert_eq!(
                    u_fast, 0,
                    "unqualified worker (0x9f80) must execute R checked loop exclusively (simd={use_simd})"
                );
                assert_eq!(
                    q_qual + u_unqual,
                    expected_units * calls,
                    "total dispatched units mismatch (simd={use_simd})"
                );
                q_ran = q_qual;
                u_ran = u_unqual;
                if q_ran > 0 && u_ran > 0 {
                    break;
                }
            }
            assert!(
                q_ran > 0 && u_ran > 0,
                "both workers must execute units in mixed pool (simd={use_simd}, q_ran={q_ran}, u_ran={u_ran}, calls={calls})"
            );
        }
    }

    // 4. Existing R usage & caller environment rejections happen BEFORE worker dispatch (0 units)
    let sink = Arc::new(test_counters::Sink::default());
    let prev = test_counters::attach_thread(Some(Arc::clone(&sink)));
    FpEnv::DEFAULT.rounding(Rounding::TowardZero).set(); // caller non-RN
    let bad_rate = ZwtvProcessor::new().process_with(&sig, 44100.0, FieldType::Free, NlInit::Zero);
    assert!(matches!(
        bad_rate,
        Err(SoneflowError::UnsupportedSampleRate(_))
    ));
    let bad_short =
        ZwtvProcessor::new().process_with(&sig[..100], 48000.0, FieldType::Free, NlInit::Zero);
    assert!(matches!(
        bad_short,
        Err(SoneflowError::SignalTooShort { .. })
    ));
    let bad_env = ZwtvProcessor::new().process_with(&sig, 48000.0, FieldType::Free, NlInit::Zero);
    assert!(matches!(
        bad_env,
        Err(SoneflowError::InternalNumericFault {
            stage: Stage::Environment,
            ..
        })
    ));
    test_counters::attach_thread(prev);
    assert_eq!(sink.snapshot(), test_counters::TolDispatchCounts::default());
}

#[test]
fn order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore() {
    use std::sync::Arc;

    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    let sig_norm: Vec<f64> = (0..4800)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let mut sig_start = vec![0.01f64; 4800];
    sig_start[0] = f64::MAX;
    let mut sig_mid = vec![0.01f64; 4800];
    sig_mid[2400] = f64::MAX;
    let mut sig_end = vec![0.01f64; 4800];
    sig_end[4799] = f64::MAX;
    let sig_level = vec![1e155_f64; 4800];

    let mut sig_minnorm_tail = vec![0.0f64; 4800];
    sig_minnorm_tail[2400] = 1e200;
    for x in sig_minnorm_tail.iter_mut().skip(2401) {
        *x = f64::MIN_POSITIVE;
    }

    for &use_simd in backends {
        let expected_units = if use_simd { 7 } else { 28 };

        // 1. Normal signal under qualified workers: fast_blocks == units, cold_replays == 0
        for wcsr in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.sticky_invalid(),
            FpEnv::FLUSH,
            FpEnv::FLUSH.sticky_invalid(),
        ] {
            let sink = Arc::new(test_counters::Sink::default());
            let sw = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&sw)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| levels_with_backend(&sig_norm, ParMode::Rayon, use_simd));
            assert!(res.is_ok(), "normal qualified {wcsr:#06x} failed: {res:?}");
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_fast_blocks, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.simd_cold_replays, 0, "wcsr={wcsr:#06x}");
            } else {
                assert_eq!(c.scalar_fast_blocks, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.scalar_cold_replays, 0, "wcsr={wcsr:#06x}");
            }
        }

        // 2. Natural overflow at start/mid/end & level overflow: triggers cold replay
        for (tag, sig) in [
            ("start", sig_start.as_slice()),
            ("mid", sig_mid.as_slice()),
            ("end", sig_end.as_slice()),
            ("level", sig_level.as_slice()),
        ] {
            let sink = Arc::new(test_counters::Sink::default());
            let sw = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    FpEnv::DEFAULT.set();
                    test_counters::attach_thread(Some(Arc::clone(&sw)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| levels_with_backend(sig, ParMode::Rayon, use_simd));
            assert!(
                matches!(
                    res,
                    Err(SoneflowError::InternalNumericFault {
                        stage: Stage::Filter,
                        ..
                    })
                ),
                "{tag} expected Filter fault, got {res:?}"
            );
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_fast_blocks, expected_units, "{tag}");
                assert!(c.simd_cold_replays > 0, "{tag} expected cold_replays > 0");
            } else {
                assert_eq!(c.scalar_fast_blocks, expected_units, "{tag}");
                assert!(c.scalar_cold_replays > 0, "{tag} expected cold_replays > 0");
            }
        }

        // 3. Min-normal tail fault: cold replay MUST restore MXCSR so UE (0x10) is NOT raised
        for wcsr in [
            FpEnv::DEFAULT,
            FpEnv::DEFAULT.sticky_invalid(),
            FpEnv::FLUSH,
            FpEnv::FLUSH.sticky_invalid(),
        ] {
            let sink = Arc::new(test_counters::Sink::default());
            let sw = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&sw)));
                })
                .build()
                .unwrap();
            let (res, exit_csr) = pool.install(|| {
                wcsr.set();
                let r = levels_with_backend(&sig_minnorm_tail, ParMode::Rayon, use_simd);
                let after = FpEnv::read();
                (r, after)
            });
            assert!(
                matches!(
                    res,
                    Err(SoneflowError::InternalNumericFault {
                        stage: Stage::Filter,
                        index: 2400,
                        band: Some(0),
                        ..
                    })
                ),
                "minnorm_tail {wcsr:#06x} got {res:?}"
            );
            assert!(
                !exit_csr.underflow_flag(),
                "minnorm_tail {wcsr:#06x} leaked UE flag: exit_csr={exit_csr:#06x}"
            );
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_fast_blocks, expected_units);
                assert_eq!(c.simd_cold_replays, expected_units);
            } else {
                assert_eq!(c.scalar_fast_blocks, expected_units);
                assert_eq!(c.scalar_cold_replays, expected_units);
            }
        }

        // 4. Unqualified worker: fast_blocks == 0, cold_replays == 0
        let unqualified = [
            Some(FpEnv::DEFAULT.rounding(Rounding::TowardZero)),
            Some(FpEnv::UNQUALIFIED_FLUSH),
            Some(FpEnv::UNQUALIFIED_NO_FLUSH),
            FpEnv::DEFAULT.trap_enabled(),
        ];
        for wcsr in unqualified.into_iter().flatten() {
            let sink = Arc::new(test_counters::Sink::default());
            let sw = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&sw)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| levels_with_backend(&sig_norm, ParMode::Rayon, use_simd));
            assert!(res.is_ok());
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.simd_unqualified, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.simd_fast_blocks, 0, "wcsr={wcsr:#06x}");
                assert_eq!(c.simd_cold_replays, 0, "wcsr={wcsr:#06x}");
            } else {
                assert_eq!(c.scalar_unqualified, expected_units, "wcsr={wcsr:#06x}");
                assert_eq!(c.scalar_fast_blocks, 0, "wcsr={wcsr:#06x}");
                assert_eq!(c.scalar_cold_replays, 0, "wcsr={wcsr:#06x}");
            }
        }
    }
}

#[test]
fn order5_batch_hooks_snapshots_due_cd_and_ie_case1() {
    use batch_hooks::BatchHookEvent;

    let _restore = FpEnv::guard();
    let backends = fast_path_backends();

    let calm: Vec<f64> = (0..4800)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let hev = |sample, stage, band, field, raw_u64| BatchHookEvent {
        public_call_id: 0,
        sample,
        stage,
        band,
        field,
        raw_u64,
    };

    for &use_simd in backends {
        let pool1 = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::DEFAULT.set())
            .build()
            .unwrap();

        // 1. Review counterexamples (s=25, s=0): fault must be at s, NOT natural 100
        let mut sig_nat100 = calm.clone();
        sig_nat100[100] = f64::MAX;
        for s_pos in [0usize, 25] {
            let res = pool1.install(|| {
                batch_hooks::install_thread_schedule(vec![hev(
                    s_pos,
                    1,
                    0,
                    0,
                    1e155_f64.to_bits(),
                )]);
                let r = levels_with_backend(&sig_nat100, ParMode::Rayon, use_simd);
                batch_hooks::clear_thread_schedule();
                r
            });
            assert!(
                matches!(
                    res,
                    Err(SoneflowError::InternalNumericFault {
                        stage: Stage::Filter,
                        index,
                        band: Some(0),
                        ..
                    }) if index == s_pos
                ),
                "counterexample s={s_pos} simd={use_simd}: got {res:?}"
            );
        }

        // 2. Multi-hook snapshot overwrite (hook1 at 25 valid, hook2 at 50 triggers 1e155 overflow)
        let res_m = pool1.install(|| {
            batch_hooks::install_thread_schedule(vec![
                hev(25, 1, 0, 0, 0.5_f64.to_bits()),
                hev(50, 1, 0, 0, 1e155_f64.to_bits()),
            ]);
            let r = levels_with_backend(&sig_nat100, ParMode::Rayon, use_simd);
            batch_hooks::clear_thread_schedule();
            r
        });
        assert!(
            matches!(
                res_m,
                Err(SoneflowError::InternalNumericFault {
                    stage: Stage::Filter,
                    index: 50,
                    band: Some(0),
                    ..
                })
            ),
            "multi-hook overwrite simd={use_simd}: got {res_m:?}"
        );

        // 3. Due rule c under DAZ (0x9fc0): neg min subnormal in sm[0] MUST be caught at s
        let pool_daz = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::FLUSH.set())
            .build()
            .unwrap();
        for s_pos in [0usize, 25] {
            let res_daz = pool_daz.install(|| {
                batch_hooks::install_thread_schedule(vec![hev(
                    s_pos,
                    1,
                    0,
                    6,
                    0x8000_0000_0000_0001,
                )]);
                let r = levels_with_backend(&calm, ParMode::Rayon, use_simd);
                batch_hooks::clear_thread_schedule();
                r
            });
            assert!(
                matches!(
                    res_daz,
                    Err(SoneflowError::InternalNumericFault {
                        stage: Stage::Filter,
                        reason: crate::NumericFaultReason::NegativeDomain,
                        index,
                        band: Some(0),
                    }) if index == s_pos
                ),
                "DAZ negsub s={s_pos} simd={use_simd}: got {res_daz:?}"
            );
        }

        // 4. IE case 1: scalar R stops at sec 0 with IE=0; cold replay must restore MXCSR!
        if !use_simd {
            for init_csr in [
                FpEnv::DEFAULT,
                FpEnv::DEFAULT.sticky_div_by_zero(),
                FpEnv::FLUSH,
                FpEnv::FLUSH.sticky_div_by_zero(),
            ] {
                let pool_ie = rayon::ThreadPoolBuilder::new()
                    .num_threads(1)
                    .start_handler(move |_| init_csr.set())
                    .build()
                    .unwrap();
                let mut sig_ie = vec![0.0f64; 4800];
                sig_ie[25] = f64::MAX;
                let (r, exit_csr) = pool_ie.install(|| {
                    init_csr.set();
                    batch_hooks::install_thread_schedule(vec![hev(
                        25,
                        1,
                        0,
                        0,
                        f64::MAX.to_bits(),
                    )]);
                    let res = levels_with_backend(&sig_ie, ParMode::Rayon, false);
                    let after = FpEnv::read();
                    batch_hooks::clear_thread_schedule();
                    (res, after)
                });
                assert!(matches!(
                    r,
                    Err(SoneflowError::InternalNumericFault {
                        stage: Stage::Filter,
                        index: 25,
                        band: Some(0),
                        ..
                    })
                ));
                assert!(
                    !exit_csr.invalid_flag(),
                    "IE Case 1 leaked IE flag under init={init_csr:#06x}: exit={exit_csr:#06x}"
                );
            }
        }

        // 5. Due rule d (batch NL MosqitoTail due at t=0, cleared at t>=1; Zero not due unless hooked)
        let core_ok = vec![0.25f64; 21 * 8];
        let run_nl = |init: NlInit| {
            let b = nl_coeffs();
            let hook_ctx = batch_hooks::snapshot_stage(3, 8);
            let mut out = vec![0.0; 21 * 8];
            #[cfg(target_arch = "x86_64")]
            if use_simd {
                for g in 0..5usize {
                    let band = 4 * g;
                    unsafe {
                        avx2::nonlinear(
                            &core_ok,
                            &mut out[band * 8..(band + 4) * 8],
                            8,
                            band,
                            b,
                            init,
                            UNVALIDATED,
                            CtxNlHooks::new(&hook_ctx, band, 4, true),
                        )
                        .unwrap();
                    }
                }
                nl_band(
                    &core_ok[20 * 8..21 * 8],
                    &mut out[20 * 8..21 * 8],
                    &b,
                    init,
                    20,
                    UNVALIDATED,
                    CtxNlHooks::new(&hook_ctx, 20, 1, false),
                )
                .unwrap();
                return;
            }
            for band in 0..21usize {
                nl_band(
                    &core_ok[band * 8..(band + 1) * 8],
                    &mut out[band * 8..(band + 1) * 8],
                    &b,
                    init,
                    band,
                    UNVALIDATED,
                    CtxNlHooks::new(&hook_ctx, band, 1, false),
                )
                .unwrap();
            }
        };
        let (log_mosqito, log_zero, log_zero_hooked) = pool1.install(|| {
            batch_hooks::install_thread_schedule(Vec::new());
            batch_hooks::begin_due_log();
            run_nl(NlInit::MosqitoTail);
            let lm = batch_hooks::take_due_log();
            batch_hooks::begin_due_log();
            run_nl(NlInit::Zero);
            let lz = batch_hooks::take_due_log();
            batch_hooks::install_thread_schedule(vec![hev(3, 3, 0, 0, 0.5_f64.to_bits())]);
            batch_hooks::begin_due_log();
            run_nl(NlInit::Zero);
            let lzh = batch_hooks::take_due_log();
            batch_hooks::clear_thread_schedule();
            (lm, lz, lzh)
        });
        assert!(
            log_mosqito
                .iter()
                .filter(|r| r.stage == 3 && r.index == 0)
                .all(|r| r.due)
                && log_mosqito.iter().any(|r| r.stage == 3 && r.index == 0),
            "Rule d: MosqitoTail must set due_nl=true at t=0 (simd={use_simd})"
        );
        assert!(
            log_mosqito
                .iter()
                .filter(|r| r.stage == 3 && r.index > 0)
                .all(|r| !r.due),
            "Rule d: MosqitoTail due_nl must clear after t=0 (simd={use_simd})"
        );
        assert!(
            log_zero.iter().filter(|r| r.stage == 3).all(|r| !r.due),
            "NlInit::Zero without hooks must not set due_nl (simd={use_simd})"
        );
        assert!(
            log_zero_hooked
                .iter()
                .any(|r| r.stage == 3 && r.band == 0 && r.index == 3 && r.due)
                && log_zero_hooked
                    .iter()
                    .filter(|r| r.stage == 3 && !(r.band == 0 && r.index == 3))
                    .all(|r| !r.due),
            "Rule c: NL hook at t=3 band=0 must set due_nl ONLY at (band=0, t=3) (simd={use_simd})"
        );

        // 6. Due rule c for TW + invalid s = N rejection for TOL, NL, TW + NA stage rejection
        let tw_vals = vec![0.5f64; 8];
        let tw_log = pool1.install(|| {
            batch_hooks::install_thread_schedule(vec![hev(4, 5, 0, 0, 1.0_f64.to_bits())]);
            batch_hooks::begin_due_log();
            temporal(&tw_vals).unwrap();
            let l = batch_hooks::take_due_log();
            batch_hooks::clear_thread_schedule();
            l
        });
        assert!(tw_log.iter().any(|r| r.stage == 5 && r.index == 4 && r.due));
        assert!(tw_log
            .iter()
            .filter(|r| r.stage == 5 && r.index != 4)
            .all(|r| !r.due));

        // Invalid s == N MUST panic for TOL (4800), NL (8), TW (8), and NA stage (2)
        for (stage, bad_s) in [(1u32, 4800usize), (3, 8), (5, 8), (2, 0)] {
            let caught = pool1.install(|| {
                let res = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                    batch_hooks::install_thread_schedule(vec![hev(bad_s, stage, 0, 0, 0)]);
                    let _ = match stage {
                        1 | 2 => {
                            levels_with_backend(&calm, ParMode::Sequential, use_simd).map(|_| ())
                        }
                        3 => nonlinear(&core_ok, 8, ParMode::Sequential, NlInit::Zero).map(|_| ()),
                        5 => temporal(&tw_vals).map(|_| ()),
                        _ => unreachable!(),
                    };
                }));
                batch_hooks::clear_thread_schedule();
                res
            });
            assert!(
                caught.is_err(),
                "stage={stage} s={bad_s} must panic as invalid/NA coordinate"
            );
        }

        // 7. Unqualified worker (0x9f80) MUST still execute batch TOL hooks!
        let pool_unq = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::UNQUALIFIED_FLUSH.set())
            .build()
            .unwrap();
        let res_unq = pool_unq.install(|| {
            batch_hooks::install_thread_schedule(vec![hev(25, 1, 0, 6, 0x8000_0000_0000_0001)]);
            let r = levels_with_backend(&calm, ParMode::Rayon, use_simd);
            let w = batch_hooks::executed_writes();
            batch_hooks::clear_thread_schedule();
            (r, w)
        });
        assert_eq!(res_unq.1, 1);
        assert!(matches!(
            res_unq.0,
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::Filter,
                index: 25,
                band: Some(0),
                ..
            })
        ));
    }
}

/// E1.12: reaches the "fault in a block with no hook snapshot" branch of
/// `levels_fast_with_hooks`, which rebuilds the block's state from scratch and
/// replays it through the checked path:
/// scalar `levels.rs` (`levels_scalar_cold_replay_reconstruct`, call at 289),
/// AVX2 `avx2.rs` (`levels_cold_replay_reconstruct`, call at 371) and
/// NEON `neon.rs` (`levels_cold_replay_reconstruct`, call at 358).
///
/// The other hook tests place their hook before the fault or on it, so the
/// faulting block always has a snapshot. Here the natural fault is at sample
/// 100 and the only hook is at sample 200: the first block faults before any
/// hook has run, so it has no snapshot and must be replayed from a fresh state.
///
/// The replay must report the same fault as the unhooked call. It stops at
/// sample 100, before the hook's sample, so `executed_writes == 0` shows the
/// hook was never applied; a replay that skipped the checked path would run on
/// past the hook and report a different band.
#[test]
fn order5_batch_hooks_unhooked_first_block_fault_replays_from_start() {
    use batch_hooks::BatchHookEvent;

    let _restore = FpEnv::guard();

    let mut sig: Vec<f64> = (0..4800)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    sig[100] = f64::MAX;

    for &use_simd in fast_path_backends() {
        let pool1 = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::DEFAULT.set())
            .build()
            .unwrap();

        let plain = pool1.install(|| levels_with_backend(&sig, ParMode::Rayon, use_simd));
        let (hooked, executed_writes) = pool1.install(|| {
            batch_hooks::install_thread_schedule(vec![BatchHookEvent {
                public_call_id: 0,
                sample: 200,
                stage: 1,
                band: 0,
                field: 0,
                raw_u64: 0.5_f64.to_bits(),
            }]);
            let r = levels_with_backend(&sig, ParMode::Rayon, use_simd);
            let w = batch_hooks::executed_writes();
            batch_hooks::clear_thread_schedule();
            (r, w)
        });

        assert_eq!(
            plain,
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::Filter,
                reason: crate::NumericFaultReason::NonFinite,
                index: 100,
                band: Some(0),
            }),
            "unhooked call simd={use_simd}"
        );
        assert_eq!(hooked, plain, "hooked vs unhooked simd={use_simd}");
        assert_eq!(executed_writes, 0, "hook writes simd={use_simd}");
    }
}

/// E1.8: the SIMD backend keeps its four lanes apart. Section 2 goes through
/// `nonlinear_with_backend` (as section 1 goes through `levels_with_backend`),
/// so it runs whichever SIMD backend the target has. Both sections count the
/// SIMD units they ran, so a scalar fallback cannot pass for the wrong reason.
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
#[test]
fn order5_batch_simd_lane_isolation_tol_and_nl() {
    use crate::numeric_guard::test_env::require_simd_or_skip;
    use batch_hooks::BatchHookEvent;
    use std::sync::Arc;

    if !require_simd_or_skip("order5_batch_simd_lane_isolation_tol_and_nl") {
        return;
    }
    let _restore = FpEnv::guard();
    let pool1 = rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .start_handler(|_| FpEnv::DEFAULT.set())
        .build()
        .unwrap();

    let calm: Vec<f64> = (0..240)
        .map(|i| ((i as f64) * std::f64::consts::TAU * 1000.0 / 48000.0).sin() * 0.02)
        .collect();
    let hev = |sample, stage, band, field, raw_u64| BatchHookEvent {
        public_call_id: 0,
        sample,
        stage,
        band,
        field,
        raw_u64,
    };

    // 1. TOL SIMD lane isolation: hooking one lane of group 0 (bands 0..4) must change ONLY
    //    that band's output; the 3 sibling lanes MUST remain bit-exact identical to unhooked.
    let sink = Arc::new(test_counters::Sink::default());
    let (base_tol, n_tol) = pool1
        .install(|| {
            let previous = test_counters::attach_thread(Some(Arc::clone(&sink)));
            let r = levels_with_backend(&calm, ParMode::Sequential, true);
            test_counters::attach_thread(previous);
            r
        })
        .unwrap();
    let c = sink.snapshot();
    assert!(c.simd_qualified > 0, "TOL ran no SIMD unit: {c:?}");
    for target_lane in 0..4usize {
        let (hooked_tol, n_h) = pool1
            .install(|| {
                batch_hooks::install_thread_schedule(vec![hev(
                    25,
                    1,
                    target_lane,
                    6,
                    1.5_f64.to_bits(),
                )]);
                let r = levels_with_backend(&calm, ParMode::Sequential, true);
                let w = batch_hooks::executed_writes();
                batch_hooks::clear_thread_schedule();
                assert_eq!(w, 1);
                r
            })
            .unwrap();
        assert_eq!(n_h, n_tol);
        for lane in 0..4usize {
            let b_slice = bits(&base_tol[lane * n_tol..(lane + 1) * n_tol]);
            let h_slice = bits(&hooked_tol[lane * n_tol..(lane + 1) * n_tol]);
            if lane == target_lane {
                assert_ne!(
                    h_slice, b_slice,
                    "TOL SIMD hook on lane {target_lane} must affect target lane"
                );
            } else {
                assert_eq!(
                    h_slice, b_slice,
                    "TOL SIMD hook on lane {target_lane} clobbered sibling lane {lane}"
                );
            }
        }
    }

    // 2. NL SIMD lane isolation: hooking one lane of group 0 (bands 0..4) must change ONLY
    //    that band's output; the 3 sibling lanes MUST remain bit-exact identical to unhooked.
    //    Core not validated: the per-frame checks run, as with `UNVALIDATED`.
    let n_nl = 16usize;
    let core_ok: Vec<f64> = (0..21 * n_nl)
        .map(|i| 0.25 + ((i % 13) as f64) * 0.05)
        .collect();
    let run_nl_g0 = |hooks: Vec<BatchHookEvent>| -> (Vec<f64>, test_counters::TolDispatchCounts) {
        pool1.install(|| {
            let sink = Arc::new(test_counters::Sink::default());
            let previous = test_counters::attach_thread(Some(Arc::clone(&sink)));
            batch_hooks::install_thread_schedule(hooks);
            let out = nonlinear_with_backend(
                &core_ok,
                n_nl,
                ParMode::Sequential,
                NlInit::Zero,
                false,
                true,
            )
            .unwrap();
            batch_hooks::clear_thread_schedule();
            test_counters::attach_thread(previous);
            (out[..4 * n_nl].to_vec(), sink.snapshot())
        })
    };
    let (base_nl, c) = run_nl_g0(Vec::new());
    assert!(c.nl_simd_qualified > 0, "NL ran no SIMD unit: {c:?}");
    for target_lane in 0..4usize {
        let (hooked_nl, _) = run_nl_g0(vec![
            hev(3, 3, target_lane, 0, 5.0_f64.to_bits()),
            hev(3, 3, target_lane, 1, 2.0_f64.to_bits()),
        ]);
        for lane in 0..4usize {
            let b_slice = bits(&base_nl[lane * n_nl..(lane + 1) * n_nl]);
            let h_slice = bits(&hooked_nl[lane * n_nl..(lane + 1) * n_nl]);
            if lane == target_lane {
                assert_ne!(
                    h_slice, b_slice,
                    "NL SIMD hook on lane {target_lane} must affect target lane"
                );
            } else {
                assert_eq!(
                    h_slice, b_slice,
                    "NL SIMD hook on lane {target_lane} clobbered sibling lane {lane}"
                );
            }
        }
    }
}

#[test]
fn order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry() {
    use std::sync::Arc;

    let _restore = FpEnv::guard();
    let backends = fast_path_backends();
    let n_time = 200usize;
    let core_ok: Vec<f64> = (0..21 * n_time)
        .map(|i| 0.25 + ((i % 13) as f64) * 0.05)
        .collect();

    // 1. Qualified 1-thread pool: NL, slopes, and TW MUST take D0 fast paths!
    for &use_simd in backends {
        for wcsr in [FpEnv::DEFAULT, FpEnv::FLUSH] {
            let sink = Arc::new(test_counters::Sink::default());
            let sw = Arc::clone(&sink);
            let pool = rayon::ThreadPoolBuilder::new()
                .num_threads(1)
                .start_handler(move |_| {
                    wcsr.set();
                    test_counters::attach_thread(Some(Arc::clone(&sw)));
                })
                .build()
                .unwrap();
            let res = pool.install(|| -> Result<(), SoneflowError> {
                wcsr.set();
                let nl = nonlinear_with_backend(
                    &core_ok,
                    n_time,
                    ParMode::Rayon,
                    NlInit::Zero,
                    true,
                    use_simd,
                )?;
                let mut loud = Vec::new();
                let mut spec = Vec::new();
                let mut unq =
                    crate::zwtv::slopes::slopes_into_d0(&nl, n_time, &mut loud, &mut spec);
                validate_slopes_chunks(&loud, &spec, &mut unq)?;
                let _ = temporal(&loud)?;
                Ok(())
            });
            assert!(res.is_ok(), "simd={use_simd} wcsr={wcsr:#06x}: {res:?}");
            let c = sink.snapshot();
            if use_simd {
                assert_eq!(c.nl_simd_qualified, 5, "simd NL 5 groups");
                assert_eq!(c.nl_simd_unqualified, 0);
                assert_eq!(c.nl_simd_fast_frames, 5 * n_time);
                assert_eq!(c.nl_scalar_qualified, 1, "simd NL scalar tail band 20");
                assert_eq!(c.nl_scalar_fast_frames, n_time);
            } else {
                assert_eq!(c.nl_scalar_qualified, 21, "scalar NL 21 bands");
                assert_eq!(c.nl_scalar_unqualified, 0);
                assert_eq!(c.nl_scalar_fast_frames, 21 * n_time);
            }
            assert_eq!(
                c.slopes_qualified, 50,
                "200 frames / OUT_DECIM(4) = 50 tasks"
            );
            assert_eq!(c.slopes_unqualified, 0);
            assert_eq!(c.slopes_unqual_validated, 0);
            assert_eq!(c.tw_qualified, 1);
            assert_eq!(c.tw_unqualified, 0);
            assert_eq!(c.tw_fast_frames, n_time);
        }
    }

    // 2. Unqualified worker (0x9f80 FTZ=1,DAZ=0):
    //    NL tasks, slopes tasks, and TW MUST fall back to R checked / R validate_slopes_chunks!
    for &use_simd in backends {
        let sink = Arc::new(test_counters::Sink::default());
        let sw = Arc::clone(&sink);
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(move |_| {
                FpEnv::UNQUALIFIED_FLUSH.set();
                test_counters::attach_thread(Some(Arc::clone(&sw)));
            })
            .build()
            .unwrap();
        let res = pool.install(|| -> Result<(), SoneflowError> {
            let nl = nonlinear_with_backend(
                &core_ok,
                n_time,
                ParMode::Rayon,
                NlInit::Zero,
                true,
                use_simd,
            )?;
            let mut loud = Vec::new();
            let mut spec = Vec::new();
            let mut unq = crate::zwtv::slopes::slopes_into_d0(&nl, n_time, &mut loud, &mut spec);
            validate_slopes_chunks(&loud, &spec, &mut unq)?;
            let _ = temporal(&loud)?;
            Ok(())
        });
        assert!(res.is_ok());
        let c = sink.snapshot();
        if use_simd {
            assert_eq!(c.nl_simd_qualified, 0);
            assert_eq!(c.nl_simd_unqualified, 5);
            assert_eq!(c.nl_simd_fast_frames, 0);
            assert_eq!(c.nl_scalar_unqualified, 1);
            assert_eq!(c.nl_scalar_fast_frames, 0);
        } else {
            assert_eq!(c.nl_scalar_qualified, 0);
            assert_eq!(c.nl_scalar_unqualified, 21);
            assert_eq!(c.nl_scalar_fast_frames, 0);
        }
        assert_eq!(c.slopes_qualified, 0);
        assert_eq!(c.slopes_unqualified, 50);
        assert_eq!(c.slopes_unqual_validated, 50);
        assert_eq!(c.tw_qualified, 0);
        assert_eq!(c.tw_unqualified, 1);
        assert_eq!(c.tw_fast_frames, 0);
    }

    // 3. MosqitoTail 13*eta seed negative entry check under RN(0,0): MUST catch NegativeDomain at frame 0!
    for &use_simd in backends {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::DEFAULT.set())
            .build()
            .unwrap();
        let mut core = vec![0.0f64; 21 * 4];
        core[3] = f64::from_bits(13);
        let res = pool.install(|| {
            nonlinear_with_backend(
                &core,
                4,
                ParMode::Rayon,
                NlInit::MosqitoTail,
                true,
                use_simd,
            )
        });
        assert!(
            matches!(
                res,
                Err(SoneflowError::InternalNumericFault {
                    stage: Stage::Nonlinear,
                    reason: crate::NumericFaultReason::NegativeDomain,
                    index: 0,
                    band: Some(0),
                })
            ),
            "MosqitoTail 13*eta seed must fail NegativeDomain at frame 0 (simd={use_simd}): got {res:?}"
        );
    }

    // 4. validate_slopes_chunks preserves exact R (frame, band) ordering (total band = usize::MAX)
    {
        let mut total = [0.0; 12];
        let mut specific = [0.0; 720];
        total[8] = f64::NAN;
        specific[240 + 7] = f64::NAN;
        assert!(matches!(
            validate_slopes_chunks(&total, &specific, &mut [2, 1, 0]),
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::Slope,
                index: 4,
                band: Some(7),
                ..
            })
        ));
        total[4] = f64::INFINITY;
        assert!(matches!(
            validate_slopes_chunks(&total, &specific, &mut [2, 1, 0]),
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::Slope,
                index: 4,
                band: Some(7),
                ..
            })
        ));
        total[2] = f64::INFINITY;
        assert!(matches!(
            validate_slopes_chunks(&total, &specific, &mut [2, 1, 0]),
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::Slope,
                index: 2,
                band: None,
                ..
            })
        ));
    }

    // 5. DAZ (0x9fc0): -0.0 accepted as legal; -1*eta rejected as NegativeDomain for NL & TW
    {
        let pool_daz = rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .start_handler(|_| FpEnv::FLUSH.set())
            .build()
            .unwrap();
        let neg_zero_vals = vec![f64::from_bits(0x8000_0000_0000_0000); 4];
        let mut neg_sub_vals = vec![0.0f64; 4];
        neg_sub_vals[2] = f64::from_bits(0x8000_0000_0000_0001);
        assert!(pool_daz.install(|| temporal(&neg_zero_vals)).is_ok());
        assert!(matches!(
            pool_daz.install(|| temporal(&neg_sub_vals)),
            Err(SoneflowError::InternalNumericFault {
                stage: Stage::TemporalWeighting,
                reason: crate::NumericFaultReason::NegativeDomain,
                index: 2,
                band: None,
            })
        ));
        for &use_simd in backends {
            let core_nz = vec![f64::from_bits(0x8000_0000_0000_0000); 21 * 4];
            assert!(pool_daz
                .install(|| nonlinear_with_backend(
                    &core_nz,
                    4,
                    ParMode::Rayon,
                    NlInit::Zero,
                    false,
                    use_simd
                ))
                .is_ok());
            let mut core_ns = vec![0.0f64; 21 * 4];
            core_ns[20 * 4 + 1] = f64::from_bits(0x8000_0000_0000_0001);
            assert!(matches!(
                pool_daz.install(|| nonlinear_with_backend(
                    &core_ns,
                    4,
                    ParMode::Rayon,
                    NlInit::Zero,
                    false,
                    use_simd
                )),
                Err(SoneflowError::InternalNumericFault {
                    stage: Stage::Nonlinear,
                    reason: crate::NumericFaultReason::NegativeDomain,
                    index: 0,
                    band: Some(20),
                })
            ));
        }
    }
}
