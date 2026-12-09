# Commands and exit codes

Complete argv, cwd, per-command environment, start/end times and log pointers are in commands.jsonl. Every log has an EXIT_CODE trailer. Expected nonzero gates are distinct from unresolved environment failures and corrected audit configuration failures.

| ID | Exit | Expected | Command | Log |
|---|---:|---:|---|---|
| head | 0 | 0 | `git rev-parse HEAD` | [log](logs/head.log) |
| status-start | 0 | 0 | `git status --porcelain=v1` | [log](logs/status-start.log) |
| remote | 0 | 0 | `git remote -v` | [log](logs/remote.log) |
| commits | 0 | 0 | `git log --format=fuller b71c7cc..16425cc` | [log](logs/commits.log) |
| scope | 0 | 0 | `git diff --stat b71c7cc 16425cc` | [log](logs/scope.log) |
| full-diff | 0 | 0 | `git diff b71c7cc 16425cc` | [log](logs/full-diff.log) |
| forbidden-paths | 0 | 0 | `git diff b71c7cc 16425cc -- soneflow/src soneflow-ffi soneflow-py/src .github docs tools soneflow/public-api.txt Cargo.lock` | [log](logs/forbidden-paths.log) |
| worktree-base | 0 | 0 | `git worktree add ../tmp/base b71c7cc` | [log](logs/worktree-base.log) |
| worktree-c1 | 0 | 0 | `git worktree add ../tmp/c1 98f03e7` | [log](logs/worktree-c1.log) |
| worktree-c2 | 0 | 0 | `git worktree add ../tmp/c2 76b3952` | [log](logs/worktree-c2.log) |
| toolchain | 0 | 0 | `rustc -vV` | [log](logs/toolchain.log) |
| cargo-version | 0 | 0 | `cargo -V` | [log](logs/cargo-version.log) |
| targets | 0 | 0 | `rustup target list --installed` | [log](logs/targets.log) |
| msrv-version | 0 | 0 | `rustc +1.88 -vV` | [log](logs/msrv-version.log) |
| python-version | 0 | 0 | `python --version` | [log](logs/python-version.log) |
| fmt | 0 | 0 | `cargo fmt --check` | [log](logs/fmt.log) |
| module-graph | 0 | 0 | `python tools/module_graph.py soneflow/src` | [log](logs/module-graph.log) |
| arch | 0 | 0 | `python tools/arch_check.py --skip-crap` | [log](logs/arch.log) |
| fnmetrics | 0 | 0 | `python tools/fnmetrics.py --check` | [log](logs/fnmetrics.log) |
| ci-test-lists | 0 | 0 | `python tools/ci_test_lists.py --check` | [log](logs/ci-test-lists.log) |
| c1-clippy-native-default | 0 | 0 | `cargo clippy --all-targets -- -D warnings` | [log](logs/c1-clippy-native-default.log) |
| tools-unittest | 0 | 0 | `python -m unittest discover -s tools -p test_*.py` | [log](logs/tools-unittest.log) |
| doc-pairs | 0 | 0 | `python tools/doc_pairs.py --check` | [log](logs/doc-pairs.log) |
| references | 0 | 0 | `python -c "import sys; sys.path.insert(0, 'tools'); import contract_tests as c; from pathlib import Path; en = c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh = c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en == zh and en, (en ^ zh); print('refs ok:', len(en))"` | [log](logs/references.log) |
| c1-clippy-native-internals | 0 | 0 | `cargo clippy --all-targets --features internals -- -D warnings` | [log](logs/c1-clippy-native-internals.log) |
| clippy-native-default-all-targets | 0 | 0 | `cargo clippy --all-targets -- -D warnings` | [log](logs/clippy-native-default-all-targets.log) |
| clippy-native-default-lib | 0 | 0 | `cargo clippy --lib -- -D warnings` | [log](logs/clippy-native-default-lib.log) |
| clippy-native-internals-all-targets | 0 | 0 | `cargo clippy --all-targets --features internals -- -D warnings` | [log](logs/clippy-native-internals-all-targets.log) |
| clippy-native-internals-lib | 0 | 0 | `cargo clippy --lib --features internals -- -D warnings` | [log](logs/clippy-native-internals-lib.log) |
| base-riscv-default | 101 | 101 | `cargo clippy --target riscv64gc-unknown-linux-gnu --all-targets --keep-going --message-format=json -- -D warnings` | [log](logs/base-riscv-default.log) |
| c1-clippy-linux-arm-default | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu -- -D warnings` | [log](logs/c1-clippy-linux-arm-default.log) |
| c1-clippy-linux-arm-internals | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu --features internals -- -D warnings` | [log](logs/c1-clippy-linux-arm-internals.log) |
| base-riscv-lib-default | 0 | 0 | `cargo clippy --target riscv64gc-unknown-linux-gnu --lib -- -D warnings` | [log](logs/base-riscv-lib-default.log) |
| base-riscv-internals | 101 | 101 | `cargo clippy --target riscv64gc-unknown-linux-gnu --all-targets --keep-going --message-format=json --features internals -- -D warnings` | [log](logs/base-riscv-internals.log) |
| base-riscv-lib-internals | 0 | 0 | `cargo clippy --target riscv64gc-unknown-linux-gnu --lib --features internals -- -D warnings` | [log](logs/base-riscv-lib-internals.log) |
| clippy-linux-arm-default-all-targets | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu -- -D warnings` | [log](logs/clippy-linux-arm-default-all-targets.log) |
| clippy-linux-arm-default-lib | 0 | 0 | `cargo clippy --lib --target aarch64-unknown-linux-gnu -- -D warnings` | [log](logs/clippy-linux-arm-default-lib.log) |
| c1-clippy-mac-arm-default | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin -- -D warnings` | [log](logs/c1-clippy-mac-arm-default.log) |
| clippy-linux-arm-internals-all-targets | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu --features internals -- -D warnings` | [log](logs/clippy-linux-arm-internals-all-targets.log) |
| c1-clippy-mac-arm-internals | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin --features internals -- -D warnings` | [log](logs/c1-clippy-mac-arm-internals.log) |
| clippy-linux-arm-internals-lib | 0 | 0 | `cargo clippy --lib --target aarch64-unknown-linux-gnu --features internals -- -D warnings` | [log](logs/clippy-linux-arm-internals-lib.log) |
| c1-hash | 0 | 0 | `cargo test --test hash_gate -- --nocapture` | [log](logs/c1-hash.log) |
| clippy-mac-arm-default-all-targets | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin -- -D warnings` | [log](logs/clippy-mac-arm-default-all-targets.log) |
| base-list-lib | 0 | 0 | `cargo test --lib -- --list` | [log](logs/base-list-lib.log) |
| clippy-mac-arm-default-lib | 0 | 0 | `cargo clippy --lib --target aarch64-apple-darwin -- -D warnings` | [log](logs/clippy-mac-arm-default-lib.log) |
| clippy-mac-arm-internals-all-targets | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin --features internals -- -D warnings` | [log](logs/clippy-mac-arm-internals-all-targets.log) |
| clippy-mac-arm-internals-lib | 0 | 0 | `cargo clippy --lib --target aarch64-apple-darwin --features internals -- -D warnings` | [log](logs/clippy-mac-arm-internals-lib.log) |
| msrv-native-default | 101 | 0 | `cargo +1.88 check --all-targets --locked` | [log](logs/msrv-native-default.log) |
| base-list-lib-internals | 0 | 0 | `cargo test --lib --features internals -- --list` | [log](logs/base-list-lib-internals.log) |
| static-audit | 0 | 0 | `python <WORK_DIR>\tmp\static_e.py` | [log](logs/static-audit.log) |
| arm-cfg-audit | 0 | 0 | `git grep -n -B 4 -A 3 -E "fn rounding_rejection_is_atomic_and_follows_domain_checks_aarch64\|fn fpcr_rounding_modes_are_read_only\|fn guard_sets_fz_and_restores_fpcr_and_fpsr\|fn push_and_flush_restore_fpcr_and_fpsr\|fn filter_bank_neon_matches_scalar\|fn nl_loudness_neon_matches_scalar\|mod environment\|mod environment_aarch64\|fn toward_zero_first_then_round_to_nearest_match_run_time_values" -- soneflow/src soneflow/tests soneflow-ffi/tests/quality_v1.rs` | [log](logs/arm-cfg-audit.log) |
| python-diff | 0 | 0 | `git diff b71c7cc 16425cc -- soneflow-py/tests` | [log](logs/python-diff.log) |
| base-list-hash | 0 | 0 | `cargo test --test hash_gate -- --list` | [log](logs/base-list-hash.log) |
| tools-unittest-local-temp | 0 | 0 | `python -m unittest discover -s tools -p test_*.py` | [log](logs/tools-unittest-local-temp.log) |
| c2-clippy-native-default | 0 | 0 | `cargo clippy --all-targets -- -D warnings` | [log](logs/c2-clippy-native-default.log) |
| base-list-integration | 0 | 0 | `cargo test --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test sharpness --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon --test stream_sharpness -- --list` | [log](logs/base-list-integration.log) |
| c2-clippy-native-internals | 0 | 0 | `cargo clippy --all-targets --features internals -- -D warnings` | [log](logs/c2-clippy-native-internals.log) |
| base-list-internals | 0 | 0 | `cargo test --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps -- --list` | [log](logs/base-list-internals.log) |
| base-list-py | 0 | 0 | `cargo test --test py_contract_dump -- --list` | [log](logs/base-list-py.log) |
| base-list-py-ignored | 0 | 0 | `cargo test --test py_contract_dump -- --list --ignored` | [log](logs/base-list-py-ignored.log) |
| base-hash | 0 | 0 | `cargo test --test hash_gate -- --nocapture` | [log](logs/base-hash.log) |
| c2-clippy-linux-arm-default | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu -- -D warnings` | [log](logs/c2-clippy-linux-arm-default.log) |
| candidate-riscv-default | 101 | 101 | `cargo clippy --target riscv64gc-unknown-linux-gnu --all-targets --keep-going --message-format=json -- -D warnings` | [log](logs/candidate-riscv-default.log) |
| c2-clippy-linux-arm-internals | 0 | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu --features internals -- -D warnings` | [log](logs/c2-clippy-linux-arm-internals.log) |
| candidate-riscv-lib-default | 0 | 0 | `cargo clippy --target riscv64gc-unknown-linux-gnu --lib -- -D warnings` | [log](logs/candidate-riscv-lib-default.log) |
| candidate-riscv-internals | 101 | 101 | `cargo clippy --target riscv64gc-unknown-linux-gnu --all-targets --keep-going --message-format=json --features internals -- -D warnings` | [log](logs/candidate-riscv-internals.log) |
| candidate-riscv-lib-internals | 0 | 0 | `cargo clippy --target riscv64gc-unknown-linux-gnu --lib --features internals -- -D warnings` | [log](logs/candidate-riscv-lib-internals.log) |
| c2-clippy-mac-arm-default | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin -- -D warnings` | [log](logs/c2-clippy-mac-arm-default.log) |
| c2-clippy-mac-arm-internals | 0 | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin --features internals -- -D warnings` | [log](logs/c2-clippy-mac-arm-internals.log) |
| candidate-list-lib | 0 | 0 | `cargo test --lib -- --list` | [log](logs/candidate-list-lib.log) |
| c2-py-normal | 0 | 0 | `cargo test --test py_contract_dump` | [log](logs/c2-py-normal.log) |
| c2-py-dump | 0 | 0 | `cargo test --test py_contract_dump -- --ignored --nocapture` | [log](logs/c2-py-dump.log) |
| c2-py-compile | 0 | 0 | `python -m py_compile soneflow-py/tests/test_smoke.py soneflow-py/tests/test_sharpness.py` | [log](logs/c2-py-compile.log) |
| msrv-native-default-escalated | 101 | 0 | `cargo +1.88 check --all-targets --locked` | [log](logs/msrv-native-default-escalated.log) |
| candidate-list-lib-internals | 0 | 0 | `cargo test --lib --features internals -- --list` | [log](logs/candidate-list-lib-internals.log) |
| candidate-list-hash | 0 | 0 | `cargo test --test hash_gate -- --list` | [log](logs/candidate-list-hash.log) |
| msrv-native-default-bash | 101 | 0 | `"C:/Program Files/Git/bin/bash.exe" -lc "cargo +1.88 check --all-targets --locked"` | [log](logs/msrv-native-default-bash.log) |
| rustdoc-default | 0 | 0 | `cargo doc --no-deps` | [log](logs/rustdoc-default.log) |
| collect-lib | 0 | 0 | `python ../tools/list_tests.py rust --out <WORK_DIR>\tmp\test-lists\lib.jsonl --platform windows-local --step lib -- --lib` | [log](logs/collect-lib.log) |
| collect-hash-gate | 0 | 0 | `python ../tools/list_tests.py rust --out <WORK_DIR>\tmp\test-lists\hash-gate.jsonl --platform windows-local --step hash-gate -- --test hash_gate -- --nocapture` | [log](logs/collect-hash-gate.log) |
| lib-default | 0 | 0 | `cargo test --lib` | [log](logs/lib-default.log) |
| candidate-list-integration | 0 | 0 | `cargo test --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test sharpness --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon --test stream_sharpness -- --list` | [log](logs/candidate-list-integration.log) |
| collect-integration | 0 | 0 | `python ../tools/list_tests.py rust --out <WORK_DIR>\tmp\test-lists\integration.jsonl --platform windows-local --step integration -- --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test sharpness --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon --test stream_sharpness` | [log](logs/collect-integration.log) |
| doc-default | 0 | 0 | `cargo test --doc` | [log](logs/doc-default.log) |
| rustdoc-internals | 0 | 0 | `cargo doc --no-deps --features internals` | [log](logs/rustdoc-internals.log) |
| candidate-list-internals | 0 | 0 | `cargo test --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps -- --list` | [log](logs/candidate-list-internals.log) |
| candidate-list-py | 0 | 0 | `cargo test --test py_contract_dump -- --list` | [log](logs/candidate-list-py.log) |
| candidate-list-py-ignored | 0 | 0 | `cargo test --test py_contract_dump -- --list --ignored` | [log](logs/candidate-list-py-ignored.log) |
| collect-internals | 0 | 0 | `python ../tools/list_tests.py rust --out <WORK_DIR>\tmp\test-lists\internals.jsonl --platform windows-local --step internals -- --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps` | [log](logs/collect-internals.log) |
| collect-ffi | 0 | 0 | `python ../tools/list_tests.py rust --out <WORK_DIR>\tmp\test-lists\ffi.jsonl --platform windows-local --step ffi -- --features test-panic` | [log](logs/collect-ffi.log) |
| contracts-local | 1 | 1 | `python tools/contract_tests.py --lists <WORK_DIR>\tmp\test-lists` | [log](logs/contracts-local.log) |
| ignore-audit | 0 | 0 | `git grep -nE #\[ignore\|ignore\) -- soneflow soneflow-ffi` | [log](logs/ignore-audit.log) |
| lib-internals | 0 | 0 | `cargo test --lib --features internals` | [log](logs/lib-internals.log) |
| contract-classification | 0 | 0 | `python <WORK_DIR>\tmp\contracts_e.py` | [log](logs/contract-classification.log) |
| doc-internals | 0 | 0 | `cargo test --doc --features internals` | [log](logs/doc-internals.log) |
| cli | 0 | 0 | `cargo test --example cli` | [log](logs/cli.log) |
| integration | 0 | 0 | `cargo test --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test sharpness --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon --test stream_sharpness` | [log](logs/integration.log) |
| internals | 0 | 0 | `cargo test --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps` | [log](logs/internals.log) |
| hash | 0 | 0 | `cargo test --test hash_gate -- --nocapture` | [log](logs/hash.log) |
| py-normal | 0 | 0 | `cargo test --test py_contract_dump` | [log](logs/py-normal.log) |
| py-dump | 0 | 0 | `cargo test --test py_contract_dump -- --ignored --nocapture` | [log](logs/py-dump.log) |
| py-compile | 0 | 0 | `python -m py_compile soneflow-py/tests/test_smoke.py soneflow-py/tests/test_sharpness.py` | [log](logs/py-compile.log) |
| public-api | 1 | 0 | `python ../tools/public_api.py --check` | [log](logs/public-api.log) |
| comparison-analysis | 0 | 0 | `python <WORK_DIR>\tmp\compare_e.py` | [log](logs/comparison-analysis.log) |
| public-api-doc-dir | 0 | 0 | `python ../tools/public_api.py --check --doc-dir <WORK_DIR>\tmp\target-candidate\doc\soneflow` | [log](logs/public-api-doc-dir.log) |
| msrv-native-internals | 101 | 0 | `cargo +1.88 check --all-targets --locked --features internals` | [log](logs/msrv-native-internals.log) |
| ffi-tests | 0 | 0 | `cargo test --features test-panic` | [log](logs/ffi-tests.log) |
| msrv-linux-arm-default | 0 | 0 | `cargo +1.88 check --all-targets --locked --target aarch64-unknown-linux-gnu` | [log](logs/msrv-linux-arm-default.log) |
| msrv-linux-arm-internals | 0 | 0 | `cargo +1.88 check --all-targets --locked --target aarch64-unknown-linux-gnu --features internals` | [log](logs/msrv-linux-arm-internals.log) |
| msrv-mac-arm-default | 0 | 0 | `cargo +1.88 check --all-targets --locked --target aarch64-apple-darwin` | [log](logs/msrv-mac-arm-default.log) |
| msrv-mac-arm-internals | 0 | 0 | `cargo +1.88 check --all-targets --locked --target aarch64-apple-darwin --features internals` | [log](logs/msrv-mac-arm-internals.log) |
| ffi-msrv-native | 101 | 0 | `cargo +1.88 check --all-targets --locked` | [log](logs/ffi-msrv-native.log) |
| ffi-msrv-linux-arm | 0 | 0 | `cargo +1.88 check --all-targets --locked --target aarch64-unknown-linux-gnu` | [log](logs/ffi-msrv-linux-arm.log) |
| report-generation | 0 | 0 | `python <WORK_DIR>\tmp\report_e.py` | [log](logs/report-generation.log) |
| tracked-diff-final | 0 | 0 | `git diff --exit-code` | [log](logs/tracked-diff-final.log) |
| staged-diff-final | 0 | 0 | `git diff --cached --exit-code` | [log](logs/staged-diff-final.log) |
| status-final | 0 | 0 | `git status --porcelain=v1` | [log](logs/status-final.log) |
| redact-delivery | 0 | 0 | `python tools/redact_paths.py docs/verification/2026-12-09-wp4b-step-e-16425cc` | [log](logs/redact-delivery.log) |
| redact-delivery-strict | 0 | 0 | `python tools/redact_paths.py --check --strict docs/verification/2026-12-09-wp4b-step-e-16425cc` | [log](logs/redact-delivery-strict.log) |
| tracked-diff-final-retry-1 | 0 | 0 | `git diff --exit-code` | [log](logs/tracked-diff-final-retry-1.log) |
| staged-diff-final-retry-1 | 0 | 0 | `git diff --cached --exit-code` | [log](logs/staged-diff-final-retry-1.log) |
| status-final-retry-1 | 0 | 0 | `git status --porcelain=v1` | [log](logs/status-final-retry-1.log) |
| redact-delivery-retry-1 | 0 | 0 | `python tools/redact_paths.py docs/verification/2026-12-09-wp4b-step-e-16425cc` | [log](logs/redact-delivery-retry-1.log) |
| redact-delivery-strict-retry-1 | 0 | 0 | `python tools/redact_paths.py --check --strict docs/verification/2026-12-09-wp4b-step-e-16425cc` | [log](logs/redact-delivery-strict-retry-1.log) |
| doc-pairs-final | 0 | 0 | `python tools/doc_pairs.py --check` | [log](logs/doc-pairs-final.log) |
| redact-docs-final | 0 | 0 | `python tools/redact_paths.py --check --strict docs` | [log](logs/redact-docs-final.log) |
