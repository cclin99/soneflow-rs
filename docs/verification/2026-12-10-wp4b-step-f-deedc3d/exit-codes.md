# Command exit-code inventory

Full argv, cwd and environment are preserved in the four command JSON files. Each ID maps to logs/<ID>.txt. Inspection searches may intentionally return 1 for no matches.

| ID | Exit | Command |
|---|---:|---|
| identity | 0 | `git rev-parse HEAD` |
| status-before | 0 | `git status --short` |
| commits | 0 | `git log "--format=%H %s" 2d40746..deedc3d` |
| remote | 0 | `git remote -v` |
| diff-full | 0 | `git diff 2d40746 deedc3d` |
| scope-stat | 0 | `git diff --stat 2d40746 HEAD` |
| scope-src | 0 | `git diff 2d40746 HEAD -- soneflow/src` |
| scope-tests | 0 | `git diff 2d40746 HEAD -- soneflow/tests soneflow-py/tests` |
| scope-manifest | 0 | `git diff 2d40746 HEAD -- soneflow/Cargo.toml` |
| scope-protected | 0 | `git diff 2d40746 HEAD -- Cargo.lock soneflow/public-api.txt .github tools docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md docs/verification` |
| diff-check | 0 | `git diff --check 2d40746 deedc3d` |
| toolchain | 0 | `rustc -Vv` |
| worktree-base | 0 | `git worktree add ../tmp/base 2d40746` |
| worktree-c1 | 0 | `git worktree add ../tmp/c1 19cabe4` |
| worktree-c2 | 0 | `git worktree add ../tmp/c2 737bf6e` |
| worktree-c3 | 0 | `git worktree add ../tmp/c3 bd666f1` |
| base-hash | 0 | `cargo test --test hash_gate -- --nocapture` |
| c1-fmt | 0 | `cargo fmt --check` |
| c1-clippy-default-host | 0 | `cargo clippy --all-targets -- -D warnings` |
| c1-doc-default | 0 | `cargo doc --no-deps` |
| c1-doctest-default | 0 | `cargo test --doc` |
| c1-clippy-internals-host | 0 | `cargo clippy --all-targets --features internals -- -D warnings` |
| c1-doc-internals | 0 | `cargo doc --no-deps --features internals` |
| c1-doctest-internals | 0 | `cargo test --doc --features internals` |
| c1-doc-pairs | 0 | `python tools/doc_pairs.py --check` |
| c2-fmt | 0 | `cargo fmt --check` |
| c2-clippy-default-host | 0 | `cargo clippy --all-targets -- -D warnings` |
| c2-clippy-default-aarch64-unknown-linux-gnu | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu -- -D warnings` |
| c2-clippy-default-aarch64-apple-darwin | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin -- -D warnings` |
| c2-doc-default | 0 | `cargo doc --no-deps` |
| c2-doctest-default | 0 | `cargo test --doc` |
| c2-doc-pairs | 0 | `python tools/doc_pairs.py --check` |
| c2-hash | 0 | `cargo test --test hash_gate -- --nocapture` |
| c2-pycompile | 0 | `python -m py_compile soneflow-py/tests/test_smoke.py` |
| c3-fmt | 0 | `cargo fmt --check` |
| c3-clippy-default-host | 0 | `cargo clippy --all-targets -- -D warnings` |
| c3-doc-default | 0 | `cargo doc --no-deps` |
| c3-doctest-default | 0 | `cargo test --doc` |
| c3-doc-pairs | 0 | `python tools/doc_pairs.py --check` |
| final-fmt | 0 | `cargo fmt --check` |
| final-check-default | 0 | `cargo check --all-targets --locked` |
| final-clippy-default-host | 0 | `cargo clippy --all-targets -- -D warnings` |
| final-clippy-default-aarch64-unknown-linux-gnu | 0 | `cargo clippy --all-targets --target aarch64-unknown-linux-gnu -- -D warnings` |
| final-clippy-default-aarch64-apple-darwin | 0 | `cargo clippy --all-targets --target aarch64-apple-darwin -- -D warnings` |
| final-doc-default | 0 | `cargo doc --no-deps` |
| final-doctest-default | 0 | `cargo test --doc` |
| final-check-internals | 0 | `cargo check --all-targets --locked --features internals` |
| final-clippy-internals-host | 0 | `cargo clippy --all-targets --features internals -- -D warnings` |
| final-clippy-internals-aarch64-unknown-linux-gnu | 0 | `cargo clippy --all-targets --features internals --target aarch64-unknown-linux-gnu -- -D warnings` |
| final-clippy-internals-aarch64-apple-darwin | 0 | `cargo clippy --all-targets --features internals --target aarch64-apple-darwin -- -D warnings` |
| final-doc-internals | 0 | `cargo doc --no-deps --features internals` |
| final-doctest-internals | 0 | `cargo test --doc --features internals` |
| final-doc-pairs | 0 | `python tools/doc_pairs.py --check` |
| final-hash | 0 | `cargo test --test hash_gate -- --nocapture` |
| final-api-original | 1 | `python ../tools/public_api.py --check` |
| final-doc-api-default | 0 | `cargo doc --no-deps` |
| final-api-docdir | 1 | `python ../tools/public_api.py --check --doc-dir <WORK_DIR>\tmp\targets\final\doc` |
| redact-initial | 1 | `python tools/redact_paths.py --check --strict docs` |
| ci-lists | 0 | `python tools/ci_test_lists.py --check` |
| fnmetrics | 0 | `python tools/fnmetrics.py --check` |
| arch | 0 | `python tools/arch_check.py --skip-crap` |
| tool-tests | 0 | `python -m unittest discover -s tools -p test_*.py` |
| pycompile | 0 | `python -m py_compile soneflow-py/tests/test_smoke.py soneflow-py/tests/test_sharpness.py` |
| references | 0 | `python -c "import sys; sys.path.insert(0, 'tools'); import contract_tests as c; from pathlib import Path; en = c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh = c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en == zh and en, (en ^ zh); print('refs ok:', len(en))"` |
| scan-old | 0 | `git grep -n -iE "scalar only\|only scalar\|scalar backend only\|has the scalar backend\|scalar path\|scalar backend\|no NEON\|NEON kernel (is )?(pending\|yet)\|not yet.*NEON\|NEON.*not yet\|NEON will\|scalar on aarch64\|aarch64 uses the scalar\|ARM uses the scalar\|no runtime detection\|next main line.*NEON\|純量.*唯一\|只有 scalar\|尚無 NEON\|還沒有.*NEON\|沒有 NEON\|NEON 完成後\|NEON kernel 待\|待.*NEON\|走 scalar\|scalar 路徑\|自動分派.*scalar\|下一個主線.*NEON" -- . :!docs/verification :!data` |
| scan-avx | 0 | `git grep -n -E AVX2 -- README.md README.zh-TW.md soneflow/README.md docs/ROADMAP.md docs/ROADMAP.zh-TW.md docs/RELEASE-CHECKLIST.md docs/RELEASE-CHECKLIST.zh-TW.md soneflow/Cargo.toml soneflow/src/lib.rs soneflow/src/internals.rs` |
| scan-independent | 0 | `git grep -n -iE "(aarch64\|ARM\|NEON).*(scalar\|純量\|尚未\|未完成\|pending\|not yet\|only\|沒有)\|(scalar\|純量\|尚未\|only\|沒有).*(aarch64\|ARM\|NEON)" -- . :!docs/verification :!data` |
| bindings-switch | 1 | `git grep -n -E set_force_scalar\|force_scalar -- soneflow-ffi/include/soneflow.h soneflow-ffi/src soneflow-py/src` |
| binding-entry | 0 | `git grep -n -E loudness_zwst\|loudness_zwtv\|sharpness_din\|ZwtvStream::new -- soneflow-ffi/src soneflow-py/src` |
| dispatch-evidence | 0 | `git grep -n -E use_simd\|simd_kernel\|TolGroupState\|NlGroupState\|fp_env\|qualified -- soneflow/src/zwtv/batch_checked/levels.rs soneflow/src/zwtv/batch_checked/nonlinear.rs soneflow/src/zwtv/stream/state.rs soneflow/src/zwtv/stream/engine.rs soneflow/src/zwtv/stream/mod.rs` |
| intrinsics | 0 | `git grep -n -E float64x2_t\|vfmaq_f64\|vfmsq_f64\|vmulq_f64\|vaddq_f64\|vsubq_f64\|vcgeq_f64\|vcgtq_f64\|vcleq_f64\|vcltq_f64\|vbslq_f64\|vmaxq_f64\|vminq_f64 -- soneflow/src/zwtv/third_octave_levels/neon.rs soneflow/src/zwtv/nonlinear_decay/neon.rs soneflow/src/zwtv/batch_checked/neon.rs` |
| stationary-dispatch | 1 | `git grep -n -E simd\|neon\|avx2 -- soneflow/src/zwst` |
| sharpness-parity-search | 0 | `git grep -n -iE neon\|scalar\|toleranc\|assert_close -- soneflow/tests/sharpness.rs soneflow/tests/stream_sharpness.rs soneflow/src/zwtv/stream/sharpness_tests.rs` |
| parking-commit-lock | 0 | `git show "--format=%H %s" --stat 43080a1` |
| parking-commit-bench | 0 | `git show "--format=%H %s" --stat 623844d` |
| line-endings | 0 | `git ls-files --eol soneflow/tests/hash_gate.rs` |
| final-correction-diff | 0 | `git diff bd666f1 deedc3d` |
| tracked-clean | 0 | `git diff --exit-code HEAD` |
| release-api-diff | 0 | `git diff v0.4.0 deedc3d -- soneflow/public-api.txt soneflow-ffi/include/soneflow.h soneflow-py/src/lib.rs` |
| release-stationary-diff | 0 | `git diff v0.4.0 deedc3d -- soneflow/src/zwst soneflow/src/sharpness/mod.rs` |
| api-correct-default-rebuild | 0 | `cargo doc --no-deps` |
| api-correct-docdir | 0 | `python ../tools/public_api.py --check --doc-dir <WORK_DIR>\tmp\targets\final\doc\soneflow` |
| doc-pairs-final | 0 | `python tools/doc_pairs.py --check` |
| tracked-diff-final | 0 | `git diff --exit-code HEAD` |
| tracked-index-final | 0 | `git diff --cached --exit-code` |
| status-final | 0 | `git status --short` |
| whitespace-final | 0 | `git diff --check` |