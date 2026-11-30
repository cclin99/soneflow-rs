# 驗證指令與結束碼紀錄（`ec65778`）

以下紀錄獨立驗證期間實測執行之每一條指令、工作目錄（CWD）、結束碼及輸出摘要／尾端。

## 1. V1：範圍、不變條件與先紅後綠驗證

### 1.1 Git 狀態、提交歷史、變動統計與逐位元不變檢查
- **CWD**：`<WORK_DIR>\repo`
- **指令**：
  - `git status` → exit `0`（`nothing to commit, working tree clean`）
  - `git rev-parse HEAD` → exit `0`（`ec657789ba629403ca0393bb332755f5c3aecd0d`）
  - `git log --oneline 6a7d6b8..ec65778` → exit `0`（6 commits：`69b7438`, `ffc6585`, `69fb2a6`, `6939776`, `7b9bddf`, `ec65778`）
  - `git diff --stat 6a7d6b8..ec65778` → exit `0`（`9 files changed, 200 insertions(+), 87 deletions(-)`）
  - `git diff --quiet 6a7d6b8 ec65778 -- soneflow soneflow-ffi/src soneflow-ffi/include` → exit `0`
  - `git rev-parse 6a7d6b8:soneflow ec65778:soneflow 6a7d6b8:soneflow-ffi/src ec65778:soneflow-ffi/src 6a7d6b8:soneflow-ffi/include ec65778:soneflow-ffi/include` → exit `0`
    ```text
    5d8e4b315c40a777f01c9a17f8f85dffbd590b6e
    5d8e4b315c40a777f01c9a17f8f85dffbd590b6e
    e618543aab78dd7f7b745b58d818800112f8ca1b
    e618543aab78dd7f7b745b58d818800112f8ca1b
    ce5f18cb83456e88c5d59d2d19589055076dc0c9
    ce5f18cb83456e88c5d59d2d19589055076dc0c9
    ```
  - `git diff 6a7d6b8 ec65778 -- .github/workflows/ci.yml` → exit `0`（存於 `evidence/v1-ci-diff.txt`）
  - `git show --stat 69fb2a6` → exit `0`（僅 `tools/test_arch_check.py | 47 +++++++++++++++++++`）

### 1.2 Worktree 先紅後綠測試（`69fb2a6` vs `6939776`）
- **CWD**：`<WORK_DIR>\scratch\wt-69fb2a6`
- **指令**：`python -m unittest tools.test_arch_check -v`
- **結束碼**：`1`
- **紀錄**：`evidence/v1-red-69fb2a6.log`
- **輸出尾端**：
  ```text
  Ran 34 tests in 16.512s

  FAILED (failures=3)
  ```
- **CWD**：`<WORK_DIR>\scratch\wt-6939776`
- **指令**：`python -m unittest tools.test_arch_check -v`
- **結束碼**：`0`
- **紀錄**：`evidence/v1-green-6939776.log`
- **輸出尾端**：
  ```text
  Ran 34 tests in 15.770s

  OK
  ```
- **清理**：`git worktree remove --force` 移除兩座暫存 worktree（exit `0`）。

---

## 2. V2：依賴檢查、Lockfile 比對與 Python 綁定建置測試

### 2.1 `cargo deny`（受驗快照 `ec65778` vs 基線 `6a7d6b8`）
- **CWD**：`<WORK_DIR>\repo`（`ec65778`）
- **指令**：`cargo deny check advisories bans sources`
- **結束碼**：`0`
- **紀錄**：`evidence/v2-deny-ec65778.log`
- **輸出尾端**：
  ```text
  advisories ok, bans ok, sources ok
  ```
- **CWD**：`<WORK_DIR>\scratch\wt-6a7d6b8`（基線 `6a7d6b8`）
- **指令**：`cargo deny check advisories bans sources`
- **結束碼**：`1`
- **紀錄**：`evidence/v2-deny-6a7d6b8.log`
- **輸出尾端**：
  ```text
     ├ ID: RUSTSEC-2025-0020
     ├ ID: RUSTSEC-2026-0177
  advisories FAILED, bans ok, sources ok
  ```

### 2.2 `Cargo.lock` 與 `soneflow-py` 未更動檔案檢查
- **CWD**：`<WORK_DIR>\repo`
- **指令**：
  - Python `tomllib` 解析比對 `6a7d6b8:Cargo.lock` 與 `ec65778:Cargo.lock` → exit `0`（`evidence/v2-cargo-lock-diff.txt`）
  - `git diff --quiet 6a7d6b8 ec65778 -- soneflow-py/pyproject.toml soneflow-py/python soneflow-py/tests/test_smoke.py soneflow-py/tests/test_stream.py soneflow-py/tests/test_quality_v1.py` → exit `0`

### 2.3 本機乾淨 venv 建置 wheel 與 `pytest`
- **環境準備**（清除 `VIRTUAL_ENV`、`HASH_GATE_DUMP_ONLY`）：
  - `python -m venv <WORK_DIR>\scratch\venv-build` → exit `0`
  - `<WORK_DIR>\scratch\venv-build\Scripts\python.exe -m pip install --no-cache-dir maturin` → exit `0`
- **建置 wheel**：
  - **CWD**：`<WORK_DIR>\repo\soneflow-py`
  - **指令**：`<WORK_DIR>\scratch\venv-build\Scripts\maturin.exe build --release --out <WORK_DIR>\scratch\dist --interpreter <WORK_DIR>\scratch\venv-build\Scripts\python.exe`
  - **結束碼**：`0`
  - **紀錄**：`evidence/v2-maturin-build.log`
  - **輸出尾端**：
    ```text
       Finished `release` profile [optimized] target(s) in 3m 21s
    📦 Built wheel for abi3 Python ≥ 3.9 to <WORK_DIR>\scratch\dist\soneflow-0.2.1-cp39-abi3-win_amd64.whl
    ```
- **安裝與執行 pytest**：
  - `python -m venv <WORK_DIR>\scratch\venv-test` → exit `0`
  - `<WORK_DIR>\scratch\venv-test\Scripts\python.exe -m pip install --no-cache-dir <WORK_DIR>\scratch\dist\soneflow-0.2.1-cp39-abi3-win_amd64.whl pytest` → exit `0`
  - **CWD**：`<WORK_DIR>\repo\soneflow-py`
  - **指令**：`<WORK_DIR>\scratch\venv-test\Scripts\python.exe -m pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP`
  - **結束碼**：`0`
  - **紀錄**：`evidence/v2-pytest.log`
  - **輸出尾端**：
    ```text
    py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
    py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))
    py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))
    ============================= 47 passed in 14.01s =============================
    ```

---

## 3. V3：C Smoke、MSVC 編譯期斷言與 `cmd` 錯誤退出驗證

### 3.1 MSVC `SNF_STATIC_ASSERT` 假條件測試
- **CWD**：`<WORK_DIR>\scratch`（透過 `vcvars64.bat`）
- **指令**：`cl /nologo /W3 /c /Fo<WORK_DIR>\scratch\static_assert_false.obj <WORK_DIR>\scratch\static_assert_false.c`
- **結束碼**：`2`（外層 wrapper 列印 `CL_EXIT=2`）
- **紀錄**：`evidence/v3-static-assert-false.log`（測試源碼複本存於 `evidence/fixtures/static_assert_false.c`）
- **輸出尾端**：
  ```text
  <WORK_DIR>\scratch\static_assert_false.c(12): error C2118: 負數註標
  <WORK_DIR>\scratch\static_assert_false.c(12): error C2148: 陣列的總大小不能超過 0x7fffffff 位元組
  CL_EXIT=2
  ```

### 3.2 本機 `soneflow-ffi` release 建置與 MSVC C smoke
- **CWD**：`<WORK_DIR>\repo\soneflow-ffi`
- **指令 1**：`cargo build --release` → exit `0`（`evidence/v3-ffi-release-build.log`）
- **指令 2**（透過 `vcvars64.bat` + `cmd /d /c`）：
  ```cmd
  cl /nologo /W3 /Iinclude /Fo<WORK_DIR>\scratch\c-smoke\smoke.obj /Fe<WORK_DIR>\scratch\c-smoke\smoke.exe tests\smoke.c /link /LIBPATH:..\target\release soneflow_ffi.dll.lib || exit /b 1
  copy /Y ..\target\release\soneflow_ffi.dll <WORK_DIR>\scratch\c-smoke\ >NUL || exit /b 1
  <WORK_DIR>\scratch\c-smoke\smoke.exe || exit /b 1
  cl /nologo /W3 /Iinclude /Fo<WORK_DIR>\scratch\c-smoke\quality_v1_smoke.obj /Fe<WORK_DIR>\scratch\c-smoke\quality_v1_smoke.exe tests\quality_v1_smoke.c /link /LIBPATH:..\target\release soneflow_ffi.dll.lib || exit /b 1
  <WORK_DIR>\scratch\c-smoke\quality_v1_smoke.exe || exit /b 1
  ```
- **結束碼**：`0`
- **紀錄**：`evidence/v3-msvc-smoke.log`
- **輸出尾端**：
  ```text
  smoke ok: frames=500 zwtv_n0=3.778508
  quality_v1_smoke.c
  include\soneflow.h(1): warning C4819: ...
  PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback
  ```

### 3.3 Windows `cmd` 多行失敗掩蓋實測
- **CWD**：`<WORK_DIR>\scratch`
- **指令**：`cmd /D /E:ON /V:OFF /S /C "<WORK_DIR>\scratch\probe_no_guard.cmd"` 與 `probe_with_guard.cmd`
- **結束碼**：無 `|| exit /b 1` 時為 `0`（印出 `after_first_cmd`）；有 `|| exit /b 1` 時為 `1`（立即中止）。
- **紀錄**：`evidence/v3-cmd-exit-probe.log`

---

## 4. V4：`tools/arch_check.py` 合成 Fixture 測試

- **CWD**：除了 `case4b` 使用 `<WORK_DIR>\scratch`，其餘皆為 `<WORK_DIR>\repo`
- **指令**：`python <WORK_DIR>\repo\tools\arch_check.py --crap <WORK_DIR>\scratch\crap-fixtures\<case>.json`
- **紀錄**：`evidence/v4-fixtures.log`（12 組 fixture 存於 `evidence/fixtures/`）
- **實測結束碼彙整**：
  - `case1_ffi_over_30` → exit `1`（`CRAP 31.0 > 30.0 ffi_high soneflow-ffi/src/lib.rs:10`）
  - `case2_ffi_under_30_high_cc` → exit `0`（`crap per crate: soneflow: 2, soneflow-ffi: 2`）
  - `case3_outside_workspace` → exit `1`（`unattributed metric outside_fn`）
  - `case4a_relative_paths_from_repo_cwd` → exit `0`
  - `case4b_relative_paths_from_other_cwd` → exit `1`（CWD 非 repo 根目錄時相對路徑無法歸屬）
  - `case4c_abs_forward_slashes` → exit `0`
  - `case4d_abs_backslashes` → exit `0`
  - `case4e_case_diff_existing_file` → exit `0`
  - `case4f_case_diff_nonexistent_file` → exit `0`
  - `case5_cfg_test_file_excluded` → exit `0`（`core/calc_slopes/checked_tests.rs` CRAP 99.0 被排除）
  - `case6_src_empty_ffi_present` → exit `1`（`have no entry under ...`）
  - `case7_primary_crate_non_src_file` → exit `1`（`unattributed metric hash_gate_fn`）

---

## 5. V5：本機允許套件與工具檢查

### 5.1 根目錄工具與 Rust 格式／Clippy
- **CWD**：`<WORK_DIR>\repo`
- `cargo fmt --check` → exit `0`（`evidence/v5-fmt.log`）
- `cargo clippy --workspace --all-targets -- -D warnings` → exit `0`（`evidence/v5-clippy.log`）
- `python -m unittest discover -s tools -v` → exit `0`（`Ran 74 tests ... OK`，`evidence/v5-tools-unittest.log`）
- `python tools/fnmetrics.py --check` → exit `0`（`over limits (cc > 15 or ploc > 80): 0`，`evidence/v5-fnmetrics.log`）
- `python tools/public_api.py --check` → exit `0`（`public_api: ok (266 lines)`，`evidence/v5-public-api.log`）
- `python tools/doc_pairs.py --check` → exit `0`（`ok`，`evidence/v5-doc-pairs.log`）
- `python tools/contract_tests.py` → exit `0`（`contract_tests: ok (111 tests)`，`evidence/v5-contract-tests.log`）

### 5.2 `soneflow/` 允許測試與 Rustdoc（`REQUIRE_AVX2=1`，未設 `HASH_GATE_DUMP_ONLY`）
- **CWD**：`<WORK_DIR>\repo\soneflow`
- `cargo test --lib` → exit `0`（`143 passed; 0 failed; 0 ignored`，`evidence/v5-soneflow-lib.log`）
- `cargo test --doc` → exit `0`（`20 passed; 0 failed; 0 ignored`，`evidence/v5-soneflow-doc.log`）
- `cargo test --doc --features internals` → exit `0`（`20 passed; 0 failed; 0 ignored`，`evidence/v5-soneflow-doc-internals.log`）
- `cargo test --test hash_gate -- --nocapture` → exit `0`（`1 passed`，`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`，`evidence/v5-soneflow-hash-gate.log`）
- `cargo test --test api_errors --test fp_environment --test l4_batch_fault --test nl_zero_init --test output_grid --test py_contract_dump --test simd_dispatch --test stream_alloc --test stream_fault_rt --test stream_no_rayon` → exit `0`（10 個測試二進位合計 `34 passed; 0 failed; 1 ignored`，`evidence/v5-soneflow-default-int.log`）
- `cargo test --features internals --test core_characterization --test determinism --test low_freq_correction --test main_loudness_rounding --test simd_parity --test stream_contract --test stream_scalar --test zup_eps` → exit `0`（8 個測試二進位合計 `44 passed; 0 failed; 1 ignored`，`evidence/v5-soneflow-internals-int.log`）
- `cargo test --example cli` → exit `0`（`6 passed; 0 failed; 0 ignored`，`evidence/v5-soneflow-cli.log`）
- `cargo doc --no-deps`（`RUSTDOCFLAGS=-D warnings`）→ exit `0`（`evidence/v5-soneflow-rustdoc.log`）
- `cargo doc --no-deps --features internals`（`RUSTDOCFLAGS=-D warnings`）→ exit `0`（`evidence/v5-soneflow-rustdoc-internals.log`）

### 5.3 `soneflow-ffi/` 測試
- **CWD**：`<WORK_DIR>\repo\soneflow-ffi`
- `cargo test --features test-panic` → exit `0`（`tests/ffi.rs` 17 passed、`tests/quality_v1.rs` 6 passed；`evidence/v5-ffi-test-panic.log`）

---

## 6. 交付前去識別化與完整性清單

- **CWD**：`<WORK_DIR>\repo`
- 初次去識別化：`python tools/redact_paths.py docs/verification/2026-11-30-deps-ci-gates-ec65778` → exit `0`（`31 file(s) changed`）
- 手動補處理 `commands.md` 中緊接 `/Fo`、`/Fe` 的三個工作目錄路徑並再次執行：
  - `python tools/redact_paths.py docs/verification/2026-11-30-deps-ci-gates-ec65778` → exit `0`（`0 file(s) changed`）
  - `python tools/redact_paths.py --check docs/verification/2026-11-30-deps-ci-gates-ec65778` → exit `0`（`clean`）
  - `python tools/redact_paths.py --check --strict docs/verification/2026-11-30-deps-ci-gates-ec65778` → exit `0`（`clean`，0 筆非 UTF-8 略過檔）
- 額外人工掃描整個交付資料夾確認無殘留本機識別路徑後，產製去識別化後版本之 `MANIFEST.sha256`。
