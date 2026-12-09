# V8 Local contract inventories and missing references

Actual local result: 130/164 references matched from 308 inventory rows; 34 missing, 0 ambiguous, 0 ignored/skipped references. contract_tests.py exits 1 as expected. The six Rust omissions are due to this host being x86_64 (not merely non-Linux); those tests compile on both Linux and macOS aarch64. Python was not executed or collected locally.

| Missing reference | Category | Source line / cfg line | Future collection | Static path rule |
|---|---|---|---|---|
| soneflow-py/tests/test_quality_v1.py::test_diagnostics_peek_stale_ack_reset_and_flush | Python; no local pytest execution | 27 / none | pytest-junit | matches |
| soneflow-py/tests/test_quality_v1.py::test_dtype_shape_rejection_does_not_change_diagnostics | Python; no local pytest execution | 44 / none | pytest-junit | matches |
| soneflow-py/tests/test_quality_v1.py::test_internal_numeric_batch_fault_is_runtime_error | Python; no local pytest execution | 54 / none | pytest-junit | matches |
| soneflow-py/tests/test_quality_v1.py::test_numeric_fault_quality_and_sticky_snapshot_are_exposed | Python; no local pytest execution | 61 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_fault_fallback_frames_have_zero_sharpness | Python; no local pytest execution | 344 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_from_loudness_shape_errors | Python; no local pytest execution | 211 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_from_loudness_type_errors | Python; no local pytest execution | 197 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_from_loudness_value_errors | Python; no local pytest execution | 216 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_st_matches_from_loudness_bitwise | Python; no local pytest execution | 139 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_stream_matches_batch_and_push_with_quality | Python; no local pytest execution | 258 / none | pytest-junit | matches |
| soneflow-py/tests/test_sharpness.py::test_tv_matches_from_loudness_bitwise | Python; no local pytest execution | 149 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_batch_rejects_nonfinite_input | Python; no local pytest execution | 127 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_bitwise_contract_mosqito_tail_init | Python; no local pytest execution | 95 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_bitwise_contract_n_and_time_axis | Python; no local pytest execution | 89 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_error_mapping | Python; no local pytest execution | 115 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_nl_init_rejects_unknown_value | Python; no local pytest execution | 108 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_sone2phon_matches_frozen_formula | Python; no local pytest execution | 163 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_negative_sone | Python; no local pytest execution | 176 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_nonfinite_sone | Python; no local pytest execution | 182 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_strict_input_contract | Python; no local pytest execution | 155 / none | pytest-junit | matches |
| soneflow-py/tests/test_smoke.py::test_zwtv_output_grid_contract | Python; no local pytest execution | 141 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_chunk_invariance_bitwise | Python; no local pytest execution | 50 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_constants_are_frozen | Python; no local pytest execution | 32 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_max_frames_for_chunk_bounds_push_output | Python; no local pytest execution | 40 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_nan_is_flagged_not_raised | Python; no local pytest execution | 75 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_push_after_flush_raises_and_reset_recovers | Python; no local pytest execution | 95 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_stream_matches_batch_after_warmup | Python; no local pytest execution | 59 / none | pytest-junit | matches |
| soneflow-py/tests/test_stream.py::test_tail_nan_surfaces_in_residual_flags | Python; no local pytest execution | 83 / none | pytest-junit | matches |
| soneflow/src/core/calc_slopes/checked_tests.rs::rounding_rejection_is_atomic_and_follows_domain_checks_aarch64 | Rust aarch64-only; local architecture is x86_64 | 153 / 151 | lib | matches |
| soneflow/src/numeric_guard.rs::fpcr_rounding_modes_are_read_only | Rust aarch64-only; local architecture is x86_64 | 585 / 583 | lib | matches |
| soneflow/src/zwtv/stream/denormal.rs::guard_sets_fz_and_restores_fpcr_and_fpsr | Rust aarch64-only; local architecture is x86_64 | 124 / 85 | lib | matches |
| soneflow/tests/fp_environment.rs::push_and_flush_restore_fpcr_and_fpsr | Rust aarch64-only; local architecture is x86_64 | 297 / 295 | integration | matches |
| soneflow/tests/simd_parity.rs::filter_bank_neon_matches_scalar | Rust aarch64-only; local architecture is x86_64 | 347 / 345 | internals | matches |
| soneflow/tests/simd_parity.rs::nl_loudness_neon_matches_scalar | Rust aarch64-only; local architecture is x86_64 | 366 / 364 | internals | matches |

The expected_src/expected_test fields in the JSON are static predictions only, never merged into actual test inventories. All 28 Python references occur once in their file; the four workflow files contain no skip/skipif/xfail calls/decorators. HASH_GATE_DUMP_ONLY returns normally and does not emit a JUnit skipped testcase.

The expanded ignore search (`git grep -nE '#\[ignore|ignore\)' -- soneflow soneflow-ffi`) has four hits: two local-only golden helpers, the manual py_contract_dump helper, and stream_contract throughput helper. None is a contract reference. Two Rust references have duplicate function names: quality_v1 environment modules are x86_64 versus aarch64; main_loudness_rounding functions are any(x86_64,aarch64) versus its negation. They are mutually exclusive within every platform/step.

Prediction: after all prerequisite jobs succeed, contracts matches 164/164 and exits 0. This is code-based prediction; the real CI inventories and job remain pending.
