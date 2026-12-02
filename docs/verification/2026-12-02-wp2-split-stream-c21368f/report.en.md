# WP2 Split `soneflow/src/zwtv/stream/mod.rs` — Independent Verification Report

- **Overall Verdict**: **PASS** (V1–V4 all **PASS**; U "User's ISO material tests and private check" is reserved for the user by license rule, listed under "Pending User Execution", and is not a failure)
- **Verification Date**: 2026-12-02 (Asia/Taipei)
- **Independent Verifier**: Gemini 4 Neon (assigned by the user on 2026-12-02 because GPT-6 Astra implemented this round)
- **Candidate Commit**: `c21368fa3d4cfccc122e88f696a9146cc688b89a` (`c21368f`, branch `refactor/wp2-split-stream`)
- **Baseline Commit**: `f7dc8df466543388f324e8aef63d3eecfab60bc6` (`f7dc8df`, `main`)
- **Commits Under Review** (`f7dc8df..c21368f`, 3 commits):
  - `4f0625e085cf8a6b7a9486377490ad0894ae1dc3`: `refactor(stream): extract test modules`
  - `1a603acd623863fb7943c61051b71f5595bb0600`: `refactor(stream): split checked and speculative controllers`
  - `c21368fa3d4cfccc122e88f696a9146cc688b89a`: `docs(arch): describe the stream module split`
- **CI Evidence**: `run-46678243006.json`, `run-46678243006.log` (`workflow_dispatch`, 17/17 jobs `completed / success`)
- **Local Environment**: Windows x86_64, `rustc 1.99.1 (58cf8f9c3 2026-10-13)` (`x86_64-pc-windows-msvc`, LLVM `23.1.1`), `cargo 1.99.1 (5f94df478 2026-08-27)`, `rustfmt 1.10.0-stable (58cf8f9c3 2026-10-13)`, `Python 3.11.9`

---

## Verdict Summary

| Criterion | Summary | Verdict | Blockers |
|---|---|---|---|
| **V1** | Bitwise-identical output (verbatim move, no hash refreeze, local `hash_gate` asserted, all 4 CI platforms & local suites pass, identical test list) | **PASS** | 0 |
| **V2** | Line-count headroom & all existing gates pass (740 limit unchanged, `mod.rs` 230 ≤ 350, others ≤ 550, `arch_check`/CRAP/`source_only`/`fnmetrics`/`fmt`/`clippy`/`doc` pass without new exemptions) | **PASS** | 0 |
| **V3** | Unchanged public interface (`public-api.txt`, `public_api.py`, `semver`, `cbindgen` header, `BEHAVIOUR-CONTRACTS*`, `contracts` 111/111) | **PASS** | 0 |
| **V4** | No performance regression (independent foreground re-measurement per `prereg.md` §2; Batch 1 passes 4/4 arms with max noise ratio 0.0102 ≤ 0.05) | **PASS** | 0 |
| **U** | User's own ISO material tests and private checker | **Pending User Execution** | — |

- **Blockers**: None (0).
- **Correction Items (non-blocking)**:
  - **C1**: Brief §3.3 item 3 stated that `ffi`'s `header up-to-date (cbindgen regen + diff)` step passed on all four CI platforms. Direct inspection of `.github/workflows/ci.yml:292–296` and `run-46678243006.log` shows that this step is gated by `if: matrix.os == 'ubuntu-latest'` and therefore ran only on `ffi (ubuntu-latest)` (L4621–4631); the other three platforms do not execute that step, though all four platforms pass `cargo test --features test-panic` (`17 + 6`) and native C smoke tests against the committed `include/soneflow.h`, and `soneflow-ffi/include` has zero diff from `f7dc8df`. V3 remains PASS.
  - **C2**: The delegator's helper script `claude-wp2_check.py` exits 0 but has lexical and automation blind spots (detailed in §1.1.7). Independent structural verification (`move-check/independent_move_check.py`) closed all of these gaps and confirmed zero defects in `c21368f`.
- **Parking Lot (non-blocking, out of scope)**:
  - **P1**: `arch` and `coverage-aarch64` run `hash_gate` under `cargo llvm-cov` without `--nocapture`, so their logs record `test result: ok. 1 passed` without printing the `hash gate: asserted [...]` line (verbatim asserted lines are captured in `test (ubuntu-latest)` and `test (ubuntu-24.04-arm)`).
  - **P2**: After the split, the largest product file under `stream/` is `emitter.rs` (437 code lines), still well below the 550 and 740 limits; no WP2 action needed.

---

## Pending User Execution (U: ISO Material Tests & Private Check)

Under ISO license §7 b, AI agents must not open, quote, or execute any program or test that reads `data/` or official ISO materials. Please run the following on your local working copy at `c21368f` where `data/` and `private/` are present:

```bash
# 1a. Rust integration tests reading data/ (default features, run in soneflow/)
cargo test --test annexb --test annexb_validator

# 1b. Rust integration tests reading data/ (requires internals feature, run in soneflow/)
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden

# 2. Python MoSQITo parity test reading data/ (run in repo root)
pytest soneflow-py/tests/test_parity_mosqito.py

# 3. Private ISO material check (run in repo root)
python private/tools/iso_material_check.py --check
```

---

## 1. V1: Bitwise-Identical Output (PASS)

### 1.1 Independent Verbatim-Move Audit

An independent verifier (`move-check/independent_move_check.py`) was written from scratch to read git blobs directly (`git show f7dc8df:...` and `git show c21368f:...`, avoiding working-tree CRLF), with no hardcoded line ranges, proper Rust lexing (hash-matched raw strings and nested block comments), and structural brace-balanced item parsing. Results (`move-check/independent_move_check.log`, `move-check/independent_move_report.json`, **exit code 0**):

1. **1-to-1 item bijection**: Old `mod.rs` decomposed into 40 product items (top-level structs/traits/types/impls/fns and `impl ZwtvStream` methods) plus 3 inline test modules; **40/40 matched 1-to-1** in `c21368f` with zero missing, duplicate, or extra items. All 9 changed git blobs contain **0 CR (`\r`) bytes**.
2. **Every token difference enumerated** (no silent pre-normalization):
   - **Added `pub(super)`**: **17 sites**, every one at a valid item/field visibility site; zero `pub(crate)`, `pub(in ...)`, `pub(self)`, or newly added `pub` (global visibility delta `{'pub': 0, 'pub(super)': 17}`):
     - `checked.rs` (3): `L12 pub(super) fn push_checked`, `L45 pub(super) fn filter_fault`, `L80 pub(super) fn push_checked_range_on_kernel`
     - `fast_x86.rs` (1): `L17 pub(super) fn push_speculative`
     - `sink.rs` (5): `L6 pub(super) struct FrameSink`, `L7 pub(super) out`, `L8 pub(super) quality`, `L9 pub(super) written`, `L15 pub(super) fn rest`
     - `push_hooks.rs` (8): `L9 pub(super) struct Due`, `L10 pub(super) tol`, `L11 pub(super) downstream`, `L16 pub(super) const fn all_true`, `L25 pub(super) type DueSlot` (`x86_64`), `L27 pub(super) type DueSlot` (`not(x86_64)`), `L33 pub(super) trait PushHooks`, `L66 pub(super) struct NoPushHooks`
   - **Trailing comma diffs**: **1 site** — `checked.rs:49` (old `mod.rs:1004`), where adding `pub(super)` caused rustfmt to wrap `filter_fault`'s parameter list and append a trailing comma after `transaction: &mut bool` (function parameter list, not a 1-tuple).
   - **Other token diffs**: **0**.
   - **String literals**: All 175 string literals across the 40 product items and 3 test modules match 100% (0 added, 0 removed, 0 multiline strings). Globally, +2 `"x86_64"` literals come exclusively from the two new `#[cfg(all(test, target_arch = "x86_64"))]` test `use` attributes in `mod.rs`.
3. **Non-item structural residue** (enumerated per file):
   - `mod.rs`: `L1–L7` module doc comment (one added sentence describing the four new modules), `L9–L21` `mod` declarations (added `checked`, `#[cfg(target_arch = "x86_64")] mod fast_x86`, `push_hooks`, `sink`), `L23–L26` existing `pub use`, `L28–L44` `use` items (including 4 test-only `use` statements for `Due`, `DueSlot`, `SpecEmission`, `TolKernel`), `L46–L52` & `L477–L488` out-of-line test module declarations, `L125..L392` `impl ZwtvStream { ... }` shell.
   - `checked.rs`: `L1–L7` seven `use` lines, `L9..L60` `impl super::ZwtvStream { ... }` shell.
   - `fast_x86.rs`: `L1–L9` eight `use` lines (including `L5–L6 #[cfg(test)] use super::test_stream_hooks;`), `L11..L191` `impl super::ZwtvStream { ... }` shell.
   - `sink.rs`: `L1–L2` two `use` lines (`super::diagnostics::FrameQualityV1`, `super::frame::StreamFrame`).
   - `push_hooks.rs`: `L1–L4` three `use` lines (including `#[cfg(target_arch = "x86_64")] use super::emitter::DownstreamDue;`).
4. **Three extracted test modules**:
   - `test_stream_hooks.rs`: 814 → 814 tokens, 0 comma diffs, 0 other diffs, equal attributes & strings, 0 multiline strings; dedent + `rustfmt --edition 2021` is byte-identical (3,157 bytes).
   - `stream_hooks.rs`: 1,382 → 1,382 tokens, 0 comma diffs, 0 other diffs, equal attributes & strings, 0 multiline strings; dedent + rustfmt is byte-identical (6,730 bytes).
   - `tests.rs`: 6,738 → 6,738 tokens, 0 comma diffs, 0 other diffs, equal attributes & strings, 0 multiline strings; dedent + rustfmt is byte-identical (36,450 bytes).
5. **Attribute preservation**: Every `#[inline(always)]`, `#[inline]`, `#[cold]`, `#[inline(never)]`, `#[cfg(...)]`, `#[cfg_attr(...)]`, `#[allow(...)]`, `#[expect(...)]`, and `#[derive(...)]` on all 40 product items and 3 test modules matches 1-to-1 (0 missing, 0 extra).
6. **Untouched sibling files**: All 9 existing sibling files in `stream/` (`containment_tests.rs`, `denormal.rs`, `diagnostics.rs`, `diagnostics/coverage.rs`, `emitter.rs`, `frame.rs`, `nl_stage.rs`, `reference.rs`, `tol_stage.rs`) have identical SHA-256 to `f7dc8df`.
7. **Critique of delegator script `claude-wp2_check.py`** (re-run logged in `move-check/claude_wp2_check.log`, exit code 0):
   - **Raw string regex bug**: `r\#*"(?:.|\n)*?"\#*` does not match equal `#` counts on opening and closing delimiters and would mis-tokenize raw strings containing `"`.
   - **Indiscriminate trailing comma stripping**: `normalise()` removes every `,` before `)]}`, which would silently mask a semantic 1-tuple change `(x,)` → `(x)`.
   - **Number/comment lexer gaps**: `(?P<num>\d[\w.]*)` merges range literals like `0..10` into one token; nested `/* /* */ */` block comments are unsupported.
   - **Hardcoded ranges & manual checks**: `ITEMS` hardcodes 38 line spans; `find()` returns only the first match per file; test-module dedent does not guard against multiline string literals; sections B/C/D (residue, visibility, attributes) print for manual reading without automated assertions. All of these gaps were eliminated in `independent_move_check.py`.

### 1.2 Scope & Frozen Hash Constants

- `git diff --stat f7dc8df c21368f` (exit 0): exactly 9 files — 8 under `soneflow/src/zwtv/stream/` (`mod.rs`, `checked.rs`, `fast_x86.rs`, `push_hooks.rs`, `sink.rs`, `stream_hooks.rs`, `test_stream_hooks.rs`, `tests.rs`) and `tools/arch_rules.toml`.
- `git diff --exit-code f7dc8df c21368f -- soneflow/tests soneflow/benches soneflow/Cargo.toml Cargo.lock soneflow-ffi soneflow-py .github docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md`: **exit 0** (empty diff).
- Frozen constants in `soneflow/tests/hash_gate.rs` and `soneflow-py/tests/test_smoke.py` are completely unchanged (explicit `git diff --exit-code` exit 0).

### 1.3 Local Tests & `hash_gate` Assertion

Environment: `REQUIRE_AVX2=1`, `HASH_GATE_DUMP_ONLY` unset, `CARGO_TARGET_DIR=<WORK_DIR>\t-test`, `--offline` (logs in `commands/v1_*.log`):

| Command | Exit | Passed | Failed | Ignored | Notes |
|---|---:|---:|---:|---:|---|
| `cargo test --offline --test hash_gate -- --nocapture` | 0 | 1 | 0 | 0 | Verbatim: `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` |
| `cargo test --offline --lib` | 0 | 143 | 0 | 0 | — |
| `cargo test --offline --lib --features internals` | 0 | 143 | 0 | 0 | — |
| `cargo test --offline --doc` | 0 | 20 | 0 | 0 | — |
| `cargo test --offline --doc --features internals` | 0 | 20 | 0 | 0 | — |
| CI list 1 (10 default-feature `--test` targets) | 0 | 34 | 0 | 1 | `dump_py_bitwise_contract_hashes` (`py_contract_dump.rs:23`, confirmed `#[ignore]` at `f7dc8df`) |
| CI list 2 (8 `--features internals` `--test` targets) | 0 | 44 | 0 | 1 | `silence_throughput_within_20pct_of_sine` (`stream_contract.rs:232`, confirmed `#[ignore]` at `f7dc8df`) |
| `cargo test --offline --example cli` | 0 | 6 | 0 | 0 | — |

- **Test list invariance (`--lib -- --list`)**:
  - Default features: `f7dc8df` 143 vs `c21368f` 143 — identical sets (0 added, 0 removed).
  - `--features internals`: `f7dc8df` 143 vs `c21368f` 143 — identical sets (0 added, 0 removed).

### 1.4 CI Run Audit (Run `46678243006`)

- **17 jobs**: all `completed / success` — `test` (×4), `ffi` (×4), `py` (×4), `coverage-aarch64`, `arch`, `semver`, `tools`, `contracts`.
- **Rust `hash_gate` verbatim lines**:
  - `test (ubuntu-latest)` (L8970): `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` (asserted).
  - `test (ubuntu-24.04-arm)` (L10716): `hash gate: asserted ["scalar", "scalar mosqito_tail"]` (asserted).
  - `test (windows-latest)` (L6085) & `test (macos-15)` (L7167): `hash gate: dump only, not asserted (no frozen snapshot for this environment, or HASH_GATE_DUMP_ONLY=1)` (dump only by design; not counted as evidence).
- **Python hash assertions (`py` jobs, 47 passed on each platform)**:
  - `py (ubuntu-latest)` (`HASH_GATE_DUMP_ONLY: 0`, L2344–2345, L2392, L2395–2396): `test_bitwise_contract_n_and_time_axis` & `test_bitwise_contract_mosqito_tail_init` both `PASSED`, printing `(asserted on ('linux', 'x86_64'))` (not dump only).
  - `py (ubuntu-24.04-arm)` (`HASH_GATE_DUMP_ONLY: 0`, L8044–8045, L8092, L8095–8096): both `PASSED`, printing `(asserted on ('linux', 'aarch64'))` (not dump only).
  - `py (windows-latest)` (L11649–11653) & `py (macos-15)` (L9902–9906): `(dump only, not asserted, ...)` (by design; not counted as evidence).
- **Four-platform stream test counts (all > 0, no zero-test runs)**:

| Platform | `--lib` | `stream_contract` | `stream_scalar` | `stream_alloc` | `ffi` (`ffi.rs` + `quality_v1.rs` + C smoke) | `py` (`test_smoke` + `test_stream` + `test_quality_v1`) |
|---|---:|---:|---:|---:|---|---|
| `ubuntu-latest` (x86_64) | 143 | 10 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + gcc smoke ok | 47 passed |
| `windows-latest` (x86_64) | 143 | 10 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + MSVC smoke ok | 47 passed |
| `ubuntu-24.04-arm` (aarch64) | 118 | 9 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + gcc smoke ok | 47 passed |
| `macos-15` (aarch64) | 118 | 9 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + cc smoke ok | 47 passed |

### 1.5 Cell-by-Cell Check Against `prereg.md` §1 (11 Cells)

| # | Cell Summary | Evidence | Asserted / Dump-Only | Verdict |
|---|---|---|---|---|
| 1 | Local Windows x86_64 `hash_gate` (scalar + AVX2 × both init modes) | `commands/v1_hash_gate.log` (exit 0, verbatim 4-arm asserted line) | Asserted | **PASS** |
| 2 | CI `ubuntu-latest` `hash_gate` (`test` & `arch` jobs) | `run-46678243006.log` L8970 (verbatim 4-arm asserted); L12344–12345, L12567–12572 (`arch` with `REQUIRE_AVX2=1`, `HASH_GATE_DUMP_ONLY=0`, 1 passed) | Asserted | **PASS** |
| 3 | CI `ubuntu-24.04-arm` `hash_gate` (`test` & `coverage-aarch64`) | `run-46678243006.log` L10716 (verbatim 2-arm asserted); L469, L661 (`coverage-aarch64` with `HASH_GATE_DUMP_ONLY=0`, 1 passed) | Asserted | **PASS** |
| 4 | CI `windows-latest`, `macos-15` `hash_gate` | `run-46678243006.log` L6085, L7167 | Dump-only (`HASH_GATE_DUMP_ONLY=1`, not evidence) | N/A (by design) |
| 5 | CI `ubuntu-latest`, `ubuntu-24.04-arm` Python bitwise contract | `run-46678243006.log` L2392–2396 (`linux/x86_64`), L8092–8096 (`linux/aarch64`) | Asserted | **PASS** |
| 6 | CI `windows-latest`, `macos-15` Python bitwise contract | `run-46678243006.log` L11649–11653, L9902–9906 | Dump-only (not evidence) | N/A (by design) |
| 7 | 4 CI platforms + local stream-vs-batch (`stream_contract`, `stream_scalar`, `--lib`) | All 4 CI platforms passed (table above); local `v1_test_lib_*.log` (143), `v1_test_ci_list2_internals.log` (10 + 1) | Asserted (bitwise) | **PASS** |
| 8 | 4 CI platforms Rust-vs-C (`ffi`) and Rust-vs-Python (`py`) | All 4 CI platforms `ffi` 17 + 6 passed + C smoke ok; `py` 47 passed (`test_stream.py`, `test_quality_v1.py`) | Asserted | **PASS** |
| 9 | 4 CI platforms remaining test lists (`stream_alloc`, `stream_no_rayon`, `stream_fault_rt`, `simd_parity`, `simd_dispatch`, `fp_environment`, etc.) | All 4 CI platforms passed (all > 0); local `commands/v1_test_ci_list{1,2}_*.log` passed | Asserted | **PASS** |
| 10 | User's machine `data/`-reading tests (ISO material) | Prohibited for AI | Asserted (pending) | **Pending User Execution** |
| 11 | Test-list invariance (`--lib -- --list` ×2) + `contracts` 111/111 | `commands/v1_list_*.log` (143 == 143 identical sets); CI `contracts` L13228–13229 (`matched 111/111`, `ok (111 tests)`) | Asserted | **PASS** |

---

## 2. V2: Line-Count Headroom & All Existing Gates Pass (PASS)

### 2.1 `arch_check.py` Code Lines & File Classification

Executed `python tools/arch_check.py --skip-crap --json ...` on both `c21368f` and `f7dc8df` (both **exit code 0**, `commands/v2_arch_check_new.log`, `commands/v2_arch_check_base.log`). All `zwtv/stream/` entries in `info.code_lines`:

| File (relative to `soneflow/src/`) | Baseline `f7dc8df` | Candidate `c21368f` | Limit |
|---|---:|---:|---|
| `zwtv/stream/mod.rs` | 614 | **230** | ≤ 350 (PASS) |
| `zwtv/stream/checked.rs` | — | **127** | ≤ 550 (PASS) |
| `zwtv/stream/fast_x86.rs` | — | **183** | ≤ 550 (PASS) |
| `zwtv/stream/push_hooks.rs` | — | **89** | ≤ 550 (PASS) |
| `zwtv/stream/sink.rs` | — | **17** | ≤ 550 (PASS) |
| `zwtv/stream/emitter.rs` | 437 | 437 | ≤ 550 (PASS) |
| `zwtv/stream/tol_stage.rs` | 350 | 350 | ≤ 550 (PASS) |
| `zwtv/stream/diagnostics.rs` | 255 | 255 | ≤ 550 (PASS) |
| `zwtv/stream/nl_stage.rs` | 180 | 180 | ≤ 550 (PASS) |
| `zwtv/stream/denormal.rs` | 64 | 64 | ≤ 550 (PASS) |
| `zwtv/stream/diagnostics/coverage.rs` | 57 | 57 | ≤ 550 (PASS) |
| `zwtv/stream/reference.rs` | 36 | 36 | ≤ 550 (PASS) |
| `zwtv/stream/frame.rs` | 30 | 30 | ≤ 550 (PASS) |
| `test_stream_hooks.rs`, `stream_hooks.rs`, `tests.rs`, `containment_tests.rs` | absent | **absent** | Must not be counted as product files (PASS) |

### 2.2 Module Dependency Graph (`module_graph.py`)

Executed `python tools/module_graph.py soneflow/src` (**exit code 0**, `commands/v2_module_graph.log`):
- `modules: 70  edges: 212`, `cycles (strongly connected components > 1): 0`; `arch_check.py` reports `unsupported: PASS` (0 violations).
- `crate::zwtv::stream -> crate::core::main_loudness, crate::error, crate::numeric_guard, crate::simd, crate::types, crate::zwtv::grid, crate::zwtv::stream::denormal, crate::zwtv::stream::diagnostics, crate::zwtv::stream::emitter, crate::zwtv::stream::frame, crate::zwtv::stream::push_hooks, crate::zwtv::stream::reference, crate::zwtv::stream::sink, crate::zwtv::stream::tol_stage` — **does NOT contain `checked` or `fast_x86`**.
- `crate::zwtv::stream::sink -> crate::zwtv::stream::diagnostics, crate::zwtv::stream::frame` — **no back-edge to `crate::zwtv::stream`**.
- `crate::zwtv::stream::push_hooks -> crate::zwtv::stream::emitter, crate::zwtv::stream::tol_stage` — **no back-edge to `crate::zwtv::stream`**.

### 2.3 No Relaxation & No New Exemptions

- `tools/arch_rules.toml`: parsed via `tomllib.loads` on both commits and confirmed **identical** (`tomllib_equal: True`, exit 0); only lines 141–142 comments changed. No other file under `tools/` changed.
- Zero new `#[allow(...)]` or `#[expect(...)]` in `soneflow/src/zwtv/stream/`: distinguished from moved existing attributes via per-item and global attribute multiset comparison in `move-check/independent_move_check.py`, confirming `#[allow(clippy::too_many_arguments)]` (`checked.rs:79`, `fast_x86.rs:198`, `mod.rs:403`) and `#[cfg_attr(..., expect(clippy::undocumented_unsafe_blocks, ...))]` (`mod.rs:481`) are all preserved originals (**0 added**).

### 2.4 Local Metrics, Formatting, Clippy & Rustdoc

| Command | Target Dir | Exit | Key Tail Output |
|---|---|---:|---|
| `python tools/fnmetrics.py --check` | — | 0 | `functions 1089 product 568 test 521`; `over limits (cc > 15 or ploc > 80): 0` |
| `python tools/doc_pairs.py --check` | — | 0 | `ok` |
| `cargo fmt --check` | — | 0 | (no output) |
| `cargo clippy --offline --all-targets -- -D warnings` | `<WORK_DIR>\t-clippy` (fresh) | 0 | `Finished dev profile [unoptimized + debuginfo]` |
| `cargo clippy --offline --all-targets --features internals -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished dev profile [unoptimized + debuginfo]` |
| `cargo clippy --offline --target aarch64-unknown-linux-gnu --all-targets -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished` (cross-compile lint only, not aarch64 runtime evidence) |
| `cargo clippy --offline --target aarch64-unknown-linux-gnu --all-targets --features internals -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished` (cross-compile lint only, not aarch64 runtime evidence) |
| `RUSTDOCFLAGS=-D warnings cargo doc --offline --no-deps` | `<WORK_DIR>\t-test` | 0 | `Generated ...\doc\soneflow\index.html` |
| `RUSTDOCFLAGS=-D warnings cargo doc --offline --no-deps --features internals` | `<WORK_DIR>\t-doc-int` | 0 | `Generated ...\doc\soneflow\index.html` |

### 2.5 CRAP & `source_only` (CI `arch` Job, Combined x86_64 + aarch64 LCOV)

Audited from `run-46678243006.log` L12302–12328 and L12880–12939 (not re-run locally since CI `arch` merges both x86_64 and aarch64 coverage records):
- **Seven gate categories**: `cycles: PASS`, `layers: PASS`, `unruled: PASS`, `unsupported: PASS`, `crap: PASS`, `size: PASS`, `forbid: PASS`.
- **`crap diagnostics`**: `analyzed_files: 71`, `lcov_files: 61`, `matched_files: 60`, `source_only: 11`, `lcov_only: 1` (`tables.rs`).
- **`allowed unmatched` (11 entries)**: all 11 are classified as `test-only module` — `core/calc_slopes/tests/{analytic,area_domain,cut_clamp,extremes,pieces,targeted,terminal_slice}.rs`, `numeric_guard/c4_tests.rs`, `zwtv/batch_checked/tests.rs`, `zwtv/stream/containment_tests.rs`, `zwtv/stream/tests.rs`. None of the four new product files (`sink.rs`, `push_hooks.rs`, `checked.rs`, `fast_x86.rs`) appear in `allowed unmatched`; all four have coverage records.
- **Highest CRAP scores** (362 product functions: `soneflow: 343`, `soneflow-ffi: 19`; limit 30):
  - `20.0`: `product_model` (`core/calc_slopes/product.rs:10`, CC 4, cov 0.0%)
  - `13.0`: `run_unit` (`zwtv/batch_checked/nl_unit.rs:50`, CC 13, cov 96.55%)
  - `12.0`: `TolKernel::advance_sample_checked` (`zwtv/stream/tol_stage.rs:388`, CC 12, cov 93.33%)
  - `11.1`: `FrameEmitter::emit` (`zwtv/stream/emitter.rs:445`, CC 11, cov 90.57%)
  - `10.0`: `TolBandState::advance_checked`, `TwState::advance_checked`, `loudness_zwst`
- **`fnmetrics`**: `over limits (cc > 15 or ploc > 80): 0` (max CC 14, max ploc 78).

### 2.6 Module Doc & Rule Comment Consistency

- `mod.rs:1–7` added sentence (`checked` holds the checked controller, `fast_x86` the speculative x86 path, `sink` the output buffers, and `push_hooks` the push observation points) matches the actual four new product files.
- `tools/arch_rules.toml:141–142` updated comment matches the actual split layout.

---

## 3. V3: Unchanged Public Interface (PASS)

1. **Protected interface files unchanged**: `git diff --exit-code f7dc8df c21368f -- soneflow/public-api.txt soneflow-ffi/include soneflow/src/lib.rs soneflow/src/internals.rs docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` **exit code 0**.
2. **Local `public_api.py --check`**: after default-feature `cargo doc --offline --no-deps`, ran `python tools/public_api.py --check --doc-dir <WORK_DIR>\t-test\doc\soneflow` → `public_api: ok (266 lines)`, **exit code 0**.
3. **CI records**:
   - `semver` (L2902–2914): baseline `v0.3.0`, `Checked [0.156s] 229 checks: 229 pass, 31 skip`, `Summary no semver update required`.
   - `ffi` header check: `header up-to-date (cbindgen regen + diff)` ran and passed on `ffi (ubuntu-latest)` (L4621–4631, `cbindgen@0.29.4` regen + `git diff --exit-code include/soneflow.h`; see Correction Item C1 regarding `ci.yml:293` gating to `ubuntu-latest`, while all 4 platforms passed 17 + 6 FFI tests and C smoke).
   - `contracts` (L13228–13229): `contract_tests: matched 111/111 references`, `contract_tests: ok (111 tests)`.
4. **Contract-referenced `stream/` tests**: `git grep -n "stream/" -- docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` references only `soneflow/src/zwtv/stream/denormal.rs` (L39) and `soneflow/src/zwtv/stream/containment_tests.rs` (L59); neither file was moved or renamed and both have identical SHA-256 to `f7dc8df`.

---

## 4. V4: No Performance Regression (PASS)

Independently re-measured in the foreground on this Windows x86_64 host per `prereg.md` §2 after all other agent workloads had stopped (exact method and differences from 0.2.1 `method.md` are recorded in `performance/method.md`).

- **Snapshot archive SHA-256**:
  - `perf-base.tar` (`f7dc8df`): `E4783670CED9FC0DDD6F84498E62D87E4FD30ACDCA72A30F951E5EF3F994ADDD`
  - `perf-new.tar` (`c21368f`): `93C100D0853BD9CFA8F74546621A47CDEDB877962624CCEB615F2B01D77C38BA`
- **Batch 1 wall-clock window**: `2026-12-02T00:45:27+08:00` to `2026-12-02T00:52:04+08:00` (`base1, new1, base2, new2, base3, new3` all exit 0; auto-dispatch label was `avx2` in all rounds, no `auto_scalar_fallback`).
- **Limitation**: background OS or user workstation activity cannot be guaranteed absent during measurement; this is bounded by the preregistered `range / median <= 0.05` noise gate. Batch 1's maximum `range / median` across all 8 arm×version cells was `0.010211` (well below 0.05), so no second batch was needed.
- **Decision rule**: all four arms must satisfy `new_median - base_median <= max(base_range, new_range)` (percentages are not used for the verdict).

### Batch 1 Results (`median.point_estimate`, ns)

| Arm | Version | Three Rounds (ns) | Median (ns) | Range (ns) | Range / Median | New − Base (ns) | Limit max(Base Range, New Range) (ns) | Verdict |
|---|---|---|---:|---:|---:|---:|---:|---|
| `zwtv_10s_t1/scalar/480000` | Base (`f7dc8df`) | `182,684,236.508`, `181,877,506.250`, `180,827,060.000` | `181,877,506.250` | `1,857,176.508` | `0.010211` | **`-396,691.250`** | `1,857,176.508` | **PASS** |
| | New (`c21368f`) | `182,062,128.571`, `181,343,600.000`, `181,480,815.000` | `181,480,815.000` | `718,528.571` | `0.003959` | | | |
| `zwtv_10s_t1/avx2/480000` | Base (`f7dc8df`) | `92,282,907.292`, `91,888,017.411`, `91,459,246.667` | `91,888,017.411` | `823,660.625` | `0.008964` | **`+554,613.839`** | `877,516.042` | **PASS** |
| | New (`c21368f`) | `92,442,631.250`, `91,615,997.500`, `92,493,513.542` | `92,442,631.250` | `877,516.042` | `0.009493` | | | |
| `stream_push_10s_480chunk/scalar` | Base (`f7dc8df`) | `172,303,800.000`, `172,226,865.714`, `172,987,125.000` | `172,303,800.000` | `760,259.286` | `0.004412` | **`+713,379.365`** | `760,259.286` | **PASS** |
| | New (`c21368f`) | `173,017,179.365`, `173,017,739.286`, `172,293,855.000` | `173,017,179.365` | `723,884.286` | `0.004184` | | | |
| `stream_push_10s_480chunk/avx2` | Base (`f7dc8df`) | `73,613,330.000`, `73,358,911.111`, `73,762,783.333` | `73,613,330.000` | `403,872.222` | `0.005486` | **`-44,347.014`** | `403,872.222` | **PASS** |
| | New (`c21368f`) | `73,568,982.986`, `73,562,418.750`, `73,741,139.286` | `73,568,982.986` | `178,720.536` | `0.002429` | | | |

Untouched Criterion `estimates.json` payloads and per-round logs are preserved in `performance/batch1/{base1,new1,base2,new2,base3,new3}/`, with aggregation script and outputs in `performance/summarize_perf.py` and `performance/batch1-summary.{json,txt}`.

---

## 5. Redaction, ISO Compliance & Integrity Manifest

- **Path redaction**:
  - `python repo/tools/redact_paths.py <delivery>`: **exit code 0**, output `28 file(s) changed`, **0 skipped**.
  - `python repo/tools/redact_paths.py --check --strict <delivery>`: **exit code 0**, output `clean`, **0 skipped** (no skipped files requiring manual exception).
  - Additional regex scan for any remaining drive-letter paths across the entire delivery folder found only 1 hit: the standard Windows OS utility path `C:\Windows\System32\tar.exe` (`performance/method.md:8`), with zero user- or workstation-identifying paths remaining.
- **ISO material compliance**: this delivery contains no official program source or snippets, no Annex B signal or workbook data, no `data/` contents, and no copies of `inputs/`.
- **Integrity manifest**: `MANIFEST.sha256` records SHA-256 hashes of all files in the delivery folder computed **after** path redaction (excluding `MANIFEST.sha256` itself), and `.gitattributes` sets `* -text` to prevent CRLF conversion from invalidating blob hashes upon commit.
