# soneflow `fix/deps-ci-gates` 獨立驗證報告

- **總判定**：**PASS**
- **受驗分支／commit**：`fix/deps-ci-gates` @ `ec657789ba629403ca0393bb332755f5c3aecd0d`（簡寫 `ec65778`）
- **基準 commit**：`6a7d6b89f568a5cce5e85ecf6704a25f731aa62e`（`main`）
- **受驗 CI 紀錄**：GitHub Actions run `46330394075`（`inputs/ci-run-46330394075.log`，15 個 job 全綠）
- **驗證環境**：Windows (`x86_64`)、`rustc 1.99.1 (58cf8f9c3 2026-10-13)`、`cargo 1.99.1`、`cargo-deny 0.20.2`、`Python 3.11.9`、MSVC Build Tools 2022 (`cl` `/W3`)、`maturin 1.16.0`、`pytest 9.2.0`、`numpy 2.4.6`

---

## 完成條件逐項驗證

### 條件 1：`cargo deny check advisories bans sources` 與 CI 閘門

- **判定**：**PASS**
- **查證事實**：
  1. `deny.toml` 檢查：`[advisories]` 無任何 `ignore` 條目；`[bans]` 設 `multiple-versions = "warn"`；`[sources]` 設 `unknown-registry = "deny"`、`unknown-git = "deny"`，且 `allow-registry = ["https://github.com/rust-lang/crates.io-index"]`（未啟用 `licenses` 檢查，屬範圍外）。
  2. 基線 `6a7d6b8`（於獨立 worktree 執行）`cargo deny check advisories bans sources` 結束碼 **1**：偵測到 `pyo3 v0.23.5` 兩項漏洞 `RUSTSEC-2025-0020` 與 `RUSTSEC-2026-0177`（`advisories FAILED, bans ok, sources ok`）。
  3. 受驗快照 `ec65778` 本機執行 `cargo deny check advisories bans sources` 結束碼 **0**：`advisories ok, bans ok, sources ok`（`syn 2.0.119` 與 `syn 3.0.10` 並存僅觸發 `warning[duplicate]`）。
  4. `.github/workflows/ci.yml` 的 `on:` 區塊與 `6a7d6b8` 完全相同（`push: branches: [main]`、`pull_request:`、`workflow_dispatch:`），未更改觸發條件；`tools` job（`ubuntu-latest`）新增安裝 `cargo-deny@0.20.2` 並執行 `cargo deny check advisories bans sources`，於 CI run `46330394075` 通過（`advisories ok, bans ok, sources ok`）。
  5. 比對 `inputs/implementer-report.md`：該回報撰寫於 `7b9bddf`（當時尚未還原 `branches: [main]`），與最終 `ec65778` 不符；`ec65778` 已正確還原 `branches: [main]` 並同步更新 `CHANGELOG.md`。
- **證據與指令**：
  - `cargo deny check advisories bans sources` on `6a7d6b8` → exit `1`（[`evidence/v2-deny-6a7d6b8.log`](evidence/v2-deny-6a7d6b8.log)）
  - `cargo deny check advisories bans sources` on `ec65778` → exit `0`（[`evidence/v2-deny-ec65778.log`](evidence/v2-deny-ec65778.log)）
  - CI `tools` job 摘要（[`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt)）

---

### 條件 2：Python 綁定（`soneflow-py`）依賴升級與行為／雜湊不變性

- **判定**：**PASS**
- **查證事實**：
  1. `soneflow-py/Cargo.toml` 升級為 `pyo3 = { version = "0.30", features = ["abi3-py39", "extension-module"] }` 與 `numpy = "0.30"`，`abi3-py39` 不變。
  2. `Cargo.lock` 程式化比對顯示所有版本與依賴字串變更皆來自 `pyo3`（`0.23.5 -> 0.30.1`）與 `numpy`（`0.23.0 -> 0.30.0`）及其傳遞依賴：`pyo3-build-config` / `pyo3-ffi` / `pyo3-macros` / `pyo3-macros-backend`（`0.23.5 -> 0.30.1`）、`target-lexicon`（`0.12.16 -> 0.13.6`）、`syn` 新增 `3.0.10`（並將 `serde_derive`、`thiserror-impl`、`wasm-bindgen-macro-support`、`zerocopy-derive` 的 `"syn"` 明確消歧義為 `"syn 2.0.119"`，版本與 checksum 不變）、移除 `indoc 2.0.7`、`memoffset 0.9.1`、`unindent 0.2.4`。沒有任何不相關套件被升級。
  3. `soneflow-py/src/lib.rs` 僅有 6 處 API 改名（`Python::allow_threads` → `Python::detach`），分別位於 `loudness_zwtv`、`loudness_zwst`、`PyZwtvStream::push`、`PyZwtvStream::flush`、`push_with_quality`、`flush_with_quality`，每次釋放 GIL 的閉包範圍、輸入複製與錯誤映射與基線完全相同。
  4. `git diff --quiet 6a7d6b8 ec65778 -- soneflow-py/pyproject.toml soneflow-py/python soneflow-py/tests/test_smoke.py soneflow-py/tests/test_stream.py soneflow-py/tests/test_quality_v1.py` 結束碼 **0**；`requires-python = ">=3.9"` 不變。
  5. 本機清掉 `VIRTUAL_ENV` 與 `HASH_GATE_DUMP_ONLY` 後以 `maturin build --release` 建出 `soneflow-0.2.1-cp39-abi3-win_amd64.whl`（exit `0`），裝入全新 venv 跑 `pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP`：**47 passed**（exit `0`），且 Windows `x86_64` N 雜湊為 **asserted**（`zero: 0x14ea93cd3db8ee1e`、`mosqito_tail: 0x6b9dfe6cb1b8dc0a`）。
  6. CI run `46330394075` 四個 `py` runner（`windows-latest`、`ubuntu-latest`、`ubuntu-24.04-arm`、`macos-15`）全部 **47 passed**；其中 Linux x86_64（`zero: 0x0903a8cd5d00e13d`、`mosqito_tail: 0xd6208c5d3656eecb`）與 Linux aarch64（`zero: 0xe620694f2130d45b`、`mosqito_tail: 0xe234c0d052d7e3bd`）皆為 **asserted**，數值與 `soneflow-py/tests/test_smoke.py` 中 `N_HASHES` 完全一致。
- **證據與指令**：
  - `Cargo.lock` 比對（[`evidence/v2-cargo-lock-diff.txt`](evidence/v2-cargo-lock-diff.txt)）
  - 本機建置與測試紀錄（[`evidence/v2-maturin-build.log`](evidence/v2-maturin-build.log)、[`evidence/v2-pytest.log`](evidence/v2-pytest.log)）
  - CI `py` job 彙總（[`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt)）

---

### 條件 3：`soneflow-ffi/tests/quality_v1_smoke.c` 在四個 FFI runner 編譯與執行

- **判定**：**PASS**
- **查證事實**：
  1. CI run `46330394075` 四個 `ffi` runner 皆以與 `smoke.c` 完全相同的編譯旗標編譯並執行 `quality_v1_smoke.c`，且全部印出 `PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback`：
     - `ubuntu-latest` / `ubuntu-24.04-arm`：`gcc -Wall -Wextra -Iinclude tests/quality_v1_smoke.c -L../target/release -lsoneflow_ffi -lm -o quality_v1_smoke`
     - `macos-15`：`cc -Wall -Wextra -Iinclude tests/quality_v1_smoke.c -L../target/release -lsoneflow_ffi -lm -o quality_v1_smoke`
     - `windows-latest`：`cl /nologo /W3 /Iinclude tests\quality_v1_smoke.c /link /LIBPATH:..\target\release soneflow_ffi.dll.lib || exit /b 1`
  2. 比對 `quality_v1_smoke.c` diff：所有 15 條編譯期斷言（3 個 `sizeof`、3 個對齊、6 個 `offsetof`、3 個 flag 常數）的條件與數值與基線一字不差，所有 runtime 斷言未更動；僅新增 `_MSC_VER` 分支將 `_Static_assert`／`_Alignof` 封裝為 `SNF_STATIC_ASSERT`／`SNF_ALIGNOF` 以相容 MSVC 預設 C 模式。
  3. 本機 MSVC 負長度陣列探針（[`evidence/fixtures/static_assert_false.c`](evidence/fixtures/static_assert_false.c)，條件 `1 == 2`）以 `cl /nologo /W3 /c` 編譯確實失敗（exit `2`，`error C2118`、`error C2148`），證實 `_MSC_VER` 分支不是空巨集。
  4. 本機編譯 `soneflow-ffi` release（exit `0`）後以相同 MSVC `/W3` 旗標編譯並執行 `smoke.c` 與 `quality_v1_smoke.c`，兩者皆通過（exit `0`）。
  5. 本機 `cmd /D /E:ON /V:OFF /S /C` 實測確認：未加 `|| exit /b 1` 時前一行失敗會被後續 `echo` 掩蓋而結束碼為 `0`；加上 `|| exit /b 1` 後會立即以結束碼 `1` 失敗退出。
- **證據與指令**：
  - CI FFI 紀錄摘錄（[`evidence/v3-ci-ffi-extract.txt`](evidence/v3-ci-ffi-extract.txt)）
  - 本機 MSVC 編譯期斷言失敗探針與煙霧測試（[`evidence/v3-static-assert-false.log`](evidence/v3-static-assert-false.log)、[`evidence/v3-ffi-release-build.log`](evidence/v3-ffi-release-build.log)、[`evidence/v3-msvc-smoke.log`](evidence/v3-msvc-smoke.log)）
  - Windows `cmd` exit-code 探針（[`evidence/v3-cmd-exit-probe.log`](evidence/v3-cmd-exit-probe.log)）

---

### 條件 4：`tools/arch_check.py` 跨 crate CRAP 檢查與先紅後綠測試

- **判定**：**PASS**
- **查證事實**：
  1. Commit 順序與先紅後綠驗證：`69fb2a6` 只修改 `tools/test_arch_check.py` 新增 3 項測試。在獨立 worktree 執行 `python -m unittest tools.test_arch_check -v`：
     - `69fb2a6`（RED）：結束碼 **1**（Ran 34 tests, `FAILED (failures=3)`），失敗的 3 項正是新增測試：
       - `test_other_workspace_crate_exceeding_crap_limit_fails`
       - `test_other_workspace_crate_is_counted_without_primary_scope_limits`
       - `test_unattributed_metric_is_reported_as_violation`
     - `6939776`（GREEN）：結束碼 **0**（Ran 34 tests, `OK`）。
  2. 自製 12 組 `crap.json` fixture（含 `evidence/fixtures/case*.json`）實測 `tools/arch_check.py`：
     - `case1_ffi_over_30`（FFI CRAP 31.0 > 30.0）：exit **1**，`FAIL (1)`，`CRAP 31.0 > 30.0 ffi_high soneflow-ffi/src/lib.rs:10`，`crap per crate: soneflow: 2, soneflow-ffi: 1`。
     - `case2_ffi_under_30_high_cc`（FFI `src/core/probe.rs` CRAP 20.0, CC 25.0）：exit **0**，`PASS`，`crap per crate: soneflow: 2, soneflow-ffi: 2`，主 crate `per_scope` 仍為 `{'core': 1, 'zwtv': 1}`（未誤套主 crate `core` cc_max=8）。
     - `case3_outside_workspace`：exit **1**，`FAIL (1)`，回報 `unattributed metric outside_fn ...: path is outside --src and declared workspace crates`。
     - `case4a_relative_paths_from_repo_cwd` / `case4c_abs_forward_slashes` / `case4d_abs_backslashes` / `case4e_case_diff_existing_file` / `case4f_case_diff_nonexistent_file`：皆 exit **0**，`soneflow-ffi` 正確歸屬計數 1。
     - `case4b_relative_paths_from_other_cwd`（在非 repo root 的 CWD 下使用相對路徑）：exit **1**（詳見停車場項 1）。
     - `case5_cfg_test_file_excluded`（`soneflow/src/core/calc_slopes/checked_tests.rs` CRAP 99.0）：exit **0**，該 `cfg(test)` 檔案維持排除，`soneflow` 計數仍為 2。
     - `case6_src_empty_ffi_present`（僅有 FFI 紀錄、`--src` 無紀錄）：exit **1**，`FAIL (3)`（回報無 `--src` 紀錄及兩項空 scope）。
     - `case7_primary_crate_non_src_file`（`soneflow/tests/hash_gate.rs`）：exit **1**（詳見停車場項 2）。
  3. CI run `46330394075` `arch` job 輸出：`crap: PASS`、`crap per crate: soneflow: 403, soneflow-ffi: 19`、`crap: 422 functions {'core': 42, 'zwtv': 311}`，最高 CRAP `20.0`。
- **證據與指令**：
  - 先紅後綠紀錄（[`evidence/v1-red-69fb2a6.log`](evidence/v1-red-69fb2a6.log)、[`evidence/v1-green-6939776.log`](evidence/v1-green-6939776.log)）
  - Fixture 執行與 CI `arch` 摘錄（[`evidence/v4-fixtures.log`](evidence/v4-fixtures.log)、[`evidence/v4-ci-arch-extract.txt`](evidence/v4-ci-arch-extract.txt)）

---

### 條件 5：產品碼與標頭逐位元不變、`hash_gate` 與 CI 全綠

- **判定**：**PASS**
- **查證事實**：
  1. `git diff --stat 6a7d6b8..ec65778` 僅變動 9 個檔案（`.github/workflows/ci.yml`、`CHANGELOG.md`、`Cargo.lock`、`deny.toml`、`soneflow-ffi/tests/quality_v1_smoke.c`、`soneflow-py/Cargo.toml`、`soneflow-py/src/lib.rs`、`tools/arch_check.py`、`tools/test_arch_check.py`），全部屬於條件 1–4 範圍。
  2. `git diff --quiet 6a7d6b8 ec65778 -- soneflow soneflow-ffi/src soneflow-ffi/include` 結束碼 **0**；兩個 commit 的 tree hash 完全一致：
     - `soneflow`：`5d8e4b315c40a777f01c9a17f8f85dffbd590b6e`
     - `soneflow-ffi/src`：`e618543aab78dd7f7b745b58d818800112f8ca1b`
     - `soneflow-ffi/include`：`ce5f18cb83456e88c5d59d2d19589055076dc0c9`
  3. 逐段比對 `.github/workflows/ci.yml` diff：沒有刪除或放寬任何既有 job、步驟、環境變數、feature 或測試清單。
  4. CI run `46330394075` 全部 15 個 job（`arch`、`coverage-aarch64`、4 個 `ffi`、4 個 `py`、4 個 `test`、`tools`）均確認 checkout `ec657789ba629403ca0393bb332755f5c3aecd0d` 並執行至 `Complete job`，無 `##[error]` 或失敗結束碼；`hash_gate` 於 `ubuntu-latest`（4 組）與 `ubuntu-24.04-arm`（2 組）均為 **asserted**。
  5. 本機執行所有允許檢查全數結束碼 **0**：
     - `cargo fmt --check`、`cargo clippy --workspace --all-targets -- -D warnings`
     - `python -m unittest discover -s tools -v`（74 tests OK）、`fnmetrics.py --check`（over limits: 0）、`public_api.py --check`（266 lines）、`doc_pairs.py --check`、`contract_tests.py`（111 tests）
     - `soneflow/`：`--lib`（143 passed）、`--doc`（20 passed）、`--doc --features internals`（20 passed）、`--test hash_gate -- --nocapture`（1 passed，asserted `["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`）、default integration 10 套（34 passed, 1 ignored）、internals integration 8 套（44 passed, 1 ignored）、`--example cli`（6 passed）、`cargo doc --no-deps`（含 default 與 `internals`）
     - `soneflow-ffi/`：`cargo test --features test-panic`（17 + 6 = 23 passed）
- **證據與指令**：[`evidence/v1-ci-diff.txt`](evidence/v1-ci-diff.txt)、[`evidence/v5-ci-summary.txt`](evidence/v5-ci-summary.txt) 及各本機執行紀錄（詳見 [`commands.md`](commands.md)）。

---

## 發現

- **阻擋項**：0 項。
- **更正項**：0 項。
- **停車場項**：
  1. **`arch_check.py` 相對路徑與 CWD 相依性**：當 `--crap` JSON 含相對路徑且呼叫者 CWD 非 repo 根目錄時（`case4b_relative_paths_from_other_cwd`），`Path(e["file"]).resolve()` 依 CWD 解析而判定為 `unattributed metric`（exit `1`）。CI 環境下 `cargo crap` 輸出絕對路徑且 `arch_check.py` 於 repo 根目錄執行，不影響現有閘門。
  2. **`arch_check.py` 主 crate 非 `src/` 路徑歸屬**：`_crap_crates` 排除了 `member == root`（`soneflow`），若未來出現主 crate 非 `src/` 的 metric（例如 `soneflow/tests/hash_gate.rs` 的 `case7`），會被判為 `unattributed metric`。目前 `cargo crap` 僅分析 `src/` 下函式。
  3. **實作回報與最終 commit 時點落差**：`inputs/implementer-report.md` 記錄的是 `7b9bddf`（當時移除 `push.branches: [main]`），而 `ec65778` 已還原 `branches: [main]` 並調整 `CHANGELOG.md`。受驗快照 `ec65778` 本身符合條件 1。
  4. **`syn` 雙版本警告**：`pyo3 0.30.1` 使用 `syn 3.0.10`，既有相依鏈使用 `syn 2.0.119`，`cargo deny` 依 `deny.toml` 的 `multiple-versions = "warn"` 輸出 duplicate warning 並正常通過。
  5. **MSVC CP950 警告 C4819**：本機繁體中文 Windows 語系下編譯 `smoke.c`、`quality_v1_smoke.c` 與 `include\soneflow.h` 時，MSVC 維持輸出既有的 `warning C4819`（未影響編譯與執行）。

---

## 沒能驗證的項目

1. **ISO 532-1 材料與禁止測試**：依規則未執行、未讀取 `annexb*`、`golden_*`、`stream_golden`、`annexb_validator`（含 `--skip csv_`）、`soneflow-py/tests/test_parity_mosqito.py`、`private/tools/iso_material_check.py` 或任何讀取 `data/` 的程式（此工作區亦無 `data/`）。
2. **Linux / macOS / aarch64 本機實體執行**：本機僅為 Windows x86_64；跨平台結果係依據受驗快照 `ec65778` 的 GitHub Actions run `46330394075` 完整日誌驗證。
3. **效能基準與變異測試**：依委託指示未執行 `tools/bench_binding.py`、`cargo bench` 與 `cargo-mutants`。
