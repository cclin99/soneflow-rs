# Commands / 指令紀錄

All commands ran under the authorized acceptance root. Each command below records its actual cwd, exit and output tail. Reused round-1 commands remain in the immutable sibling delivery commands.md. No product tests were rerun to change an outcome.

## Preparation and evidence handling

- Read BRIEF-r2.md and referenced BRIEF.md in full; read only explicitly permitted round-1 delivery, selected source/tool paths and provided synthetic/CI inputs. Read-only PowerShell Get-Content/Get-ChildItem/Select-String diagnostics returned 0 except polling a not-yet-created log returned 1 (no test failure).
- API/FFI/MSRV orchestration scripts and evidence-only report writers returned 0. Initial mut_prepare.py returned 1 at its selected-count assertion: its reused redacted regex selected 62, not 60. The initial listing exited 0 and was retained; mut_prepare_continue.py reconstructed the exact same two omitted names using character classes and verified all 60 names match. No mutation was executed during this correction. Later launch corrections are detailed in mutation-setup-corrections.json: incompatible --jobs parsed out with exit 1; an unrestricted no-run build preceded an interrupted allowed baseline; formal cargo-arg then restricted both build/test. No mutant outcome was rerun. The initial discovery parser returned 1 because UTF-8 decoding of CP950 vswhere output failed; the original bytes were decoded as CP950 without a discovery rerun. MSVC diagnostic output, conversely, was UTF-8 even with source codepage 950; it was recovered from unchanged raw bytes without recompilation.
- Read-only process diagnostic: initial Get-CimInstance access denied inside sandbox; same targeted process query succeeded under authorized escalation. No process was terminated. Get-Process returned 1 when a requested process name did not exist.
- Existing VS discovery/VsDevCmd was expressly authorized by the parent. VsDevCmd printed a nonfatal vswhere PATH warning, then returned 0 and populated PATH/INCLUDE/LIB/LIBPATH; actual compiler/run success establishes availability. Unrelated inherited PATH entries were omitted from delivery.

## snapshot

cwd: `<WORK_DIR>\repo`

```json
["git", "rev-parse", "HEAD"]
```

exit: **0**; duration: 0.03 s; output: `evidence/snapshot.log`

```text
3601ef702b1ae71a548b075c9de0bc155ffc950e
```

## status-initial

cwd: `<WORK_DIR>\repo`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.12 s; output: `evidence/status-initial.log`

```text
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c/
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7/
```

## scope-stat

cwd: `<WORK_DIR>\repo`

```json
["git", "diff", "--stat", "03ee16c", "3601ef7", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/scope-stat.log`

```text
 README.md       | 2 +-
 README.zh-TW.md | 2 +-
 2 files changed, 2 insertions(+), 2 deletions(-)
```

## scope-diff

cwd: `<WORK_DIR>\repo`

```json
["git", "diff", "03ee16c", "3601ef7", "--", "README.md", "README.zh-TW.md"]
```

exit: **0**; duration: 0.03 s; output: `evidence/scope-diff.log`

```text
 | The same loudness result given to both sharpness formulas | relative max 2.6e-15 |
 
diff --git a/README.zh-TW.md b/README.zh-TW.md
index 66a19b9..3a6b454 100644
--- a/README.zh-TW.md
+++ b/README.zh-TW.md
@@ -317,7 +317,7 @@ Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那
 
 | 尖銳度（DIN 45692），訊號由 `tools/compare_sharpness_mosqito.py` 產生 | 尖銳度 |
 |---|---|
-| 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.2e-5） |
+| 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.1e-5） |
 | 時變，4 個合成訊號（1、8 kHz 正弦，音調脈衝，60→80 dB 階躍），`nl_init="mosqito_tail"` | 最大 5.8e-3 acum（相對最大 6.8e-4） |
 | 同一份響度結果分別交給兩邊的尖銳度公式 | 相對最大 2.6e-15 |
 
```

## unchanged-code-tests-tools

cwd: `<WORK_DIR>\repo`

```json
["git", "diff", "03ee16c", "3601ef7", "--", "soneflow", "soneflow-ffi", "soneflow-py", "tools", ".github", "docs", "CHANGELOG.md", "CITATION.cff", "Cargo.toml", "Cargo.lock", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/unchanged-code-tests-tools.log`

```text
(empty)
```

## python-freeze

cwd: `<WORK_DIR>\repo`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "-m", "pip", "freeze"]
```

exit: **0**; duration: 0.66 s; output: `evidence/python-freeze.log`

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
soneflow @ file:///<WORK_DIR>/wheels/soneflow-0.4.0-cp39-abi3-win_amd64.whl#sha256=ce099c6a836a950a5fe6cf2b3531031efba85eb577d75b47ffa9e8569eb3b8ba
```

## codepage

cwd: `<WORK_DIR>\repo`

```json
["cmd", "/c", "chcp"]
```

exit: **0**; duration: 0.02 s; output: `evidence/codepage.log`

```text
Active code page: 950
```

## msvc-discovery

cwd: `<WORK_DIR>\repo`

```json
["C:\\Program Files (x86)\\Microsoft Visual Studio\\Installer\\vswhere.exe", "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-format", "json"]
```

exit: **0**; duration: 0.05 s; output: `evidence/msvc-discovery.log`

```text

      "channelManifestId": "VisualStudio.17.Release/17.14.37+37516.0.-july.2026-",

      "includeRecommended": "0",

      "nickname": "",

      "setupEngineFilePath": "C:\\Program Files (x86)\\Microsoft Visual Studio\\Installer\\setup.exe"

    }

  }

]

```

## msvc-env

cwd: `<WORK_DIR>`

```json
["cmd", "/d", "/c", "<WORK_DIR>\\tmp-r2\\msvc-env.cmd"]
```

exit: **0**; duration: 1.09 s; output: `evidence/msvc-env.log`

```text
'vswhere.exe' is not recognized as an internal or external command,

operable program or batch file.

PATH=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\bin\HostX64\x64;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\IDE\VC\VCPackages;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\IDE\CommonExtensions\Microsoft\TestWindow;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\bin\Roslyn;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Team Tools\DiagnosticsHub\Collector;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\IDE\Extensions\Microsoft\CodeCoverage.Console;C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\\x64;C:\Program Files (x86)\Windows Kits\10\bin\\x64;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\\MSBuild\Current\Bin\amd64;C:\Windows\Microsoft.NET\Framework64\v4.0.30319;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\IDE\;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\IDE\VC\Linux\bin\ConnectionManagerExe;<INHERITED_PATH>

INCLUDE=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\include;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\VS\include;C:\Program Files (x86)\Windows Kits\10\include\10.0.26100.0\ucrt;C:\Program Files (x86)\Windows Kits\10\\include\10.0.26100.0\\um;C:\Program Files (x86)\Windows Kits\10\\include\10.0.26100.0\\shared;C:\Program Files (x86)\Windows Kits\10\\include\10.0.26100.0\\winrt;C:\Program Files (x86)\Windows Kits\10\\include\10.0.26100.0\\cppwinrt

LIB=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\lib\x64;C:\Program Files (x86)\Windows Kits\10\lib\10.0.26100.0\ucrt\x64;C:\Program Files (x86)\Windows Kits\10\\lib\10.0.26100.0\\um\x64

LIBPATH=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\lib\x64;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\lib\x86\store\references;C:\Program Files (x86)\Windows Kits\10\UnionMetadata\10.0.26100.0;C:\Program Files (x86)\Windows Kits\10\References\10.0.26100.0;C:\Windows\Microsoft.NET\Framework64\v4.0.30319

```

## sharpness-synthetic-spec

cwd: `<WORK_DIR>\repo`

```json
["git", "grep", "-n", "-E", "250|4000|8000|60|80|TRIM_FRAMES|N_FLOOR", "--", "tools/compare_sharpness_mosqito.py", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/sharpness-synthetic-spec.log`

```text
tools/compare_sharpness_mosqito.py:62:    ("step_60_80", "step", False, True),
tools/compare_sharpness_mosqito.py:63:    ("sine_8k_60", "high_frequency", True, True),
tools/compare_sharpness_mosqito.py:71:    "n_floor_sone": N_FLOOR,
tools/compare_sharpness_mosqito.py:77:    "trimmed_frames": TRIM_FRAMES,
tools/compare_sharpness_mosqito.py:112:    above_test = n_test >= N_FLOOR
tools/compare_sharpness_mosqito.py:113:    above_ref = n_ref >= N_FLOOR
tools/compare_sharpness_mosqito.py:169:    positions = np.flatnonzero(n >= N_FLOOR)
tools/compare_sharpness_mosqito.py:270:        "sine_1k_60": lambda: sine(1000, 60, 1.0),
tools/compare_sharpness_mosqito.py:271:        "sine_250_80": lambda: sine(250, 80, 1.0),
tools/compare_sharpness_mosqito.py:272:        "sine_4k_60": lambda: sine(4000, 60, 1.0),
tools/compare_sharpness_mosqito.py:273:        "white_60": lambda: white_noise(60),
tools/compare_sharpness_mosqito.py:275:        "step_60_80": lambda: np.concatenate([sine(1000, 60, 0.5), sine(1000, 80, 0.5)]),
tools/compare_sharpness_mosqito.py:276:        "sine_8k_60": lambda: sine(8000, 60, 1.0),
tools/compare_sharpness_mosqito.py:353:                s_test[TRIM_FRAMES:], s_ref[TRIM_FRAMES:], n_test[TRIM_FRAMES:], n_ref[TRIM_FRAMES:],
tools/compare_sharpness_mosqito.py:354:                offset=TRIM_FRAMES,
```

## msrv188-workspace

cwd: `<WORK_DIR>\repo\soneflow`

```json
["cargo", "+1.88.0", "check", "--workspace", "--all-targets", "--locked", "--offline"]
```

exit: **0**; duration: 266.59 s; output: `evidence/msrv188-workspace.log`

```text
   Compiling pyo3-build-config v0.30.1
    Checking ndarray v0.16.1
   Compiling pyo3-ffi v0.30.1
   Compiling pyo3 v0.30.1
   Compiling numpy v0.30.0
   Compiling pyo3-macros v0.30.1
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Checking soneflow-ffi v0.4.0 (<WORK_DIR>\repo\soneflow-ffi)
    Checking tinytemplate v1.2.1
    Checking half v2.7.1
    Checking ciborium-ll v0.2.2
    Checking ciborium v0.2.2
    Checking criterion v0.5.1
    Checking soneflow-py v0.4.0 (<WORK_DIR>\repo\soneflow-py)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 4m 26s
```

## msrv188-internals

cwd: `<WORK_DIR>\repo\soneflow`

```json
["cargo", "+1.88.0", "check", "-p", "soneflow", "--all-targets", "--features", "internals", "--locked", "--offline"]
```

exit: **0**; duration: 19.66 s; output: `evidence/msrv188-internals.log`

```text
   Compiling num-traits v0.2.19
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Checking plotters v0.3.7
    Checking criterion v0.5.1
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 19.59s
```

## msrv187-negative

cwd: `<WORK_DIR>\repo\soneflow`

```json
["cargo", "+1.87.0", "check", "--workspace", "--all-targets", "--locked", "--ignore-rust-version", "--offline"]
```

exit: **101**; duration: 20.6 s; output: `evidence/msrv187-negative.log`

```text
   |
78 |     let (words, rest) = bytes.as_chunks::<8>();
   |                               ^^^^^^^^^
   |
   = note: see issue #74985 <https://github.com/rust-lang/rust/issues/74985> for more information

    Checking soneflow-py v0.4.0 (<WORK_DIR>\repo\soneflow-py)
For more information about this error, try `rustc --explain E0658`.
error: could not compile `soneflow` (test "stream_alloc") due to 1 previous error
warning: build failed, waiting for other jobs to finish...
error: could not compile `soneflow` (test "annexb") due to 1 previous error
error: could not compile `soneflow` (test "py_contract_dump") due to 1 previous error
error: could not compile `soneflow` (test "fp_environment") due to 1 previous error
error: could not compile `soneflow` (test "output_grid") due to 1 previous error
error: could not compile `soneflow` (test "nl_zero_init") due to 1 previous error
```

## api-target-junction

cwd: `<WORK_DIR>`

```json
["cmd", "/c", "mklink", "/J", "<WORK_DIR>\\repo\\target", "<WORK_DIR>\\tapi"]
```

exit: **0**; duration: 0.01 s; output: `evidence/api-target-junction.log`

```text
Junction created for <WORK_DIR>\repo\target <<===>> <WORK_DIR>\tapi
```

## public-api

cwd: `<WORK_DIR>\repo`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/public_api.py", "--check"]
```

exit: **0**; duration: 98.9 s; output: `evidence/public-api.log`

```text
public_api: ok (297 lines)
```

## ffi-test-panic

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["cargo", "test", "--offline", "--features", "test-panic"]
```

exit: **0**; duration: 155.25 s; output: `evidence/ffi-test-panic.log`

```text
test stream_matches_rust_on_signed_synthetic_chunks ... ok
test stream_flush_errors_are_atomic ... ok
test stream_push_errors_are_atomic ... ok
test batch_errors_match_rust_codes_without_output_writes ... ok
test stream_matches_batch_tv_bitwise ... ok
test batch_matches_rust_bitwise_on_synthetic_signals ... ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.17s

   Doc-tests soneflow_ffi

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

## ffi-release-build

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["cargo", "build", "--offline", "--release"]
```

exit: **0**; duration: 66.5 s; output: `evidence/ffi-release-build.log`

```text
   Compiling crossbeam-utils v0.8.22
   Compiling proc-macro2 v1.0.106
   Compiling quote v1.0.46
   Compiling unicode-ident v1.0.24
   Compiling crossbeam-epoch v0.9.20
   Compiling crossbeam-deque v0.8.7
   Compiling rayon-core v1.13.0
   Compiling thiserror v1.0.69
   Compiling either v1.16.0
   Compiling syn v2.0.119
   Compiling rayon v1.12.0
   Compiling thiserror-impl v1.0.69
   Compiling soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
   Compiling soneflow-ffi v0.4.0 (<WORK_DIR>\repo\soneflow-ffi)
    Finished `release` profile [optimized] target(s) in 1m 06s
```

## c-compile-smoke

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Tools\\MSVC\\14.44.35207\\bin\\HostX64\\x64\\cl.exe", "/nologo", "/W3", "/Iinclude", "tests\\smoke.c", "/FoD:\\soneflow-040-acc\\tmp-r2\\c-smoke\\smoke.obj", "/FeD:\\soneflow-040-acc\\tmp-r2\\c-smoke\\smoke.exe", "/link", "/LIBPATH:<WORK_DIR>\\tffi\\release", "soneflow_ffi.dll.lib"]
```

exit: **0**; duration: 0.27 s; output: `evidence/c-compile-smoke.log`

```text
smoke.c

tests\smoke.c(1): warning C4819: 檔案含有無法在目前字碼頁 (950) 中表示的字元。請以 Unicode 格式儲存檔案以防止資料遺失

```

## c-run-smoke

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["<WORK_DIR>\\tmp-r2\\c-smoke\\smoke.exe"]
```

exit: **0**; duration: 0.77 s; output: `evidence/c-run-smoke.log`

```text
stream[0]: t=0 n=0.000000 phon=2.797045 flags=4
stream[1]: t=1 n=0.173680 phon=21.697473 flags=4
stream[2]: t=2 n=0.508414 phon=31.578075 flags=4
sharpness ok: st=1.393466 tv[499]=0.925118
smoke ok: frames=500 zwtv_n0=3.778508
```

## c-compile-quality_v1_smoke

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Tools\\MSVC\\14.44.35207\\bin\\HostX64\\x64\\cl.exe", "/nologo", "/W3", "/Iinclude", "tests\\quality_v1_smoke.c", "/FoD:\\soneflow-040-acc\\tmp-r2\\c-smoke\\quality_v1_smoke.obj", "/FeD:\\soneflow-040-acc\\tmp-r2\\c-smoke\\quality_v1_smoke.exe", "/link", "/LIBPATH:<WORK_DIR>\\tffi\\release", "soneflow_ffi.dll.lib"]
```

exit: **0**; duration: 0.16 s; output: `evidence/c-compile-quality_v1_smoke.log`

```text
quality_v1_smoke.c
```

## c-run-quality_v1_smoke

cwd: `<WORK_DIR>\repo\soneflow-ffi`

```json
["<WORK_DIR>\\tmp-r2\\c-smoke\\quality_v1_smoke.exe"]
```

exit: **0**; duration: 0.36 s; output: `evidence/c-run-quality_v1_smoke.log`

```text
PASS native C ABI sharpness: stream, batch parity, atomic rejection
PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback
```

## mut2-archive

cwd: `<WORK_DIR>\repo`

```json
["git", "archive", "3601ef7", "--format=tar", "--output", "<WORK_DIR>\\tmp-r2\\mut2.tar"]
```

exit: **0**; duration: 0.29 s; output: `evidence/mut2-archive.log`

```text
(empty)
```

## mut2-extract

cwd: `<WORK_DIR>`

```json
["C:\\Windows\\System32\\tar.exe", "-xf", "<WORK_DIR>\\tmp-r2\\mut2.tar", "-C", "<WORK_DIR>\\mut2"]
```

exit: **0**; duration: 3.19 s; output: `evidence/mut2-extract.log`

```text
(empty)
```

## mut2-init

cwd: `<WORK_DIR>\mut2`

```json
["git", "init"]
```

exit: **0**; duration: 0.04 s; output: `evidence/mut2-init.log`

```text
Initialized empty Git repository in <WORK_DIR>/mut2/.git/
```

## mut2-add

cwd: `<WORK_DIR>\mut2`

```json
["git", "add", "."]
```

exit: **0**; duration: 67.41 s; output: `evidence/mut2-add.log`

```text
(empty)
```

## mut2-commit

cwd: `<WORK_DIR>\mut2`

```json
["git", "-c", "user.name=Independent Acceptance", "-c", "user.email=acceptance@example.invalid", "commit", "-m", "Frozen 3601ef7 acceptance snapshot"]
```

exit: **0**; duration: 59.29 s; output: `evidence/mut2-commit.log`

```text
 create mode 100644 tools/requirements.lock
 create mode 100644 tools/rust_source.py
 create mode 100644 tools/setup_env.sh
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

## mut2-list

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--list", "--json", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod\\.rs:50:9:\\ replace\\ LoudnessStationary::sharpness_din\\ \\->\\ Result<f64,\\ SharpnessInputError>\\ with\\ Ok\\(<UNC_SHARE>\\)$|^soneflow/src/zwtv/stream/emitter\\.rs:440:9:\\ replace\\ FrameEmitter::frame_sharpness\\ \\->\\ f64\\ with\\ <UNC_SHARE>", "--", "--lib", "--test", "sharpness", "--test", "stream_sharpness", "--test", "hash_gate", "--test", "api_errors", "--no-fail-fast", "--offline"]
```

exit: **0**; duration: 0.34 s; output: `evidence/mut2-list.log`

```text
    "name": "soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1.0",
    "package": "soneflow",
    "replacement": "-1.0",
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

## mut2-list-selected

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--list", "--json", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod[.]rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok[(]-1[.]0[)]$|^soneflow/src/zwtv/stream/emitter[.]rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1[.]0$", "--", "--lib", "--test", "sharpness", "--test", "stream_sharpness", "--test", "hash_gate", "--test", "api_errors", "--no-fail-fast", "--offline"]
```

exit: **0**; duration: 0.3 s; output: `evidence/mut2-list-selected.log`

```text
    "name": "soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 1.0",
    "package": "soneflow",
    "replacement": "1.0",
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

## mut2-unmutated-hash

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "test", "--offline", "--test", "hash_gate", "--", "--nocapture"]
```

exit: **0**; duration: 247.22 s; output: `evidence/mut2-unmutated-hash.log`

```text
     Running tests\hash_gate.rs (<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe)

running 1 test
scalar: n=0xa5c169e50eb05414 spec=0x63a0952e4d8f6bea time=0xf076bcb342595537
scalar mosqito_tail: n=0x3b2600d6861db12e spec=0x63fb11bfc7004645 time=0xf076bcb342595537
avx2: n=0x0ea36644a71c49e0 spec=0x316e5578a19148d7 time=0xf076bcb342595537
avx2 mosqito_tail: n=0xb6ce4544b62cd31e spec=0x8cc468510ee4babf time=0xf076bcb342595537
sharpness scalar: st=0x4304f899364ff4cf tv=0xcda358167dac76d7 tv_tail=0x5a431d6858b6489d
sharpness avx2: st=0x4304f899364ff4cf tv=0x1f0a9c4e042a7bc7 tv_tail=0xf385060bc18bc897
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
test zwtv_backend_hashes_match_frozen_snapshot ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.69s

```

## mut2-ready-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-ready-status.log`

```text
(empty)
```

## mut2-ready-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-ready-diff.log`

```text
(empty)
```

## repo-ready-diff

cwd: `<WORK_DIR>\repo`

```json
["git", "diff", "--exit-code", "3601ef7", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/repo-ready-diff.log`

```text
(empty)
```

## repo-ready-status

cwd: `<WORK_DIR>\repo`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.08 s; output: `evidence/repo-ready-status.log`

```text
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c/
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7/
```

## mutations

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod[.]rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok[(]-1[.]0[)]$|^soneflow/src/zwtv/stream/emitter[.]rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1[.]0$", "--no-shuffle", "--jobs", "1", "--output", "<WORK_DIR>\\tmp-r2\\mutation", "--caught", "--unviable", "--", "--lib", "--test", "sharpness", "--test", "stream_sharpness", "--test", "hash_gate", "--test", "api_errors", "--no-fail-fast", "--offline"]
```

exit: **1**; duration: 0.08 s; output: `evidence/mutations.log`

```text
error: the argument '--in-place' cannot be used with '--jobs <JOBS>'

Usage: cargo mutants --in-place --package <package> --file <FILE> --re <EXAMINE_RE> --exclude-re <EXCLUDE_RE> --no-shuffle --output <OUTPUT> --caught --unviable -- <CARGO_TEST_ARGS>...

For more information, try '--help'.
```

## mut2-final-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-final-status.log`

```text
(empty)
```

## mut2-final-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-final-diff.log`

```text
(empty)
```

## mut2-list-compliant

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--list", "--json", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod[.]rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok[(]-1[.]0[)]$|^soneflow/src/zwtv/stream/emitter[.]rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1[.]0$", "--no-shuffle", "--output", "<WORK_DIR>\\tmp-r2\\mutation-compliant", "--cargo-arg=--lib", "--cargo-arg=--test=sharpness", "--cargo-arg=--test=stream_sharpness", "--cargo-arg=--test=hash_gate", "--cargo-arg=--test=api_errors", "--cargo-arg=--offline", "--", "--no-fail-fast", "--offline"]
```

exit: **0**; duration: 0.33 s; output: `evidence/mut2-list-compliant.log`

```text
    "name": "soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 1.0",
    "package": "soneflow",
    "replacement": "1.0",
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

## mutations-run-interrupted

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod[.]rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok[(]-1[.]0[)]$|^soneflow/src/zwtv/stream/emitter[.]rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1[.]0$", "--no-shuffle", "--output", "<WORK_DIR>\\tmp-r2\\mutation", "--caught", "--unviable", "--", "--lib", "--test", "sharpness", "--test", "stream_sharpness", "--test", "hash_gate", "--test", "api_errors", "--no-fail-fast", "--offline"]
```

exit: **interrupted; outer executor exit 1, no natural baseline-test exit**; duration: None s; output: `evidence/mutations-run-interrupted.log`

```text
Found 60 mutants to test
```

## mutations-compliant

cwd: `<WORK_DIR>\mut2\soneflow`

```json
["cargo", "mutants", "--in-place", "-p", "soneflow", "--file", "soneflow/src/core/sharpness.rs", "--file", "soneflow/src/sharpness/mod.rs", "--file", "soneflow/src/zwtv/stream/emitter.rs", "--file", "soneflow/src/zwtv/stream/mod.rs", "--re", "core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|60[0-2]):", "--exclude-re", "^soneflow/src/sharpness/mod[.]rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok[(]-1[.]0[)]$|^soneflow/src/zwtv/stream/emitter[.]rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with -1[.]0$", "--no-shuffle", "--output", "<WORK_DIR>\\tmp-r2\\mutation-compliant", "--caught", "--unviable", "--cargo-arg=--lib", "--cargo-arg=--test=sharpness", "--cargo-arg=--test=stream_sharpness", "--cargo-arg=--test=hash_gate", "--cargo-arg=--test=api_errors", "--cargo-arg=--offline", "--", "--no-fail-fast"]
```

exit: **0**; duration: 6188.35 s; output: `evidence/mutations-compliant.log`

```text
caught   soneflow/src/zwtv/stream/mod.rs:353:22: replace < with <= in ZwtvStream::push_with_sharpness_din in 1s build + 71s test
caught   soneflow/src/zwtv/stream/mod.rs:356:26: replace < with == in ZwtvStream::push_with_sharpness_din in 1s build + 74s test
caught   soneflow/src/zwtv/stream/mod.rs:356:26: replace < with > in ZwtvStream::push_with_sharpness_din in 1s build + 102s test
caught   soneflow/src/zwtv/stream/mod.rs:356:26: replace < with <= in ZwtvStream::push_with_sharpness_din in 1s build + 73s test
caught   soneflow/src/zwtv/stream/mod.rs:359:28: replace < with == in ZwtvStream::push_with_sharpness_din in 1s build + 74s test
caught   soneflow/src/zwtv/stream/mod.rs:359:28: replace < with > in ZwtvStream::push_with_sharpness_din in 1s build + 101s test
caught   soneflow/src/zwtv/stream/mod.rs:359:28: replace < with <= in ZwtvStream::push_with_sharpness_din in 1s build + 74s test
caught   soneflow/src/zwtv/stream/mod.rs:544:9: replace ZwtvStream::flush_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(0) in 1s build + 75s test
caught   soneflow/src/zwtv/stream/mod.rs:544:9: replace ZwtvStream::flush_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(1) in 1s build + 73s test
caught   soneflow/src/zwtv/stream/emitter.rs:401:9: replace FrameEmitter::wants_spec -> bool with true in 1s build + 137s test
caught   soneflow/src/zwtv/stream/emitter.rs:401:9: replace FrameEmitter::wants_spec -> bool with false in 1s build + 86s test
caught   soneflow/src/zwtv/stream/emitter.rs:401:19: replace && with || in FrameEmitter::wants_spec in 1s build + 127s test
caught   soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 0.0 in 1s build + 135s test
caught   soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 1.0 in 1s build + 76s test
60 mutants tested in 2h: 59 caught, 1 unviable
```

## mut2-complete-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.11 s; output: `evidence/mut2-complete-status.log`

```text
 M soneflow/src/core/sharpness.rs
 M soneflow/src/sharpness/mod.rs
 M soneflow/src/zwtv/stream/emitter.rs
 M soneflow/src/zwtv/stream/mod.rs
```

## mut2-complete-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.07 s; output: `evidence/mut2-complete-diff.log`

```text
warning: in the working copy of 'soneflow/src/core/sharpness.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/sharpness/mod.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/emitter.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/mod.rs', LF will be replaced by CRLF the next time Git touches it
```

## mut2-post-diff-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.08 s; output: `evidence/mut2-post-diff-status.log`

```text
 M soneflow/src/core/sharpness.rs
 M soneflow/src/sharpness/mod.rs
 M soneflow/src/zwtv/stream/emitter.rs
 M soneflow/src/zwtv/stream/mod.rs
```

## mut2-eol-state

cwd: `<WORK_DIR>\mut2`

```json
["git", "ls-files", "--eol", "--", "soneflow/src/core/sharpness.rs", "soneflow/src/sharpness/mod.rs", "soneflow/src/zwtv/stream/emitter.rs", "soneflow/src/zwtv/stream/mod.rs"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-eol-state.log`

```text
i/lf    w/lf    attr/                 	soneflow/src/core/sharpness.rs
i/lf    w/lf    attr/                 	soneflow/src/sharpness/mod.rs
i/lf    w/lf    attr/                 	soneflow/src/zwtv/stream/emitter.rs
i/lf    w/lf    attr/                 	soneflow/src/zwtv/stream/mod.rs
```

## mut2-index-refresh

cwd: `<WORK_DIR>\mut2`

```json
["git", "update-index", "--refresh"]
```

exit: **1**; duration: 0.06 s; output: `evidence/mut2-index-refresh.log`

```text
soneflow/src/core/sharpness.rs: needs update
soneflow/src/sharpness/mod.rs: needs update
soneflow/src/zwtv/stream/emitter.rs: needs update
soneflow/src/zwtv/stream/mod.rs: needs update
```

## mut2-refreshed-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-refreshed-status.log`

```text
 M soneflow/src/core/sharpness.rs
 M soneflow/src/sharpness/mod.rs
 M soneflow/src/zwtv/stream/emitter.rs
 M soneflow/src/zwtv/stream/mod.rs
```

## mut2-refreshed-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.07 s; output: `evidence/mut2-refreshed-diff.log`

```text
warning: in the working copy of 'soneflow/src/core/sharpness.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/sharpness/mod.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/emitter.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/mod.rs', LF will be replaced by CRLF the next time Git touches it
```

## mut2-lf-index-refresh

cwd: `<WORK_DIR>\mut2`

```json
["git", "-c", "core.autocrlf=false", "update-index", "--refresh"]
```

exit: **1**; duration: 0.06 s; output: `evidence/mut2-lf-index-refresh.log`

```text
soneflow/src/core/sharpness.rs: needs update
soneflow/src/sharpness/mod.rs: needs update
soneflow/src/zwtv/stream/emitter.rs: needs update
soneflow/src/zwtv/stream/mod.rs: needs update
```

## mut2-final-normal-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-final-normal-status.log`

```text
 M soneflow/src/core/sharpness.rs
 M soneflow/src/sharpness/mod.rs
 M soneflow/src/zwtv/stream/emitter.rs
 M soneflow/src/zwtv/stream/mod.rs
```

## mut2-final-normal-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.07 s; output: `evidence/mut2-final-normal-diff.log`

```text
warning: in the working copy of 'soneflow/src/core/sharpness.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/sharpness/mod.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/emitter.rs', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'soneflow/src/zwtv/stream/mod.rs', LF will be replaced by CRLF the next time Git touches it
```

## tested-tree

cwd: `<WORK_DIR>\repo`

```json
["git", "rev-parse", "3601ef7:soneflow", "3601ef7:soneflow-ffi", "3601ef7:soneflow-py", "3601ef7:tools", "3601ef7:.github", "3601ef7:Cargo.toml", "3601ef7:Cargo.lock", "3601ef7:README.md", "3601ef7:README.zh-TW.md"]
```

exit: **0**; duration: 0.03 s; output: `evidence/tested-tree.log`

```text
54d7e54638a45ed21cca9c13e8b5cd7ed9cff1e5
da79671cd4058dbfb666e9344e0d712bf8f3bd43
c3e4ec71f483e6f33882d2ef157c91940faf72c2
0fd5880b0a00d9be256c159fd131beb176161dc2
dcd50fd8c355e7e957810a15e09ef12b7974f490
a63c48464035d056e4f86926979abffc2cf9a6f8
f2d59c55a191f81db898bbbed3b0c4f039c611a8
7f276c8754b65b423bb7c831634a4a8cc41972c4
3a6b45430ba762273330687d031b8e2bf03da3db
```

## mut2-archive-tree

cwd: `<WORK_DIR>\mut2`

```json
["git", "rev-parse", "HEAD:soneflow", "HEAD:soneflow-ffi", "HEAD:soneflow-py", "HEAD:tools", "HEAD:.github", "HEAD:Cargo.toml", "HEAD:Cargo.lock", "HEAD:README.md", "HEAD:README.zh-TW.md"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-archive-tree.log`

```text
54d7e54638a45ed21cca9c13e8b5cd7ed9cff1e5
da79671cd4058dbfb666e9344e0d712bf8f3bd43
c3e4ec71f483e6f33882d2ef157c91940faf72c2
8a2f8298df9c87281a1e424ded2fd2c2a729bb97
dcd50fd8c355e7e957810a15e09ef12b7974f490
a63c48464035d056e4f86926979abffc2cf9a6f8
f2d59c55a191f81db898bbbed3b0c4f039c611a8
7f276c8754b65b423bb7c831634a4a8cc41972c4
3a6b45430ba762273330687d031b8e2bf03da3db
```

## mut2-same-blob-index-restat

cwd: `<WORK_DIR>\mut2`

```json
["git", "-c", "core.autocrlf=false", "add", "--renormalize", "--", "soneflow/src/core/sharpness.rs", "soneflow/src/sharpness/mod.rs", "soneflow/src/zwtv/stream/emitter.rs", "soneflow/src/zwtv/stream/mod.rs"]
```

exit: **0**; duration: 0.04 s; output: `evidence/mut2-same-blob-index-restat.log`

```text
(empty)
```

## mut2-restat-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-restat-status.log`

```text
(empty)
```

## mut2-restat-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "HEAD", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-restat-diff.log`

```text
(empty)
```

## tested-tree

cwd: `<WORK_DIR>\repo`

```json
["git", "rev-parse", "3601ef7:soneflow", "3601ef7:soneflow-ffi", "3601ef7:soneflow-py", "3601ef7:.github", "3601ef7:Cargo.toml", "3601ef7:Cargo.lock", "3601ef7:README.md", "3601ef7:README.zh-TW.md"]
```

exit: **0**; duration: 0.03 s; output: `evidence/tested-tree.log`

```text
54d7e54638a45ed21cca9c13e8b5cd7ed9cff1e5
da79671cd4058dbfb666e9344e0d712bf8f3bd43
c3e4ec71f483e6f33882d2ef157c91940faf72c2
dcd50fd8c355e7e957810a15e09ef12b7974f490
a63c48464035d056e4f86926979abffc2cf9a6f8
f2d59c55a191f81db898bbbed3b0c4f039c611a8
7f276c8754b65b423bb7c831634a4a8cc41972c4
3a6b45430ba762273330687d031b8e2bf03da3db
```

## mut2-archive-tree

cwd: `<WORK_DIR>\mut2`

```json
["git", "rev-parse", "HEAD:soneflow", "HEAD:soneflow-ffi", "HEAD:soneflow-py", "HEAD:.github", "HEAD:Cargo.toml", "HEAD:Cargo.lock", "HEAD:README.md", "HEAD:README.zh-TW.md"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-archive-tree.log`

```text
54d7e54638a45ed21cca9c13e8b5cd7ed9cff1e5
da79671cd4058dbfb666e9344e0d712bf8f3bd43
c3e4ec71f483e6f33882d2ef157c91940faf72c2
dcd50fd8c355e7e957810a15e09ef12b7974f490
a63c48464035d056e4f86926979abffc2cf9a6f8
f2d59c55a191f81db898bbbed3b0c4f039c611a8
7f276c8754b65b423bb7c831634a4a8cc41972c4
3a6b45430ba762273330687d031b8e2bf03da3db
```

## mut2-ready-status

cwd: `<WORK_DIR>\mut2`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.09 s; output: `evidence/mut2-ready-status.log`

```text
(empty)
```

## mut2-ready-diff

cwd: `<WORK_DIR>\mut2`

```json
["git", "diff", "--exit-code", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/mut2-ready-diff.log`

```text
(empty)
```

## repo-ready-diff

cwd: `<WORK_DIR>\repo`

```json
["git", "diff", "--exit-code", "3601ef7", "--", ".", ":!docs/verification"]
```

exit: **0**; duration: 0.03 s; output: `evidence/repo-ready-diff.log`

```text
(empty)
```

## repo-ready-status

cwd: `<WORK_DIR>\repo`

```json
["git", "status", "--porcelain"]
```

exit: **0**; duration: 0.11 s; output: `evidence/repo-ready-status.log`

```text
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c/
?? docs/verification/2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7/
```

## Additional command evidence

All 121 natural baseline/mutant build/test phase commands, statuses and output tails are listed in [mutation-phase-commands.md](evidence/mutation-phase-commands.md). Initial broader tree-query outputs are retained as tested-tree-initial.log and mut2-archive-tree-initial.log from the complete captured tails. The later scoped tree-query logs correspond to the final source check. Closeout assertion/refresh diagnostics are explained in evidence/closeout-notes.json; no source bytes changed. Read-only progress.py polling returned 0 throughout and never launched tests. cargo mutants --help exited 0; the attempted Cargo-cache source lookup returned 1 because that optional installed-source path did not exist.

## redaction-normal

cwd: `<WORK_DIR>/repo`

```json
["<WORK_DIR>/venv-py/Scripts/python.exe", "tools/redact_paths.py", "<WORK_DIR>\\repo\\docs\\verification\\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7"]
```

exit: 0

```text
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_353_col_22_001.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_353_col_22_002.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_356_col_26.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_356_col_26_001.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_356_col_26_002.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_359_col_28.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_359_col_28_001.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_359_col_28_002.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_544_col_9.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\log\soneflow__src__zwtv__stream__mod.rs_line_544_col_9_001.log: 65 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutants.out\outcomes.json: 121 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutation-command.json: 7 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\mutation-phase-commands.md: 1833 replaced
<WORK_DIR>\repo\docs\verification\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7\evidence\python-freeze.log: 1 replaced
79 file(s) changed
```

## redaction-strict

cwd: `<WORK_DIR>/repo`

```json
["<WORK_DIR>/venv-py/Scripts/python.exe", "tools/redact_paths.py", "--check", "--strict", "<WORK_DIR>\\repo\\docs\\verification\\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7"]
```

exit: 0

```text
clean
```

## redaction-final-strict

cwd: `<WORK_DIR>/repo`

```json
["<WORK_DIR>/venv-py/Scripts/python.exe", "tools/redact_paths.py", "--check", "--strict", "<WORK_DIR>\\repo\\docs\\verification\\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7"]
```

exit: 0

```text
clean
```

## Final delivery diff review

cwd: `<WORK_DIR>/repo`

```json
["git", "diff", "--no-index", "--stat", "--", "<WORK_DIR>\\tmp-r2\\empty-delivery-review", "<WORK_DIR>\\repo\\docs\\verification\\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7"]
```

exit: 1 (expected: entirely new delivery). Reviewed bilingual reports, command/status evidence, all-file inventory and path/format audit; no previous delivery was modified.

```text
 .../evidence/scope-diff.log"                       |   26 +
 .../evidence/scope-stat.log"                       |    3 +
 .../evidence/sharpness-synthetic-spec.log"         |   21 +
 .../evidence/snapshot-metadata-audit.json"         |   37 +
 .../evidence/snapshot.log"                         |    1 +
 .../evidence/status-initial.log"                   |    2 +
 .../evidence/tested-tree-initial.log"              |    9 +
 .../evidence/tested-tree.log"                      |    8 +
 .../evidence/unchanged-code-tests-tools.log"       |    0
 .../report.en.md"                                  |   80 +
 .../report.md"                                     |   80 +
 241 files changed, 61068 insertions(+)
```

## Post-review final strict check

cwd: `<WORK_DIR>/repo`

```json
["<WORK_DIR>\\venv-py\\Scripts\\python.exe", "tools/redact_paths.py", "--check", "--strict", "<WORK_DIR>\\repo\\docs\\verification\\2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7"]
```

exit: 0

```text
clean
```
