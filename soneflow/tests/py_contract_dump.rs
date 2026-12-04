//! R3-P3 跨語言 bitwise 契約的凍結工具(手動執行)。
//! 重凍:cargo test --test py_contract_dump -- --ignored --nocapture
//! Python 對應物:tools/soneflow_testkit.py(contract_signal / fnv1a_f64)。

#[allow(dead_code)]
mod common;

use common::fnv1a_f64;
use soneflow::FieldType;

fn contract_signal() -> Vec<f64> {
    (0..48_000_u64)
        .map(|i| ((i * 2_654_435_761) % 96_001) as f64 / 96_000.0 * 0.02 - 0.01)
        .collect()
}

#[test]
fn fnv1a_known_answer_matches_python_testkit() {
    assert_eq!(fnv1a_f64(&[0.0, 1.0, 2.0, 3.0]), 0xb905_57cf_d5e8_3390);
}

#[test]
#[ignore = "manual: freeze constants for soneflow-py/tests/test_smoke.py (R3-P3)"]
fn dump_py_bitwise_contract_hashes() {
    let r = soneflow::loudness_zwtv(&contract_signal(), 48_000.0, FieldType::Free).unwrap();
    eprintln!(
        "py-contract: n={:#018x} time={:#018x} frames={}",
        fnv1a_f64(&r.n),
        fnv1a_f64(&r.time_axis),
        r.n.len()
    );
    let tail = soneflow::ZwtvProcessor::new()
        .process_with(
            &contract_signal(),
            48_000.0,
            FieldType::Free,
            soneflow::NlInit::MosqitoTail,
        )
        .unwrap();
    eprintln!(
        "py-contract mosqito_tail: n={:#018x} time={:#018x}",
        fnv1a_f64(&tail.n),
        fnv1a_f64(&tail.time_axis)
    );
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
    eprintln!(
        "py-contract sharpness: st={:#018x} tv={:#018x} tv_tail={:#018x}",
        fnv1a_f64(&[st]),
        fnv1a_f64(&tv),
        fnv1a_f64(&tv_tail)
    );
}
