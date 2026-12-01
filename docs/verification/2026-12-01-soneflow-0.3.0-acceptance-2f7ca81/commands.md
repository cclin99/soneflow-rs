# Commands Executed — soneflow 0.3.0 Acceptance (`2f7ca81`)

All builds, clones, snapshots, venvs, and temp directories ran inside `<WORK_DIR>`. `TEMP`/`TMP` were pointed to `<WORK_DIR>/tmp`; each snapshot used its own `CARGO_TARGET_DIR`.

| # | Section | Working Directory | Command | Exit Code | Notes / Evidence |
|---:|---|---|---|---:|---|
| 1 | Setup | `<WORK_DIR>` | `git -C <WORK_DIR>/repo rev-parse HEAD; git -C <WORK_DIR>/repo status --short; git -C <WORK_DIR>/repo remote -v; git -C <WORK_DIR>/repo tag -l` | 0 | HEAD `2f7ca8129a03eeace57f048d7648d14d9b974daf`, clean, no remote, tags `v0.1.0`/`v0.2.0`/`v0.2.1` |
| 2 | Setup | `<WORK_DIR>` | `rustc --version; rustup toolchain list; cargo mutants --version; cbindgen --version; python --version` | 0 | `rustc 1.99.1`, toolchains `1.85.0`/`1.87.0`/`1.88.0`, `cargo-mutants 27.1.0`, `cbindgen 0.29.4`, `Python 3.11.9` |
| 3 | A1(a) | `<WORK_DIR>/repo/soneflow` | `cargo test --test hash_gate -- --nocapture` (`HASH_GATE_DUMP_ONLY` unset, `REQUIRE_AVX2=1`) | 0 | `asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` (`evidence/a1a_hash_gate_debug.log`) |
| 4 | A1(a) | `<WORK_DIR>/repo/soneflow` | `cargo test --release --test hash_gate -- --nocapture` (`HASH_GATE_DUMP_ONLY` unset, `REQUIRE_AVX2=1`) | 0 | `asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` (`evidence/a1a_hash_gate_release.log`) |
| 5 | A1(c) | `<WORK_DIR>/repo/soneflow` | `cargo test --features internals --test simd_parity` (`REQUIRE_AVX2=1`) | 0 | 2 passed (`evidence/a1c_simd_parity.log`) |
| 6 | A1(d) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- soneflow/tests/hash_gate.rs soneflow-py/tests/test_smoke.py` | 0 | x86_64 frozen constants unchanged (`evidence/a1d_hash_diff.patch`) |
| 7 | A1(e) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- soneflow/src soneflow-ffi/src soneflow-py/src` | 0 | 15 files, 0 "other" x86_64 hunks (`evidence/a1e_src_diff.patch`) |
| 8 | A1(b) | `<WORK_DIR>/repo/soneflow-py` | `python -m venv <WORK_DIR>/venv; pip install --no-cache-dir maturin pytest numpy; maturin build --release --out <WORK_DIR>/dist; pip install --no-cache-dir --force-reinstall <whl>` | 0 | Built `soneflow-0.3.0-cp39-abi3-win_amd64.whl` |
| 9 | A1(b) | `<WORK_DIR>/repo/soneflow-py` | `<WORK_DIR>/venv/Scripts/python.exe -m pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP` (`HASH_GATE_DUMP_ONLY` unset) | 0 | 47 passed, N hashes `asserted on ('win32', 'x86_64')` (`evidence/a1b_pytest.log`) |
| 10 | A2/A3 | `<WORK_DIR>` | `git -C <WORK_DIR>/repo archive v0.2.1 \| tar -xf - -C <WORK_DIR>/base` | 0 | Created `v0.2.1` baseline snapshot |
| 11 | A2(a) | `<WORK_DIR>/repo` | `cargo-semver-checks semver-checks -p soneflow --default-features --baseline-rev v0.2.1 --release-type patch` (`cargo-semver-checks 0.51.0`) | 0 | 229 pass, 31 skip, no semver update required (`evidence/a2a_semver_rev.log`) |
| 12 | A2(a) | `<WORK_DIR>/repo` | `cargo-semver-checks semver-checks -p soneflow --default-features --baseline-root <WORK_DIR>/base --release-type patch` | 0 | 229 pass, 31 skip (`evidence/a2a_semver_root.log`) |
| 13 | A2(b) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- soneflow/public-api.txt` & `python tools/public_api.py --check` | 0 | Empty diff; `public_api: ok (266 lines)` (`evidence/a2b_public_api.log`) |
| 14 | A2(c) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- soneflow-ffi/include/soneflow.h` & `cbindgen --config <WORK_DIR>/tmp/cbindgen_lf.toml --crate soneflow-ffi --output <WORK_DIR>/tmp/soneflow_regen.h` | 0 | Bit-identical SHA-256 `d15241c28cd21dd8405f37ed97b2fe01887d2e79f97490e11db462ebad6cb60a` (`evidence/a2c_cbindgen.log`) |
| 15 | A2(d) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- soneflow-py/pyproject.toml soneflow-py/Cargo.toml` | 0 | `requires-python` and `abi3-py39` unchanged |
| 16 | A4(redact) | `<WORK_DIR>` | Synthetic `redact_paths.py` suite (UTF-8 + 4 UTF-16 BOM/no-BOM LE/BE, preserve cases, idempotence, `SKIP_DIRS` `--strict` exit 2, known limitations) | 0 | All checks matched (`evidence/a4_redact_probe.log`) |
| 17 | A4(Step 0) | `<WORK_DIR>/s0-{813c0a0,ad4dfa3,7835dd0,359cea4}` | `git archive <rev> -- . ':!docs/verification'` + `python -m unittest discover -s tools -v` | 1 / 0 / 1 / 0 | Red/green pairs verified (`evidence/a4_s0_*.log`) |
| 18 | A4(Step 0) | `<WORK_DIR>` | Synthetic `rust_source.TestClassifier` product-vs-test fixture | 0 | 10/10 assertions passed (`evidence/a4_classifier_fixture.log`) |
| 19 | A4(Step 0) | `<WORK_DIR>/repo` | `git diff v0.2.1 2f7ca81 -- tools/arch_rules.toml` & `git show --stat 3514416` | 0 | Comment-only change in `arch_rules.toml`; `semver` CI job only in `3514416` |
| 20 | A4(mut) | `<WORK_DIR>/mut` | `cargo test -p soneflow --test hash_gate -- --nocapture` & whitelist baseline (`--features internals`) | 0 | Both `asserted` (`evidence/a4_mut_baseline_def.log`, `evidence/a4_mut_baseline_int.log`) |
| 21 | A4(mut) | `<WORK_DIR>/mut` | `cargo mutants --package soneflow --features internals --in-place --no-shuffle --output <WORK_DIR>/tmp/mut-final --cargo-arg=--test --cargo-arg=hash_gate ... --file ... --re ... -- --no-fail-fast` (16 mutants across 4 stages) | 2 | 15 caught, 1 missed (`core_band.rs:19:12`), `git status`/`git diff` clean (`evidence/a4_mut_final_run.log`, `evidence/a4-mut-final/outcomes.json`) |
| 22 | A4(mut-lib) | `<WORK_DIR>/mut` | `cargo mutants --package soneflow --features internals --in-place --no-shuffle --output <WORK_DIR>/tmp/mut-lib-check --cargo-arg=--lib --file ... --re 'core_band\.rs:19:12...|temporal_weighting\.rs:69:9...' -- --no-fail-fast` | 0 | 2/2 caught by `--lib` unit tests; `git status`/`git diff` clean (`evidence/a4_mut_lib_check.log`) |
| 23 | A5(sf) | `<WORK_DIR>/repo/soneflow` | `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo clippy --all-targets --features internals -- -D warnings`, `cargo doc --no-deps` (`RUSTDOCFLAGS=-D warnings`, default & `internals`) | 0 | All clean |
| 24 | A5(sf) | `<WORK_DIR>/repo/soneflow` | `cargo test --lib`, `cargo test --doc` (default & `internals`), 10 default integration tests, 8 `internals` integration tests, `cargo test --example cli` (NO `annexb`/`golden_*`) | 0 | All passed (`evidence/a5_soneflow_*.log`) |
| 25 | A5(ffi) | `<WORK_DIR>/repo/soneflow-ffi` | `cargo fmt --check`, `cargo clippy --all-targets --all-features -- -D warnings`, `cargo test --features test-panic`, `cargo build --release` | 0 | All passed (`evidence/a5_ffi_test.log`) |
| 26 | A5(ffi-c) | `<WORK_DIR>/tmp/c-smoke` | MSVC `/W3`: `cl ... smoke.c` & `smoke.exe`; `cl ... quality_v1_smoke.c` & `quality_v1_smoke.exe` | 0 | Both C smokes passed (`evidence/a5_ffi_c_smoke.log`) |
| 27 | A5(py) | `<WORK_DIR>/repo/soneflow-py` | `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` | 0 | Clean |
| 28 | A5(tools) | `<WORK_DIR>/repo` | `python -m unittest discover -s tools -v`, `python tools/fnmetrics.py --check`, `python tools/doc_pairs.py --check`, `python tools/contract_tests.py`, `cargo deny check advisories bans sources` | 0 | 155 OK, 0 over limits, `ok`, `ok (111 tests)`, `advisories ok, bans ok, sources ok` (`evidence/a5_*.log`) |
| 29 | A5(arch) | `<WORK_DIR>/repo` | `cargo llvm-cov` (default+`internals` data-free tests excluding `annexb_validator`, plus `soneflow-ffi`) + `cargo crap` + `python tools/arch_check.py --crap <WORK_DIR>/tmp/crap.json` | 0 | All 7 categories PASS, max CRAP 20.0 (`evidence/a5_arch_check.log`) |
| 30 | R1/R5 | `<WORK_DIR>/repo` | `git grep -n '0\.2\.1' -- . ':!docs/verification'`, `git grep -niE 'not yet announced as a public release\|尚未對外宣布發布' -- README.md README.zh-TW.md`, `git ls-files` | 0 / 1 / 0 | Version refs historical only; 0 draft hits (`evidence/r1_grep_021.log`) |
| 31 | R3 | `<WORK_DIR>/repo` | `cargo +1.88.0 check --workspace --all-targets --locked` & `cargo +1.88.0 check -p soneflow --all-targets --features internals --locked` | 0 / 0 | Both passed (`evidence/r3_msrv_188_*.log`) |
| 32 | R3 | `<WORK_DIR>/repo` | `cargo +1.87.0 check --workspace --all-targets --locked`, `cargo +1.87.0 check --workspace --all-targets --locked --ignore-rust-version`, `cargo +1.85.0 check -p soneflow --lib --locked --ignore-rust-version` | 101 / 101 / 101 | 1.87 rejected by `rust-version` & fails on `slice_as_chunks`; 1.85 fails on `unsigned_is_multiple_of` (`evidence/r3_msrv_187_*.log`, `evidence/r3_msrv_185_ignore.log`) |
| 33 | R5 | `<WORK_DIR>/repo/soneflow` | `cargo build --release --lib` (default & `--features internals`) + `llvm-objdump -d -r <rlib>` | 0 | 20 `IMAGE_REL_AMD64_REL32 pow` relocations in `init_mp1_table_rn` for each rlib (`evidence/r5_llvm_objdump.log`) |
| 34 | A3(pre) | `<WORK_DIR>/{base,repo}/soneflow` | `cargo bench --bench loudness --no-run` (separate `CARGO_TARGET_DIR`s) | 0 / 0 | Both pre-built cleanly |
| 35 | A3 | `<WORK_DIR>/{base,repo}/soneflow` | `$env:RAYON_NUM_THREADS="1"; cargo bench --bench loudness -- --noplot "zwtv_10s_t1\|stream_push_10s_480chunk"` × 6 interleaved rounds (`base1`, `new1`, `base2`, `new2`, `base3`, `new3`) | 0 (×6) | All 4 `estimates.json` updated every round; all `range/median <= 1.99%`; all 4 groups PASS (`evidence/a3-batch1/`) |

## Redaction & Integrity Verification

1. Working directory: `<WORK_DIR>/repo`
   - Command: `python tools/redact_paths.py docs/verification/2026-12-01-soneflow-0.3.0-acceptance-2f7ca81`
   - Exit code: `0`
   - Output:
     ```text
     docs\verification\2026-12-01-soneflow-0.3.0-acceptance-2f7ca81\evidence\a4-mut-final\outcomes.json: 34 replaced
     docs\verification\2026-12-01-soneflow-0.3.0-acceptance-2f7ca81\evidence\a4-mut-lib\outcomes.json: 6 replaced
     docs\verification\2026-12-01-soneflow-0.3.0-acceptance-2f7ca81\evidence\a4_s0_813c0a0.log: 3 replaced
     3 file(s) changed
     ```
2. Manual scrub of the short isolated workspace root (unrecognized by `redact_paths.py`'s `iso532|soneflow` prefix rule, replaced with `<WORK_DIR>` across 28 evidence files), followed by a full UTF-8 and residual workstation-path scan (0 workstation paths, 0 non-UTF-8 files, 0 skipped files).
3. Working directory: `<WORK_DIR>/repo`
   - Command: `python tools/redact_paths.py --check --strict docs/verification/2026-12-01-soneflow-0.3.0-acceptance-2f7ca81`
   - Exit code: `0`
   - Output: `clean`
4. Final post-update verification (after recording this section) and `MANIFEST.sha256` generation:
   - `python tools/redact_paths.py docs/verification/2026-12-01-soneflow-0.3.0-acceptance-2f7ca81` → exit `0` (`0 file(s) changed`)
   - `python tools/redact_paths.py --check --strict docs/verification/2026-12-01-soneflow-0.3.0-acceptance-2f7ca81` → exit `0` (`clean`)
   - `MANIFEST.sha256` generated over all post-redaction delivery files (excluding `MANIFEST.sha256` itself) and re-checked with `--check --strict` → exit `0` (`clean`).
