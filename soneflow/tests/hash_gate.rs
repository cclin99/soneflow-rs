#[allow(dead_code)]
mod common;

use soneflow::NlInit;
use soneflow::{sharpness_din_st, sharpness_din_tv, simd, FieldType, ZwtvProcessor};

const FS: f64 = 48_000.0;

// Frozen bitwise snapshots of (fnv1a(n), fnv1a(n_specific), fnv1a(time_axis))
// for the synthetic signal below, one per backend, OS, architecture and
// nonlinear-decay initialisation. Scalar and the SIMD backends (AVX2, NEON)
// differ in ULP (AVX2 because FMA rounds once); libm
// (sin/powf/log10) differs in ULP across platforms as well. Each path must
// stay bitwise-stable against its own snapshot (refactor invariance).
//
// Scope of the contract: time_axis is bitwise-identical across every
// environment tested. n_specific and n carry libm ULP noise (the total is not
// rounded per frame, so nothing hides that noise). glibc values are stable
// across machines (frozen from an ubuntu:24.04 container, glibc 2.39, rustc
// 1.99.1; GitHub CI with rustc 1.100 prints the same values). Windows UCRT
// dispatches libm by CPU and varies by OS build, so the windows constants only
// hold on the machine that froze them — windows CI therefore runs dump-only
// via HASH_GATE_DUMP_ONLY=1 (see .github/workflows/ci.yml); a different dev
// machine should re-freeze locally.
//
// aarch64 has two backends, scalar and NEON (the NEON values are frozen
// further down). Linux aarch64 (glibc) gives the Linux
// x86_64 scalar values bit for bit (2026-11-28 trial run on ubuntu-24.04-arm);
// they are kept as constants of their own all the same. macOS libm differs
// from glibc and has no frozen values: the gate prints them and asserts
// nothing there (CI sets HASH_GATE_DUMP_ONLY=1 on macos as on windows).
//
// `*_MOSQITO_TAIL` pin `NlInit::MosqitoTail`; the others pin the default
// `NlInit::Zero`. Only `n` and `n_specific` differ between the two;
// `time_axis` is the same.
// Regenerate: set a pair to (0, 0, 0), run
// `cargo test --test hash_gate -- --nocapture`, copy the printed values.
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_SCALAR: (u64, u64, u64) =
    (0xa5c169e50eb05414, 0x63a0952e4d8f6bea, 0xf076bcb342595537);
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_AVX2: (u64, u64, u64) = (0x0ea36644a71c49e0, 0x316e5578a19148d7, 0xf076bcb342595537);
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_SCALAR_MOSQITO_TAIL: (u64, u64, u64) =
    (0x3b2600d6861db12e, 0x63fb11bfc7004645, 0xf076bcb342595537);
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_AVX2_MOSQITO_TAIL: (u64, u64, u64) =
    (0xb6ce4544b62cd31e, 0x8cc468510ee4babf, 0xf076bcb342595537);

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_SCALAR: (u64, u64, u64) =
    (0x924db9f750987806, 0x703fab1a5ecb2d74, 0xf076bcb342595537);
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_AVX2: (u64, u64, u64) = (0x4d03ad33f1b83dcf, 0x1f03d0e7af6dd0da, 0xf076bcb342595537);
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_SCALAR_MOSQITO_TAIL: (u64, u64, u64) =
    (0xcc54d94d2033a5ea, 0x4dcb1dda99efd42e, 0xf076bcb342595537);
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_AVX2_MOSQITO_TAIL: (u64, u64, u64) =
    (0x3ddcf3034b61da04, 0x01eaa3bce1557cde, 0xf076bcb342595537);

// Linux aarch64, the scalar values (forced scalar); the NEON values are
// further down.
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_SCALAR: (u64, u64, u64) =
    (0x924db9f750987806, 0x703fab1a5ecb2d74, 0xf076bcb342595537);
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_SCALAR_MOSQITO_TAIL: (u64, u64, u64) =
    (0xcc54d94d2033a5ea, 0x4dcb1dda99efd42e, 0xf076bcb342595537);

// unfrozen (macOS among them): regenerate per note above
#[cfg(not(any(
    all(target_os = "windows", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "aarch64"),
)))]
const EXPECTED_SCALAR: (u64, u64, u64) = (0, 0, 0);
#[cfg(not(any(
    all(target_os = "windows", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "aarch64"),
)))]
const EXPECTED_SCALAR_MOSQITO_TAIL: (u64, u64, u64) = (0, 0, 0);
#[cfg(all(
    target_arch = "x86_64",
    not(any(target_os = "windows", target_os = "linux"))
))]
const EXPECTED_AVX2: (u64, u64, u64) = (0, 0, 0);
#[cfg(all(
    target_arch = "x86_64",
    not(any(target_os = "windows", target_os = "linux"))
))]
const EXPECTED_AVX2_MOSQITO_TAIL: (u64, u64, u64) = (0, 0, 0);

// aarch64 NEON (WP4b step E): Linux aarch64 frozen from the `neon` and
// `neon mosqito_tail` lines that this gate printed in CI run 48286704905 at
// 7fc9834 (ubuntu-24.04-arm). They equal the Linux x86_64 AVX2 values above
// bit for bit; they are kept as constants of their own all the same. macOS
// (and any other aarch64 OS) stays unfrozen: NEON is printed, not asserted.
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_NEON: (u64, u64, u64) = (0x4d03ad33f1b83dcf, 0x1f03d0e7af6dd0da, 0xf076bcb342595537);
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_NEON_MOSQITO_TAIL: (u64, u64, u64) =
    (0x3ddcf3034b61da04, 0x01eaa3bce1557cde, 0xf076bcb342595537);
#[cfg(all(target_arch = "aarch64", not(target_os = "linux")))]
const EXPECTED_NEON: (u64, u64, u64) = (0, 0, 0);
#[cfg(all(target_arch = "aarch64", not(target_os = "linux")))]
const EXPECTED_NEON_MOSQITO_TAIL: (u64, u64, u64) = (0, 0, 0);

// WP3 T10: frozen (fnv1a(sharpness_din_st), fnv1a(sharpness_din_tv),
// fnv1a(MosqitoTail sharpness_din)) of the same signal, per backend, grouped
// by platform as above, frozen from the dumps (`sharpness scalar: ...`,
// `sharpness avx2: ...`): Linux x86_64 and Linux aarch64 from CI run
// 47344417192 at 8bef3c7 (ubuntu-latest, ubuntu-24.04-arm; aarch64 scalar
// equals x86_64 scalar bit for bit), Windows on the machine that froze the
// loudness values above (windows CI prints a different MosqitoTail AVX2
// value, as UCRT varies by machine). Unfrozen platforms (macOS) only print.
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_SHARPNESS_SCALAR: (u64, u64, u64) =
    (0x4304f899364ff4cf, 0xcda358167dac76d7, 0x5a431d6858b6489d);
#[cfg(all(target_os = "windows", target_arch = "x86_64"))]
const EXPECTED_SHARPNESS_AVX2: (u64, u64, u64) =
    (0x4304f899364ff4cf, 0x1f0a9c4e042a7bc7, 0xf385060bc18bc897);

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_SHARPNESS_SCALAR: (u64, u64, u64) =
    (0x286a120386410eec, 0xb0f9cf54f62c5293, 0x2dcfe72dfcf50435);
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
const EXPECTED_SHARPNESS_AVX2: (u64, u64, u64) =
    (0x286a120386410eec, 0x43764069325e0d74, 0x5cc12bd5f92825d5);

// Linux aarch64, the scalar value (forced scalar); the NEON value is further
// down.
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_SHARPNESS_SCALAR: (u64, u64, u64) =
    (0x286a120386410eec, 0xb0f9cf54f62c5293, 0x2dcfe72dfcf50435);

// unfrozen (macOS among them)
#[cfg(not(any(
    all(target_os = "windows", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "x86_64"),
    all(target_os = "linux", target_arch = "aarch64"),
)))]
const EXPECTED_SHARPNESS_SCALAR: (u64, u64, u64) = (0, 0, 0);
#[cfg(all(
    target_arch = "x86_64",
    not(any(target_os = "windows", target_os = "linux"))
))]
const EXPECTED_SHARPNESS_AVX2: (u64, u64, u64) = (0, 0, 0);

// aarch64 NEON sharpness (WP4b step E): Linux aarch64 frozen from the
// `sharpness neon` line of CI run 48286704905 at 7fc9834 (ubuntu-24.04-arm);
// equal to the Linux x86_64 AVX2 value above bit for bit, kept as a constant
// of its own. macOS stays unfrozen and only prints.
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
const EXPECTED_SHARPNESS_NEON: (u64, u64, u64) =
    (0x286a120386410eec, 0x43764069325e0d74, 0x5cc12bd5f92825d5);
#[cfg(all(target_arch = "aarch64", not(target_os = "linux")))]
const EXPECTED_SHARPNESS_NEON: (u64, u64, u64) = (0, 0, 0);

fn sharpness_hashes(signal: &[f64]) -> (u64, u64, u64) {
    let st = sharpness_din_st(signal, FS, FieldType::Free).unwrap();
    let tv = sharpness_din_tv(signal, FS, FieldType::Free).unwrap();
    let tv_tail = ZwtvProcessor::new()
        .process_with(signal, FS, FieldType::Free, NlInit::MosqitoTail)
        .unwrap()
        .sharpness_din()
        .unwrap();
    (
        common::fnv1a_f64(&[st]),
        common::fnv1a_f64(&tv),
        common::fnv1a_f64(&tv_tail),
    )
}

fn print_sharpness(label: &str, h: (u64, u64, u64)) {
    eprintln!(
        "sharpness {label}: st={:#018x} tv={:#018x} tv_tail={:#018x}",
        h.0, h.1, h.2
    );
}

fn run_hashes(signal: &[f64], init: NlInit) -> (u64, u64, u64) {
    let r = ZwtvProcessor::new()
        .process_with(signal, FS, FieldType::Free, init)
        .unwrap();
    (
        common::fnv1a_f64(&r.n),
        common::fnv1a_f64(&r.n_specific),
        common::fnv1a_f64(&r.time_axis),
    )
}

fn print(label: &str, h: (u64, u64, u64)) {
    eprintln!(
        "{label}: n={:#018x} spec={:#018x} time={:#018x}",
        h.0, h.1, h.2
    );
}

type Hashes = (u64, u64, u64);

/// Asserts the scalar sharpness hashes when this platform has them frozen;
/// returns the asserted labels.
fn assert_scalar_sharpness(sharpness_scalar: Hashes) -> Vec<&'static str> {
    let mut sharpness_asserted = Vec::new();
    if EXPECTED_SHARPNESS_SCALAR != (0, 0, 0) {
        assert_eq!(
            sharpness_scalar, EXPECTED_SHARPNESS_SCALAR,
            "scalar sharpness hash drifted"
        );
        sharpness_asserted.push("scalar");
    }
    sharpness_asserted
}

/// The NEON loudness (`Zero`, `MosqitoTail`) and sharpness hashes, printed;
/// `None` when the CPU has no NEON, and a failure instead under
/// `REQUIRE_NEON` (`require_neon_or_skip`).
#[cfg(target_arch = "aarch64")]
fn neon_hashes(signal: &[f64]) -> Option<(Hashes, Hashes, Hashes)> {
    if !common::require_neon_or_skip("zwtv_backend_hashes neon") {
        return None;
    }
    let neon = run_hashes(signal, NlInit::Zero);
    let neon_tail = run_hashes(signal, NlInit::MosqitoTail);
    print("neon", neon);
    print("neon mosqito_tail", neon_tail);
    let sharpness_neon = sharpness_hashes(signal);
    print_sharpness("neon", sharpness_neon);
    Some((neon, neon_tail, sharpness_neon))
}

// FORCE_SCALAR is process-global. Keep this integration test file to one
// #[test] so flag changes cannot race another test in this binary.
#[test]
fn zwtv_backend_hashes_match_frozen_snapshot() {
    let signal = common::synth_signal();

    // Compute and print every scalar (and on x86_64 every AVX2) value before
    // asserting so a single failing run (e.g. a new OS) still reveals every
    // value needed to freeze. aarch64 computes NEON after the scalar values
    // are asserted; see the NEON guard below.
    simd::set_force_scalar(true);
    let scalar = run_hashes(&signal, NlInit::Zero);
    let scalar_tail = run_hashes(&signal, NlInit::MosqitoTail);
    simd::set_force_scalar(false);
    print("scalar", scalar);
    print("scalar mosqito_tail", scalar_tail);

    #[cfg(target_arch = "x86_64")]
    let avx2 = if common::require_avx2_or_skip("zwtv_backend_hashes avx2") {
        let avx2 = run_hashes(&signal, NlInit::Zero);
        let avx2_tail = run_hashes(&signal, NlInit::MosqitoTail);
        print("avx2", avx2);
        print("avx2 mosqito_tail", avx2_tail);
        Some((avx2, avx2_tail))
    } else {
        None
    };
    #[cfg(not(target_arch = "x86_64"))]
    eprintln!("avx2: no such backend on this architecture");

    // WP3 T10: sharpness hashes, computed and printed before any assertion.
    simd::set_force_scalar(true);
    let sharpness_scalar = sharpness_hashes(&signal);
    simd::set_force_scalar(false);
    print_sharpness("scalar", sharpness_scalar);
    #[cfg(target_arch = "x86_64")]
    let sharpness_avx2 = if common::require_avx2_or_skip("sharpness hashes avx2") {
        let h = sharpness_hashes(&signal);
        print_sharpness("avx2", h);
        Some(h)
    } else {
        None
    };

    let dump_only = EXPECTED_SCALAR == (0, 0, 0)
        || std::env::var("HASH_GATE_DUMP_ONLY").is_ok_and(|v| v == "1");
    if dump_only {
        // The NEON guard runs on dump-only runners too (macOS), so a missing
        // NEON still fails under REQUIRE_NEON there.
        #[cfg(target_arch = "aarch64")]
        neon_hashes(&signal);
        eprintln!(
            "hash gate: dump only, not asserted (no frozen snapshot for this environment, \
             or HASH_GATE_DUMP_ONLY=1)"
        );
        return;
    }
    let mut asserted = Vec::new();
    assert_eq!(scalar, EXPECTED_SCALAR, "scalar backend hash drifted");
    asserted.push("scalar");
    assert_eq!(
        scalar_tail, EXPECTED_SCALAR_MOSQITO_TAIL,
        "scalar backend (mosqito tail) hash drifted"
    );
    asserted.push("scalar mosqito_tail");
    #[cfg(target_arch = "x86_64")]
    if let Some((avx2, avx2_tail)) = avx2 {
        assert_eq!(avx2, EXPECTED_AVX2, "avx2 backend hash drifted");
        asserted.push("avx2");
        assert_eq!(
            avx2_tail, EXPECTED_AVX2_MOSQITO_TAIL,
            "avx2 backend (mosqito tail) hash drifted"
        );
        asserted.push("avx2 mosqito_tail");
    }
    // aarch64, NEON guard after the scalar assertions: the scalar loudness
    // above and the scalar sharpness here are asserted before the guard can
    // fail, so Linux aarch64 asserts its frozen scalar values even when the
    // NEON guard then fails (no NEON under REQUIRE_NEON), and a scalar drift
    // is reported before any NEON drift.
    #[cfg(target_arch = "aarch64")]
    let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);
    #[cfg(target_arch = "aarch64")]
    let neon = neon_hashes(&signal);
    #[cfg(target_arch = "aarch64")]
    if let Some((neon, neon_tail, _)) = neon {
        if EXPECTED_NEON == (0, 0, 0) {
            eprintln!("hash gate: neon not frozen for this environment, printed only");
        } else {
            assert_eq!(neon, EXPECTED_NEON, "neon backend hash drifted");
            asserted.push("neon");
            assert_eq!(
                neon_tail, EXPECTED_NEON_MOSQITO_TAIL,
                "neon backend (mosqito tail) hash drifted"
            );
            asserted.push("neon mosqito_tail");
        }
    }
    eprintln!("hash gate: asserted {asserted:?}");

    // WP3 T10: the sharpness hashes, once frozen for this platform.
    #[cfg(target_arch = "x86_64")]
    let unfrozen = EXPECTED_SHARPNESS_SCALAR == (0, 0, 0)
        || (sharpness_avx2.is_some() && EXPECTED_SHARPNESS_AVX2 == (0, 0, 0));
    #[cfg(not(target_arch = "x86_64"))]
    let unfrozen = EXPECTED_SHARPNESS_SCALAR == (0, 0, 0);
    if unfrozen {
        eprintln!("sharpness hash gate: dump only, not frozen");
        return;
    }
    #[cfg(target_arch = "x86_64")]
    let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
    let sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);
    #[cfg(target_arch = "x86_64")]
    if let Some(h) = sharpness_avx2 {
        assert_eq!(h, EXPECTED_SHARPNESS_AVX2, "avx2 sharpness hash drifted");
        sharpness_asserted.push("avx2");
    }
    #[cfg(target_arch = "aarch64")]
    if let Some((_, _, h)) = neon {
        if EXPECTED_SHARPNESS_NEON == (0, 0, 0) {
            eprintln!("sharpness hash gate: neon not frozen for this environment, printed only");
        } else {
            assert_eq!(h, EXPECTED_SHARPNESS_NEON, "neon sharpness hash drifted");
            sharpness_asserted.push("neon");
        }
    }
    eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
}
