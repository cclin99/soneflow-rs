# Independent Verification Report for soneflow `fix/deps-ci-gates`

- **Overall Verdict**: **PASS**
- **Branch / Commit Under Test**: `fix/deps-ci-gates` @ `ec657789ba629403ca0393bb332755f5c3aecd0d` (`ec65778`)
- **Baseline Commit**: `6a7d6b89f568a5cce5e85ecf6704a25f731aa62e` (`main`)
- **CI Run Audited**: GitHub Actions run `46330394075` (`inputs/ci-run-46330394075.log`, all 15 jobs green)
- **Verification Environment**: Windows (`x86_64`), `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `cargo 1.99.1`, `cargo-deny 0.20.2`, `Python 3.11.9`, MSVC Build Tools 2022 (`cl` `/W3`), `maturin 1.16.0`, `pytest 9.2.0`, `numpy 2.4.6`

---

## Acceptance Criteria Verification

### Criterion 1: `cargo deny check advisories bans sources` Locally & in CI

- **Verdict**: **PASS**
- **Findings**:
  1. `deny.toml` inspection: `[advisories]` contains no `ignore` entries; `[bans]` sets `multiple-versions = "warn"`; `[sources]` sets `unknown-registry = "deny"`, `unknown-git = "deny"`, and `allow-registry = ["https://github.com/rust-lang/crates.io-index"]` (license checking is intentionally omitted as out of scope).
  2. Baseline `6a7d6b8` (checked in an isolated worktree) ran `cargo deny check advisories bans sources` and exited **1**, reporting `RUSTSEC-2025-0020` and `RUSTSEC-2026-0177` on `pyo3 v0.23.5` (`advisories FAILED, bans ok, sources ok`).
  3. Under `ec65778`, local `cargo deny check advisories bans sources` exited **0** with `advisories ok, bans ok, sources ok` (`syn 2.0.119` and `syn 3.0.10` emit only a duplicate warning).
  4. The `on:` trigger block of `.github/workflows/ci.yml` is identical to `6a7d6b8` (`push: branches: [main]`, `pull_request:`, `workflow_dispatch:`). The `tools` job (`ubuntu-latest`) installs `cargo-deny@0.20.2` and runs `cargo deny check advisories bans sources` on every push, PR, and manual dispatch, passing in CI run `46330394075`.
  5. Note on `inputs/implementer-report.md`: that report was authored at `7b9bddf` (when `push.branches: [main]` was temporarily removed); `ec65778` restored `branches: [main]` and updated `CHANGELOG.md` accordingly.
- **Evidence & Commands**:
  - `cargo deny check advisories bans sources` on `6a7d6b8` → exit `1` ([`evidence/v2-deny-6a7d6b8.log`](evidence/v2-deny-6a7d6b8.log))
  - `cargo deny check advisories bans sources` on `ec65778` → exit `0` ([`evidence/v2-deny-ec65778.log`](evidence/v2-deny-ec65778.log))
  - CI `tools` job extract ([`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt))

---

### Criterion 2: `soneflow-py` Dependency Upgrade & API/Behavior/Hash Parity

- **Verdict**: **PASS**
- **Findings**:
  1. `soneflow-py/Cargo.toml` upgrades to `pyo3 = { version = "0.30", features = ["abi3-py39", "extension-module"] }` and `numpy = "0.30"`, preserving `abi3-py39`.
  2. Programmatic `Cargo.lock` diff confirms all package/dependency changes originate strictly from upgrading `pyo3` (`0.23.5 -> 0.30.1`) and `numpy` (`0.23.0 -> 0.30.0`): `pyo3-build-config` / `pyo3-ffi` / `pyo3-macros` / `pyo3-macros-backend` (`0.23.5 -> 0.30.1`), `target-lexicon` (`0.12.16 -> 0.13.6`), `syn 3.0.10` added alongside `syn 2.0.119` (with disambiguated `"syn 2.0.119"` dependency strings on `serde_derive`, `thiserror-impl`, `wasm-bindgen-macro-support`, `zerocopy-derive` whose versions and checksums are unchanged), and `indoc 2.0.7`, `memoffset 0.9.1`, `unindent 0.2.4` removed. No unrelated crate was upgraded.
  3. `soneflow-py/src/lib.rs` contains only 6 API renames (`Python::allow_threads` → `Python::detach`) in `loudness_zwtv`, `loudness_zwst`, `PyZwtvStream::push`, `PyZwtvStream::flush`, `push_with_quality`, and `flush_with_quality`. All GIL-release closure scopes, input copies, and error mappings remain identical.
  4. `git diff --quiet 6a7d6b8 ec65778 -- soneflow-py/pyproject.toml soneflow-py/python soneflow-py/tests/test_smoke.py soneflow-py/tests/test_stream.py soneflow-py/tests/test_quality_v1.py` exited **0**; `requires-python = ">=3.9"` is unchanged.
  5. Locally built `soneflow-0.2.1-cp39-abi3-win_amd64.whl` via `maturin build --release` (with `VIRTUAL_ENV` and `HASH_GATE_DUMP_ONLY` cleared, exit `0`), installed into a fresh venv, and ran `pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP`: **47 passed** (exit `0`), with Windows `x86_64` N hashes **asserted** (`zero: 0x14ea93cd3db8ee1e`, `mosqito_tail: 0x6b9dfe6cb1b8dc0a`).
  6. CI run `46330394075` passed **47 passed** on all 4 `py` runners (`windows-latest`, `ubuntu-latest`, `ubuntu-24.04-arm`, `macos-15`). Both Linux `x86_64` (`zero: 0x0903a8cd5d00e13d`, `mosqito_tail: 0xd6208c5d3656eecb`) and Linux `aarch64` (`zero: 0xe620694f2130d45b`, `mosqito_tail: 0xe234c0d052d7e3bd`) ran **asserted** and matched `N_HASHES` in `soneflow-py/tests/test_smoke.py`.
- **Evidence & Commands**:
  - `Cargo.lock` diff ([`evidence/v2-cargo-lock-diff.txt`](evidence/v2-cargo-lock-diff.txt))
  - Local build & pytest logs ([`evidence/v2-maturin-build.log`](evidence/v2-maturin-build.log), [`evidence/v2-pytest.log`](evidence/v2-pytest.log))
  - CI `py` job summary ([`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt))

---

### Criterion 3: `soneflow-ffi/tests/quality_v1_smoke.c` on All 4 FFI Runners

- **Verdict**: **PASS**
- **Findings**:
  1. In CI run `46330394075`, all 4 `ffi` runners compiled and executed `quality_v1_smoke.c` using the exact same compiler flags as `smoke.c`, and all printed `PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback`:
     - `ubuntu-latest` / `ubuntu-24.04-arm`: `gcc -Wall -Wextra -Iinclude tests/quality_v1_smoke.c -L../target/release -lsoneflow_ffi -lm -o quality_v1_smoke`
     - `macos-15`: `cc -Wall -Wextra -Iinclude tests/quality_v1_smoke.c -L../target/release -lsoneflow_ffi -lm -o quality_v1_smoke`
     - `windows-latest`: `cl /nologo /W3 /Iinclude tests\quality_v1_smoke.c /link /LIBPATH:..\target\release soneflow_ffi.dll.lib || exit /b 1`
  2. Diff of `quality_v1_smoke.c` confirms all 15 static assertions (3 `sizeof`, 3 alignment, 6 `offsetof`, 3 flag constants) preserve identical conditions and values, and runtime checks are unchanged; only an `#ifdef _MSC_VER` compatibility wrapper (`SNF_STATIC_ASSERT` / `SNF_ALIGNOF`) was added for MSVC's default C mode.
  3. Local MSVC negative probe ([`evidence/fixtures/static_assert_false.c`](evidence/fixtures/static_assert_false.c), asserting `1 == 2`) failed to compile under `cl /nologo /W3 /c` (exit `2`, `error C2118`, `error C2148`), confirming the MSVC macro enforces compile-time failures.
  4. Local release build of `soneflow-ffi` (exit `0`) plus compilation and execution of both `smoke.c` and `quality_v1_smoke.c` under MSVC `/W3` passed (exit `0`).
  5. Local `cmd /D /E:ON /V:OFF /S /C` probe empirically confirmed that without `|| exit /b 1`, a failing first command is masked by subsequent lines and returns exit `0`, whereas `|| exit /b 1` terminates immediately with exit `1`.
- **Evidence & Commands**:
  - CI FFI extract ([`evidence/v3-ci-ffi-extract.txt`](evidence/v3-ci-ffi-extract.txt))
  - MSVC static-assert negative probe & smoke logs ([`evidence/v3-static-assert-false.log`](evidence/v3-static-assert-false.log), [`evidence/v3-ffi-release-build.log`](evidence/v3-ffi-release-build.log), [`evidence/v3-msvc-smoke.log`](evidence/v3-msvc-smoke.log))
  - Windows `cmd` exit-code probe ([`evidence/v3-cmd-exit-probe.log`](evidence/v3-cmd-exit-probe.log))

---

### Criterion 4: `tools/arch_check.py` Cross-Crate CRAP Enforcement & Red-Then-Green Tests

- **Verdict**: **PASS**
- **Findings**:
  1. Commit sequence & red-then-green verification: `69fb2a6` touched only `tools/test_arch_check.py` (+47 lines, 3 new tests). Running `python -m unittest tools.test_arch_check -v` in isolated worktrees:
     - `69fb2a6` (RED): exit **1** (`Ran 34 tests`, `FAILED (failures=3)`), failing specifically on the 3 new tests (`test_other_workspace_crate_exceeding_crap_limit_fails`, `test_other_workspace_crate_is_counted_without_primary_scope_limits`, `test_unattributed_metric_is_reported_as_violation`).
     - `6939776` (GREEN): exit **0** (`Ran 34 tests`, `OK`).
  2. 12 synthetic `crap.json` fixture tests (`evidence/fixtures/case*.json`) verified `tools/arch_check.py`:
     - `case1_ffi_over_30` (FFI CRAP 31.0 > 30.0): exit **1**, `FAIL (1)`, `CRAP 31.0 > 30.0 ffi_high soneflow-ffi/src/lib.rs:10`, `crap per crate: soneflow: 2, soneflow-ffi: 1`.
     - `case2_ffi_under_30_high_cc` (FFI `src/core/probe.rs` CRAP 20.0, CC 25.0): exit **0**, `PASS`, `crap per crate: soneflow: 2, soneflow-ffi: 2`, primary `per_scope` unchanged (`{'core': 1, 'zwtv': 1}`).
     - `case3_outside_workspace`: exit **1**, `FAIL (1)`, `unattributed metric outside_fn ...: path is outside --src and declared workspace crates`.
     - `case4a_relative_paths_from_repo_cwd` / `case4c_abs_forward_slashes` / `case4d_abs_backslashes` / `case4e_case_diff_existing_file` / `case4f_case_diff_nonexistent_file`: all exit **0**, attributing the `soneflow-ffi` entry properly.
     - `case4b_relative_paths_from_other_cwd` (relative paths invoked from non-repo CWD): exit **1** (see Parking Lot #1).
     - `case5_cfg_test_file_excluded` (`soneflow/src/core/calc_slopes/checked_tests.rs` with CRAP 99.0): exit **0**, excluded as `cfg(test)`, `soneflow` count remains 2.
     - `case6_src_empty_ffi_present` (only FFI entry, 0 `--src` entries): exit **1**, `FAIL (3)`.
     - `case7_primary_crate_non_src_file` (`soneflow/tests/hash_gate.rs`): exit **1** (see Parking Lot #2).
  3. CI run `46330394075` `arch` job output: `crap: PASS`, `crap per crate: soneflow: 403, soneflow-ffi: 19`, `crap: 422 functions {'core': 42, 'zwtv': 311}`, max CRAP `20.0`.
- **Evidence & Commands**:
  - Red/green test logs ([`evidence/v1-red-69fb2a6.log`](evidence/v1-red-69fb2a6.log), [`evidence/v1-green-6939776.log`](evidence/v1-green-6939776.log))
  - Fixture execution & CI `arch` extract ([`evidence/v4-fixtures.log`](evidence/v4-fixtures.log), [`evidence/v4-ci-arch-extract.txt`](evidence/v4-ci-arch-extract.txt))

---

### Criterion 5: Product/Header Bitwise Invariance, `hash_gate`, & CI Green

- **Verdict**: **PASS**
- **Findings**:
  1. `git diff --stat 6a7d6b8..ec65778` modifies only 9 files (`.github/workflows/ci.yml`, `CHANGELOG.md`, `Cargo.lock`, `deny.toml`, `soneflow-ffi/tests/quality_v1_smoke.c`, `soneflow-py/Cargo.toml`, `soneflow-py/src/lib.rs`, `tools/arch_check.py`, `tools/test_arch_check.py`), all within Criteria 1–4.
  2. `git diff --quiet 6a7d6b8 ec65778 -- soneflow soneflow-ffi/src soneflow-ffi/include` exited **0**, with identical tree hashes across both commits:
     - `soneflow`: `5d8e4b315c40a777f01c9a17f8f85dffbd590b6e`
     - `soneflow-ffi/src`: `e618543aab78dd7f7b745b58d818800112f8ca1b`
     - `soneflow-ffi/include`: `ce5f18cb83456e88c5d59d2d19589055076dc0c9`
  3. Line-by-line diff of `.github/workflows/ci.yml` confirms no existing job, step, env flag, feature, or test list was removed or relaxed.
  4. CI run `46330394075`: all 15 jobs (`arch`, `coverage-aarch64`, 4× `ffi`, 4× `py`, 4× `test`, `tools`) checked out `ec657789ba629403ca0393bb332755f5c3aecd0d` and reached `Complete job` with zero error markers; `hash_gate` ran **asserted** on `ubuntu-latest` (4 configs) and `ubuntu-24.04-arm` (2 configs).
  5. All allowed local verification commands exited **0**:
     - `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`
     - `python -m unittest discover -s tools -v` (74 tests OK), `fnmetrics.py --check` (over limits: 0), `public_api.py --check` (266 lines), `doc_pairs.py --check`, `contract_tests.py` (111 tests)
     - `soneflow/`: `--lib` (143 passed), `--doc` (20 passed), `--doc --features internals` (20 passed), `--test hash_gate -- --nocapture` (1 passed, asserted `["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`), 10 default integration suites (34 passed, 1 ignored), 8 internals integration suites (44 passed, 1 ignored), `--example cli` (6 passed), `cargo doc --no-deps` (default and `internals`)
     - `soneflow-ffi/`: `cargo test --features test-panic` (17 + 6 = 23 passed)
- **Evidence & Commands**: [`evidence/v1-ci-diff.txt`](evidence/v1-ci-diff.txt), [`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt), and local command logs listed in [`commands.md`](commands.md).

---

## Findings

- **Blockers**: 0.
- **Corrections**: 0.
- **Parking Lot**:
  1. **`arch_check.py` relative-path CWD coupling**: When `--crap` JSON contains relative `file` paths and `arch_check.py` is invoked from outside the repo root (`case4b_relative_paths_from_other_cwd`), `Path(e["file"]).resolve()` resolves against CWD and reports `unattributed metric` (exit `1`). In CI `cargo crap` emits absolute paths and the tool runs from repo root.
  2. **`arch_check.py` primary crate non-`src/` paths**: `_crap_crates` skips `member == root` (`soneflow`), so any metric path in the primary crate outside `soneflow/src/` (e.g., `soneflow/tests/hash_gate.rs` in `case7`) is reported as `unattributed metric`. Currently `cargo crap` analyzes crate `src/` targets only.
  3. **Implementer report snapshot lag**: `inputs/implementer-report.md` reflects `7b9bddf` (claiming `push.branches: [main]` was removed), whereas `ec65778` restored `branches: [main]` and updated `CHANGELOG.md` accordingly.
  4. **`syn` duplicate-version warning**: `pyo3 0.30.1` pulls `syn 3.0.10` alongside existing `syn 2.0.119`, causing `cargo deny` to emit a duplicate warning under `multiple-versions = "warn"` while exiting `0`.
  5. **MSVC CP950 warning C4819**: Compiling `smoke.c`, `quality_v1_smoke.c`, and `include\soneflow.h` under a CP950 Windows locale emits pre-existing `warning C4819` without affecting compilation or test execution.

---

## Items Not Verified

1. **ISO 532-1 restricted materials and forbidden tests**: Per rules, did not run or read `annexb*`, `golden_*`, `stream_golden`, `annexb_validator` (including `--skip csv_`), `soneflow-py/tests/test_parity_mosqito.py`, `private/tools/iso_material_check.py`, or any test reading `data/` (no `data/` exists in this workspace).
2. **Local non-Windows hardware execution**: Local verification ran on Windows `x86_64`; Linux `x86_64`, Linux `aarch64`, and macOS `aarch64` results were verified from CI run `46330394075`.
3. **Benchmarks and mutation testing**: Per instructions, did not run `tools/bench_binding.py`, `cargo bench`, or `cargo-mutants`.
