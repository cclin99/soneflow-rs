//! R3-P3 跨語言 bitwise 契約的凍結工具(手動執行)。
//! 重凍:cargo test --test py_contract_dump -- --ignored --nocapture
//! Python 對應物:tools/soneflow_testkit.py(contract_signal / fnv1a_f64)。
//!
//! The dump prints two sets in one run: `[auto]`, the backend the automatic
//! dispatch picks (the one Python always runs), and `[scalar]`, with the
//! scalar backend forced. On Linux aarch64 the two are also asserted
//! (`py_contract_hashes_scalar_and_neon_on_linux_aarch64`, WP4b E3.4).

#[allow(dead_code)]
mod common;

use common::fnv1a_f64;
use soneflow::FieldType;
use std::sync::{Mutex, MutexGuard};

/// `set_force_scalar` is process-global and the tests here run in parallel
/// (e.g. under `-- --include-ignored`): each test that switches it holds this
/// lock from its first line to its end.
static FORCE_SCALAR_LOCK: Mutex<()> = Mutex::new(());

fn lock() -> MutexGuard<'static, ()> {
    FORCE_SCALAR_LOCK
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

/// Forces the scalar backend until dropped, then restores `false`, also
/// while unwinding.
struct ForceScalar;

impl ForceScalar {
    fn on() -> Self {
        soneflow::simd::set_force_scalar(true);
        ForceScalar
    }
}

impl Drop for ForceScalar {
    fn drop(&mut self) {
        soneflow::simd::set_force_scalar(false);
    }
}

fn contract_signal() -> Vec<f64> {
    (0..48_000_u64)
        .map(|i| ((i * 2_654_435_761) % 96_001) as f64 / 96_000.0 * 0.02 - 0.01)
        .collect()
}

/// The hashes of the Python contract on the backend the dispatch picks now.
struct ContractHashes {
    /// `fnv1a(n)` of `loudness_zwtv` (`NlInit::Zero`), its `time_axis` and
    /// its frame count.
    n: u64,
    time: u64,
    frames: usize,
    /// `fnv1a(n)` and `fnv1a(time_axis)` with `NlInit::MosqitoTail`.
    n_tail: u64,
    time_tail: u64,
    /// `(fnv1a(sharpness_din_st), fnv1a(sharpness_din_tv),
    /// fnv1a(MosqitoTail sharpness_din))`.
    sharpness: (u64, u64, u64),
}

fn contract_hashes() -> ContractHashes {
    let r = soneflow::loudness_zwtv(&contract_signal(), 48_000.0, FieldType::Free).unwrap();
    let tail = soneflow::ZwtvProcessor::new()
        .process_with(
            &contract_signal(),
            48_000.0,
            FieldType::Free,
            soneflow::NlInit::MosqitoTail,
        )
        .unwrap();
    // WP3 stage C: the anchors of S_HASHES in soneflow-py/tests/test_sharpness.py.
    let st = soneflow::sharpness_din_st(&contract_signal(), 48_000.0, FieldType::Free).unwrap();
    let tv = soneflow::sharpness_din_tv(&contract_signal(), 48_000.0, FieldType::Free).unwrap();
    let tv_tail = soneflow::ZwtvProcessor::new()
        .process_with(
            &contract_signal(),
            48_000.0,
            FieldType::Free,
            soneflow::NlInit::MosqitoTail,
        )
        .unwrap()
        .sharpness_din()
        .unwrap();
    ContractHashes {
        n: fnv1a_f64(&r.n),
        time: fnv1a_f64(&r.time_axis),
        frames: r.n.len(),
        n_tail: fnv1a_f64(&tail.n),
        time_tail: fnv1a_f64(&tail.time_axis),
        sharpness: (fnv1a_f64(&[st]), fnv1a_f64(&tv), fnv1a_f64(&tv_tail)),
    }
}

fn print_contract_hashes(set: &str, h: &ContractHashes) {
    eprintln!(
        "py-contract [{set}]: n={:#018x} time={:#018x} frames={}",
        h.n, h.time, h.frames
    );
    eprintln!(
        "py-contract [{set}] mosqito_tail: n={:#018x} time={:#018x}",
        h.n_tail, h.time_tail
    );
    eprintln!(
        "py-contract [{set}] sharpness: st={:#018x} tv={:#018x} tv_tail={:#018x}",
        h.sharpness.0, h.sharpness.1, h.sharpness.2
    );
}

#[test]
fn fnv1a_known_answer_matches_python_testkit() {
    assert_eq!(fnv1a_f64(&[0.0, 1.0, 2.0, 3.0]), 0xb905_57cf_d5e8_3390);
}

#[test]
#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py and test_sharpness.py (R3-P3)"]
fn dump_py_bitwise_contract_hashes() {
    let _lock = lock();
    let auto = contract_hashes();
    print_contract_hashes("auto", &auto);
    let scalar = {
        let _scalar = ForceScalar::on();
        contract_hashes()
    };
    print_contract_hashes("scalar", &scalar);
}

/// WP4b E3.4: on Linux aarch64 the forced scalar backend still gives the
/// Python contract hashes frozen before NEON (the old
/// `("linux", "aarch64")` entries of `N_HASHES` in
/// soneflow-py/tests/test_smoke.py and `S_HASHES` in test_sharpness.py, moved
/// here at step E), and the automatic backend, NEON, gives the values those
/// entries hold now. HASH_GATE_DUMP_ONLY=1 prints and asserts nothing, as
/// `hash_gate` does.
#[cfg(all(target_os = "linux", target_arch = "aarch64"))]
#[test]
fn py_contract_hashes_scalar_and_neon_on_linux_aarch64() {
    // `time_axis` hash and frame count, the same on every backend.
    const TIME: u64 = 0xf076_bcb3_4259_5537;
    const FRAMES: usize = 500;
    // Scalar, frozen before NEON (`N_HASHES` from CI runs 46241729291 and
    // 46242754769, commit 3ddbc98; `S_HASHES` from CI run 47368528170 on
    // e99dc84, commit 7ce87d5): (N_HASH, N_HASH_MOSQITO_TAIL) and
    // (ST_HASH, TV_HASH, TV_TAIL_HASH).
    const SCALAR_N: (u64, u64) = (0xE620_694F_2130_D45B, 0xE234_C0D0_52D7_E3BD);
    const SCALAR_S: (u64, u64, u64) = (
        0x5317_2CB2_126F_1A2A,
        0x61A6_0699_2B5B_AF90,
        0x930C_85E5_00FE_E486,
    );
    // NEON, frozen from the dump step of CI run 48286704905 at 7fc9834
    // (ubuntu-24.04-arm); the same values as Python's new
    // `("linux", "aarch64")` entries.
    const NEON_N: (u64, u64) = (0x0903_A8CD_5D00_E13D, 0xD620_8C5D_3656_EECB);
    const NEON_S: (u64, u64, u64) = (
        0x5317_2CB2_126F_1A2A,
        0x0F4F_4B11_B38C_76CC,
        0xBAFE_A9A5_FE24_CA9B,
    );

    let _lock = lock();
    if !common::require_neon_or_skip("py_contract_hashes_scalar_and_neon_on_linux_aarch64") {
        return;
    }
    let auto_is_neon = soneflow::simd::use_neon();
    let auto = contract_hashes();
    print_contract_hashes("auto", &auto);
    let (scalar_is_neon, scalar) = {
        let _scalar = ForceScalar::on();
        (soneflow::simd::use_neon(), contract_hashes())
    };
    print_contract_hashes("scalar", &scalar);
    if std::env::var("HASH_GATE_DUMP_ONLY").is_ok_and(|v| v == "1") {
        eprintln!("py-contract: dump only, not asserted (HASH_GATE_DUMP_ONLY=1)");
        return;
    }

    assert!(auto_is_neon, "the automatic backend must be NEON");
    assert!(!scalar_is_neon, "forced scalar must not run NEON");
    for (set, h) in [("auto", &auto), ("scalar", &scalar)] {
        assert_eq!(h.time, TIME, "{set}: time_axis hash drifted");
        assert_eq!(
            h.time_tail, TIME,
            "{set}: mosqito_tail time_axis hash drifted"
        );
        assert_eq!(h.frames, FRAMES, "{set}: frame count changed");
    }
    assert_eq!(
        (scalar.n, scalar.n_tail),
        SCALAR_N,
        "forced scalar: N hashes differ from the values frozen before NEON"
    );
    assert_eq!(
        scalar.sharpness, SCALAR_S,
        "forced scalar: sharpness hashes differ from the values frozen before NEON"
    );
    assert_eq!(
        (auto.n, auto.n_tail),
        NEON_N,
        "NEON: N hashes differ from the frozen values"
    );
    assert_eq!(
        auto.sharpness, NEON_S,
        "NEON: sharpness hashes differ from the frozen values"
    );
    eprintln!("py-contract: asserted [\"scalar\", \"neon\"]");
}
