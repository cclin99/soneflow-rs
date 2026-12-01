# Independent Acceptance Report: Verification Tools Round 2 (`fix/tools-gates-r2` @ `e897454`)

- **Reviewer**: Gemini 4 Neon (independent acceptance; approved by user on 2026-12-01 because this round was implemented by GPT-6 Astra)
- **Date**: 2026-12-01 (Asia/Taipei)
- **Commit Under Review**: `e897454efc2453c282f72acc0e86b249d075473c` (`e897454`, branch `fix/tools-gates-r2`)
- **Baseline**: `ab4b6df` (`main`, tag `v0.3.0`)
- **Commit Range**: `ab4b6df..e897454` (8 commits: `5645a3f`, `4588113`, `b928fae`, `9287ffd`, `8f096fe`, `76dfc05`, `0104a2b`, `e897454`)
- **CI Evidence**: workflow_dispatch run `46636376118` (input files `run-46636376118.json`, `run-46636376118.log`)
- **Local Environment**: Windows x86_64, `rustc 1.99.1`, `cargo 1.99.1`, Python `3.11.9` (locked deps `numpy 2.4.6`, `scipy 1.17.1`, `maturin 1.14.1`, `pytest 9.1.1`)

---

## Overall Verdict & Summary

- **Overall Verdict**: **PASS**
- **Blockers**: **0**

| # | Completion Criterion | Verdict | Summary Evidence |
|---|---|---|---|
| **V1** | Contract tests are genuinely collected | **PASS** | CI `contracts` read 24 JSONL inventories across 4 platforms, reporting `matched 111/111` and `ok (111 tests)`; all 5 aarch64-only references are confirmed in `ubuntu-24.04-arm` / `macos-15` logs (0 hits on x86_64); local reproduction matched `106/111` (missing only those 5 aarch64 refs, 0 ambiguous, 0 ignored); `ci.yml` args match execution commands verbatim; all 8 tool-level canaries (6 must-fail + 2 must-pass) behaved as expected; C1 (`b928fae`) and C4 (`0104a2b`) red-test failures reproduce the implementer's report with no weakened baseline assertions. |
| **V2** | Coefficient table & generator drift is caught by CI | **PASS** | CI `tools` passed `gen_tables.py --check` (`compared=601 unequal=99 max_relative_error=7.2494272242368075e-15 max_ulp_difference=53`); local locked-venv `gen_tables.py --check` gave `unequal=0` and bit-exact equality with `git show e897454:soneflow/src/tables_noct.rs`; all 5 tool-level canaries (`1e-9` fail, 3 ulp pass, `NOCT_DECIM_Q` fail, `FS` fail, `0.0 -> 1e-300` fail) behaved as expected; `1e-12` tolerance is quantitatively justified. |
| **V3** | Product output unchanged | **PASS** | `ab4b6df..e897454` modifies only `tools/`, `.github/workflows/ci.yml`, and `CHANGELOG.md` (8 files); zero diff across product code, product tests, Cargo/pyproject manifests, and bilingual contract docs (exit 0); local `hash_gate` (debug, default features) printed `asserted` (exit 0); all 17 CI jobs green with both Linux `test` and `py` jobs asserting hashes; all 9 `tools/` test files (209 tests) pass (exit 0); `cargo fmt --check` and `cargo clippy --workspace --all-targets -- -D warnings` both exit 0; `CHANGELOG.md` and tool docstrings match behavior. |
| **U** | User-executed ISO tests & material check | **Pending User Execution** | Per project rules and ISO license §7 b, the AI reviewer did not access ISO materials or run tests reading `data/`; does not count as a failure. Exact commands are listed below. |

### Blockers

None (0).

### Corrections (Non-Blocking)

1. **Understated ULP phrasing in `tools/gen_tables.py` docstring (line 9)**: The docstring states "math libraries that can differ by a few ulps", whereas observed Linux CI (`ubuntu-latest`) differs on 99 of 328 non-integer floats with a maximum of **53 ulp** (`7.25e-15` relative), due to filter synthesis conditioning (~40–50×). Recommend rewording to "can differ by tens of ulps (measured up to 53 ulp / 7.25e-15 relative on ubuntu-latest)".
2. **Stray short line wrap in `CHANGELOG.md` (lines 18–19)**: Minor wrapping break after `Check generated coefficient tables with` (cosmetic only; content matches actual behavior).

### Parking Lot (Out-of-Scope / Future Hardening, Non-Blocking)

1. **No platform/file completeness gate in CI `contracts` (potential false-green gap)**: `actions/download-artifact@v6` (`pattern: test-list-*`) and `contract_tests.py --lists` only require each reference to appear at least once across merged lists. If one runner (e.g., `windows-latest`) silently lost its artifact upload—or if one of the 4 collect steps in `test` were removed while the remaining `.jsonl` files still satisfied `if-no-files-found: error`—the sibling runner on the same architecture (e.g., `ubuntu-latest`) would still satisfy all 111 references, letting `contracts` pass while missing a platform-specific `ignored/skipped` regression. Recommend asserting the expected `(platform, step)` matrix (or all 24 expected files) in `contracts`.
2. **`tools/list_tests.py rust` does not forward libtest filter arguments after `--`**: `rust_records` passes `-- <args>` to `cargo test --no-run` (where Cargo ignores test-binary arguments) and then runs `[executable, '--list', '--format', 'terse']` without forwarding them. Safe today because the only collected `--` argument in `ci.yml` is `-- --nocapture` on `hash_gate` (not a filter), and `annexb_validator -- --skip csv_` is intentionally excluded. If a future collected step added `-- --skip <name>` or a filter, `list_tests.py` would still list the skipped test as active.
3. **Separate trailing step for `test_list_tests.py` in `tools` job**: `ci.yml` line 260 runs 8 `tools/test_*.py` modules and line 267 runs `tools/test_list_tests.py` separately. Both execute unconditionally in `tools`, so behavior is equivalent; combining them yields a single unified 209-test report.
4. **Abbreviated workstation directory prefixes in `tools/redact_paths.py`**: `WORK_DIR_NAME` only matches `(?:iso532|soneflow)[\w.-]*`, not abbreviated work directories; deliveries must therefore also be scanned manually for drive/work-dir prefixes beyond `redact_paths.py --check --strict`.

### Pending User Execution (U: ISO Material & `data/` Checks)

To be executed by the user locally in a working copy containing `data/` and `private/` (not executed and not accessed by this reviewer):

```bash
cargo test --manifest-path soneflow/Cargo.toml --test annexb
cargo test --manifest-path soneflow/Cargo.toml --test annexb_validator
cargo test --manifest-path soneflow/Cargo.toml --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

---

## 1. V1 Verification Details: Actual Contract Test Collection

### 1.1 CI Log Verification (`run-46636376118.log` / `run-46636376118.json`)

- Workflow run `46636376118` (`event=workflow_dispatch`, `headSha=e897454efc2453c282f72acc0e86b249d075473c`, `conclusion=success`).
- The `contracts` job downloaded `Total of 12 artifact(s) downloaded`, and `contract_tests.py --lists test-lists` read **24** `.jsonl` inventory files:
  - 4 platforms × `ffi.jsonl` (23 rows each)
  - 4 platforms × `pytest.jsonl` (47 rows each)
  - 4 platforms × 4 `test` files: `hash-gate.jsonl` (1 row each), `integration.jsonl` (36 on both aarch64 runners, 35 on both x86_64 runners), `internals.jsonl` (43 on both aarch64 runners, 45 on both x86_64 runners), `lib.jsonl` (118 on both aarch64 runners, 143 on both x86_64 runners).
- Output: `contract_tests: matched 111/111 references`, `contract_tests: ok (111 tests)`.
- **Verification of the 5 aarch64-only references** (see `commands/ci-run-46636376118-extract.txt`): searching the entire `run-46636376118.log` confirmed all 5 executed and passed **exclusively** in `test (ubuntu-24.04-arm)`, `test (macos-15)`, and `coverage-aarch64`, with 0 hits on `ubuntu-latest` or `windows-latest`:
  1. `soneflow/src/core/calc_slopes/checked_tests.rs::rounding_rejection_is_atomic_and_follows_domain_checks_aarch64` (`lib`)
  2. `soneflow/src/numeric_guard.rs::fpcr_rounding_modes_are_read_only` (`lib`)
  3. `soneflow/src/zwtv/stream/denormal.rs::guard_sets_fz_and_restores_fpcr_and_fpsr` (`lib`)
  4. `soneflow/tests/fp_environment.rs::push_and_flush_restore_fpcr_and_fpsr` (`integration`)
  5. `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_scalar_backend` (`internals`)

### 1.2 Local Reproduction (Windows x86_64)

Generated all 6 local inventories in `repo/` using the exact `ci.yml` arguments (saved under `lists/`; logs in `commands/v1-local-lists.txt`, `commands/v1-pytest-local.txt`, `commands/v1-contracts-local.txt`):

| Inventory | Exit Code | Rows | Notes |
|---|---:|---:|---|
| `lists/lib.jsonl` | 0 | 143 | Matches CI `windows-latest` |
| `lists/hash-gate.jsonl` | 0 | 1 | Matches CI |
| `lists/integration.jsonl` | 0 | 35 | Matches CI `windows-latest` |
| `lists/internals.jsonl` | 0 | 45 | Matches CI `windows-latest` |
| `lists/ffi.jsonl` | 0 | 23 | Matches CI |
| `lists/pytest.jsonl` | 0 | 47 | Built wheel with `maturin 1.14.1 --release`, ran 3 pytest files in clean venv (`47 passed`), Windows N hashes printed `asserted on ('win32', 'x86_64')` |

Running `python tools/contract_tests.py --lists <lists>`:
- Exit code: **1** (expected on Windows x86_64)
- Result: `contract_tests: matched 106/111 references`, `contract_tests: 5 problem(s)` — missing exclusively the 5 aarch64-only references above, **0 ambiguous, 0 ignored/skipped**.

### 1.3 CI Wiring Review (`git diff ab4b6df e897454 -- .github/workflows/ci.yml`)

- Every Cargo inventory step in `test` (`lib`, `hash-gate`, `integration`, `internals`) and `ffi` (`--features test-panic`) matches its corresponding execution step's Cargo arguments **verbatim**.
- Existing execution commands are unchanged except for adding `--junitxml=../test-lists/pytest.xml` to the `py` pytest invocation.
- Artifact upload names (`test-list-test-${{ matrix.os }}`, `test-list-ffi-${{ matrix.os }}`, `test-list-py-${{ matrix.os }}`) match `contracts`'s `pattern: test-list-*` and `path: test-lists`.
- `contracts` specifies `needs: [test, ffi, py]`, covering all three matrix jobs.
- Potential false-green wiring gaps are documented in Parking Lot items #1 and #2 (non-blocking for current scope).

### 1.4 Tool-Level Canaries (Isolated `canary` Snapshot, 8 Cases)

Each canary mutated exactly one location in a clean `git archive e897454` snapshot, regenerated only that step's inventory, evaluated `contract_tests.py --lists`, and restored the exact original bytes afterward. Full diffs, matching inventory rows, and outputs are saved in `canary/v1*.txt`. Because x86_64 locally always misses the 5 aarch64 refs against the full `BEHAVIOUR-CONTRACTS.md`, each canary was evaluated against both a minimal single-reference bilingual doc (verifying exit 0 vs exit 1) and the full `BEHAVIOUR-CONTRACTS.md` (verifying problem count delta 5→6 vs unchanged 5):

| ID | Single-Site Mutation | Target Reference | Single-Ref Exit (Exp) | Full-Doc Result | Key Diagnostic / Inventory Row |
|---|---|---|---|---|---|
| `v1a` | Rust integration test: comment out `#[test]` | `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection` | 1 (1) | 105/111, 6 problems | Absent from list; `missing (source/module/name rule)` |
| `v1b` | Rust integration test: add `#[ignore]` | Same | 1 (1) | 106/111, 6 problems | `ignored: true`; `ignored/skipped in windows-local/integration` |
| `v1c` | Rust integration test: wrap in `#[cfg(any())]` | Same | 1 (1) | 105/111, 6 problems | Absent from list; `missing (source/module/name rule)` |
| `v1d` | Rust unit test: add `#[ignore]` | `soneflow/src/sone2phon.rs::anchors_and_branch_monotonicity` | 1 (1) | 106/111, 6 problems | `ignored: true`; `ignored/skipped in windows-local/lib` |
| `v1e` | Python test: add `@pytest.mark.skip` | `soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_negative_sone` | 1 (1) | 106/111, 6 problems | `ignored: true`; `ignored/skipped in windows-local/pytest` |
| `v1f` | Python parametrized test: skip only 1 case (`4800`) | `soneflow-py/tests/test_smoke.py::test_zwtv_output_grid_contract` | 1 (1) | 106/111, 6 problems | Of 13 rows, only `case: "[4800]"` has `ignored: true`, 12 have `false`; `ignored/skipped in windows-local/pytest` (no ambiguity) |
| `v1g` | Reverse: Rust `///` doc comment between `#[test]` and `fn` | `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection` | **0 (0)** | 106/111, 5 problems | `ignored: false`; `ok (1 tests)` |
| `v1h` | Reverse: Rust `pub(crate) fn` | Same | **0 (0)** | 106/111, 5 problems | `ignored: false`; `ok (1 tests)` |

### 1.5 Red-Test History & Baseline Assertion Audit

- **C1 (`b928fae`)**: `git show --stat b928fae` touches only `tools/test_contract_tests.py` (1 file). Running `python -m unittest -v tools/test_contract_tests.py` on `git archive b928fae -- tools/` produced `Ran 29 tests ... FAILED (failures=2, errors=27)` (exit 1), matching every failure and error name reported in `astra-implementation.md` (see `commands/v1-red-c1-b928fae.txt`).
- **C4 (`0104a2b`)**: `git show --stat 0104a2b` touches only `tools/test_contract_tests.py` and `tools/test_list_tests.py` (2 files, +90/-0 lines). Running `python -m unittest -v tools/test_contract_tests.py tools/test_list_tests.py` on `git archive 0104a2b -- tools/` produced `Ran 44 tests ... FAILED (failures=18)` (exit 1), matching all 18 failure/subtest names reported in `astra-implementation.md` Resume 1 (see `commands/v1-red-c4-0104a2b.txt`).
- **Line-by-line review of deleted lines in `tools/test_contract_tests.py` (`ab4b6df..e897454`)**: Only 9 lines were deleted, all legitimate fixture adaptations to the new contract: replacing `#[ignore = "slow"]` with `#[cfg(all())]` in the `RUST` fixture (so `test_listed_tests_that_exist_pass` still exercises an extra attribute while `#[ignore]` is tested to fail by `test_rust_ignore` and `test_ignored_on_any_platform_fails`), updating the fixture path `py/test_stream.py` to `soneflow-py/tests/test_stream.py`, and passing `--lists` in `run_check`. All 6 original test methods and their assertions remain intact and unweakened.

---

## 2. V2 Verification Details: Coefficient Table & Generator Drift

### 2.1 CI Log Verification

In `run-46636376118.log`, the `tools` job installed `numpy-2.4.6 scipy-1.17.1` and ran `python tools/gen_tables.py --check`:
```text
compared=601 unequal=99 max_relative_error=7.2494272242368075e-15 max_ulp_difference=53
table up to date: /home/runner/work/soneflow-rs/soneflow-rs/soneflow/src/tables_noct.rs
```
This matches the coordinator's reported numbers digit-for-digit; job conclusion `success`.

### 2.2 Local Reproduction

In a locked venv (Python 3.11.9, `numpy 2.4.6`, `scipy 1.17.1`), `python tools/gen_tables.py --check` produced (see `commands/v2-gen-tables-local.txt`):
- Exit code: **0**
- Output: `compared=601 unequal=0 max_relative_error=0 max_ulp_difference=0`, `table up to date`
- Independent byte comparison of `generate().encode('utf-8')` against `git show e897454:soneflow/src/tables_noct.rs` confirmed **bit-exact equality across all 11449 bytes** (LF).

### 2.3 Tool-Level Canaries (Isolated `canary` Snapshot, 5 Cases)

Each canary mutated one location and restored exact original bytes afterward; full diffs and outputs are in `canary/v2*.txt`:

| ID | Single-Site Mutation | Exit (Exp) | Diagnostics |
|---|---|---|---|
| `v2a` | `tables_noct.rs` float shifted by `+1e-9` relative | 1 (1) | `compared=601 unequal=1 max_relative_error=1.0000000595736886e-09 max_ulp_difference=7207874` (line 11) |
| `v2b` | `tables_noct.rs` same float shifted by `+3 ulp` | **0 (0)** | `compared=601 unequal=1 max_relative_error=4.162115183646474e-16 max_ulp_difference=3`, `table up to date` |
| `v2c` | `NOCT_DECIM_Q` first element `10 -> 11` | 1 (1) | `compared=601 unequal=1 max_relative_error=0.090909090909090912` (line 6) |
| `v2d` | `gen_tables.py` `FS = 48001` without regenerating | 1 (1) | `compared=601 unequal=251 max_relative_error=0.00044059828408170179` (line 11) |
| `v2e` | `tables_noct.rs` coefficient `0.0 -> 1e-300` | 1 (1) | `compared=601 unequal=1 max_relative_error=1 max_ulp_difference=6032057205060441` (line 12) |

### 2.4 Evaluation of the `1e-12` Tolerance

- `tables_noct.rs` contains 601 numeric literals: 273 exact integer-valued literals (array lengths, `NOCT_DECIM_Q`, `CHEBY_QS`, and `0.0 / ±1.0 / ±2.0` SOS entries—all required to match exactly) and 328 non-integer floating-point coefficients (magnitudes `3.59e-09` to `2.00`).
- A 1-ulp input perturbation sensitivity test in the locked environment (`commands/v2-sensitivity-analysis.txt`) showed:
  - A **1-ulp** `(w1, w2)` perturbation to narrow-band 3rd-order bandpass `butter(3, (w1, w2), "bandpass", output="sos")` produces up to **42 ulp (`5.74e-15` relative)** change in `b0` (`~4.84e-08`), due to bandwidth cancellation `w2 - w1` raised to the 3rd power plus bilinear-transform pole-zero products.
  - A **1-ulp** `wn` perturbation to 8th-order lowpass `cheby1(8, 0.05, 0.8/q, output="sos")` produces up to **16 ulp (`2.61e-15` relative)** change in `b0` (`~2.02e-08`), due to 8th-power gain scaling.
- Therefore, 1–2 ulp transcendental differences (`pow`/`tan`/`sin`/`cos`/`sinh`/`cosh`) between Linux `glibc libm` and Windows `UCRT libm`, magnified by a ~40–50× synthesis condition number, fully explain `ubuntu-latest`'s observed `max_relative_error=7.25e-15` (53 ulp across 99/328 non-integer floats).
- Setting the threshold at `1e-12` provides ~**138× headroom** above observed platform rounding (avoiding false failures across minor glibc/OpenBLAS updates) while staying **>8 orders of magnitude below** meaningful parameter edits (e.g., `v2d` changing `FS` by 1 Hz causes `4.4e-4` error across 251 coefficients). Bitwise output stability remains independently gated by `hash_gate`. Assessment: **`1e-12` is sound and V2 holds**.

---

## 3. V3 Verification Details: Product Output Unchanged

1. **Zero Product Diff**:
   - `git diff --stat ab4b6df e897454 -- . ':!docs/verification'` lists only 8 files: `.github/workflows/ci.yml`, `CHANGELOG.md`, `tools/contract_tests.py`, `tools/gen_tables.py`, `tools/list_tests.py`, `tools/test_contract_tests.py`, `tools/test_gen_tables.py`, `tools/test_list_tests.py` (exit 0).
   - `git diff --exit-code ab4b6df e897454 -- soneflow/src soneflow/tests soneflow-ffi/src soneflow-ffi/tests soneflow-py/src soneflow-py/tests soneflow/Cargo.toml soneflow-ffi/Cargo.toml soneflow-py/Cargo.toml soneflow-py/pyproject.toml docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` produced no output and **exit 0**.
   - `docs/verification` also had zero diff across this range (exit 0).
   - Local `cargo fmt --check` exited **0**; `cargo clippy --workspace --all-targets -- -D warnings` exited **0** (see `commands/v3-diff-and-lint.txt`).
2. **Local `hash_gate`**: Running `cargo test --test hash_gate -- --nocapture` in `soneflow` (debug, default features, `HASH_GATE_DUMP_ONLY` unset) exited **0** and printed `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` (see `commands/v3-hash-gate-local.txt`).
3. **CI Record**: All 17 jobs `completed / success`.
   - `test (ubuntu-latest)`: `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`.
   - `test (ubuntu-24.04-arm)`: `hash gate: asserted ["scalar", "scalar mosqito_tail"]`.
   - `py (ubuntu-latest)`: `py-contract zero/mosqito_tail: ... (asserted on ('linux', 'x86_64'))`, `47 passed`.
   - `py (ubuntu-24.04-arm)`: `py-contract zero/mosqito_tail: ... (asserted on ('linux', 'aarch64'))`, `47 passed`.
   - `windows-latest` and `macos-15` `test`/`py` jobs printed `dump only, not asserted` as designed.
4. **Tools Unit Tests**: Local locked venv `python -m unittest discover -s tools -p "test_*.py" -v`: **Ran 209 tests, OK, exit 0** (see `commands/v3-tools-unittest.txt`), matching CI `tools` (199 + 10 = 209 tests).
5. **Documentation & Docstring Consistency**:
   - `CHANGELOG.md` (`Unreleased`) accurately reflects inventory-based `contract_tests`, parameterized test identity / class paths / per-case skip failure, same-platform/step ambiguity semantics, and `gen_tables --check` rules.
   - Docstrings in `tools/list_tests.py`, `tools/contract_tests.py`, and `tools/gen_tables.py` match CLI and implementation behavior (except the minor "a few ulps" wording in `gen_tables.py`, recorded as Correction #1).

---

## 4. Redaction & Integrity Verification

- This delivery folder includes `.gitattributes` (`* -text`), and all files use UTF-8 encoding with LF line endings.
- No ISO material, official program snippets, `data/` content, or copies of `inputs/` are included.
- Execution of `python repo/tools/redact_paths.py <delivery_dir>` and `python repo/tools/redact_paths.py --check --strict <delivery_dir>`:
  - `redact_paths.py <delivery_dir>`: exit code **0**, `0 file(s) changed` (abbreviated workstation paths outside `redact_paths.py`'s built-in rules were normalized during packaging), **skipped = 0**.
  - `redact_paths.py --check --strict <delivery_dir>`: exit code **0**, output `clean`, **skipped = 0** (no skipped files).
  - Additional manual/regex scan across every file in the delivery folder for drive letters, usernames, and abbreviated workstation directory names confirmed 0 remaining occurrences.
- `MANIFEST.sha256` was computed **after** final redaction and report finalization, covering every file in the delivery folder except `MANIFEST.sha256` itself.
