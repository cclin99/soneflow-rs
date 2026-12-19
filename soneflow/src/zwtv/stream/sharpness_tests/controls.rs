//! Independent expected order for T7 and rejection cases for T9.
//! Do not derive expectations from scenarios(), injection() or t9_message().
use super::*;

const CASES_PER_BACKEND: usize = 23;
const DEFAULT_CASES: usize = 14;

/// Check actual scheduled calls, including both APIs, in their original order.
#[derive(Default)]
pub(super) struct Schedule {
    calls: usize,
}

impl Schedule {
    pub(super) fn run(
        &mut self,
        env: FpEnv,
        simd: bool,
        signal: &[f64],
        events: &[StreamHookEvent],
        api: Api,
    ) -> Run {
        let index = self.calls / 2;
        let case = index % CASES_PER_BACKEND;
        let expected_api = [Api::Sharpness, Api::Quality][self.calls % 2];
        let expected_env = if case < DEFAULT_CASES {
            FpEnv::DEFAULT
        } else {
            FpEnv::DEFAULT.checked_twin()
        };
        assert_eq!(api, expected_api, "T7 API at call {}", self.calls);
        assert_eq!(simd, index >= CASES_PER_BACKEND, "T7 backend");
        assert_eq!(env, expected_env, "T7 environment");
        check_case(case, signal, events);
        self.calls += 1;
        run_scheduled(env, simd, signal, events, api)
    }

    pub(super) fn finish(self) {
        #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]
        let simd = crate::numeric_guard::test_env::require_simd_or_skip("T7");
        #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]
        let simd = false;
        let backends = 1 + usize::from(simd);
        assert_eq!(self.calls, backends * CASES_PER_BACKEND * 2, "T7 calls");
    }
}

fn check_case(case: usize, signal: &[f64], events: &[StreamHookEvent]) {
    match case {
        12 => {
            assert!(events.is_empty());
            assert_eq!(signal.len(), 14_400);
            assert_eq!(signal[4_800].to_bits(), 0);
            assert_eq!(signal[4_801], f64::MAX);
        }
        13 => {
            assert!(events.is_empty());
            assert_eq!(signal.len(), 14_402);
            assert_eq!(signal[2_001], f64::MAX);
            assert_eq!(signal[14_400].to_bits(), 0);
            assert_eq!(signal[14_401], f64::MAX);
        }
        _ => {
            assert_eq!(signal.len(), 14_400);
            let expected = expected_event(case);
            assert_eq!(events, &[expected], "T7 schedule mismatch at case {case}");
        }
    }
}

fn expected_event(case: usize) -> StreamHookEvent {
    let (offset, values): (usize, &[f64]) = if case < DEFAULT_CASES {
        (case, &[f64::NAN, f64::INFINITY, -1.0, f64::MAX])
    } else {
        (
            case - DEFAULT_CASES,
            &[f64::NAN, f64::INFINITY, f64::NEG_INFINITY],
        )
    };
    let (stage, band) = [(2, 5), (3, 3), (5, 0)][offset / values.len()];
    StreamHookEvent {
        public_call_id: 3,
        sample: 100,
        stage,
        band,
        field: 0,
        raw_u64: values[offset % values.len()].to_bits(),
    }
}

#[test]
fn t9_rejects_each_record_difference() {
    let (actual, expected) = recorder_pair();
    assert_eq!(actual, expected);
    assert_eq!(actual.len(), 1);
    let reject = |field: &str, changed: &[SharpnessRecord]| {
        let Err(message) = check_records_match(changed, &expected) else {
            panic!("T9 accepted invalid {field}");
        };
        assert!(message.contains("differences=1;"), "{message}");
        assert!(message.contains(field), "missing {field}: {message}");
    };
    let row = actual[0];
    for (field, changed) in [
        ("total", SharpnessRecord { total: 9.0, ..row }),
        (
            "tenth_sum",
            SharpnessRecord {
                tenth_sum: 9.0,
                ..row
            },
        ),
        (
            "n_visible",
            SharpnessRecord {
                n_visible: 9.0,
                ..row
            },
        ),
        ("s", SharpnessRecord { s: 9.0, ..row }),
    ] {
        reject(&format!("record[0].{field}:"), &[changed]);
    }
    for (index, value) in [(0, 1.25), (120, 1.25), (120, f64::NAN), (239, 1.25)] {
        let mut changed = row;
        changed.spec[index] = value;
        reject(&format!("record[0].spec[{index}]:"), &[changed]);
    }
    reject("record[0] missing", &[]);
    reject("record[1] extra", &[row, row]);
    let zero = SharpnessRecord { s: 0.0, ..row };
    let negative_zero = SharpnessRecord { s: -0.0, ..row };
    assert!(check_records_match(&[zero], &[negative_zero]).is_ok());
}
