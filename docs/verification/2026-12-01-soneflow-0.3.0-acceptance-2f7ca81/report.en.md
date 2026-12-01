# Independent Pre-Tag Acceptance Report: soneflow 0.3.0 (Neon)

- **Overall Verdict**: **FAIL** (1 blocker: A4 canary mutation found 1 non-equivalent mutant missed by the 7 whitelisted integration tests; see §A4 and §Findings)
- **Date**: 2026-12-01 (Asia/Taipei)
- **Verifier**: Gemini 4 Neon (independent verifier; assigned by user-approved exception on 2026-11-30 because dependencies, `redact_paths`, and Step 0 tool fixes in this release were implemented by Astra, avoiding self-verification)
- **Tested Commit**: `2f7ca8129a03eeace57f048d7648d14d9b974daf` (`2f7ca81`, branch `release/0.3.0`)
- **Baseline**: tag `v0.2.1` (`3cc93eb`)
- **Tested CI Run**: `46526039049` (`workflow_dispatch`, all 16 jobs green)
- **Execution Environment**: Windows 10 (x86_64, AMD Zen 2, 12 logical CPUs), `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, Python 3.11.9, `cargo-semver-checks 0.51.0`, `cargo-mutants 27.1.0`, `cbindgen 0.29.4`, MSVC Build Tools 2022 (`/W3`). All builds, snapshots, and scratch files stayed isolated inside `<WORK_DIR>`; the primary repo was never read or modified, and no ISO material or pre-existing `docs/verification/` files were touched.

## Summary Table

| ID | Criterion / Prerequisite | Verdict | Summary |
|---|---|---|---|
| A1 | Output invariance | **PASS** | Local Windows debug/release `hash_gate` (4 groups) and Python wheel N hashes all `asserted`; `simd_parity` passed; hunk-by-hunk diff audit of `v0.2.1..2f7ca81` found zero substantive x86_64 product changes; CI Linux x86_64/aarch64 `asserted`, macOS `dump only`. |
| A2 | Interface compatibility | **PASS** | `cargo-semver-checks 0.51.0` (`--baseline-rev v0.2.1` and `--baseline-root` both 229 checks pass, 0 violations); `public-api.txt` zero diff & `--check` passed; `soneflow.h` zero diff & `cbindgen 0.29.4` regen bit-identical; all 4 CI `py` jobs green, `requires-python` and `abi3-py39` unchanged. |
| A3 | Performance within upper bound | **PASS** | Single-threaded (`RAYON_NUM_THREADS=1`) 6-round interleaved run passed on first batch: `range / median` is 0.09%–1.99% (all ≤ 5%), and all four groups satisfy `candidate_median - base_median <= max(candidate_range, base_range)`. |
| A4 | CI trustworthiness | **FAIL** | Step 0 tools red/green & synthetic fixture **PASS**; `redact_paths.py` synthetic suite & CI `--strict` **PASS**; canary mutations: **15 caught, 1 missed** out of 16 (`core_band.rs:19:12`, non-equivalent Diffuse correction sign flip). CI's `cargo test --lib` catches it, but the 7 whitelisted integration tests (including `hash_gate`) miss it; classified as a blocker per §3. |
| A5 | Existing tests & CI green | **PASS** | `soneflow`, `soneflow-ffi` (including both MSVC `/W3` C smokes), `soneflow-py` (fmt/clippy), `tools` (155 unittests, `fnmetrics`, `doc_pairs`, `contract_tests`, `cargo deny`, local CRAP/`arch_check` excluding `annexb_validator`) all passed; all 16 CI jobs green. |
| R1 | Versioning | **PASS** | All three crates, `Cargo.lock`, and `CITATION.cff` are `0.3.0`; every remaining `0.2.1` hit (excluding `docs/verification`) is historical, a third-party crate version, or test data. |
| R2 | CHANGELOG 0.3.0 grounded | **PASS** | Every sentence verified against source, CI logs, MSRV tests, and A1/A2/A5 evidence; no stale draft items remain. |
| R3 | MSRV | **PASS** | All three crates declare `rust-version = "1.88"`; `+1.88.0` passes all targets (default & `internals`); `+1.87.0` fails (both normally and with `--ignore-rust-version` at `slice_as_chunks`), proving 1.88 is the true lower bound; docs consistent. |
| R4 | Documentation | **PASS** | ROADMAP, RELEASE-CHECKLIST, BEHAVIOUR-CONTRACTS (line 73 `detach`), and both READMEs are consistent; A3 single-thread medians are within 0.36%–0.79% of README (well under 10%). |
| R5 | Executable RELEASE-CHECKLIST items | **PASS** | Both default and `internals` release rlibs have exactly 20 `pow` relocations in `init_mp1_table_rn`; no draft wording; community templates and policy docs consistent; no local-only files, `data/`, credentials, or workstation paths staged. |
| U | User ISO tests & material check | Deferred to user | Listed under "Pending User Actions"; not a failure. |

---

## A1. Output Invariance — PASS

### (a) Local Windows `hash_gate` (debug & release, default features, `HASH_GATE_DUMP_ONLY` unset)
- `cargo test --test hash_gate -- --nocapture` (cwd `<WORK_DIR>/repo/soneflow`): exit **0**.
  - Tail: `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`, `test result: ok. 1 passed; 0 failed` (`evidence/a1a_hash_gate_debug.log`).
- `cargo test --release --test hash_gate -- --nocapture`: exit **0**.
  - Tail: `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`, `test result: ok. 1 passed; 0 failed` (`evidence/a1a_hash_gate_release.log`).

### (b) Local Python Wheel & Contract Suite
- Built `soneflow-0.3.0-cp39-abi3-win_amd64.whl` in an isolated venv `<WORK_DIR>/venv` (`VIRTUAL_ENV` cleared, `pip --no-cache-dir`, `maturin build --release`, exit **0**), installed it, and ran `pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP`: exit **0**, 47 passed.
- N-hash assertions (`evidence/a1b_pytest.log`):
  - `py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))`
  - `py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))`

### (c) `simd_parity`
- `cargo test --features internals --test simd_parity` (`REQUIRE_AVX2=1`): exit **0**, 2 passed (`nl_loudness_avx2_matches_scalar`, `filter_bank_avx2_matches_scalar`; `evidence/a1c_simd_parity.log`).

### (d) Frozen Hash Constant Diff Audit
- `git diff v0.2.1 2f7ca81 -- soneflow/tests/hash_gate.rs soneflow-py/tests/test_smoke.py` (exit **0**, `evidence/a1d_hash_diff.patch`):
  - `soneflow/tests/hash_gate.rs`: all 4 Windows x86_64 constants and all 4 Linux x86_64 constants are **unchanged**; `cfg` gates narrowed to `(target_os, target_arch = "x86_64")`, adding 2 Linux aarch64 scalar constants and explicit `asserted` / `dump only, not asserted` reporting.
  - `soneflow-py/tests/test_smoke.py`: all 4 `("linux", "x86_64")` and `("win32", "x86_64")` constants are **unchanged**; added `("linux", "aarch64")` entry and architecture helper.

### (e) Hunk-by-Hunk Source Diff Classification (`v0.2.1..2f7ca81`)
- `git diff v0.2.1 2f7ca81 -- soneflow/src soneflow-ffi/src soneflow-py/src` touches 15 files (0 files in `soneflow-ffi/src`; `evidence/a1e_src_diff.patch`):

| File | Category | Justification |
|---|---|---|
| `soneflow-py/src/lib.rs` | PyO3 API rename | 6 calls `py.allow_threads(...)` → `py.detach(...)` (PyO3 0.30 rename); no effect on core arithmetic. |
| `soneflow/src/core/calc_slopes/checked_tests.rs` | Non-x86_64 + test-only | Adds `#[cfg(target_arch = "aarch64")] #[test] fn rounding_rejection_..._aarch64`. |
| `soneflow/src/numeric_guard.rs` | Non-x86_64 + cfg attrs + test-only | Adds `#[cfg(target_arch = "aarch64")]` `rounding_bits` arm, `read/write_fpcr`/`fpsr`, and unit test; widens fallback cfg to `not(any(x86_64, aarch64))`. |
| `soneflow/src/zwtv/batch_checked/levels.rs` | cfg attrs + test-only | 2 `#[cfg(test)]` narrowed to `#[cfg(all(test, target_arch = "x86_64"))]`. |
| `soneflow/src/zwtv/batch_checked/nonlinear.rs` | cfg attrs + non-x86_64 | Gates `StageCtx::avx2` init with `#[cfg(target_arch = "x86_64")]`; adds `let _ = use_avx2;` on non-x86_64. |
| `soneflow/src/zwtv/batch_checked/shared.rs` | cfg attrs | Gates `StageCtx::avx2` field with `#[cfg(target_arch = "x86_64")]`. |
| `soneflow/src/zwtv/batch_checked/test_counters.rs` | Test-only + cfg attrs | Test-only counters module; adjusts `#[cfg(target_arch = "x86_64")]`. |
| `soneflow/src/zwtv/batch_checked/tests.rs` | Test-only + cfg attrs | Gates test `expect` attr, imports, and constants to `target_arch = "x86_64"`. |
| `soneflow/src/zwtv/nonlinear_decay/mod.rs` | cfg attrs | Gates module-level `expect(clippy::undocumented_unsafe_blocks)` to `target_arch = "x86_64"`. |
| `soneflow/src/zwtv/stream/denormal.rs` | cfg attrs + non-x86_64 + test-only | Gates `expect` to x86_64; adds `#[cfg(target_arch = "aarch64")] DenormalGuard` (FPCR FZ & FPCR/FPSR restore) and unit test. |
| `soneflow/src/zwtv/stream/mod.rs` | cfg attrs + test-only | Moves `impl PushHooks for HookCursor` into `#[cfg(test)] pub mod stream_hooks`; gates x86_64-only hook methods on `PushHooks`/`NoPushHooks`. |
| `soneflow/src/zwtv/stream/nl_stage.rs` | cfg attrs | Gates `expect` to x86_64; adds `#[cfg(any(target_arch = "x86_64", feature = "internals"))]` on `NlStage::advance`. |
| `soneflow/src/zwtv/stream/tol_stage.rs` | cfg attrs + test-only | Gates `expect`, x86_64-only constants/structs, and test helpers with `#[cfg(target_arch = "x86_64")]` / `#[cfg(all(test, target_arch = "x86_64"))]`. |
| `soneflow/src/zwtv/third_octave_levels/mod.rs` | cfg attrs | Gates module-level `expect` to `target_arch = "x86_64"`. |
| `soneflow/src/zwtv/third_octave_levels/scalar.rs` | cfg attrs + test-only | Adds x86_64 `cfg` gates to `sync_numeric_from`, test helpers, and `advance`. |

- **"Other" hunks: 0**. Every x86_64 compiled product code path is structurally identical to `v0.2.1`.

### (f) CI Logs (Run `46526039049`)
- `test (ubuntu-latest)` L1699: `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`
- `test (ubuntu-24.04-arm)` L7710: `hash gate: asserted ["scalar", "scalar mosqito_tail"]`
- `py (ubuntu-latest)` L9840/9843/9844: `asserted on ('linux', 'x86_64')`
- `py (ubuntu-24.04-arm)` L5883/5886/5887: `asserted on ('linux', 'aarch64')`
- `test (macos-15)` L6683 & `py (macos-15)` L3794/3797/3798: `dump only, not asserted` (expected; macOS has no frozen hashes)

---

## A2. Interface Compatibility — PASS

- **(a) `cargo-semver-checks` 0.51.0** (matching Step 0 CI pin):
  - `cargo semver-checks -p soneflow --default-features --baseline-rev v0.2.1 --release-type patch`: exit **0**, `Checked 229 checks: 229 pass, 31 skip`, `Summary no semver update required` (`evidence/a2a_semver_rev.log`).
  - `cargo semver-checks -p soneflow --default-features --baseline-root <WORK_DIR>/base --release-type patch`: exit **0**, identical pass (`evidence/a2a_semver_root.log`).
- **(b) `public-api.txt`**:
  - `git diff v0.2.1 2f7ca81 -- soneflow/public-api.txt`: empty (exit **0**).
  - `python tools/public_api.py --check`: exit **0**, `public_api: ok (266 lines)` (`evidence/a2b_public_api.log`).
- **(c) C Header `soneflow-ffi/include/soneflow.h`**:
  - `git diff v0.2.1 2f7ca81 -- soneflow-ffi/include/soneflow.h`: empty (exit **0**).
  - Regenerated with `cbindgen 0.29.4` using the LF blob `git show 2f7ca81:soneflow-ffi/cbindgen.toml` written outside the repo and compared byte-for-byte with `git show 2f7ca81:soneflow-ffi/include/soneflow.h`: both 12,586 bytes, SHA-256 `d15241c28cd21dd8405f37ed97b2fe01887d2e79f97490e11db462ebad6cb60a` (`BIT_IDENTICAL: True`, exit **0**; `evidence/a2c_cbindgen.log`).
- **(d) Python Contract & Metadata**:
  - All four CI `py` jobs (`windows-latest`, `ubuntu-latest`, `ubuntu-24.04-arm`, `macos-15`) succeeded.
  - `soneflow-py/pyproject.toml` has zero diff vs `v0.2.1` (`requires-python = ">=3.9"`); `soneflow-py/Cargo.toml` retains `features = ["abi3-py39", "extension-module"]`.

---

## A3. Performance Within Upper Bound — PASS

Measured on a quiet machine in the foreground with `RAYON_NUM_THREADS=1`, after `--no-run` pre-builds in isolated `CARGO_TARGET_DIR`s, in 6 interleaved rounds (`base1 → new1 → base2 → new2 → base3 → new3`). All four `estimates.json` timestamps updated in every round. Using `median.point_estimate` (converted to ms; raw JSONs and summary in `evidence/a3-batch1/`):

| Group | `v0.2.1` 3 rounds (ms) | `v0.2.1` median / range (rel) | `2f7ca81` 3 rounds (ms) | `2f7ca81` median / range (rel) | `cand − base` (ms) | Bound `max(range)` (ms) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| `zwtv_10s_t1/scalar/480000` | 180.414, 180.996, 179.764 | 180.414 / 1.232 (0.68%) | 180.057, 183.418, 179.834 | 180.057 / 3.584 (1.99%) | −0.357 | 3.584 | PASS |
| `zwtv_10s_t1/avx2/480000` | 90.496, 90.053, 89.749 | 90.053 / 0.747 (0.83%) | 89.379, 89.439, 89.356 | 89.379 / 0.082 (0.09%) | −0.674 | 0.747 | PASS |
| `stream_push_10s_480chunk/scalar` | 172.190, 171.521, 171.285 | 171.521 / 0.905 (0.53%) | 172.383, 171.390, 171.926 | 171.926 / 0.994 (0.58%) | +0.405 | 0.994 | PASS |
| `stream_push_10s_480chunk/avx2` | 73.351, 73.561, 73.205 | 73.351 / 0.356 (0.49%) | 73.506, 73.209, 73.244 | 73.244 / 0.297 (0.41%) | −0.107 | 0.356 | PASS |

- All four groups have `range / median` in **0.09%–1.99% ≤ 5%**; no batch rerun was triggered.
- All four groups satisfy the no-regression criterion `candidate_median - base_median <= max(candidate_range, base_range)`.

---

## A4. CI Trustworthiness — FAIL (1 Blocker)

### (1) Canary Mutations (`cargo-mutants 27.1.0`, dedicated clone `<WORK_DIR>/mut`, `--in-place`, debug)
- **Unmutated baseline**: With `HASH_GATE_DUMP_ONLY` unset, both default-feature and `--features internals` runs of `hash_gate` printed `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` (exit **0**; `evidence/a4_mut_baseline_def.log`, `evidence/a4_mut_baseline_int.log`).
- **Explicit whitelist enforcement**: Passed `--cargo-arg=--test --cargo-arg=<name>` with `-- --no-fail-fast`, verified via `baseline.log` that both `--no-run` and `cargo test` built and ran only the 7 whitelisted integration tests (`hash_gate`, `core_characterization`, `zup_eps`, `low_freq_correction`, `nl_zero_init`, `stream_contract`, `output_grid`), never compiling or running `annexb`, `annexb_validator`, `golden_*`, or `stream_golden`.
- **Selection rationale (16 mutants, 4 per output-path stage, mixing return-value and operator mutations)**:
  1. Third-octave filter bank: `soneflow/src/zwtv/third_octave_levels/coeffs.rs::intensity_to_db` (line 48, 4 mutants) — shared intensity-to-dB conversion across scalar/AVX2 and batch/stream.
  2. Main loudness: `soneflow/src/core/main_loudness/core_band.rs::excitation_level` (lines 17–19, 4 mutants) — per-band excitation level and Diffuse correction.
  3. Slopes: `soneflow/src/core/calc_slopes/walk.rs::Piece::area` (line 19, 4 mutants) — Bark slope trapezoid integration into total loudness N.
  4. Temporal weighting: `soneflow/src/zwtv/temporal_weighting.rs::TwState::advance` (lines 117, 129, 4 mutants) — x86_64 fast-path `0.47 * y_fast + 0.53 * y_slow` output weighting. (Note: an initial probe targeted `TwState::advance_checked`, which on x86_64 RN is bypassed in favor of `TwState::advance` and serves aarch64/fallback; a separate `--lib` check confirmed 7 unit tests catch `TwState::advance_checked`, `evidence/a4_mut_lib_check.log`.)
- **Result** (`evidence/a4_mut_final_run.log`, `evidence/a4-mut-final/outcomes.json`): exit **2**, **15 caught, 1 missed, 0 unviable, 0 timeout**; post-run `git status --short` and `git diff --exit-code` clean (exit **0**).
- **Analysis of the 1 missed mutant (Blocker B1)**:
  - Mutant: `soneflow/src/core/main_loudness/core_band.rs:19:12: replace += with -= in excitation_level` (`if field == FieldType::Diffuse { le += DDF_C[band]; }` → `le -= DDF_C[band];`).
  - **Equivalence**: **Non-equivalent**. `DDF_C` is non-zero across most critical bands, so negating it alters every `FieldType::Diffuse` loudness output.
  - **Why missed by the 7 whitelisted integration tests**: `hash_gate` only freezes `FieldType::Free` (no `FieldType::Diffuse` snapshot); `core_characterization` checks only structural properties (non-negativity, monotonicity, low-level zero) on Diffuse; `low_freq_correction` checks Diffuse only on band 0 where `DDF_C[0] = 0.0`; `output_grid` checks only frame counts.
  - **Supplemental CI check (`cargo test --lib`)**: Tested this exact mutant against CI's `cargo test --lib` (`evidence/a4_mut_lib_check.log`, `evidence/a4-mut-lib/outcomes.json`): **caught** (exit **0**) by two failing unit tests (`core::main_loudness::core_band::tests::diffuse_and_free_field_differ_only_by_ddf` at band 2 and `zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab`). Thus CI as a whole does guard Diffuse field, but `hash_gate` + the 7 whitelisted integration contract tests have a real coverage gap. Per §3, an uncaught non-equivalent mutant is a **blocker (FAIL)** unless explicitly accepted by the user.

### (2) Step 0 Checking Tools (Items 1–4, `73c8af5..3514416`) — PASS
- **Red/green commit reproduction** (isolated `git archive <rev> -- . ':!docs/verification'` + `python -m unittest discover -s tools -v`):
  - `813c0a0` (red 1): exit **1**, 149 tests, FAILED (failures=28, errors=1; `evidence/a4_s0_813c0a0.log`).
  - `ad4dfa3` (fix 1): exit **0**, 153 tests, OK (`evidence/a4_s0_ad4dfa3.log`).
  - `7835dd0` (red 2): exit **1**, 155 tests, FAILED (failures=2; `evidence/a4_s0_7835dd0.log`).
  - `359cea4` (fix 2): exit **0**, 155 tests, OK (`evidence/a4_s0_359cea4.log`).
  - `3514416` (CI `semver` job): `git show --stat 3514416` modifies only `.github/workflows/ci.yml` (+20/−3), adding `fetch-depth: 0`, `cargo-semver-checks@0.51.0`, and `git describe --tags --abbrev=0 --match 'v[0-9]*' HEAD^`.
- **Independent synthetic classifier fixture**: Tested comments, nested block comments, strings, raw strings containing `#[cfg(test)]`, `#[cfg(not(test))]`, `#[cfg(any(test, feature = "internals"))]`, product code following generic `#[cfg(test)]` functions, mixed product/test lines, and a non-test-gated file named `tests_util.rs` — `rust_source.TestClassifier` passed 10/10 assertions (exit **0**, `evidence/a4_classifier_fixture.log`).
- **`arch_check` & `arch_rules.toml` audit**: `tools/arch_check.py::check_diagnostics` (lines 220–238) allows unmatched files purely programmatically (`classifier.is_test_file(path)` or `rust-code-analysis-cli` reporting no functions, failing closed on error) with zero hardcoded filename lists; `git diff v0.2.1 2f7ca81 -- tools/arch_rules.toml` changes only a 2-line comment and keeps all limits identical to `v0.2.1`.
- **CI evidence**: In run `46526039049`, `semver` checked `soneflow v0.2.1 -> v0.3.0 (assume patch change)` (229 pass, not self-comparison); `arch` verified CRAP diagnostics (64 analyzed / 55 LCOV / 54 matched; all 10 `source_only` programmatically classified as `test-only module`).

### (3) `tools/redact_paths.py` Fixes (`ec65778..8f6fff6`) — PASS
- **Independent synthetic corpus** (fake names only, never using `docs/`; `evidence/a4_redact_probe.log`):
  - Positive cases: Windows drive path, quadruple backslashes, UNC, driveless `\Users\<name>`, `file:///C%3A/...`, spaced profile name, `C--Users-<name>`, `/home/<name>`, `/Users/<name>`, paths after/inside URLs, WSL `/mnt/d/...`, `<WORK_DIR>`, and 4 UTF-16 variants (LE/BE × BOM/no-BOM). Pre-redaction `--check --strict` exited **1** (17 findings); post-redaction `--check --strict` exited **0** (`clean`); second run was byte-identical (`IDEMPOTENT: True`).
  - Preservation cases: `repo:/soneflow-rs`, `https://api.github.com/users/octocat`, `\\d+`, `\\xe2\\x80\\x94`, `\\n\\t`, paths after placeholders, `/home/runner/...`, `/Users/runner/...` — all preserved untouched (`NEG_PRESERVED: True`, exit **0**).
  - `SKIP_DIRS` & `--strict` exit codes: files under `__pycache__` skipped without reading; `--check` exited **0**, `--check --strict` exited **2**.
  - All 4 documented known limitations matched behavior (`\\n\\t\file`, `<tag>\\srv\share\file`, odd-length UTF-16 undetected; UTF-8-decodable `.bin` matched).
- **CI evidence**: Run `46526039049` `tools` job L5266 ran `python tools/redact_paths.py --check --strict docs` → `clean` (exit **0**).

---

## A5. Existing Tests & CI Green — PASS

- **`soneflow`** (`REQUIRE_AVX2=1`, strictly data-free):
  - `cargo fmt --check` (0), `cargo clippy --all-targets -- -D warnings` (0), `cargo clippy --all-targets --features internals -- -D warnings` (0).
  - `RUSTDOCFLAGS=-D warnings` `cargo doc --no-deps` (0) and `--features internals` (0).
  - `cargo test --lib` (0, 143 passed), `cargo test --doc` (0, 20 passed), `cargo test --doc --features internals` (0, 20 passed), `cargo test --example cli` (0, 6 passed).
  - All 10 default-feature integration tests passed (0; `evidence/a5_soneflow_def_tests.log`); all 8 `--features internals` integration tests passed (0; `evidence/a5_soneflow_int_tests.log`).
- **`soneflow-ffi`**:
  - `cargo fmt --check` (0), `cargo clippy --all-targets --all-features -- -D warnings` (0), `cargo test --features test-panic` (0; `evidence/a5_ffi_test.log`), `cargo build --release` (0).
  - MSVC `/W3` compiled and executed `tests/smoke.c` (`smoke ok: frames=500 zwtv_n0=3.778508`) and `tests/quality_v1_smoke.c` (`PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback`), exit **0** (`evidence/a5_ffi_c_smoke.log`).
- **`soneflow-py`**: `cargo fmt --check` (0), `cargo clippy --all-targets -- -D warnings` (0); local pytest 47 passed (see A1(b)).
- **Tools & local CRAP / `arch_check`** (excluding `annexb_validator`):
  - `python -m unittest discover -s tools -v` (0, Ran 155 tests OK; `evidence/a5_tools_unittest.log`).
  - `python tools/fnmetrics.py --check` (0, over limits: 0; `evidence/a5_fnmetrics.log`).
  - `python tools/doc_pairs.py --check` (0, `ok`), `python tools/contract_tests.py` (0, `ok (111 tests)`), `cargo deny check advisories bans sources` (0, `advisories ok, bans ok, sources ok`).
  - `cargo llvm-cov` (without `annexb_validator`) + `cargo crap` (0) + `python tools/arch_check.py --crap ...` (0, all 7 categories PASS, 362 product functions: 343 soneflow + 19 soneflow-ffi, max CRAP 20.0; `evidence/a5_arch_check.log`).
- **CI Run `46526039049`**: all 16 jobs `success` (`coverage-aarch64`, 4×`test`, 4×`ffi`, 4×`py`, `tools`, `semver`, `arch`).

---

## R1–R5. Release Prerequisites

### R1. Versioning — PASS
- `soneflow/Cargo.toml`, `soneflow-ffi/Cargo.toml`, `soneflow-py/Cargo.toml`, `Cargo.lock` (all 3 workspace members), and `CITATION.cff` (`version: 0.3.0`) are all `0.3.0`.
- `git grep -n '0\.2\.1' -- . ':!docs/verification'` (exit **0**, `evidence/r1_grep_021.log`): every remaining match is historical (`CHANGELOG.md`, `README*`, `docs/ROADMAP*`, `tools/arch_rules.toml` comment), a third-party dependency version in `Cargo.lock` (e.g. `windows-link 0.2.1`), or a test fixture string in `tools/test_redact_paths.py`.

### R2. `CHANGELOG.md` 0.3.0 Grounded — PASS
- Checked every sentence in `CHANGELOG.md` lines 9–89:
  - "On x86-64, under round-to-nearest, output is bit for bit that of 0.2.1 built on the same machine": supported by the inference chain **A1(e)** (zero substantive x86_64 product code changes between `v0.2.1` and `2f7ca81`) combined with **A1(a)–(c)** (local debug/release `hash_gate`, Python N hashes, and `simd_parity`).
  - "The public API does not change": verified by A2(a)–(c).
  - "aarch64 (Linux, and macOS on Apple Silicon) now computes, on the checked scalar path...": verified by A1(e) (`numeric_guard.rs`, `denormal.rs`) and CI `ubuntu-24.04-arm`/`macos-15` logs.
  - Rust MSRV & history statements (`1.88`, `1.87` `u64::is_multiple_of`, `1.88` `<[T]>::as_chunks`, PyO3 0.30 `1.85`): verified directly by R3 (`+1.88.0`, `+1.87.0 --ignore-rust-version`, `+1.85.0 --ignore-rust-version`).
  - Documentation and Tools entries match the committed files, Step 0 commits, and CI logs; obsolete draft bullets ("not usable yet", "not covered by CI yet") are gone.

### R3. MSRV — PASS
- All three crate `Cargo.toml` files declare `rust-version = "1.88"`.
- Verified **all targets** on `rustc 1.88.0 (6b00bc388 2025-06-23)`:
  - `cargo +1.88.0 check --workspace --all-targets --locked`: exit **0** (`evidence/r3_msrv_188_ws.log`).
  - `cargo +1.88.0 check -p soneflow --all-targets --features internals --locked`: exit **0** (`evidence/r3_msrv_188_int.log`).
- Verified **one minor version lower** on `rustc 1.87.0 (17067e9ac 2025-05-09)` across **all targets**:
  - `cargo +1.87.0 check --workspace --all-targets --locked`: exit **101** (rejected by `rust-version = "1.88"`; `evidence/r3_msrv_187_ws.log`).
  - `cargo +1.87.0 check --workspace --all-targets --locked --ignore-rust-version`: exit **101**, compiler error `error[E0658]: use of unstable library feature 'slice_as_chunks'` at `soneflow\tests\common\mod.rs:78:31` (`evidence/r3_msrv_187_ignore.log`), proving 1.88 is the genuine technical lower bound.
  - Also verified `cargo +1.85.0 check -p soneflow --lib --locked --ignore-rust-version`: exit **101**, `unsigned_is_multiple_of` at `soneflow\src\zwtv\stream\emitter.rs:397,479` (`evidence/r3_msrv_185_ignore.log`).
- `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md`, and `README.zh-TW.md` all state Rust 1.88 or newer consistently.

### R4. Documentation — PASS
- `docs/ROADMAP.md` & `docs/ROADMAP.zh-TW.md`: current state is `0.3.0`; execution order marks 0.3.0 aarch64 CI complete and keeps sharpness + NEON as next main line; `synced 2026-11-30`.
- `docs/RELEASE-CHECKLIST.md` & `docs/RELEASE-CHECKLIST.zh-TW.md`: measured-results step references `0.3.0` in both English and Chinese halves; `synced 2026-11-30`.
- `docs/BEHAVIOUR-CONTRACTS.md` & `docs/BEHAVIOUR-CONTRACTS.zh-TW.md`: line 73 names `detach` (no test claimed, no new promises); `synced 2026-11-30`.
- `README.md` & `README.zh-TW.md`: "Measured results (0.3.0)" omits aarch64 timings, makes no unmeasured cross-architecture speed claims, and gives full date/environment metadata. Single-thread A3 medians vs README:
  - Batch scalar: `180.057 ms` vs `181.2 ms` (**0.63%** ≤ 10%)
  - Batch AVX2: `89.379 ms` vs `89.7 ms` (**0.36%** ≤ 10%)
  - Stream scalar: `171.926 ms` vs `173.3 ms` (**0.79%** ≤ 10%)
  - Stream AVX2: `73.244 ms` vs `73.6 ms` (**0.48%** ≤ 10%)

### R5. Executable RELEASE-CHECKLIST Items — PASS
- **`llvm-objdump -d -r`**: Inspected both default release rlib (`libsoneflow-53c5dc2457829c64.rlib`) and `--features internals` release rlib (`libsoneflow-d7d357f5b289032c.rlib`); `init_mp1_table_rn` has exactly **20 `IMAGE_REL_AMD64_REL32 pow` relocations** in each (exit **0**; `evidence/r5_llvm_objdump.log`).
- **Draft wording check**: `git grep -niE 'not yet announced as a public release|尚未對外宣布發布' -- README.md README.zh-TW.md` returned 0 hits (exit **1**).
- **Community & policy files**: Checked `THIRD_PARTY_NOTICES.md`, `CITATION.cff` (includes `aarch64` keyword and `version: 0.3.0`), `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/` templates (`pull_request_template.md`, `ISSUE_TEMPLATE/{config,bug_report,feature_request}.yml`), and `docs/GOLDEN-REGEN-SOP.md` — all consistent with `0.3.0`.
- **Repository hygiene**: `git ls-files` contains no `data/`, `private/`, credentials, or local-only files; CI `redact_paths.py --check --strict docs` printed `clean`.

---

## Findings (Categorized per AGENTS.md §3.4)

### Blockers (1)
- **B1 (A4 canary mutation test gap)**: `soneflow/src/core/main_loudness/core_band.rs:19:12` (`excitation_level` replacing `le += DDF_C[band]` with `le -= DDF_C[band]` under `FieldType::Diffuse`) is a **non-equivalent mutant** that was **missed** by the 7 whitelisted integration tests specified in §3 (`hash_gate`, `core_characterization`, `zup_eps`, `low_freq_correction`, `nl_zero_init`, `stream_contract`, `output_grid`). `hash_gate` only freezes `FieldType::Free`, leaving `FieldType::Diffuse` unpinned in the integration contract whitelist. Supplemental verification confirmed that CI's `cargo test --lib` **does** catch this mutant (`diffuse_and_free_field_differ_only_by_ddf` and `order4_downstream_restart_flush_and_due_ab` both fail). Per §3, an uncaught non-equivalent mutant is classified as a blocker (A4 = **FAIL**, overall = **FAIL**) unless explicitly accepted by the user.

### Correction Items (0)
- None.

### Parking Lot (2)
- **P1**: `CONTRIBUTING.md` lines 85–91 still state that `cargo crap` counts `#[cfg(test)]` test functions inside product files toward CRAP limits, which became outdated after Step 0 (`ad4dfa3`) and `CHANGELOG.md` line 88 (`tools/arch_check.py` now excludes test functions). Update in a future docs cleanup.
- **P2**: If the user accepts CI `--lib` coverage for Diffuse field (waiving B1 for 0.3.0), consider adding frozen `FieldType::Diffuse` hashes to `hash_gate` (or listing `diffuse_and_free_field_differ_only_by_ddf` in `BEHAVIOUR-CONTRACTS.md`) and including `--lib` in future canary mutation whitelists.

---

## Pending User Actions (Not Executed by Verifier)

1. **`data/` Rust tests** (at tested commit `2f7ca81` in the user's licensed working tree):
   ```powershell
   cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
   ```
2. **Python MoSQITo parity tests**:
   ```powershell
   python -m pytest soneflow-py/tests/test_parity_mosqito.py -v
   ```
3. **ISO material compliance check** (from the user's original repo root):
   ```powershell
   python private/tools/iso_material_check.py --check
   ```
4. **RELEASE-CHECKLIST antivirus scan**: Build and scan release DLL/static library and wheel with normal antivirus protection enabled, recording product, version, artifact SHA-256, and exact build command.

---

## Items Not Verified Locally

- **Linux x86_64, Linux aarch64, and macOS Apple Silicon execution**: This workstation is Windows x86_64; those three platforms were verified via the complete logs of CI run `46526039049`.
- **ISO 532-1 Annex B & MoSQITo golden `data/` tests, ISO material check, and antivirus scan**: Deferred to the user per AGENTS.md ISO AI restrictions and §5.
