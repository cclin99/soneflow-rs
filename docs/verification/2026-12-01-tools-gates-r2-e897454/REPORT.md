# 獨立驗收報告：檢查工具第二輪（`fix/tools-gates-r2` @ `e897454`）

- **驗收者**：Gemini 4 Neon（獨立驗收；經使用者 2026-12-01 核可，因本輪實作者為 GPT-6 Astra）
- **日期**：2026-12-01（Asia/Taipei）
- **受驗 commit**：`e897454efc2453c282f72acc0e86b249d075473c`（`e897454`，分支 `fix/tools-gates-r2`）
- **比較基準**：`ab4b6df`（`main`，tag `v0.3.0`）
- **受驗範圍**：`ab4b6df..e897454` 共 8 個 commit（`5645a3f`、`4588113`、`b928fae`、`9287ffd`、`8f096fe`、`76dfc05`、`0104a2b`、`e897454`）
- **CI 證據**：workflow_dispatch run `46636376118`（輸入檔 `run-46636376118.json`、`run-46636376118.log`）
- **驗收環境**：Windows x86_64、`rustc 1.99.1`、`cargo 1.99.1`、Python `3.11.9`（鎖定環境 `numpy 2.4.6`、`scipy 1.17.1`、`maturin 1.14.1`、`pytest 9.1.1`）

---

## 總判定與摘要

- **總判定**：**PASS**
- **阻擋項**：**0**

| # | 完成條件 | 判定 | 摘要證據 |
|---|---|---|---|
| **V1** | 契約測試是真的有被收集到 | **PASS** | CI `contracts` 讀取 4 平台共 24 份清單、`matched 111/111`、`ok (111 tests)`；5 個 aarch64 專屬引用均證實出自 `ubuntu-24.04-arm`／`macos-15`；本機重現 `106/111`（僅缺該 5 項、0 歧義、0 ignored）；`ci.yml` 參數逐字對齊；8 組工具層金絲雀（6 反向阻擋＋2 正向放行）全數符合預期；C1（`b928fae`）與 C4（`0104a2b`）紅燈證據重現與實作回報一致且未削弱既有斷言。 |
| **V2** | 係數表與產生器的漂移會被 CI 抓到 | **PASS** | CI `tools` 執行 `gen_tables.py --check` 綠燈（`compared=601 unequal=99 max_relative_error=7.2494272242368075e-15 max_ulp_difference=53`）；本機鎖定 venv 跑 `gen_tables.py --check` 為 `unequal=0` 且與 `git show e897454:soneflow/src/tables_noct.rs` 逐位元相同；5 組金絲雀（`1e-9` 失敗、3 ulp 通過、`NOCT_DECIM_Q` 失敗、`FS` 失敗、`0.0 -> 1e-300` 失敗）全數符合預期；`1e-12` 容差經敏感度分析屬合理。 |
| **V3** | 產品輸出不變 | **PASS** | `ab4b6df..e897454` 僅修改 `tools/`、`.github/workflows/ci.yml`、`CHANGELOG.md`（8 檔），產品碼、產品測試、Cargo/pyproject 與雙語契約檔零差異（exit 0）；本機 `hash_gate` debug 預設 feature 輸出 `asserted`（exit 0）；CI 17 個 job 全綠且兩 Linux `test`／`py` job 皆為 asserted；`tools/` 全部 9 個測試檔 209 tests 全過（exit 0）；`cargo fmt --check` 與 `cargo clippy --workspace --all-targets -- -D warnings` 皆為 exit 0；`CHANGELOG.md` 與工具 docstring 與行為一致。 |
| **U** | 使用者本人的 ISO 測試與材料檢查 | **待使用者執行** | 依專案規則與 ISO 授權 §7 b，AI 代理未接觸任何 ISO 材料或執行讀 `data/` 的測試，不算失敗；清單見下方「待使用者執行」。 |

### 阻擋項（Blockers）

無（0 項）。

### 更正項（Corrections，非阻擋）

1. **`tools/gen_tables.py` docstring 第 9 行措辭偏低估**：註解寫「math libraries that can differ by a few ulps」，但實際在 `ubuntu-latest` 上測得 328 個非整數浮點係數中有 99 個不同、最大差異達 **53 ulp**（相對誤差 `7.25e-15`），因高階／窄頻濾波器合成條件數約 40–50 倍所致。建議改寫為「can differ by tens of ulps (measured up to 53 ulp / 7.25e-15 relative on ubuntu-latest)」。
2. **`CHANGELOG.md` 第 18–19 行斷行不齊**：`Check generated coefficient tables with` 處有一處多餘短換行（純排版細節，敘述內容與實作完全一致）。

### 停車場（Parking Lot，範圍外／未來強化建議，非阻擋）

1. **`contracts` job 缺少平台／檔案完整性斷言（潛在假綠缺口）**：`.github/workflows/ci.yml` 的 `contracts` 使用 `actions/download-artifact@v6` 搭配 `pattern: test-list-*`，且 `contract_tests.py --lists` 僅檢查每個引用至少出現一次。若未來某個 runner（例如 `windows-latest`）誤刪上傳步驟、或 `test` job 內四個收集步驟之一被刪而 `test-lists/*.jsonl` 仍有其餘檔案（`if-no-files-found: error` 僅在 0 檔時觸發），同架構的另一 runner（例如 `ubuntu-latest`）仍會補足全部引用，導致 `contracts` 仍報 `111/111 ok`，進而漏抓只在缺失平台上發生的 `ignored/skipped`。建議在 `contracts` 驗證預期的 `(platform, step)` 矩陣（或 24 份清單齊全）。
2. **`tools/list_tests.py rust` 未將 `--` 後的測試執行檔篩選參數轉交給 libtest**：`rust_records` 將 `-- <args>` 傳給 `cargo test --no-run`（Cargo 在 `--no-run` 時忽略 `--` 後參數），後續只跑 `[executable, '--list', '--format', 'terse']`。目前 `ci.yml` 所有被收集步驟中僅 `hash_gate` 帶有 `-- --nocapture`（非篩選參數），因此**現況無假綠風險**；但若未來有被收集步驟加上 `-- --skip <name>` 或篩選詞，`list_tests.py` 仍會將被跳過的測試列為 active。
3. **`tools` job 將 `test_list_tests.py` 拆在尾端獨立步驟**：`ci.yml` 第 260 行跑 8 個 `tools/test_*.py`，第 267 行才另跑 `tools/test_list_tests.py`。兩步皆無條件執行，功能等價；合併成單一 unittest 步驟可讓工具測試總數（209）一目了然。
4. **`tools/redact_paths.py` 不識別縮寫工作目錄前綴**：`WORK_DIR_NAME` 僅涵蓋 `(?:iso532|soneflow)[\w.-]*`，不含如本輪工作目錄的簡稱；因此交付前除跑 `redact_paths.py --check --strict` 外，必須照規則人工掃描磁碟機代號與自訂工作路徑。

### 待使用者執行（U：ISO 材料與 `data/` 相關檢查）

請使用者本人在具 `data/` 與 `private/` 的本機工作複本上執行以下指令（本獨立驗收未執行亦未存取相關檔案）：

```bash
cargo test --manifest-path soneflow/Cargo.toml --test annexb
cargo test --manifest-path soneflow/Cargo.toml --test annexb_validator
cargo test --manifest-path soneflow/Cargo.toml --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

---

## 1. V1 驗證細節：契約測試實際收集

### 1.1 CI 紀錄核對（`run-46636376118.log`／`run-46636376118.json`）

- Workflow run `46636376118`（`event=workflow_dispatch`、`headSha=e897454efc2453c282f72acc0e86b249d075473c`、`conclusion=success`）。
- `contracts` job 下載 `Total of 12 artifact(s) downloaded`，`contract_tests.py --lists test-lists` 實際讀入 **24 份** `.jsonl` 清單：
  - 4 平台 × `ffi.jsonl`（各 23 列）
  - 4 平台 × `pytest.jsonl`（各 47 列）
  - 4 平台 × `test` 4 份：`hash-gate.jsonl`（各 1 列）、`integration.jsonl`（aarch64 兩平台各 36 列，x86_64 兩平台各 35 列）、`internals.jsonl`（aarch64 兩平台各 43 列，x86_64 兩平台各 45 列）、`lib.jsonl`（aarch64 兩平台各 118 列，x86_64 兩平台各 143 列）。
- 輸出結果：`contract_tests: matched 111/111 references`、`contract_tests: ok (111 tests)`。
- **5 個 aarch64 專屬引用驗證**（見 `commands/ci-run-46636376118-extract.txt`）：在整份 `run-46636376118.log` 搜尋以下 5 個測試名稱，全部**僅**出現於 `test (ubuntu-24.04-arm)`、`test (macos-15)` 與 `coverage-aarch64`（且皆為 `ok`），在 `ubuntu-latest` 與 `windows-latest` 皆為 0 命中，證實非誤對：
  1. `soneflow/src/core/calc_slopes/checked_tests.rs::rounding_rejection_is_atomic_and_follows_domain_checks_aarch64`（`lib`）
  2. `soneflow/src/numeric_guard.rs::fpcr_rounding_modes_are_read_only`（`lib`）
  3. `soneflow/src/zwtv/stream/denormal.rs::guard_sets_fz_and_restores_fpcr_and_fpsr`（`lib`）
  4. `soneflow/tests/fp_environment.rs::push_and_flush_restore_fpcr_and_fpsr`（`integration`）
  5. `soneflow/tests/simd_parity.rs::automatic_dispatch_is_the_scalar_backend`（`internals`）

### 1.2 本機重現（Windows x86_64）

以 `ci.yml` 相同參數在 `repo/` 產生 6 份清單（存於 `lists/`，命令詳見 `commands/v1-local-lists.txt`、`commands/v1-pytest-local.txt`、`commands/v1-contracts-local.txt`）：

| 清單 | 結束碼 | 列數 | 備註 |
|---|---:|---:|---|
| `lists/lib.jsonl` | 0 | 143 | 與 CI `windows-latest` 一致 |
| `lists/hash-gate.jsonl` | 0 | 1 | 與 CI 一致 |
| `lists/integration.jsonl` | 0 | 35 | 與 CI `windows-latest` 一致 |
| `lists/internals.jsonl` | 0 | 45 | 與 CI `windows-latest` 一致 |
| `lists/ffi.jsonl` | 0 | 23 | 與 CI 一致 |
| `lists/pytest.jsonl` | 0 | 47 | `maturin 1.14.1 --release` 建 wheel、乾淨 venv 跑 3 份 pytest 全過（`47 passed`），且 Windows N 雜湊輸出 `asserted on ('win32', 'x86_64')` |

執行 `python tools/contract_tests.py --lists <lists>`：
- 結束碼：**1**（Windows x86_64 預期行為）
- 結果：`contract_tests: matched 106/111 references`、`contract_tests: 5 problem(s)`，缺漏恰好為上述 5 個 aarch64 專屬引用，**0 歧義、0 ignored/skipped**。

### 1.3 CI 接線審查（`git diff ab4b6df e897454 -- .github/workflows/ci.yml`）

- `test` 4 個收集步驟（`lib`、`hash-gate`、`integration`、`internals`）與 `ffi` 收集步驟（`--features test-panic`）之 cargo 參數與對應執行步驟**逐字一致**。
- 既有執行步驟指令除 `py` job 的 pytest 新增 `--junitxml=../test-lists/pytest.xml` 外，**完全未改**。
- Artifact 名稱（`test-list-test-${{ matrix.os }}`、`test-list-ffi-${{ matrix.os }}`、`test-list-py-${{ matrix.os }}`）均對齊 `contracts` 的 `pattern: test-list-*` 與 `path: test-lists`。
- `contracts` 的 `needs: [test, ffi, py]` 完整涵蓋三個 matrix job。
- 潛在假綠缺口評估已記錄於上方「停車場」第 1、2 項（對目前提交不構成阻擋）。

### 1.4 工具層金絲雀（獨立 `canary` 快照，8 組）

所有金絲雀均於 `git archive e897454` 建立之獨立快照中一次僅改一處、跑完還原並核對原始位元組無誤。各組 diff、清單對應列與完整輸出存於 `canary/v1*.txt`。由於本機為 x86_64（完整 `BEHAVIOUR-CONTRACTS.md` 固定少 5 個 aarch64 引用），每組皆同時以「單一引用雙語文件（驗證 exit 0 vs exit 1）」與「完整 `BEHAVIOUR-CONTRACTS.md`（驗證問題數 5→6 或維持 5）」交叉檢驗：

| 編號 | 改動（單處） | 目標引用 | 單引檔結束碼（預期） | 完整文件結果 | 關鍵訊息／清單列 |
|---|---|---|---|---|---|
| `v1a` | Rust 整合測試註解 `#[test]` | `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection` | 1 (1) | 105/111, 6 problems | 清單無該列；`missing (source/module/name rule)` |
| `v1b` | Rust 整合測試加 `#[ignore]` | 同上 | 1 (1) | 106/111, 6 problems | `ignored: true`；`ignored/skipped in windows-local/integration` |
| `v1c` | Rust 整合測試包進 `#[cfg(any())]` | 同上 | 1 (1) | 105/111, 6 problems | 清單無該列；`missing (source/module/name rule)` |
| `v1d` | Rust 單元測試加 `#[ignore]` | `soneflow/src/sone2phon.rs::anchors_and_branch_monotonicity` | 1 (1) | 106/111, 6 problems | `ignored: true`；`ignored/skipped in windows-local/lib` |
| `v1e` | Python 測試加 `@pytest.mark.skip` | `soneflow-py/tests/test_smoke.py::test_sone2phon_rejects_negative_sone` | 1 (1) | 106/111, 6 problems | `ignored: true`；`ignored/skipped in windows-local/pytest` |
| `v1f` | Python 參數化測試僅 1 案 skip（`4800`） | `soneflow-py/tests/test_smoke.py::test_zwtv_output_grid_contract` | 1 (1) | 106/111, 6 problems | 13 列中僅 `case: "[4800]"` 為 `ignored: true`，其餘 12 列為 `false`；`ignored/skipped in windows-local/pytest`（無歧義） |
| `v1g` | 反向：Rust `#[test]` 與 `fn` 間加 `///` | `soneflow/tests/simd_dispatch.rs::force_scalar_overrides_runtime_detection` | **0 (0)** | 106/111, 5 problems | `ignored: false`；`ok (1 tests)` |
| `v1h` | 反向：Rust 改為 `pub(crate) fn` | 同上 | **0 (0)** | 106/111, 5 problems | `ignored: false`；`ok (1 tests)` |

### 1.5 紅燈歷史與既有斷言核對

- **C1（`b928fae`）**：`git show --stat b928fae` 確認僅修改 `tools/test_contract_tests.py`（1 檔）。在 `git archive b928fae -- tools/` 執行 `python -m unittest -v tools/test_contract_tests.py` 得 `Ran 29 tests ... FAILED (failures=2, errors=27)`（exit 1），失敗與錯誤名稱與 `astra-implementation.md` 逐項一致（詳見 `commands/v1-red-c1-b928fae.txt`）。
- **C4（`0104a2b`）**：`git show --stat 0104a2b` 確認僅修改 `tools/test_contract_tests.py` 與 `tools/test_list_tests.py`（2 檔，純新增 90 行）。在 `git archive 0104a2b -- tools/` 執行 `python -m unittest -v tools/test_contract_tests.py tools/test_list_tests.py` 得 `Ran 44 tests ... FAILED (failures=18)`（exit 1），全部 18 項子案例／測試名稱與 `astra-implementation.md` 續做 1 逐項一致（詳見 `commands/v1-red-c4-0104a2b.txt`）。
- **既有斷言逐行審查（`git diff ab4b6df e897454 -- tools/test_contract_tests.py`）**：僅刪除 9 行，皆為配合新契約的合理測試環境調整——將 `RUST` 測試夾具中的 `#[ignore = "slow"]` 改為 `#[cfg(all())]`（因新契約明確要求 `#[ignore]` 必須失敗，原測試 `test_listed_tests_that_exist_pass` 旨在驗證帶額外屬性的有效測試，而 `#[ignore]` 改由 `test_rust_ignore` 與 `test_ignored_on_any_platform_fails` 驗紅）、將夾具路徑 `py/test_stream.py` 改為 `soneflow-py/tests/test_stream.py`、以及在 `run_check` 傳入 `--lists`。全部 6 個原有測試方法與斷言強度均保留、未刪除或放寬。

---

## 2. V2 驗證細節：係數表與產生器漂移檢查

### 2.1 CI 紀錄核對

`run-46636376118.log` 中 `tools` job 安裝 `numpy-2.4.6 scipy-1.17.1` 後執行 `python tools/gen_tables.py --check` 輸出：
```text
compared=601 unequal=99 max_relative_error=7.2494272242368075e-15 max_ulp_difference=53
table up to date: /home/runner/work/soneflow-rs/soneflow-rs/soneflow/src/tables_noct.rs
```
與交辦單所述數值逐位一致，job 結論 `success`。

### 2.2 本機重現

於鎖定版本 venv（Python 3.11.9、`numpy 2.4.6`、`scipy 1.17.1`）執行 `python tools/gen_tables.py --check`（見 `commands/v2-gen-tables-local.txt`）：
- 結束碼：**0**
- 輸出：`compared=601 unequal=0 max_relative_error=0 max_ulp_difference=0`、`table up to date`
- 另以 `git show e897454:soneflow/src/tables_noct.rs` 逐位元比對 `generate().encode('utf-8')`，確認 **11449 bytes 完全一致**（LF）。

### 2.3 工具層金絲雀（獨立 `canary` 快照，5 組）

每組單處修改、跑完還原，完整 diff 與輸出存於 `canary/v2*.txt`：

| 編號 | 改動（單處） | 結束碼（預期） | 診斷輸出 |
|---|---|---|---|
| `v2a` | `tables_noct.rs` 浮點係數改相對差 `+1e-9` | 1 (1) | `compared=601 unequal=1 max_relative_error=1.0000000595736886e-09 max_ulp_difference=7207874`（line 11） |
| `v2b` | `tables_noct.rs` 同係數移 `+3 ulp` | **0 (0)** | `compared=601 unequal=1 max_relative_error=4.162115183646474e-16 max_ulp_difference=3`、`table up to date` |
| `v2c` | `NOCT_DECIM_Q` 首元素 `10 -> 11` | 1 (1) | `compared=601 unequal=1 max_relative_error=0.090909090909090912`（line 6） |
| `v2d` | `gen_tables.py` 改 `FS = 48001` 不重產 | 1 (1) | `compared=601 unequal=251 max_relative_error=0.00044059828408170179`（line 11） |
| `v2e` | `tables_noct.rs` 係數 `0.0 -> 1e-300` | 1 (1) | `compared=601 unequal=1 max_relative_error=1 max_ulp_difference=6032057205060441`（line 12） |

### 2.4 容差 `1e-12` 的合理性評估

- `tables_noct.rs` 共含 601 個數值常數：273 個精確整數值（含陣列維度、`NOCT_DECIM_Q`、`CHEBY_QS` 與 SOS 中的 `0.0 / ±1.0 / ±2.0`，全部強制精確相等）及 328 個非整數浮點係數（量級 `3.59e-09` 至 `2.00`）。
- 我們在相同鎖定環境進行輸入 1-ulp 擾動敏感度分析（`commands/v2-sensitivity-analysis.txt`）：
  - 對 3 階窄頻帶通 `butter(3, (w1, w2), "bandpass", output="sos")` 施加僅 **1 ulp** 的 `(w1, w2)` 擾動，即會在 `b0`（量級 `4.84e-08`）產生最高 **42 ulp（相對誤差 `5.74e-15`）** 的放大（因窄頻帶寬 `w2 - w1` 相減損失位元後再經 3 次方增益與雙線性變換極點連乘）。
  - 對 8 階低通 `cheby1(8, 0.05, 0.8/q, output="sos")` 施加僅 **1 ulp** 的 `wn` 擾動，即會在 `b0`（量級 `2.02e-08`）產生最高 **16 ulp（相對誤差 `2.61e-15`）** 的放大（8 次方增益放大）。
- 因此，Linux CI（`glibc libm`）與 Windows（`UCRT libm`）之間在 `pow`/`tan`/`sin`/`cos`/`sinh`/`cosh` 上 1–2 ulp 的底層差異，經上述 40–50 倍條件數放大後，完全能定量解釋 `ubuntu-latest` 實測的 `max_relative_error=7.25e-15`（53 ulp，99/328 非整數浮點不同）。
- 門檻 `1e-12` 位於實測平台雜訊（`7.25e-15`）上方約 **138 倍**（足以避免 glibc／OpenBLAS 小版本更新造成誤報），同時低於任何有意義參數改動 **8 個數量級以上**（如 `v2d` 將 `FS` 僅改 1 Hz 即造成 `4.4e-4` 誤差、251 個數值漂移），且位元級穩定性仍由 `hash_gate` 獨立把關。結論：**`1e-12` 合理，V2 成立**。

---

## 3. V3 驗證細節：產品輸出不變

1. **零產品差異**：
   - `git diff --stat ab4b6df e897454 -- . ':!docs/verification'` 僅列 8 個檔案：`.github/workflows/ci.yml`、`CHANGELOG.md`、`tools/contract_tests.py`、`tools/gen_tables.py`、`tools/list_tests.py`、`tools/test_contract_tests.py`、`tools/test_gen_tables.py`、`tools/test_list_tests.py`（exit 0）。
   - `git diff --exit-code ab4b6df e897454 -- soneflow/src soneflow/tests soneflow-ffi/src soneflow-ffi/tests soneflow-py/src soneflow-py/tests soneflow/Cargo.toml soneflow-ffi/Cargo.toml soneflow-py/Cargo.toml soneflow-py/pyproject.toml docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` 無輸出且 **exit 0**。
   - `docs/verification` 在此區間亦無變更（exit 0）。
   - 本機 `cargo fmt --check` **exit 0**；`cargo clippy --workspace --all-targets -- -D warnings` **exit 0**（見 `commands/v3-diff-and-lint.txt`）。
2. **本機 `hash_gate`**：在 `soneflow`（debug、預設 feature、`HASH_GATE_DUMP_ONLY` 未設）執行 `cargo test --test hash_gate -- --nocapture`，結束碼 **0**，輸出 `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`（見 `commands/v3-hash-gate-local.txt`）。
3. **CI 紀錄**：17 個 job 全部 `completed / success`。
   - `test (ubuntu-latest)`：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`。
   - `test (ubuntu-24.04-arm)`：`hash gate: asserted ["scalar", "scalar mosqito_tail"]`。
   - `py (ubuntu-latest)`：`py-contract zero/mosqito_tail: ... (asserted on ('linux', 'x86_64'))`，`47 passed`。
   - `py (ubuntu-24.04-arm)`：`py-contract zero/mosqito_tail: ... (asserted on ('linux', 'aarch64'))`，`47 passed`。
   - `test`/`py` 的 `windows-latest` 與 `macos-15` 皆為已知設計的 `dump only, not asserted`。
4. **工具單元測試**：本機鎖定 venv 執行 `python -m unittest discover -s tools -p "test_*.py" -v`：**Ran 209 tests, OK, exit 0**（見 `commands/v3-tools-unittest.txt`），與 CI `tools` job（199 + 10 = 209 tests）一致。
5. **文件與 docstring 一致性**：
   - `CHANGELOG.md` 的 `Unreleased` 段準確反映 `contract_tests` 清單制、參數化身分／類別路徑／單案 skip 失敗、同平台步驟歧義定義及 `gen_tables --check` 規則。
   - `tools/list_tests.py`、`tools/contract_tests.py`、`tools/gen_tables.py` 的 docstring 與 CLI／行為一致（唯 `gen_tables.py` 的「a few ulps」已列於更正項 #1）。

---

## 4. 去識別化與完整性檢核

- 本交付資料夾放有 `.gitattributes`（`* -text`），全數檔案皆採 UTF-8 與 LF 換行。
- 交付資料夾不含任何 ISO 材料、官方程式片段、`data/` 內容或 `inputs/` 副本。
- `python repo/tools/redact_paths.py <交付資料夾>` 與 `python repo/tools/redact_paths.py --check --strict <交付資料夾>` 執行結果：
  - `redact_paths.py <交付資料夾>`：結束碼 **0**，`0 file(s) changed`（已於封裝時一併處理 `redact_paths.py` 未涵蓋之本機簡稱工作路徑前綴），**skipped = 0**。
  - `redact_paths.py --check --strict <交付資料夾>`：結束碼 **0**，輸出 `clean`，**skipped = 0**（無任何被跳過之檔案）。
  - 額外針對全交付資料夾進行磁碟機代號、使用者名稱與本機工作目錄簡稱之人工／正規式掃描：確認 0 殘留。
- `MANIFEST.sha256` 係於上述去識別化與報告定稿**之後**計算，涵蓋交付資料夾內除 `MANIFEST.sha256` 本身外之全部檔案。
