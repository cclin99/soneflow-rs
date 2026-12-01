# soneflow 0.3.0 打 tag 前獨立驗收報告（Neon）

- **總判定**：**FAIL**（1 項阻擋項：A4 金絲雀突變出現 1 支未被 7 個白名單整合測試抓到的非等價突變，見 §A4 與 §發現）
- **日期**：2026-12-01（Asia/Taipei）
- **驗收者**：Gemini 4 Neon（獨立驗收者；依使用者 2026-11-30 核可之例外指派，因本版依賴、`redact_paths` 與步驟 0 工具修正由 Astra 實作，避免自己驗自己）
- **受驗 commit**：`2f7ca8129a03eeace57f048d7648d14d9b974daf`（`2f7ca81`，分支 `release/0.3.0`）
- **基準**：tag `v0.2.1`（`3cc93eb`）
- **受驗 CI run**：`46526039049`（`workflow_dispatch`，16 個 job 全綠）
- **執行環境**：Windows 10（x86_64，AMD Zen 2 12 邏輯核心），`rustc 1.99.1 (58cf8f9c3 2026-10-13)`，Python 3.11.9，`cargo-semver-checks 0.51.0`，`cargo-mutants 27.1.0`，`cbindgen 0.29.4`，MSVC Build Tools 2022（`/W3`）。所有建置、快照與暫存皆隔離於 `<WORK_DIR>`，未讀取或修改原始工作區，未觸碰任何 ISO 材料或既有 `docs/verification/` 檔案。

## 總覽表

| 項目 | 條件／前提 | 判定 | 摘要 |
|---|---|---|---|
| A1 | 輸出不變 | **PASS** | Windows debug/release `hash_gate`（4 組）與 Python wheel N 雜湊均 `asserted`；`simd_parity` 通過；`v0.2.1..2f7ca81` 原始碼 diff 逐 hunk 分類無任何影響 x86_64 輸出之變更；CI Linux x86_64／aarch64 均 `asserted`、macOS `dump only`。 |
| A2 | 介面不破 | **PASS** | `cargo-semver-checks 0.51.0`（`--baseline-rev v0.2.1` 與 `--baseline-root` 均 229 checks pass、0 違規）；`public-api.txt` 零差異且 `--check` 通過；`soneflow.h` 零差異且 `cbindgen 0.29.4` 重產逐位元一致；CI 4 個 `py` job 全綠、`requires-python` 與 `abi3-py39` 不變。 |
| A3 | 效能不超過上緣 | **PASS** | 單執行緒（`RAYON_NUM_THREADS=1`）交錯六輪一次完成：四組 `全距/中位數` 為 0.09%–1.99%（皆 ≤ 5%），且四組皆滿足 `候選中位數 − 基準中位數 ≤ max(候選全距, 基準全距)`。 |
| A4 | CI 可信 | **FAIL** | 步驟 0 檢查工具紅綠與合成夾具 **PASS**；`redact_paths.py` 合成語料與 CI `--strict` **PASS**；金絲雀突變 16 支中 **15 caught、1 missed**（`core_band.rs:19:12`，非等價 Diffuse 場修正反號）。該突變可被 CI 的 `cargo test --lib` 抓到，但未被交辦指定的 7 個白名單整合測試（含 `hash_gate`）抓到，依 §3 規則列為阻擋項。 |
| A5 | 既有測試與 CI 全綠 | **PASS** | `soneflow`、`soneflow-ffi`（含 MSVC `/W3` 兩支 C smoke）、`soneflow-py`（fmt/clippy）、`tools`（155 unittest、`fnmetrics`、`doc_pairs`、`contract_tests`、`cargo deny`、排除 `annexb_validator` 的本地 CRAP/`arch_check`）全過；CI 16 個 job 全綠。 |
| R1 | 版號 | **PASS** | 三個 crate、`Cargo.lock`、`CITATION.cff` 均為 `0.3.0`；排除 `docs/verification` 後所有 `0.2.1` 命中均屬歷史／第三方依賴／測試資料。 |
| R2 | CHANGELOG 0.3.0 逐句有據 | **PASS** | 逐句對照原始碼、CI 日誌、MSRV 實測與 A1/A2/A5 證據，無過時條目殘留。 |
| R3 | MSRV | **PASS** | 三個 crate 皆宣告 `rust-version = "1.88"`；`+1.88.0` 全部 target（含 `internals`）通過；`+1.87.0` 均失敗（含 `--ignore-rust-version` 亦於 `slice_as_chunks` 編譯失敗），證明 1.88 為真實下限；文件一致。 |
| R4 | 文件 | **PASS** | ROADMAP、RELEASE-CHECKLIST、BEHAVIOUR-CONTRACTS（第 73 行 `detach`）與中英 README 皆一致；A3 四組單執行緒中位數與 README 差距為 0.36%–0.79%（遠低於 10%）。 |
| R5 | RELEASE-CHECKLIST 可執行項目 | **PASS** | default 與 `internals` 兩份 release rlib 的 `init_mp1_table_rn` 各含 20 筆 `pow` 重定位；無草稿用語；社群範本與法律／安全文件一致；無本機專用檔／`data/`／憑證／機器路徑。 |
| U | 使用者 ISO 測試與材料檢查 | 交使用者 | 列於「待使用者執行」，不算失敗。 |

---

## A1. 輸出不變 — PASS

### (a) 本機 Windows `hash_gate`（debug 與 release，預設 feature，`HASH_GATE_DUMP_ONLY` 未設）
- `cargo test --test hash_gate -- --nocapture`（工作目錄 `<WORK_DIR>/repo/soneflow`）：結束碼 **0**。
  - 最後輸出：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`、`test result: ok. 1 passed; 0 failed`（見 `evidence/a1a_hash_gate_debug.log`）。
- `cargo test --release --test hash_gate -- --nocapture`：結束碼 **0**。
  - 最後輸出：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`、`test result: ok. 1 passed; 0 failed`（見 `evidence/a1a_hash_gate_release.log`）。

### (b) 本機 Python wheel 與合約測試
- 於獨立虛擬環境 `<WORK_DIR>/venv`（已清除 `VIRTUAL_ENV`，pip 加 `--no-cache-dir`）建置 `soneflow-0.3.0-cp39-abi3-win_amd64.whl`（`maturin build --release`，結束碼 **0**）並安裝後執行：
  `pytest tests/test_smoke.py tests/test_stream.py tests/test_quality_v1.py -v -rP`（結束碼 **0**，47 passed）。
- N 雜湊輸出（見 `evidence/a1b_pytest.log`）：
  - `py-contract zero: n=0x14ea93cd3db8ee1e (asserted on ('win32', 'x86_64'))`
  - `py-contract mosqito_tail: n=0x6b9dfe6cb1b8dc0a (asserted on ('win32', 'x86_64'))`

### (c) `simd_parity`
- `cargo test --features internals --test simd_parity`（`REQUIRE_AVX2=1`）：結束碼 **0**，2 passed（`nl_loudness_avx2_matches_scalar`、`filter_bank_avx2_matches_scalar`；見 `evidence/a1c_simd_parity.log`）。

### (d) 凍結雜湊常數差異核對
- `git diff v0.2.1 2f7ca81 -- soneflow/tests/hash_gate.rs soneflow-py/tests/test_smoke.py`（結束碼 **0**，見 `evidence/a1d_hash_diff.patch`）：
  - `soneflow/tests/hash_gate.rs`：Windows x86_64 四組常數與 Linux x86_64 四組常數**數值完全未改**，僅將 `#[cfg(target_os = "...")]` 收斂為 `#[cfg(all(target_os = "...", target_arch = "x86_64"))]`，新增 Linux aarch64 兩組 scalar 常數與明確的 `asserted`/`dump only, not asserted` 輸出。
  - `soneflow-py/tests/test_smoke.py`：`("linux", "x86_64")` 與 `("win32", "x86_64")` 的四個凍結雜湊常數**數值完全未改**，新增 `("linux", "aarch64")` 條目與架構識別輔助函式。

### (e) 產品原始碼差異逐檔逐 hunk 分類（`v0.2.1..2f7ca81`）
- `git diff v0.2.1 2f7ca81 -- soneflow/src soneflow-ffi/src soneflow-py/src` 共 15 檔（`soneflow-ffi/src` 0 檔變動；見 `evidence/a1e_src_diff.patch`）：

| 檔案 | 分類 | 說明 |
|---|---|---|
| `soneflow-py/src/lib.rs` | PyO3 API 改名 | 6 處 `py.allow_threads(...)` → `py.detach(...)`（PyO3 0.30 改名），語意與核心數值運算無涉。 |
| `soneflow/src/core/calc_slopes/checked_tests.rs` | 僅影響非 x86_64 + 測試碼 | 新增 `#[cfg(target_arch = "aarch64")] #[test] fn rounding_rejection_..._aarch64`。 |
| `soneflow/src/numeric_guard.rs` | 僅影響非 x86_64 + 條件編譯屬性 + 測試碼 | 新增 `#[cfg(target_arch = "aarch64")]` 之 `rounding_bits` 分支、`read/write_fpcr`/`fpsr` 及單元測試；將 `not(target_arch = "x86_64")` 調整為 `not(any(target_arch = "x86_64", target_arch = "aarch64"))`。 |
| `soneflow/src/zwtv/batch_checked/levels.rs` | 條件編譯屬性 + 測試碼 | 2 處 `#[cfg(test)]` 改為 `#[cfg(all(test, target_arch = "x86_64"))]`。 |
| `soneflow/src/zwtv/batch_checked/nonlinear.rs` | 條件編譯屬性 + 僅影響非 x86_64 | `StageCtx::avx2` 欄位初始化加 `#[cfg(target_arch = "x86_64")]`；非 x86_64 加 `let _ = use_avx2;`。 |
| `soneflow/src/zwtv/batch_checked/shared.rs` | 條件編譯屬性 | `StageCtx::avx2` 欄位加 `#[cfg(target_arch = "x86_64")]`。 |
| `soneflow/src/zwtv/batch_checked/test_counters.rs` | 測試碼 + 條件編譯屬性 | 僅測試計數器模組，加／調 `#[cfg(target_arch = "x86_64")]`。 |
| `soneflow/src/zwtv/batch_checked/tests.rs` | 測試碼 + 條件編譯屬性 | `expect` 屬性與測試用匯入／常數加 `target_arch = "x86_64"`。 |
| `soneflow/src/zwtv/nonlinear_decay/mod.rs` | 條件編譯屬性 | 頂層 `cfg_attr` 之 `expect(clippy::undocumented_unsafe_blocks)` 限定於 `target_arch = "x86_64"`。 |
| `soneflow/src/zwtv/stream/denormal.rs` | 條件編譯屬性 + 僅影響非 x86_64 + 測試碼 | `expect` 限定於 x86_64；新增 `#[cfg(target_arch = "aarch64")] DenormalGuard`（FPCR FZ 與 FPCR/FPSR 還原）與其測試。 |
| `soneflow/src/zwtv/stream/mod.rs` | 條件編譯屬性 + 測試碼 | 測試 hook 方法與 `PushHooks` 實作移入 `#[cfg(test)] pub mod stream_hooks` 並對僅 x86_64 使用的方法加 `#[cfg(target_arch = "x86_64")]`；`NoPushHooks` 內聯空方法對應加 `#[cfg(target_arch = "x86_64")]`。 |
| `soneflow/src/zwtv/stream/nl_stage.rs` | 條件編譯屬性 | `expect` 限定於 x86_64；`NlStage::advance` 加 `#[cfg(any(target_arch = "x86_64", feature = "internals"))]`。 |
| `soneflow/src/zwtv/stream/tol_stage.rs` | 條件編譯屬性 + 測試碼 | `expect`、x86_64 專用常數／結構與測試輔助方法加 `#[cfg(target_arch = "x86_64")]`／`#[cfg(all(test, target_arch = "x86_64"))]`。 |
| `soneflow/src/zwtv/third_octave_levels/mod.rs` | 條件編譯屬性 | 頂層 `cfg_attr` 之 `expect` 限定於 `target_arch = "x86_64"`。 |
| `soneflow/src/zwtv/third_octave_levels/scalar.rs` | 條件編譯屬性 + 測試碼 | `sync_numeric_from`、測試輔助方法與 `advance` 加 x86_64 相關 `#[cfg(...)]`。 |

- **「其他」類別數量：0**。在 x86_64 編譯條件下，所有既有產品碼分支、資料結構與指令邏輯與 `v0.2.1` 完全一致。

### (f) CI 日誌（run `46526039049`）
- `test (ubuntu-latest)` L1699：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`
- `test (ubuntu-24.04-arm)` L7710：`hash gate: asserted ["scalar", "scalar mosqito_tail"]`
- `py (ubuntu-latest)` L9840/9843/9844：`asserted on ('linux', 'x86_64')`
- `py (ubuntu-24.04-arm)` L5883/5886/5887：`asserted on ('linux', 'aarch64')`
- `test (macos-15)` L6683 與 `py (macos-15)` L3794/3797/3798：`dump only, not asserted`（macOS 無凍結值，符合既有設計）

---

## A2. 介面不破 — PASS

- **(a) `cargo-semver-checks` 0.51.0**（與步驟 0 CI 釘定版本相同）：
  - `cargo semver-checks -p soneflow --default-features --baseline-rev v0.2.1 --release-type patch`：結束碼 **0**，`Checked 229 checks: 229 pass, 31 skip`，`Summary no semver update required`（見 `evidence/a2a_semver_rev.log`）。
  - `cargo semver-checks -p soneflow --default-features --baseline-root <WORK_DIR>/base --release-type patch`：結束碼 **0**，結果一致（見 `evidence/a2a_semver_root.log`）。
- **(b) `public-api.txt`**：
  - `git diff v0.2.1 2f7ca81 -- soneflow/public-api.txt`：空（結束碼 **0**）。
  - `python tools/public_api.py --check`：結束碼 **0**，`public_api: ok (266 lines)`（見 `evidence/a2b_public_api.log`）。
- **(c) C 標頭 `soneflow-ffi/include/soneflow.h`**：
  - `git diff v0.2.1 2f7ca81 -- soneflow-ffi/include/soneflow.h`：空（結束碼 **0**）。
  - 以 `git show 2f7ca81:soneflow-ffi/cbindgen.toml`（LF 原樣）寫出至 repo 外暫存檔並執行 `cbindgen 0.29.4` 重產，與 `git show 2f7ca81:soneflow-ffi/include/soneflow.h` 逐位元比對：兩者皆為 12,586 bytes，SHA-256 皆為 `d15241c28cd21dd8405f37ed97b2fe01887d2e79f97490e11db462ebad6cb60a`（`BIT_IDENTICAL: True`，結束碼 **0**；見 `evidence/a2c_cbindgen.log`）。
- **(d) Python 契約與設定**：
  - CI 四個 `py` job（`windows-latest`、`ubuntu-latest`、`ubuntu-24.04-arm`、`macos-15`）全為 `success`。
  - `soneflow-py/pyproject.toml` 與 `v0.2.1` 零差異（`requires-python = ">=3.9"` 不變）；`soneflow-py/Cargo.toml` 維持 `features = ["abi3-py39", "extension-module"]`。

---

## A3. 效能不超過上緣 — PASS

於機器安靜狀態、前景單執行緒（`RAYON_NUM_THREADS=1`）、預建置（`--no-run`）後，以兩份隔離快照各自獨立 `CARGO_TARGET_DIR` 執行交錯六輪（`base1 → new1 → base2 → new2 → base3 → new3`），每輪均確認四個 `estimates.json` 時間戳記已更新。讀取各輪 `estimates.json` 之 `median.point_estimate`（換算為 ms；原始 JSON 與摘要見 `evidence/a3-batch1/`）：

| 群組 | `v0.2.1` 三輪（ms） | `v0.2.1` 中位數 / 全距（全距/中位數） | `2f7ca81` 三輪（ms） | `2f7ca81` 中位數 / 全距（全距/中位數） | `候選 − 基準`（ms） | 上緣 `max(全距)`（ms） | 判定 |
|---|---:|---:|---:|---:|---:|---:|---|
| `zwtv_10s_t1/scalar/480000` | 180.414, 180.996, 179.764 | 180.414 / 1.232（0.68%） | 180.057, 183.418, 179.834 | 180.057 / 3.584（1.99%） | −0.357 | 3.584 | PASS |
| `zwtv_10s_t1/avx2/480000` | 90.496, 90.053, 89.749 | 90.053 / 0.747（0.83%） | 89.379, 89.439, 89.356 | 89.379 / 0.082（0.09%） | −0.674 | 0.747 | PASS |
| `stream_push_10s_480chunk/scalar` | 172.190, 171.521, 171.285 | 171.521 / 0.905（0.53%） | 172.383, 171.390, 171.926 | 171.926 / 0.994（0.58%） | +0.405 | 0.994 | PASS |
| `stream_push_10s_480chunk/avx2` | 73.351, 73.561, 73.205 | 73.351 / 0.356（0.49%） | 73.506, 73.209, 73.244 | 73.244 / 0.297（0.41%） | −0.107 | 0.356 | PASS |

- 全部四組的 `全距 ÷ 中位數` 皆為 **0.09%–1.99% ≤ 5%**，無需重測整批。
- 全部四組皆符合無退步判定式 `候選中位數 − 基準中位數 ≤ max(候選全距, 基準全距)`。

---

## A4. CI 可信 — FAIL（1 項阻擋項）

### (1) 金絲雀突變（`cargo-mutants 27.1.0`，於專用 clone `<WORK_DIR>/mut`，`--in-place`，debug）
- **未突變基準**：`HASH_GATE_DUMP_ONLY` 未設，預設 feature 與 `--features internals` 兩次 `hash_gate` 皆印出 `hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`（結束碼 **0**；見 `evidence/a4_mut_baseline_def.log`、`evidence/a4_mut_baseline_int.log`）。
- **測試指令白名單驗證**：以 `--cargo-arg=--test --cargo-arg=<name>` 搭配 `-- --no-fail-fast`，確認 `cargo test --no-run` 與 `cargo test` 皆僅建置並執行 7 個指定白名單整合測試（`hash_gate`、`core_characterization`、`zup_eps`、`low_freq_correction`、`nl_zero_init`、`stream_contract`、`output_grid`），完全未編譯或執行 `annexb`、`annexb_validator`、`golden_*` 或 `stream_golden`。
- **挑選理由（共 16 支，四個輸出階段各 4 支，含回傳值取代與內部算術／條件運算子突變）**：
  1. 三分之一倍頻帶濾波器組：`soneflow/src/zwtv/third_octave_levels/coeffs.rs::intensity_to_db`（行 48，4 支）—— scalar/AVX2 與批次／串流共用之強度轉 dB 核心。
  2. 主響度：`soneflow/src/core/main_loudness/core_band.rs::excitation_level`（行 17–19，4 支）—— 每頻帶激發位準與 Diffuse 修正。
  3. 斜率積分：`soneflow/src/core/calc_slopes/walk.rs::Piece::area`（行 19，4 支）—— Bark 梯形面積積分至總響度 N。
  4. 時間加權：`soneflow/src/zwtv/temporal_weighting.rs::TwState::advance`（行 117、129，4 支）—— x86_64 輸出路徑之快／慢濾波器 `0.47 * y_fast + 0.53 * y_slow` 加權輸出。（附註：前期試跑曾選到 `TwState::advance_checked`，因 x86_64 正常捨入模式走快路徑 `TwState::advance`、該函式屬 aarch64／fallback 路徑，7 個整合測試不執行它；另以 `--lib` 驗證確認有 7 個單元測試覆蓋並抓到 `TwState::advance_checked`，見 `evidence/a4_mut_lib_check.log`。）
- **執行結果**（見 `evidence/a4_mut_final_run.log`、`evidence/a4-mut-final/outcomes.json`）：結束碼 **2**，**16 支中 15 caught、1 missed、0 unviable、0 timeout**；跑完後 `git status --short` 與 `git diff --exit-code` 乾淨（結束碼 **0**）。
- **唯一 `missed` 突變判定（阻擋項 B1）**：
  - 位置：`soneflow/src/core/main_loudness/core_band.rs:19:12: replace += with -= in excitation_level`（`if field == FieldType::Diffuse { le += DDF_C[band]; }` 改為 `le -= DDF_C[band];`）。
  - **是否為等價突變**：**否（非等價突變）**。`DDF_C` 在多數頻帶非零，反號會直接改變所有 `FieldType::Diffuse` 的響度輸出。
  - **為何被 7 個白名單整合測試漏掉**：`hash_gate` 僅凍結 `FieldType::Free`，未涵蓋 `FieldType::Diffuse`；`core_characterization` 對 Diffuse 僅驗結構性質（非負／單調／極低位準歸零）；`low_freq_correction` 僅驗 Diffuse 的 band 0（`DDF_C[0] = 0.0`）；`output_grid` 僅驗幀數。
  - **補充實測（CI 整體防護面）**：獨立針對此突變跑 CI 既有之 `cargo test --lib`（見 `evidence/a4_mut_lib_check.log`、`evidence/a4-mut-lib/outcomes.json`），結果 **caught**（結束碼 **0**）：`core::main_loudness::core_band::tests::diffuse_and_free_field_differ_only_by_ddf`（band 2 失敗）與 `zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab` 雙雙失敗。因此 CI 整體並非對 Diffuse 場毫無防護，但 `hash_gate` 與 7 個整合契約測試確實存在 Diffuse 數值缺口。依交辦 §3 規則，未抓到的非等價突變屬**阻擋項（FAIL）**，除非由使用者明確接受。

### (2) 步驟 0 檢查工具（併入項目 1–4，`73c8af5..3514416`）— PASS
- **紅綠 commit 獨立重現**（以 `git archive <rev> -- . ':!docs/verification'` 解開至獨立目錄跑 `python -m unittest discover -s tools -v`）：
  - `813c0a0`（紅燈 1）：結束碼 **1**，149 tests，FAILED（failures=28, errors=1；見 `evidence/a4_s0_813c0a0.log`）。
  - `ad4dfa3`（修正 1）：結束碼 **0**，153 tests，OK（見 `evidence/a4_s0_ad4dfa3.log`）。
  - `7835dd0`（紅燈 2）：結束碼 **1**，155 tests，FAILED（failures=2；見 `evidence/a4_s0_7835dd0.log`）。
  - `359cea4`（修正 2）：結束碼 **0**，155 tests，OK（見 `evidence/a4_s0_359cea4.log`）。
  - `3514416`（CI `semver` job）：`git show --stat 3514416` 僅改 `.github/workflows/ci.yml`（+20/−3），加入 `fetch-depth: 0`、`cargo-semver-checks@0.51.0` 與 `git describe --tags --abbrev=0 --match 'v[0-9]*' HEAD^`。
- **自設計分類器夾具（防止產品碼被誤判為測試碼）**：設計包含註解／巢狀註解／字串／原始字串中之 `#[cfg(test)]`、`#[cfg(not(test))]`、`#[cfg(any(test, feature = "internals"))]`、泛型 `#[cfg(test)]` 函式後方產品函式、同行混合產品＋測試函式，以及檔名為 `tests_util.rs` 但未掛 `#[cfg(test)]` 的模組——`rust_source.TestClassifier` 10 項斷言全過（結束碼 **0**，見 `evidence/a4_classifier_fixture.log`）。
- **`arch_check` 程式碼審查與規則檔對照**：`tools/arch_check.py::check_diagnostics`（第 220–238 行）僅以程式條件容許 unmatched（`classifier.is_test_file(path)` 或 `rust-code-analysis-cli` 回報無函式，失敗時 fail-closed），無任何手寫檔名清單；`git diff v0.2.1 2f7ca81 -- tools/arch_rules.toml` 僅更新兩行註解，所有上限與 `v0.2.1` 完全相同。
- **CI 證據**：run `46526039049` 的 `semver` job 實際對 `soneflow v0.2.1 -> v0.3.0 (assume patch change)` 執行 229 項檢查全過（非自己比自己）；`arch` job 完成 diagnostics 核對（64 analyzed / 55 LCOV / 54 matched，10 個 `source_only` 全為 `test-only module`）。

### (3) `tools/redact_paths.py` 修補（`ec65778..8f6fff6`）— PASS
- **自設計合成語料驗證**（全採假名，未用 `docs/`；見 `evidence/a4_redact_probe.log`）：
  - 正向案例：Windows 磁碟路徑、四反斜線、UNC、無磁碟代號 `\Users\<名>`、`file:///C%3A/...`、含空白使用者名、`C--Users-<名>`、`/home/<名>`、`/Users/<名>`、網址之後／之內路徑、WSL `/mnt/d/...`、`<WORK_DIR>`，以及 UTF-16（LE/BE × 有/無 BOM 共 4 檔）—— 去識別化前 `--check --strict` 結束碼 **1**（17 處），處理後 `--check --strict` 結束碼 **0**（`clean`），再跑一次位元組完全不變（`IDEMPOTENT: True`）。
  - 保留（不應誤改）案例：`repo:/soneflow-rs`、`https://api.github.com/users/octocat`、`\\d+`、`\\xe2\\x80\\x94`、`\\n\\t`、占位符後方路徑、`/home/runner/...`、`/Users/runner/...` —— 全部保留未改（`NEG_PRESERVED: True`，`--check --strict` 結束碼 **0**）。
  - `SKIP_DIRS` 與 `--strict` 結束碼：`__pycache__` 下檔案不讀內容直接列入 skipped；`--check` 結束碼 **0**，`--check --strict` 結束碼 **2**。
  - 已知四項限制實測與文件敘述吻合（`\\n\\t\file`、`<tag>\\srv\share\file`、奇數長度 UTF-16 未命中；可 UTF-8 解碼的 `.bin` 命中）。
- **CI 證據**：run `46526039049` `tools` job L5266 執行 `python tools/redact_paths.py --check --strict docs` 輸出 `clean`（結束碼 **0**）。

---

## A5. 既有測試與 CI 全綠 — PASS

- **`soneflow`**（`REQUIRE_AVX2=1`，皆不含 ISO／golden 測試）：
  - `cargo fmt --check`（0）、`cargo clippy --all-targets -- -D warnings`（0）、`cargo clippy --all-targets --features internals -- -D warnings`（0）。
  - `RUSTDOCFLAGS=-D warnings` 下 `cargo doc --no-deps`（0）與 `cargo doc --no-deps --features internals`（0）。
  - `cargo test --lib`（0，143 passed）、`cargo test --doc`（0，20 passed）、`cargo test --doc --features internals`（0，20 passed）、`cargo test --example cli`（0，6 passed）。
  - 10 支預設 feature 整合測試全過（0；見 `evidence/a5_soneflow_def_tests.log`）；8 支 `--features internals` 整合測試全過（0；見 `evidence/a5_soneflow_int_tests.log`）。
- **`soneflow-ffi`**：
  - `cargo fmt --check`（0）、`cargo clippy --all-targets --all-features -- -D warnings`（0）、`cargo test --features test-panic`（0；見 `evidence/a5_ffi_test.log`）、`cargo build --release`（0）。
  - MSVC `/W3` 編譯並執行 `tests/smoke.c`（`smoke ok: frames=500 zwtv_n0=3.778508`）與 `tests/quality_v1_smoke.c`（`PASS native C ABI/layout, quality, diagnostics/reset, atomic rejection, finite-MAX fallback`），結束碼 **0**（見 `evidence/a5_ffi_c_smoke.log`）。
- **`soneflow-py`**：`cargo fmt --check`（0）、`cargo clippy --all-targets -- -D warnings`（0）；本機 pytest 47 passed（見 A1(b)）。
- **工具與本地 CRAP／`arch_check`**（刪除 `annexb_validator` 那一行）：
  - `python -m unittest discover -s tools -v`（0，Ran 155 tests OK；見 `evidence/a5_tools_unittest.log`）。
  - `python tools/fnmetrics.py --check`（0，over limits: 0；見 `evidence/a5_fnmetrics.log`）。
  - `python tools/doc_pairs.py --check`（0，`ok`）、`python tools/contract_tests.py`（0，`ok (111 tests)`）、`cargo deny check advisories bans sources`（0，`advisories ok, bans ok, sources ok`）。
  - `cargo llvm-cov`（排除 `annexb_validator`）+ `cargo crap`（0）+ `python tools/arch_check.py --crap ...`（0，7 項全 PASS，362 個產品函式：soneflow 343、soneflow-ffi 19，最大 CRAP 20.0；見 `evidence/a5_arch_check.log`）。
- **CI run `46526039049`**：16 個 job 全部 `success`（`coverage-aarch64`、4×`test`、4×`ffi`、4×`py`、`tools`、`semver`、`arch`）。

---

## R1–R5. 發布前提

### R1. 版號 — PASS
- `soneflow/Cargo.toml`、`soneflow-ffi/Cargo.toml`、`soneflow-py/Cargo.toml`、`Cargo.lock`（三個 workspace crate）與 `CITATION.cff`（`version: 0.3.0`）皆為 `0.3.0`。
- `git grep -n '0\.2\.1' -- . ':!docs/verification'`（結束碼 **0**；見 `evidence/r1_grep_021.log`）：剩餘命中皆為歷史紀錄（`CHANGELOG.md`、`README*` 與 `docs/ROADMAP*` 中提及 0.2.1 當時或對照句、`tools/arch_rules.toml` 歷史註解）、`Cargo.lock` 第三方 crate 版號（如 `windows-link 0.2.1`）及 `tools/test_redact_paths.py` 測試字串，無現行版號漏改。

### R2. `CHANGELOG.md` 0.3.0 逐句對照證據 — PASS
- 逐句核對 `CHANGELOG.md` 第 9–89 行：
  - 「On x86-64, under round-to-nearest, output is bit for bit that of 0.2.1 built on the same machine」：一般性宣稱的推論鏈成立——依據 **A1(e)**（`v0.2.1..2f7ca81` 在 x86_64 產品碼零實質變動，僅條件編譯屬性／非 x86_64 分支／測試碼／PyO3 `detach` 改名）加上 **A1(a)–(c)**（本機 debug/release `hash_gate`、Python N 雜湊與 `simd_parity` 全數通過並斷言一致）。
  - 「The public API does not change」：由 A2(a)–(c) 佐證。
  - 「aarch64 (Linux, and macOS on Apple Silicon) now computes, on the checked scalar path...」：由 A1(e)（`numeric_guard.rs`、`denormal.rs`）與 CI `ubuntu-24.04-arm`/`macos-15` 全綠及 Linux aarch64 `hash_gate`／Python 斷言佐證。
  - 「Building from source requires Rust 1.88 or newer... Earlier releases... library already needed Rust 1.87 and their tests Rust 1.88... PyO3 0.30 itself needs Rust 1.85... `u64::is_multiple_of`... `<[T]>::as_chunks`」：全由 R3 實測佐證（含 `1.85.0 --ignore-rust-version` 失敗於 `emitter.rs:397,479` 與 `1.87.0 --ignore-rust-version` 失敗於 `tests/common/mod.rs:78`）。
  - Documentation 與 Tools 各條目均與實測檔案及步驟 0／CI 紀錄逐一吻合；舊草稿條目（「not usable yet」「not covered by CI yet」）已完全移除。

### R3. MSRV — PASS
- 三個 crate 的 `Cargo.toml` 皆宣告 `rust-version = "1.88"`。
- 以已安裝之 `rustc 1.88.0 (6b00bc388 2025-06-23)` 驗證**全部 target**：
  - `cargo +1.88.0 check --workspace --all-targets --locked`：結束碼 **0**（見 `evidence/r3_msrv_188_ws.log`）。
  - `cargo +1.88.0 check -p soneflow --all-targets --features internals --locked`：結束碼 **0**（見 `evidence/r3_msrv_188_int.log`）。
- 以低一個 minor 版本 `rustc 1.87.0 (17067e9ac 2025-05-09)` 驗證**全部 target**：
  - `cargo +1.87.0 check --workspace --all-targets --locked`：結束碼 **101**（因 `rust-version = "1.88"` 拒絕；見 `evidence/r3_msrv_187_ws.log`）。
  - `cargo +1.87.0 check --workspace --all-targets --locked --ignore-rust-version`：結束碼 **101**，編譯失敗於 `error[E0658]: use of unstable library feature 'slice_as_chunks'`（`soneflow\tests\common\mod.rs:78:31`；見 `evidence/r3_msrv_187_ignore.log`），實證 1.88 為真實技術下限。
  - 另驗證 `cargo +1.85.0 check -p soneflow --lib --locked --ignore-rust-version`：結束碼 **101**，失敗於 `unsigned_is_multiple_of`（`soneflow\src\zwtv\stream\emitter.rs:397,479`；見 `evidence/r3_msrv_185_ignore.log`）。
- `CHANGELOG.md`（L14–17, L31–37, L56）、`CONTRIBUTING.md`（L30）、`README.md`（L107）與 `README.zh-TW.md`（L107）均一致註明 Rust 1.88 或更新。

### R4. 文件 — PASS
- `docs/ROADMAP.zh-TW.md` 與 `docs/ROADMAP.md`：目前狀態皆為 `0.3.0`、執行順序已將 0.3.0 aarch64 進 CI 列為完成、下一步保留尖銳度與 NEON、`synced 2026-11-30`。
- `docs/RELEASE-CHECKLIST.md` 與 `docs/RELEASE-CHECKLIST.zh-TW.md`：實測重現項目皆指向 `0.3.0`（中英雙半均改）、`synced 2026-11-30`。
- `docs/BEHAVIOUR-CONTRACTS.md` 與 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md`：第 73 行皆改寫 `detach` 且維持「無測試檢查」，未新增承諾、`synced 2026-11-30`。
- `README.md` 與 `README.zh-TW.md`：「Measured results (0.3.0)／實測結果（0.3.0）」不含 aarch64 耗時、無未量測跨架構效能宣稱、日期與環境完整；與本輪 A3 單執行緒中位數對照：
  - Batch scalar：`180.057 ms` vs README `181.2 ms`（差 **0.63%** ≤ 10%）
  - Batch AVX2：`89.379 ms` vs README `89.7 ms`（差 **0.36%** ≤ 10%）
  - Stream scalar：`171.926 ms` vs README `173.3 ms`（差 **0.79%** ≤ 10%）
  - Stream AVX2：`73.244 ms` vs README `73.6 ms`（差 **0.48%** ≤ 10%）

### R5. RELEASE-CHECKLIST 可執行項目 — PASS
- **`llvm-objdump -d -r`**：針對 default release rlib（`libsoneflow-53c5dc2457829c64.rlib`）與 `--features internals` release rlib（`libsoneflow-d7d357f5b289032c.rlib`）分別反組譯檢查，`init_mp1_table_rn` 各含恰好 **20 筆 `IMAGE_REL_AMD64_REL32 pow` 重定位**（結束碼 **0**；見 `evidence/r5_llvm_objdump.log`）。
- **README 草稿用語檢查**：`git grep -niE 'not yet announced as a public release|尚未對外宣布發布' -- README.md README.zh-TW.md` 零命中（結束碼 **1**）。
- **社群與政策文件**：核對 `THIRD_PARTY_NOTICES.md`、`CITATION.cff`（含 `aarch64` 關鍵字與 `version: 0.3.0`）、`SECURITY.md`、`CODE_OF_CONDUCT.md` 與 `.github/` 範本（`pull_request_template.md`、`ISSUE_TEMPLATE/{config,bug_report,feature_request}.yml`），皆與 0.3.0 與 repo 設定一致；`docs/GOLDEN-REGEN-SOP.md` 涵蓋重建前置需求。
- **儲存庫衛生**：`git ls-files` 無 `data/`、`private/`、憑證或本機專用檔；CI `redact_paths.py --check --strict docs` 輸出 `clean`。

---

## 發現（依 AGENTS.md 第三段第 4 點分類）

### 阻擋項（1 項）
- **B1（A4 金絲雀突變測試缺口）**：`soneflow/src/core/main_loudness/core_band.rs:19:12`（`excitation_level` 在 `FieldType::Diffuse` 時將 `le += DDF_C[band]` 反號為 `le -= DDF_C[band]`）為**非等價突變**，但未被交辦 §3 指定的 7 個白名單整合測試（`hash_gate`、`core_characterization`、`zup_eps`、`low_freq_correction`、`nl_zero_init`、`stream_contract`、`output_grid`）抓到。原因為 `hash_gate` 只凍結 `FieldType::Free`、未覆蓋 `FieldType::Diffuse`。補充實測確認 CI 既有之 `cargo test --lib` 可抓到它（`diffuse_and_free_field_differ_only_by_ddf` 與 `order4_downstream_restart_flush_and_due_ab` 均失敗）。依交辦 §3 規則，在未獲使用者明確接受前，列為阻擋項並將 A4 與總判定記為 **FAIL**。

### 更正項（0 項）
- 無。

### 停車場項（2 項）
- **P1**：`CONTRIBUTING.md` 第 85–91 行仍描述 `cargo crap` 會將產品檔內 `#[cfg(test)]` 測試函式計入 CRAP，與步驟 0（`ad4dfa3`）及 `CHANGELOG.md` 第 88 行（`tools/arch_check.py` 已排除測試函式）不一致，建議於後續文件清理同步更新。
- **P2**：若使用者決定於本版接受以 `--lib` 守住 Diffuse 場（解除 B1），建議後續在 `hash_gate` 增補 `FieldType::Diffuse` 凍結雜湊或在 `BEHAVIOUR-CONTRACTS.md` 納入 `diffuse_and_free_field_differ_only_by_ddf`，並考慮在後續金絲雀突變白名單納入 `--lib`。

---

## 待使用者執行（由使用者本人於合法材料工作目錄執行；驗收者未執行）

1. **`data/` 的 Rust 測試**（於受驗 commit `2f7ca81` 上）：
   ```powershell
   cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
   ```
2. **Python MoSQITo 一致性測試**：
   ```powershell
   python -m pytest soneflow-py/tests/test_parity_mosqito.py -v
   ```
3. **ISO 材料合規檢查**（於原始 repo 根目錄）：
   ```powershell
   python private/tools/iso_material_check.py --check
   ```
4. **RELEASE-CHECKLIST 防毒掃描**：在正常開啟防毒下建置並掃描 release DLL／靜態庫與 wheel，記錄防毒產品、版本、產物 SHA-256 與實際建置指令。

---

## 沒能驗證的項目

- **Linux x86_64、Linux aarch64 與 macOS Apple Silicon 實機執行**：本機為 Windows x86_64，該三平台係依受驗 CI run `46526039049` 之完整日誌驗證。
- **ISO 532-1 Annex B 與 MoSQITo golden 資料測試、ISO 材料檢查與防毒掃描**：依 AGENTS.md ISO AI 條款與交辦 §5，均列交使用者本人執行。
