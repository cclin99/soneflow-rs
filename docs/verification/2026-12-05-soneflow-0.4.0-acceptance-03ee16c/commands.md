# Commands and exit status

All builds/tests used TEMP/TMP under the acceptance root, offline Cargo, CARGO_TARGET_DIR under that root, unset HASH_GATE_DUMP_ONLY and cleared VIRTUAL_ENV. The mutation baseline used a separate mut-target. See acceptance-scripts for exact orchestration, input selectors and comparison code. Original terminal reads were read-only; no forbidden data-dependent command was run.

## Executed subprocesses

### snapshot

Working directory: `<WORK_DIR>\repo`

Command: `git rev-parse HEAD`

Exit: **0**

Output tail:

```text
03ee16cddbeb6ff00334cb4b11566c5cf069cee6
```

### status-initial

Working directory: `<WORK_DIR>\repo`

Command: `git status --porcelain`

Exit: **0**

Output tail:

```text
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c/
```

### remotes

Working directory: `<WORK_DIR>\repo`

Command: `git remote -v`

Exit: **0**

Output tail:

```text
```

### python-freeze

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m pip freeze`

Exit: **0**

Output tail:

```text
colorama==0.4.6
iniconfig==2.3.1
maturin==1.16.0
numpy==2.4.6
packaging==26.4
pluggy==1.7.0
Pygments==2.21.0
pytest==9.2.0
```

### mosq-freeze

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-mosq\Scripts\python.exe -m pip freeze`

Exit: **0**

Output tail:

```text
numpy==2.4.6
openpyxl==3.1.5
packaging==26.2
pillow==12.3.0
pluggy==1.6.0
Pygments==2.20.0
pyparsing==3.3.2
pytest==9.1.1
python-dateutil==2.9.0.post0
pyuff==2.5.6
scipy==1.17.1
six==1.17.0
```

### rust-version

Working directory: `<WORK_DIR>\repo`

Command: `rustc -Vv`

Exit: **0**

Output tail:

```text
rustc 1.99.1 (58cf8f9c3 2026-10-13)
binary: rustc
commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67
commit-date: 2026-10-13
host: x86_64-pc-windows-msvc
release: 1.99.1
LLVM version: 23.1.1
```

### mutants-version

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo mutants --version`

Exit: **0**

Output tail:

```text
cargo-mutants 27.1.0
```

### cbindgen-version

Working directory: `<WORK_DIR>\repo\soneflow-ffi`

Command: `cbindgen --version`

Exit: **0**

Output tail:

```text
cbindgen 0.29.4
```

### release-product-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff cf4e0a7 03ee16c -- soneflow/src soneflow-ffi/src soneflow-py/src`

Exit: **0**

Output tail:

```text
```

### release-metadata-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff cf4e0a7 03ee16c -- Cargo.lock CITATION.cff soneflow/Cargo.toml soneflow-py/Cargo.toml soneflow-py/pyproject.toml soneflow-ffi/Cargo.toml soneflow/README.md docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md docs/ROADMAP.md docs/ROADMAP.zh-TW.md docs/RELEASE-CHECKLIST.md docs/RELEASE-CHECKLIST.zh-TW.md`

Exit: **0**

Output tail:

```text
diff --git a/soneflow/README.md b/soneflow/README.md
index 1f3281d..5a3b5bf 100644
--- a/soneflow/README.md
+++ b/soneflow/README.md
@@ -1,6 +1,6 @@
 # soneflow
 
-Rust implementation of ISO 532-1:2017 Zwicker loudness for calibrated pressure signals.
+Rust implementation of ISO 532-1:2017 Zwicker loudness and DIN 45692 sharpness for calibrated pressure signals.
 
 ## Scope
 
```

### historical-version-references

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -F 0.3.0 -- . :!docs/verification`

Exit: **0**

Output tail:

```text
CHANGELOG.md:148:- The roadmap's current state and execution order cover 0.3.0; the next main
CHANGELOG.md:150:  measured-results step names 0.3.0.
CHANGELOG.md:154:- The README's measured results are those of 0.3.0 (measured on 2026-12-01,
Cargo.lock:40:version = "0.3.0"
README.md:289:Measured on 2026-12-05 from the product code of 0.4.0 (tag `v0.4.0`): Windows 10 (build 19045), AMD Zen 2 CPU (family 23 model 113, 12 logical CPUs), rustc 1.99.1, Python 3.11.9, NumPy 2.4.6, MoSQITo 1.2.1. Other machines will give other timings; the commands to reproduce are listed below the tables. All rows are x86-64; aarch64 timings have not been measured yet. Under round-to-nearest, 0.4.0 computes loudness bit for bit what 0.3.0 computes on x86-64 when both are built on the same machine. Timings taken on different days differ by several percent, so do not read a version difference from this table and an older one: on this day, in 30 alternating runs of the single-thread AVX2 batch row, the 0.3.0 build took 90.9 ms on average (its own table shows 89.7 ms) and 0.4.0 took 90.8 ms; MoSQITo, which did not change, took 6.69 s here and 6.71 s on 2026-12-01.
README.md:316:The specific-loudness differences are expected: where a slope ends inside a 0.1 Bark cell, this crate writes the core loudness and MoSQITo extrapolates the slope. With the default zero initial state the first part of a signal differs further (on the step fixture up to 5.6e-2 sone), because MoSQITo seeds the nonlinear decay from the last frame of the signal. The three loudness tables `ZUP`, `RNS` and `USL` are identical to MoSQITo's (`tools/compare_mosqito.py --check-tables`). The fixture rows come from the MoSQITo golden fixtures. All three rows were measured again for 0.4.0 and are the same as for 0.3.0.
README.zh-TW.md:289:2026-12-05 以 0.4.0 的產品程式碼（tag `v0.4.0`）量測：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。換一台機器時間會不同；重現指令列在表格下方。各列都是 x86-64；aarch64 的耗時還沒量。在 round-to-nearest 下，0.4.0 在 x86-64 的響度計算結果與同一台機器上建置的 0.3.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：同一天輪流量單執行緒 AVX2 批次那一列各 30 次，0.3.0 平均 90.9 ms（它自己的表是 89.7 ms），0.4.0 是 90.8 ms；沒有改動的 MoSQITo 這次是 6.69 s，2026-12-01 是 6.71 s。
README.zh-TW.md:316:比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都為 0.4.0 重新量過，數值與 0.3.0 相同。
docs/ROADMAP.md:4:Current state (0.4.0): the `soneflow` crate (ISO 532-1:2017 Zwicker loudness, Rust + AVX2) with batch and streaming APIs, phon conversion, a C ABI v1 and a Python binding. 0.2.0 narrowed the public Rust API to the crate root and `soneflow::simd` and restructured the internals without changing any output. 0.2.1 is maintenance and caches the input-independent factor of `main_loudness`; under round-to-nearest the output does not change. 0.3.0 makes aarch64 (Linux and Apple Silicon) compute on the checked scalar path and adds it to CI; the Python binding moves to PyO3 0.30. 0.4.0 adds DIN 45692 sharpness (batch and streaming, Rust/C/Python); on aarch64, in a qualified floating-point environment, batch and stream take the same scalar fast path as x86-64, and the output does not change, bit for bit.
docs/ROADMAP.md:104:1. Done in 0.1.0: batch ZWST/ZWTV with AVX2, C ABI v1 + Python binding, streaming API + phon conversion; 0.2.0: narrower public API, maintainability refactor, behaviour contracts; 0.2.1: maintenance, cached input-independent factor of the main loudness stage; 0.3.0: aarch64 (checked scalar) computes and is in CI; 0.4.0: sharpness (DIN 45692, batch and streaming, Rust/C/Python); aarch64 takes the scalar fast path in a qualified environment
docs/ROADMAP.zh-TW.md:4:目前狀態（0.4.0）：`soneflow` crate（ISO 532-1:2017 Zwicker 響度，Rust + AVX2），含批次與串流 API、phon 轉換、C ABI v1 與 Python binding。0.2.0 把公開 Rust API 收窄到 crate 根層與 `soneflow::simd`，並重整內部結構，所有輸出都不變。0.2.1 是維護版，並把 `main_loudness` 裡與輸入無關的因子改成快取；在 round-to-nearest 下輸出不變。0.3.0 讓 aarch64（Linux 與 Apple Silicon）以 checked scalar 路徑運算並進 CI，Python binding 改用 PyO3 0.30。0.4.0 新增 DIN 45692 尖銳度（批次與串流，Rust／C／Python）；aarch64 的批次與串流在合格浮點環境走與 x86-64 相同的 scalar 快路徑，輸出逐位元不變。
docs/ROADMAP.zh-TW.md:104:1. 0.1.0 已完成：批次 ZWST／ZWTV（AVX2）、C ABI v1 + Python binding、串流 API + phon 轉換；0.2.0：公開 API 收窄、可維護性重構、行為契約；0.2.1：維護項目、快取 main loudness 階段裡與輸入無關的因子；0.3.0：aarch64（checked scalar）可運算並進 CI；0.4.0：尖銳度（DIN 45692，批次與串流，Rust／C／Python）；aarch64 合格環境走 scalar 快路徑
```

### hash-constants-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff v0.3.0 03ee16c -- soneflow/tests/hash_gate.rs soneflow-py/tests/test_smoke.py`

Exit: **0**

Output tail:

```text
+    assert_eq!(
+        sharpness_scalar, EXPECTED_SHARPNESS_SCALAR,
+        "scalar sharpness hash drifted"
+    );
+    sharpness_asserted.push("scalar");
+    #[cfg(target_arch = "x86_64")]
+    if let Some(h) = sharpness_avx2 {
+        assert_eq!(h, EXPECTED_SHARPNESS_AVX2, "avx2 sharpness hash drifted");
+        sharpness_asserted.push("avx2");
+    }
+    eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
 }
```

### api-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff v0.3.0 03ee16c -- soneflow/public-api.txt`

Exit: **0**

Output tail:

```text
 variant soneflow::StreamUsageError::UnsupportedEnvironment
 variant soneflow::StreamUsageError::UnsupportedRoundingMode
+variant-field soneflow::SharpnessInputError::Negative::bark
+variant-field soneflow::SharpnessInputError::Negative::frame
+variant-field soneflow::SharpnessInputError::NonFinite::bark
+variant-field soneflow::SharpnessInputError::NonFinite::frame
+variant-field soneflow::SharpnessInputError::Overflow::frame
+variant-field soneflow::SharpnessInputError::Shape::frames
+variant-field soneflow::SharpnessInputError::Shape::n_specific_len
 variant-field soneflow::SoneflowError::InternalNumericFault::band
 variant-field soneflow::SoneflowError::InternalNumericFault::index
 variant-field soneflow::SoneflowError::InternalNumericFault::reason
```

### header-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff v0.3.0 03ee16c -- soneflow-ffi/include/soneflow.h`

Exit: **0**

Output tail:

```text
+ * writes documented above. `field_type` must be SNF_FIELD_FREE (0) or
+ * SNF_FIELD_DIFFUSE (1); other values return SNF_ERR_INVALID_FIELD_TYPE.
+ */
+int32_t snf_sharpness_din_tv(const double *signal,
+                             size_t signal_len,
+                             double fs,
+                             int32_t field_type,
+                             double *out_s);
+
 #ifdef __cplusplus
 }  // extern "C"
 #endif  // __cplusplus
```

### arch-gates-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff cf4e0a7 03ee16c -- tools/arch_rules.toml .github/workflows/ci.yml`

Exit: **0**

Output tail:

```text
```

### tracked-files

Working directory: `<WORK_DIR>\repo`

Command: `git ls-files`

Exit: **0**

Output tail:

```text
tools/soneflow_testkit.py
tools/test_arch_check.py
tools/test_compare_sharpness_mosqito.py
tools/test_contract_tests.py
tools/test_env_guards.py
tools/test_fnmetrics.py
tools/test_gen_sharpness_weights.py
tools/test_gen_tables.py
tools/test_list_tests.py
tools/test_module_graph.py
tools/test_public_api.py
tools/test_redact_paths.py
```

### mutants-help

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo mutants --help`

Exit: **0**

Output tail:

```text
          Overrides `--test_package`.
          
          [possible values: true, false]

Misc:
      --emit-schema <EMIT_SCHEMA>
          Emit a JSON schema for the specified format and exit

          Possible values:
          - config: Emit JSON schema for the configuration file format

Support and accelerate cargo-mutants at <https://github.com/sponsors/sourcefrog>
```

### scipy-prerequisite

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -c "import scipy; print(scipy.__version__)"`

Exit: **1**

Output tail:

```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'scipy'
```

### python-freeze-provisioned

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m pip freeze`

Exit: **0**

Output tail:

```text
colorama==0.4.6
iniconfig==2.3.1
maturin==1.16.0
numpy==2.4.6
packaging==26.4
pluggy==1.7.0
Pygments==2.21.0
pytest==9.2.0
scipy==1.17.1
```

### tools-unittest

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m unittest discover -s tools`

Exit: **0**

Output tail:

```text
...................................................................
----------------------------------------------------------------------
Ran 244 tests in 10.670s

OK
list <WORK_DIR>\tmp\tmpqmjoxuoa\list.jsonl: 1 tests
list <WORK_DIR>\tmp\tmpqmjoxuoa\list.jsonl: 1 tests
list <WORK_DIR>\tmp\tmpqmjoxuoa\list.jsonl: 1 tests
list_tests: 3 tests -> <WORK_DIR>\tmp\tmp21bqar4d\nested\list.jsonl
list <WORK_DIR>\tmp\tmp21bqar4d\nested\list.jsonl: 3 tests
list_tests: 6 tests -> <WORK_DIR>\tmp\tmp4_ciwuhj\lists\test.jsonl
list <WORK_DIR>\tmp\tmp4_ciwuhj\lists\test.jsonl: 6 tests
```

### doc-pairs

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe tools/doc_pairs.py --check`

Exit: **0**

Output tail:

```text
ok
```

### gen-tables

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe tools/gen_tables.py --check`

Exit: **0**

Output tail:

```text
compared=601 unequal=0 max_relative_error=0 max_ulp_difference=0
table up to date: <WORK_DIR>\repo\soneflow\src\tables_noct.rs
```

### gen-sharpness

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe tools/gen_sharpness_weights.py --check`

Exit: **0**

Output tail:

```text
compared=240 unequal=0 max_relative_error=0
table up to date: <WORK_DIR>\repo\soneflow\src\tables_sharpness.rs
```

### hash-debug

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --test hash_gate -- --nocapture`

Exit: **0**

Output tail:

```text
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.68s

```

### hash-release

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --release --test hash_gate -- --nocapture`

Exit: **0**

Output tail:

```text
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s

```

### rust-fmt

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo fmt --check`

Exit: **0**

Output tail:

```text
```

### rust-clippy

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo clippy --offline --all-targets -- -D warnings`

Exit: **0**

Output tail:

```text
    Checking walkdir v2.5.0
    Checking clap v4.6.1
    Checking serde v1.0.228
    Checking serde_json v1.0.150
    Checking regex v1.12.4
    Checking tinytemplate v1.2.1
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Checking half v2.7.1
    Checking ciborium-ll v0.2.2
    Checking ciborium v0.2.2
    Checking criterion v0.5.1
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 9.09s
```

### rust-clippy-internals

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo clippy --offline --all-targets --features internals -- -D warnings`

Exit: **0**

Output tail:

```text
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.82s
```

### mutation-archive

Working directory: `<WORK_DIR>\repo`

Command: `git archive 03ee16c --format=tar --output <WORK_DIR>\tmp\mut.tar`

Exit: **0**

Output tail:

```text
```

### mutation-extract

Working directory: `<WORK_DIR>`

Command: `C:\Windows\System32\tar.exe -xf <WORK_DIR>\tmp\mut.tar -C <WORK_DIR>\mut`

Exit: **0**

Output tail:

```text
```

### mutation-git-init

Working directory: `<WORK_DIR>\mut`

Command: `git init`

Exit: **0**

Output tail:

```text
Initialized empty Git repository in <WORK_DIR>/mut/.git/
```

### rust-lib

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --lib`

Exit: **0**

Output tail:

```text
test zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab ... ok
test zwtv::stream::tests::reset_matches_a_new_stream_on_every_backend ... ok
test zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence ... ok
test zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore ... ok
test zwtv::stream::sharpness_tests::t7b_only_sharpness_calls_compute_specific_loudness ... ok
test zwtv::stream::sharpness_tests::t9_extreme_inputs_and_the_premises_of_the_overflow_bound ... ok
test zwtv::stream::containment_tests::fault_trace_is_chunk_invariant_and_recovers_without_ack ... ok
test zwtv::stream::containment_tests::pending_fault_placeholder_covers_all_sample_phases_and_both_apis ... ok
test zwtv::stream::sharpness_tests::t7_sharpness_calls_leave_loudness_unchanged_through_faults ... ok

test result: ok. 186 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.42s

```

### cbindgen-config-blob

Working directory: `<WORK_DIR>\repo`

Command: `git show 03ee16c:soneflow-ffi/cbindgen.toml`

Exit: **0**

Output tail:

```text
language = "C"
cpp_compat = true
include_guard = "SONEFLOW_H"
usize_is_size_t = true
header = """/* soneflow C ABI v1 -- batch and streaming interfaces are frozen.
 * Generated by cbindgen from soneflow-ffi; do not edit by hand.
 * Regenerate: cbindgen --config cbindgen.toml --crate soneflow-ffi --output include/soneflow.h */"""

[export]
exclude = ["snf__test_panic", "snf__test_panic_rayon", "snf__test_panic_stream"]
```

### cbindgen-regenerate

Working directory: `<WORK_DIR>\repo\soneflow-ffi`

Command: `cbindgen --config <WORK_DIR>\tmp\cbindgen.toml --crate soneflow-ffi --output <WORK_DIR>\tmp\soneflow.h`

Exit: **0**

Output tail:

```text
WARN: Skip soneflow-ffi::_ - (not `pub`).
```

### mutation-git-add

Working directory: `<WORK_DIR>\mut`

Command: `git add .`

Exit: **0**

Output tail:

```text
```

### rust-doc

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --doc`

Exit: **0**

Output tail:

```text
test soneflow\src\error.rs - error::SoneflowError (line 85) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) has been running for over 60 seconds
test soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93) ... ok

test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 226.46s

```

### mutation-git-commit

Working directory: `<WORK_DIR>\mut`

Command: `git -c "user.name=Independent Acceptance" -c user.email=acceptance@example.invalid commit -m "Frozen 03ee16c acceptance snapshot"`

Exit: **0**

Output tail:

```text
 create mode 100644 tools/soneflow_testkit.py
 create mode 100644 tools/test_arch_check.py
 create mode 100644 tools/test_compare_sharpness_mosqito.py
 create mode 100644 tools/test_contract_tests.py
 create mode 100644 tools/test_env_guards.py
 create mode 100644 tools/test_fnmetrics.py
 create mode 100644 tools/test_gen_sharpness_weights.py
 create mode 100644 tools/test_gen_tables.py
 create mode 100644 tools/test_list_tests.py
 create mode 100644 tools/test_module_graph.py
 create mode 100644 tools/test_public_api.py
 create mode 100644 tools/test_redact_paths.py
```

### mutation-list-all

Working directory: `<WORK_DIR>\mut\soneflow`

Command: `cargo mutants --list --json --in-place -p soneflow --file soneflow/src/core/sharpness.rs --file soneflow/src/sharpness/mod.rs --file soneflow/src/zwtv/stream/emitter.rs --file soneflow/src/zwtv/stream/mod.rs --re core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|61[0-3]): -- --lib --test sharpness --test stream_sharpness --test hash_gate --test api_errors --no-fail-fast`

Exit: **0**

Output tail:

```text
    "span": {
      "end": {
        "column": 10,
        "line": 443
      },
      "start": {
        "column": 9,
        "line": 440
      }
    }
  }
]
```

### mutation-list-selected

Working directory: `<WORK_DIR>\mut\soneflow`

Command: `cargo mutants --list --json --in-place -p soneflow --file soneflow/src/core/sharpness.rs --file soneflow/src/sharpness/mod.rs --file soneflow/src/zwtv/stream/emitter.rs --file soneflow/src/zwtv/stream/mod.rs --re core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]): --exclude-re "^soneflow/src/sharpness/mod\.rs:50:9:\ replace\ LoudnessStationary::sharpness_din\ \->\ Result<f64,\ SharpnessInputError>\ with\ Ok\(\-1\.0\)$|^soneflow/src/zwtv/stream/emitter\.rs:440:9:\ replace\ FrameEmitter::frame_sharpness\ \->\ f64\ with\ \-1\.0$" -- --lib --test sharpness --test stream_sharpness --test hash_gate --test api_errors --no-fail-fast`

Exit: **0**

Output tail:

```text
    "span": {
      "end": {
        "column": 10,
        "line": 443
      },
      "start": {
        "column": 9,
        "line": 440
      }
    }
  }
]
```

### rust-doc-internals

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --doc --features internals`

Exit: **0**

Output tail:

```text
test soneflow\src\error.rs - error::SoneflowError (line 85) ... ok
test soneflow\src\zwtv\grid.rs - zwtv::grid::zwtv_out_frames (line 29) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::loudness_zwtv (line 132) ... ok
test soneflow\src\zwst\mod.rs - zwst::loudness_zwst (line 55) ... ok
test soneflow\src\zwtv\processor.rs - zwtv::processor::ZwtvProcessor (line 24) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::push_with_sharpness_din (line 310) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream::flush_with_sharpness_din (line 514) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 68) ... ok
test soneflow\src\zwtv\stream\mod.rs - zwtv::stream::ZwtvStream (line 93) ... ok

test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 77.30s

```

### rust-example

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --example cli`

Exit: **0**

Output tail:

```text
     Running unittests examples\cli.rs (<WORK_DIR>\target\debug\examples\cli-f326cf4aafc07f04.exe)

running 6 tests
test tests::calib_must_parse_and_be_finite ... ok
test tests::calib_without_value_is_rejected ... ok
test tests::calib_value_is_parsed_and_last_one_wins ... ok
test tests::missing_path_prints_usage ... ok
test tests::path_alone_uses_unit_calibration ... ok
test tests::unknown_argument_is_rejected ... ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

### mutation-unmutated-hash

Working directory: `<WORK_DIR>\mut\soneflow`

Command: `cargo test --offline --test hash_gate -- --nocapture`

Exit: **0**

Output tail:

```text
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.71s

```

### machine-path-review

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -I -E ([A-Za-z]:[\\/](Users|soneflow|iso532)|<USER_HOME>/]+/|<USER_HOME>/]+/) -- . :!docs/verification`

Exit: **0**

Output tail:

```text
tools/redact_paths.py:99:    # repository paths are matched case-insensitively (shell output may print `<REPO>`)
tools/test_redact_paths.py:199:                     "scheme:/soneflow/x",
tools/test_redact_paths.py:200:                     "/home/runner/work/soneflow-rs/soneflow-rs/soneflow",
```

### draft-wording

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -E "not yet announced as a public release|尚未對外宣布發布" -- README.md README.zh-TW.md`

Exit: **1**

Output tail:

```text
```

### community-templates

Working directory: `<WORK_DIR>\repo`

Command: `git ls-files .github/ISSUE_TEMPLATE .github/PULL_REQUEST_TEMPLATE.md`

Exit: **0**

Output tail:

```text
.github/ISSUE_TEMPLATE/bug_report.yml
.github/ISSUE_TEMPLATE/config.yml
.github/ISSUE_TEMPLATE/feature_request.yml
```

### baseline-commit

Working directory: `<WORK_DIR>\repo`

Command: `git rev-parse v0.3.0^{}`

Exit: **0**

Output tail:

```text
ab4b6dfd1163f71d975bab0eb101ad9b64c0083d
```

### wheel-build

Working directory: `<WORK_DIR>\repo\soneflow-py`

Command: `<WORK_DIR>\venv-py\Scripts\maturin.exe build --release --offline --out <WORK_DIR>\wheels -i <WORK_DIR>\venv-py\Scripts\python.exe`

Exit: **0**

Output tail:

```text
   Compiling num-integer v0.1.46
   Compiling num-complex v0.4.6
   Compiling thiserror v1.0.69
   Compiling pyo3-ffi v0.30.1
   Compiling pyo3 v0.30.1
   Compiling numpy v0.30.0
   Compiling soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
   Compiling ndarray v0.16.1
   Compiling pyo3-macros v0.30.1
   Compiling soneflow-py v0.4.0 (<WORK_DIR>\repo\soneflow-py)
    Finished `release` profile [optimized] target(s) in 37.48s
📦 Built wheel for abi3 Python ≥ 3.9 to <WORK_DIR>\wheels\soneflow-0.4.0-cp39-abi3-win_amd64.whl
```

### install-wheel-py

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m pip install --no-deps --force-reinstall <WORK_DIR>\wheels\soneflow-0.4.0-cp39-abi3-win_amd64.whl`

Exit: **0**

Output tail:

```text
Processing <WORK_DIR>\wheels\soneflow-0.4.0-cp39-abi3-win_amd64.whl
Installing collected packages: soneflow
Successfully installed soneflow-0.4.0

[notice] A new release of pip is available: 24.0 -> 26.3
[notice] To update, run: <WORK_DIR>\venv-py\Scripts\python.exe -m pip install --upgrade pip
```

### install-wheel-mosq

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-mosq\Scripts\python.exe -m pip install --no-deps --force-reinstall <WORK_DIR>\wheels\soneflow-0.4.0-cp39-abi3-win_amd64.whl`

Exit: **0**

Output tail:

```text
Processing <WORK_DIR>\wheels\soneflow-0.4.0-cp39-abi3-win_amd64.whl
Installing collected packages: soneflow
Successfully installed soneflow-0.4.0

[notice] A new release of pip is available: 24.0 -> 26.3
[notice] To update, run: <WORK_DIR>\venv-mosq\Scripts\python.exe -m pip install --upgrade pip
```

### python-contract

Working directory: `<WORK_DIR>\repo\soneflow-py`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m pytest tests/test_smoke.py tests/test_sharpness.py tests/test_stream.py tests/test_quality_v1.py -v -rP`

Exit: **0**

Output tail:

```text
=================================== PASSES ====================================
____________________ test_bitwise_contract_n_and_time_axis ____________________
---------------------------- Captured stdout call -----------------------------
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
___________________ test_bitwise_contract_mosqito_tail_init ___________________
---------------------------- Captured stdout call -----------------------------
py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
____________________ test_cross_language_sharpness_hashes _____________________
---------------------------- Captured stdout call -----------------------------
py-contract sharpness: st=0x53172cb2126f1a2a tv=0xd0585e0a285103ce tv_tail=0x33e0cf164b92acb9 (asserted on ('win32', 'x86_64'))
============================= 84 passed in 13.30s =============================
```

### python-all-allowed

Working directory: `<WORK_DIR>\repo\soneflow-py`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -m pytest tests --ignore=tests/test_parity_mosqito.py -v -rP`

Exit: **0**

Output tail:

```text
=================================== PASSES ====================================
____________________ test_cross_language_sharpness_hashes _____________________
---------------------------- Captured stdout call -----------------------------
py-contract sharpness: st=0x53172cb2126f1a2a tv=0xd0585e0a285103ce tv_tail=0x33e0cf164b92acb9 (asserted on ('win32', 'x86_64'))
____________________ test_bitwise_contract_n_and_time_axis ____________________
---------------------------- Captured stdout call -----------------------------
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
___________________ test_bitwise_contract_mosqito_tail_init ___________________
---------------------------- Captured stdout call -----------------------------
py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))
py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
============================= 84 passed in 1.22s ==============================
```

### python-typeerror

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe -c "import numpy,soneflow
try: soneflow.sharpness_din_from_loudness(10**400,numpy.zeros(240))
except TypeError as e: print(type(e).__name__+\": \"+str(e))
else: raise AssertionError(\"TypeError was not raised\")"`

Exit: **0**

Output tail:

```text
TypeError: n must be a number or a C-contiguous 1-D float64 ndarray
```

### rust-default-tests

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test sharpness --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon --test stream_sharpness`

Exit: **0**

Output tail:

```text
running 1 test
test stream_does_not_initialize_rayon_pool ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.49s

     Running tests\stream_sharpness.rs (<WORK_DIR>\target\debug\deps\stream_sharpness-855e2365ae6aec89.exe)

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 29.01s

```

### release-internals-lib

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo build --offline --release --lib --features internals`

Exit: **0**

Output tail:

```text
   Compiling soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `release` profile [optimized] target(s) in 3.38s
```

### objdump-libsoneflow-76f4affee144ba88

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\lib\rustlib\x86_64-pc-windows-msvc\bin\llvm-objdump.exe -d -r <WORK_DIR>\target\release\deps\libsoneflow-76f4affee144ba88.rlib`

Exit: **0**

Output tail:

```text
      66: 48 89 01                     	movq	%rax, (%rcx)
      69: 48 c7 41 08 01 00 00 00      	movq	$0x1, 0x8(%rcx)
      71: 48 89 41 10                  	movq	%rax, 0x10(%rcx)
      75: 48 89 c8                     	movq	%rcx, %rax
      78: c3                           	retq
```

### objdump-libsoneflow-aa4dcacf06835ca5

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\lib\rustlib\x86_64-pc-windows-msvc\bin\llvm-objdump.exe -d -r <WORK_DIR>\target\release\deps\libsoneflow-aa4dcacf06835ca5.rlib`

Exit: **0**

Output tail:

```text

Disassembly of section .text:

0000000000000000 <_RNvXsp_NtCsg1aDjJ6Ud3l_5alloc3vecINtB5_3VecjENtNtNtCs7uUmbfRqPp3_4core3ops4drop4Drop4dropCsidsI5EwORJC_8soneflow>:
       0: c3                           	retq
```

### objdump-libsoneflow-d8c9cf20550153ee

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\lib\rustlib\x86_64-pc-windows-msvc\bin\llvm-objdump.exe -d -r <WORK_DIR>\target\release\deps\libsoneflow-d8c9cf20550153ee.rlib`

Exit: **0**

Output tail:

```text

Disassembly of section .text:

0000000000000000 <_RNvXsp_NtCsg1aDjJ6Ud3l_5alloc3vecINtB5_3VecjENtNtNtCs7uUmbfRqPp3_4core3ops4drop4Drop4dropCsbteTSNUCIJN_8soneflow>:
       0: c3                           	retq
```

### t13

Working directory: `<WORK_DIR>\repo`

Command: `<WORK_DIR>\venv-mosq\Scripts\python.exe tools/compare_sharpness_mosqito.py --out <WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\t13.json --source 03ee16c`

Exit: **0**

Output tail:

```text
<WORK_DIR>\venv-mosq\Lib\site-packages\mosqito\sq_metrics\sharpness\sharpness_din\sharpness_din_from_loudness.py:140: RuntimeWarning: invalid value encountered in divide
  S = 0.11 * sum(N_specific * g * z * 0.1, axis=0) / N
compare_sharpness_mosqito: PASS formula_max_rel=2.616e-15 violations=0 (json: <WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\t13.json)
```

### rust-internals-tests

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo test --offline --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps`

Exit: **0**

Output tail:

```text

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.39s

     Running tests\zup_eps.rs (<WORK_DIR>\target\debug\deps\zup_eps-a3cc1b87bb5878a3.exe)

running 3 tests
test flat_core_has_analytic_area_including_frozen_edge_extension ... ok
test independent_fraction_intervals_preserve_original_one_e_minus_twelve_gate ... ok
test complete_writes_repeatability_and_three_total_apis_remain_bitwise ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

```

### final-repo-diff

Working directory: `<WORK_DIR>\repo`

Command: `git diff --exit-code -- . :!docs/verification`

Exit: **0**

Output tail:

```text
```

### final-repo-status

Working directory: `<WORK_DIR>\repo`

Command: `git status --porcelain`

Exit: **0**

Output tail:

```text
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c/
```

### final-mut-status

Working directory: `<WORK_DIR>\mut`

Command: `git status --porcelain`

Exit: **0**

Output tail:

```text
```

### final-mut-diff

Working directory: `<WORK_DIR>\mut`

Command: `git diff --exit-code -- . :!docs/verification`

Exit: **0**

Output tail:

```text
```

### finding-readme-lines

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -F 8.2e-5 -- README.md README.zh-TW.md`

Exit: **0**

Output tail:

```text
README.md:320:| Stationary, 5 synthetic signals (sines at 250 Hz, 1, 4 and 8 kHz, white noise) | max 5.2e-4 acum (relative max 8.2e-5) |
README.zh-TW.md:320:| 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.2e-5） |
```

### msrv-188-workspace-terminated

Working directory: `<WORK_DIR>\repo\soneflow`

Command: `cargo +1.88.0 check --offline --workspace --all-targets --locked`

Exit: **TERMINATED — no natural result**

Output tail:

```text
No complete output was available: the pre-existing runner buffered this command. The enclosing runner was terminated with exit 1; taskkill /PID 31480 /T /F exited 0.
```

## Inspection and orchestration ledger

Semicolons separate the original sequential PowerShell lines in these transcriptions. Short Python inspection descriptions are accompanied by the complete derived-analysis scripts. A nonzero inspection exit is retained and distinguished from a product gate.

### I01

Working directory: `<WORK_DIR>`

Command: `Get-Content -LiteralPath BRIEF.md -Raw`

Exit: **0**. Complete brief including fixed rules read.

### I02

Working directory: `<WORK_DIR>\repo`

Command: `git rev-parse HEAD; git status --porcelain; git remote -v; Get-Content .github/workflows/ci.yml; Get-Content tools/requirements.lock; Get-Content ../inputs/measure/2026-12-05-0.4.0-0bc8388/README.txt`

Exit: **0**. HEAD 03ee16c; initially clean, no remotes. Semicolons here transcribe sequential PowerShell lines, not a combined shell invocation.

### I03

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -E 'data/|data\|golden|annexb|subprocess|gen_tables' -- tools/test_*.py tools/compare_sharpness_mosqito.py <the explicitly named hash/default/internals whitelist test paths from rust_stage.py> ':!docs/verification'; Get-Content ../inputs/reports/plan-excerpt.md; Get-Content README.md; Get-Content CHANGELOG.md -TotalCount 105`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I04

Working directory: `<WORK_DIR>\repo`

Command: `Get-Content tools/test_env_guards.py -TotalCount 95; Get-Content tools/gen_tables.py -TotalCount 70; Get-Content tools/test_gen_tables.py -TotalCount 130; Get-Content tools/compare_sharpness_mosqito.py -TotalCount 80; Get-ChildItem ../inputs/ci | Select-Object Name,Length; Get-Content ../inputs/measure/2026-12-05-0.4.0-0bc8388/probe-ab-t1-avx2/ab.csv -TotalCount 4`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I05

Working directory: `<WORK_DIR>\repo`

Command: `Get-Content ../inputs/ci/run-47519577160-03ee16c.json; Get-Content soneflow/src/core/sharpness.rs; Get-Content soneflow/src/sharpness/mod.rs; Get-Content soneflow/src/zwtv/stream/emitter.rs; Get-Content soneflow/src/core/bark_axis.rs; Get-Content docs/RELEASE-CHECKLIST.md`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I06

Working directory: `<WORK_DIR>`

Command: `Get-Content <delivery>/evidence/mutants-help.log | Select-String -Pattern list|json|regex|--file|--re|timeout|in-place|test-tool|baseline|shuffle -Context 1,2; Get-ChildItem inputs/measure/2026-12-05-0.4.0-0bc8388/probe-ab-t1-avx2 | Select-Object Name`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I07

Working directory: `<WORK_DIR>`

Command: `Select-String -Path inputs/ci/run-47519577160-03ee16c.log -Pattern hash gate:|py-contract|Checked.*checks|Checking.*v0.3.0|0 major|0 minor|CRAP|arch_check.*OK|clean|baseline-rev | Select-Object -First 100; Get-Content inputs/measure/2026-12-05-0.4.0-0bc8388/probe-ab-t1-avx2/ab.py -TotalCount 150; Get-Content inputs/measure/2026-12-05-0.4.0-0bc8388/probe-ab-t1-avx2/run_ab.sh -TotalCount 100`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I08

Working directory: `<WORK_DIR>`

Command: `Get-CimInstance Win32_Process -Filter "Name = cargo.exe OR Name = rustc.exe OR Name LIKE hash_gate%" | Select-Object ProcessId,ParentProcessId,CommandLine`

Exit: **1**. Access denied. No process information obtained by this first query.

### I09

Working directory: `<WORK_DIR>`

Command: `Get-Process cargo,rustc,hash_gate* -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,CPU,StartTime`

Exit: **1**. Hash test process present; command code 1 also reflects nonexistent requested process name.

### I10

Working directory: `<WORK_DIR>`

Command: `Get-Process hash_gate* | Select-Object Id,ProcessName,CPU,Responding,Threads,MainWindowTitle; Get-ChildItem target/debug/deps/hash_gate* | Select-Object Name,Length,LastWriteTime`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I11

Working directory: `<WORK_DIR>`

Command: `Get-ChildItem inputs/measure/2026-12-05-0.4.0-0bc8388; Get-ChildItem inputs/measure/2026-12-05-0.4.0-0bc8388/estimates -Recurse -File | Select-Object -First 8 FullName`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I12

Working directory: `<WORK_DIR>`

Command: `Get-ChildItem inputs/measure/2026-12-05-0.4.0-0bc8388/estimates/t1_run1 | Select-Object Name`

Exit: **0**. avx2.json; scalar.json. This corrected only the audit filename selector.

### I13

Working directory: `<WORK_DIR>\repo`

Command: `git show v0.3.0:README.md | Select-Object -Skip 287 -First 45; Get-Content ../inputs/measure/2026-12-05-0.4.0-0bc8388/compare_mosqito.txt; Get-Content ../inputs/measure/2026-12-01-0.3.0-5487de6/compare_mosqito.txt; Get-Content ../inputs/measure/2026-12-05-0.4.0-0bc8388/mosqito_stats_synthetic.txt; Get-Content docs/BEHAVIOUR-CONTRACTS.md | Select-Object -Skip 68 -First 31; Get-Content docs/BEHAVIOUR-CONTRACTS.zh-TW.md | Select-Object -Skip 68 -First 31`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I14

Working directory: `<WORK_DIR>\repo`

Command: `git show v0.3.0:README.md | Select-String -Pattern batch,1|chunks,one|Stream,|10 s signal; git grep -n sharpness_din -- soneflow/src/zwtv :!docs/verification; Get-Content tools/public_api.py -TotalCount 65`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I15

Working directory: `<WORK_DIR>\repo`

Command: `Get-Content tools/public_api.py | Select-Object -Last 65; Get-Content ../inputs/reports/version-docs-opus.md -TotalCount 100; Get-Content ../inputs/reports/claude-execution-log.md -TotalCount 140`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I16

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -E (^max|crap|550|30|exempt|allow) -- tools/arch_rules.toml :!docs/verification; Get-Content THIRD_PARTY_NOTICES.md -TotalCount 90; Get-Content CITATION.cff; Get-Content SECURITY.md -TotalCount 80; Get-Content docs/GOLDEN-REGEN-SOP.md -TotalCount 100`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I17

Working directory: `<WORK_DIR>`

Command: `Get-Process git,cargo,rustc -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,CPU,StartTime`

Exit: **1**. Monitoring only; no process cancelled here.

### I18

Working directory: `<WORK_DIR>\repo`

Command: `git grep -n -E sharpness[0]|fn wants_spec|fn frame_sharpness|pub fn (push|flush)_with_sharpness -- soneflow/src/zwtv/stream/emitter.rs soneflow/src/zwtv/stream/mod.rs :!docs/verification; Get-Content soneflow/src/zwtv/stream/mod.rs | Select-Object -Skip 337 -First 48; Get-Content soneflow/src/zwtv/stream/mod.rs | Select-Object -Skip 537 -First 48; Get-Content soneflow/tests/hash_gate.rs | Select-Object -Skip 199 -First 70`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I19

Working directory: `<WORK_DIR>`

Command: `Get-Content <delivery>/evidence/mutants-help.log | Select-String -Pattern stop|caught|missed|iterate|output|jobs -Context 1,2; Get-Process cargo,rustdoc,git -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,CPU,StartTime; Get-Date -Format o`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I20

Working directory: `<WORK_DIR>`

Command: `Get-Process rustdoc,git -ErrorAction SilentlyContinue | ForEach-Object { $_ | Select-Object Id,ProcessName; $_.Threads | Select-Object Id,ThreadState,WaitReason }; Get-ChildItem tmp -Directory | Select-Object Name,LastWriteTime | Select-Object -Last 10`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I21

Working directory: `<WORK_DIR>\mut`

Command: `git config --get commit.gpgsign; git config --get core.hooksPath; git config --get gpg.program; Get-Process gpg*,pinentry*,ssh*,rustc,rustdoc -ErrorAction SilentlyContinue | Format-Table Id,ProcessName,CPU,StartTime -AutoSize`

Exit: **0**. No requested Git values printed; subcommands with no key return 1. Final monitoring shell result 0; commit subsequently finished naturally.

### I22

Working directory: `<WORK_DIR>`

Command: `python -c "read mutation-list-all.log as JSON; print count and entries"`

Exit: **0**. 62 candidates; output was large, so next inspection printed names only.

### I23

Working directory: `<WORK_DIR>`

Command: `python -c "read mutation-list-all.log as JSON; print indexed names"`

Exit: **0**. 62 names; prospective down-selection recorded.

### I24

Working directory: `<WORK_DIR>\repo`

Command: `Get-Content .github/ISSUE_TEMPLATE/config.yml; Get-Content .github/ISSUE_TEMPLATE/bug_report.yml -TotalCount 70; Get-Content .github/ISSUE_TEMPLATE/feature_request.yml -TotalCount 50; Get-Content docs/ROADMAP.md | Select-Object -Skip 100 -First 15`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I25

Working directory: `<WORK_DIR>\repo`

Command: `Get-Content tools/redact_paths.py | Select-Object -First 150`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I26

Working directory: `<WORK_DIR>`

Command: `Get-Content <delivery>/evidence/wheel-build.log -Tail 8; Get-Date -Format o`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I27

Working directory: `<WORK_DIR>`

Command: `Get-ChildItem target/release/deps/libsoneflow-*.rlib | Select-Object Name,Length; Get-Content <delivery>/evidence/python-contract.log -Tail 5`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I28

Working directory: `<WORK_DIR>`

Command: `Get-Content target/release/.fingerprint/soneflow-76f4affee144ba88/lib-soneflow.json; Get-Content target/release/.fingerprint/soneflow-aa4dcacf06835ca5/lib-soneflow.json; Get-Content target/release/.fingerprint/soneflow-d8c9cf20550153ee/lib-soneflow.json`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I29

Working directory: `<WORK_DIR>`

Command: `python -c "read t13.json; print keys and top-level summary excluding signals/cases"`

Exit: **0**. Read-only inspection; relevant conclusions are in report and derived JSON.

### I30

Working directory: `<WORK_DIR>`

Command: `python -c "print t13[signals][0]"`

Exit: **1**. KeyError: 0. Inspection-only mapping/list mistake; did not rerun T13.

### I31

Working directory: `<WORK_DIR>`

Command: `python -c "print next(iter(t13[signals].values()))"`

Exit: **0**. Inspected one signal schema; t13_audit.py then compared entire JSON.

### I32

Working directory: `<WORK_DIR>`

Command: `Get-CimInstance Win32_Process -Filter "Name = python.exe OR Name = cargo.exe" | Where-Object { $_.CommandLine -like *tmp/runner.py rust_stage.py* -or $_.CommandLine -like *cargo* } | Select-Object ProcessId,ParentProcessId,CommandLine`

Exit: **0**. Located only this acceptance runner tree for the required stop.

### I33

Working directory: `<WORK_DIR>`

Command: `taskkill /PID 31480 /T /F`

Exit: **0**. Terminated this acceptance runner and current MSRV descendants. Enclosing exec exited 1, not an MSRV natural failure.

### I34

Working directory: `<WORK_DIR>`

Command: `python -c "extract test result lines from rust-default-tests.log/rust-internals-tests.log; count + and - changes in api-diff.log/header-diff.log"`

Exit: **0**. Default 36 passed/1 ignored; internals 44 passed/1 ignored; API +31/-0; header +103/-1.

### I35

Working directory: `<WORK_DIR>`

Command: `Select-String -Path <delivery>/evidence/rust-default-tests.log,<delivery>/evidence/rust-internals-tests.log -Pattern \.\.\. ignored`

Exit: **0**. Manual hash-freeze dump and throughput test ignored as declared.

### I36

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py stage1.py`

Exit: **0**. Both debug/release hashes asserted.

### I37

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static1.py`

Exit: **0**. Static diffs and tool versions.

### I38

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py tools_stage.py`

Exit: **0**. SciPy provision then first tools suite.

### I39

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static2.py`

Exit: **0**. Initial copied-estimate glob yielded empty medians; other checks saved.

### I40

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static3.py`

Exit: **1**. Initial t1 filename selector had no values; statistics.StatisticsError.

### I41

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static3.py`

Exit: **0**. Selector corrected to actual filenames; records recomputed, no benchmark.

### I42

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py rust_stage.py`

Exit: **1**. Terminated during first MSRV check after B1. Later gates never started.

### I43

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py python_stage.py`

Exit: **0**. Wheel, Python and T13 succeeded.

### I44

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py mut_prepare.py`

Exit: **0**. Archive/init/commit/list only.

### I45

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py header_stage.py`

Exit: **0**. Header byte equality.

### I46

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static4.py`

Exit: **0**. Rounded README baseline/statistics/path inventory.

### I47

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py mut_baseline.py`

Exit: **0**. Selected 60; unmutated hash only.

### I48

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static5.py`

Exit: **0**. Paths/draft/template inventory.

### I49

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py objdump_stage.py`

Exit: **1**. Three underlying objdump exit 0, 20 each; summary expected two rlibs and asserted.

### I50

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py static6.py`

Exit: **0**. Existing fingerprints classify 3 rlibs; no rerun. Input/wheel hashes.

### I51

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py t13_audit.py`

Exit: **0**. Exact JSON equality excluding versions and extrema.

### I52

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/runner.py close_audit.py`

Exit: **0**. Stopped state, B1 evidence, final unchanged snapshots.

### I53

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/write_reports.py`

Exit: **0**. Generated bilingual FAIL reports.

## Delivery processing

Actual redaction and integrity results are appended below after execution. No product gates run during this phase.

### Delivery redaction

Working directory: `<WORK_DIR>/repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe tools/redact_paths.py <WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c`

Exit: **0**

Output tail:

```text
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\release-internals-lib.log: 1 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-clippy-internals.log: 1 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-clippy.log: 1 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-default-tests.log: 13 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-doc-internals.log: 1 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-example.log: 2 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-internals-tests.log: 9 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\rust-lib.log: 2 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\t13.log: 2 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\tools-unittest.log: 7 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c\evidence\wheel-build.log: 3 replaced
27 file(s) changed
```

### Delivery strict check

Working directory: `<WORK_DIR>/repo`

Command: `<WORK_DIR>\venv-py\Scripts\python.exe tools/redact_paths.py --check --strict <WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-03ee16c`

Exit: **0**

```text
clean
```

Skipped: 0. Warnings: 0. Every file is UTF-8 text; binary/ZIP magic checks found none. Original-input and binary hashes retain their original meaning.

### Delivery integrity generation and verification

Working directory: `<WORK_DIR>`

Command: `venv-py/Scripts/python.exe tmp/finalize.py` (delivery-only SHA-256 generation after redaction; no product tests)

Exit: **0** upon successful completion. The script hashes every delivery file except MANIFEST.sha256, then independently rereads each listed file and checks missing/unlisted paths.
