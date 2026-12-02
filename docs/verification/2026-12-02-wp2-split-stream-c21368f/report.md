# WP2 拆 `soneflow/src/zwtv/stream/mod.rs` 獨立驗收報告

- **總判定**：**PASS**（V1–V4 全數 **PASS**；U「使用者本人的 ISO 測試與材料檢查」依法規由使用者本人執行，列於「待使用者執行」，不算失敗）
- **驗收日期**：2026-12-02（Asia/Taipei）
- **獨立驗收者**：Gemini 4 Neon（依使用者 2026-12-02 指示指派，因本輪實作者為 GPT-6 Astra）
- **受驗快照**：`c21368fa3d4cfccc122e88f696a9146cc688b89a`（`c21368f`，分支 `refactor/wp2-split-stream`）
- **基準快照**：`f7dc8df466543388f324e8aef63d3eecfab60bc6`（`f7dc8df`，`main`）
- **受驗 commit**（`f7dc8df..c21368f`，共 3 筆）：
  - `4f0625e085cf8a6b7a9486377490ad0894ae1dc3`：`refactor(stream): extract test modules`
  - `1a603acd623863fb7943c61051b71f5595bb0600`：`refactor(stream): split checked and speculative controllers`
  - `c21368fa3d4cfccc122e88f696a9146cc688b89a`：`docs(arch): describe the stream module split`
- **CI 證據來源**：`run-46678243006.json`、`run-46678243006.log`（`workflow_dispatch`，17/17 job `completed / success`）
- **本機驗證環境**：Windows x86_64，`rustc 1.99.1 (58cf8f9c3 2026-10-13)`（`x86_64-pc-windows-msvc`，LLVM `23.1.1`），`cargo 1.99.1 (5f94df478 2026-08-27)`，`rustfmt 1.10.0-stable (58cf8f9c3 2026-10-13)`，`Python 3.11.9`

---

## 判定總覽

| 項目 | 條件摘要 | 判定 | 阻擋項 |
|---|---|---|---|
| **V1** | 輸出逐位元不變（逐字搬移、未重新凍結雜湊、本機 `hash_gate` 斷言、四平台 CI 與本機既有測試全過、測試清單不變） | **PASS** | 0 |
| **V2** | 行數有空間且既有閘門全過（740 不放寬、`mod.rs` 230 ≤ 350、其餘 ≤ 550、`arch_check`／CRAP／`source_only`／`fnmetrics`／`fmt`／`clippy`／`doc` 不加豁免全過） | **PASS** | 0 |
| **V3** | 介面不變（`public-api.txt`、`public_api.py`、`semver`、`cbindgen` 標頭、`BEHAVIOUR-CONTRACTS*`、`contracts` 111/111） | **PASS** | 0 |
| **V4** | 效能不退步（依 `prereg.md` 第二節獨立前景重量，第一批 4/4 組全過且最大雜訊比 0.0102 ≤ 0.05） | **PASS** | 0 |
| **U** | 使用者本人的 ISO 測試與材料檢查 | **待使用者執行** | — |

- **阻擋項**：無（0 項）。
- **更正項（非阻擋）**：
  - **C1**：交辦書 §3.3 第 3 點述及「`ffi` 四個平台『header up-to-date』那一步通過」。實查 `.github/workflows/ci.yml:292–296` 與 `run-46678243006.log`，該步驟設有 `if: matrix.os == 'ubuntu-latest'`，因此實際僅於 `ffi (ubuntu-latest)` 執行並通過（L4621–4631）；其餘三個平台並無該步驟，但四個平台皆以進庫的 `include/soneflow.h` 通過 `cargo test --features test-panic`（17＋6）與原生 C smoke 測試，且 `soneflow-ffi/include` 對 `f7dc8df` 無任何差異，不影響 V3 PASS。
  - **C2**：交辦者核對腳本 `claude-wp2_check.py` 雖回傳退出碼 0，但在詞法與判定自動化上存在若干方法盲點（詳見 §1.1.7）。本輪另以獨立結構化檢驗腳本 `move-check/independent_move_check.py` 補強並驗證完畢，確認 `c21368f` 無實質缺陷。
- **停車場（非阻擋、範圍外）**：
  - **P1**：`arch` 與 `coverage-aarch64` job 以 `cargo llvm-cov` 執行 `hash_gate` 時未帶 `--nocapture`，日誌僅顯示 `test result: ok. 1 passed`，未印出 `hash gate: asserted [...]`（由 `test (ubuntu-latest)` 與 `test (ubuntu-24.04-arm)` 的 `--nocapture` 步驟補足原文斷言）。
  - **P2**：拆檔後 `stream/` 最大產品檔為 `emitter.rs`（437 行），仍低於 550 與 740 上限；WP2 無需處置。

---

## 待使用者執行（U：ISO 材料測試與私有檢查）

依 ISO 授權條款 §7 b，AI 代理不得開啟、引用或執行讀取 `data/` 或官方材料的任何測試與工具；以下指令請使用者本人於具備 `data/` 與 `private/` 的本機工作複本執行（在 `c21368f` 上）：

```bash
# 1a. 讀取 data/ 的 Rust 整合測試（預設 feature，於 soneflow/ 下執行）
cargo test --test annexb --test annexb_validator

# 1b. 讀取 data/ 的 Rust 整合測試（需 internals feature，於 soneflow/ 下執行）
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden

# 2. 讀取 data/ 的 Python MoSQITo 比對測試（於 repo 根目錄執行）
pytest soneflow-py/tests/test_parity_mosqito.py

# 3. 私有 ISO 材料檢查（於 repo 根目錄執行）
python private/tools/iso_material_check.py --check
```

---

## 1. V1：輸出逐位元不變（PASS）

### 1.1 獨立逐字搬移驗證

獨立撰寫 `move-check/independent_move_check.py` 直接讀取 git blob（`git show f7dc8df:...` 與 `git show c21368f:...`，避開工作樹 CRLF），不使用任何寫死行號，從詞法（含正確配對 `#` 數量的 raw string 與巢狀塊註解）與結構化括號解析 `f7dc8df:soneflow/src/zwtv/stream/mod.rs` 與 `c21368f:soneflow/src/zwtv/stream/*.rs`。執行結果（`move-check/independent_move_check.log`、`move-check/independent_move_report.json`，**結束碼 0**）：

1. **一對一項目覆蓋**：舊 `mod.rs` 共拆出 40 個產品項目（含 `impl ZwtvStream` 各方法與頂層結構／trait／type／impl／fn）與 3 個行內測試模組，在 `c21368f` 中 **40/40 一對一對應**，無遺漏、無重複、無多出項目；9 個受變更 git blob 的 CR（`\r`）位元組數皆為 **0**。
2. **所有 token 差異逐一列明**（不預先靜默正規化）：
   - **新增 `pub(super)`**：共 **17 處**，全部位於合法項目／欄位可見性位置，無任何 `pub(crate)`、`pub(in ...)`、`pub(self)` 或新增 `pub`（全域可見性差量 `{'pub': 0, 'pub(super)': 17}`）：
     - `checked.rs`（3 處）：`L12 pub(super) fn push_checked`、`L45 pub(super) fn filter_fault`、`L80 pub(super) fn push_checked_range_on_kernel`
     - `fast_x86.rs`（1 處）：`L17 pub(super) fn push_speculative`
     - `sink.rs`（5 處）：`L6 pub(super) struct FrameSink`、`L7 pub(super) out`、`L8 pub(super) quality`、`L9 pub(super) written`、`L15 pub(super) fn rest`
     - `push_hooks.rs`（8 處）：`L9 pub(super) struct Due`、`L10 pub(super) tol`、`L11 pub(super) downstream`、`L16 pub(super) const fn all_true`、`L25 pub(super) type DueSlot`（x86_64）、`L27 pub(super) type DueSlot`（not x86_64）、`L33 pub(super) trait PushHooks`、`L66 pub(super) struct NoPushHooks`
   - **尾逗號差異**：僅 **1 處**——`checked.rs:49`（舊 `mod.rs:1004`）`filter_fault` 簽名加入 `pub(super)` 後折行，於參數列表末項 `transaction: &mut bool` 後由 rustfmt 新增尾逗號（函式參數列，非單元素 tuple）。
   - **其他 token 差異**：**0 處**。
   - **字串常值**：40 個產品項目與 3 個測試模組內共 175 個字串常值完全相等（新增 0、刪除 0，多行字串 0）；全檔多出的 2 個 `"x86_64"` 僅來自 `mod.rs` 新增的兩條 `#[cfg(all(test, target_arch = "x86_64"))]` 測試 `use`。
3. **非舊項目的結構性殘餘行**（逐檔列出）：
   - `mod.rs`：`L1–L7` 模組說明（僅補上一句說明四個新模組的用途）、`L9–L21` `mod` 宣告（新增 `checked`、`#[cfg(target_arch = "x86_64")] mod fast_x86`、`push_hooks`、`sink`）、`L23–L26` 既有 `pub use`、`L28–L44` `use`（含 4 條測試用 `#[cfg(test)]`／`#[cfg(all(test, target_arch = "x86_64"))]` `use`：`Due`、`DueSlot`、`SpecEmission`、`TolKernel`）、`L46–L52` 與 `L477–L488` 測試模組外置宣告、`L125..L392` `impl ZwtvStream { ... }` 外殼。
   - `checked.rs`：`L1–L7` 七條 `use`、`L9..L60` `impl super::ZwtvStream { ... }` 外殼。
   - `fast_x86.rs`：`L1–L9` 八條 `use`（含 `L5–L6 #[cfg(test)] use super::test_stream_hooks;`）、`L11..L191` `impl super::ZwtvStream { ... }` 外殼。
   - `sink.rs`：`L1–L2` 兩條 `use`（`super::diagnostics::FrameQualityV1`、`super::frame::StreamFrame`）。
   - `push_hooks.rs`：`L1–L4` 三條 `use`（含 `#[cfg(target_arch = "x86_64")] use super::emitter::DownstreamDue;`）。
4. **三個搬出測試模組**：
   - `test_stream_hooks.rs`：814 → 814 tokens，尾逗號差 0、其他差 0、屬性相等、字串相等、多行字串 0，舊行內內容去 4 空白縮排經 `rustfmt --edition 2021` 後與新檔逐位元相同（3,157 bytes）。
   - `stream_hooks.rs`：1,382 → 1,382 tokens，尾逗號差 0、其他差 0、屬性相等、字串相等、多行字串 0，去縮排＋rustfmt 後逐位元相同（6,730 bytes）。
   - `tests.rs`：6,738 → 6,738 tokens，尾逗號差 0、其他差 0、屬性相等、字串相等、多行字串 0，去縮排＋rustfmt 後逐位元相同（36,450 bytes）。
5. **屬性保留**：所有 40 個產品項目與 3 個測試模組上的 `#[inline(always)]`、`#[inline]`、`#[cold]`、`#[inline(never)]`、`#[cfg(...)]`、`#[cfg_attr(...)]`、`#[allow(...)]`、`#[expect(...)]`、`#[derive(...)]` 皆逐項一致（0 少、0 多）。
6. **既有兄弟檔未動**：`stream/` 下其餘 9 個既有檔（`containment_tests.rs`、`denormal.rs`、`diagnostics.rs`、`diagnostics/coverage.rs`、`emitter.rs`、`frame.rs`、`nl_stage.rs`、`reference.rs`、`tol_stage.rs`）之 SHA-256 與 `f7dc8df` 完全相同。
7. **對交辦者腳本 `claude-wp2_check.py` 之檢視**（重跑結果見 `move-check/claude_wp2_check.log`，結束碼 0）：
   - **Raw string 詞法缺陷**：`r\#*"(?:.|\n)*?"\#*` 未以反向參照匹配左右 `#` 數量，遇到內含 `"` 的 `r#"..."#` 會錯誤截斷。
   - **尾逗號無條件刪除風險**：`normalise()` 無條件略過 `)]}` 前所有 `,`，若出現單元素 tuple `(x,)` 被誤改為 `(x)`，腳本無法察覺此語意變更。
   - **數字與註解詞法簡化**：`(?P<num>\d[\w.]*)` 會把 `0..10` 合併為單一 token，且未處理巢狀 `/* /* */ */` 塊註解。
   - **寫死行範圍與非自動化判定**：`ITEMS` 為手動寫死的 38 段行號；`find()` 在單檔只回傳首次命中；測試模組去縮排未檢查是否存在多行字串；B／C／D（殘餘行、可見性、屬性）僅列印供人工判讀，未納入結束碼斷言。本輪獨立腳本已全面修補上述盲點並獨立確認通過。

### 1.2 變更範圍與雜湊常數凍結

- `git diff --stat f7dc8df c21368f`（結束碼 0）：僅 9 檔——`soneflow/src/zwtv/stream/` 下 8 檔（`mod.rs`、`checked.rs`、`fast_x86.rs`、`push_hooks.rs`、`sink.rs`、`stream_hooks.rs`、`test_stream_hooks.rs`、`tests.rs`）與 `tools/arch_rules.toml`。
- `git diff --exit-code f7dc8df c21368f -- soneflow/tests soneflow/benches soneflow/Cargo.toml Cargo.lock soneflow-ffi soneflow-py .github docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md`：**結束碼 0**（空差異）。
- `soneflow/tests/hash_gate.rs` 與 `soneflow-py/tests/test_smoke.py` 之凍結雜湊值完全未變（另以單獨 `git diff --exit-code` 確認結束碼 0）。

### 1.3 本機測試與 `hash_gate` 實跑

環境：`REQUIRE_AVX2=1`、`HASH_GATE_DUMP_ONLY` 未設、`CARGO_TARGET_DIR=<WORK_DIR>\t-test`、`--offline`（詳見 `commands/v1_*.log`）：

| 測試指令 | 結束碼 | 通過 | 失敗 | Ignored | 備註 |
|---|---:|---:|---:|---:|---|
| `cargo test --offline --test hash_gate -- --nocapture` | 0 | 1 | 0 | 0 | 原文：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]` |
| `cargo test --offline --lib` | 0 | 143 | 0 | 0 | — |
| `cargo test --offline --lib --features internals` | 0 | 143 | 0 | 0 | — |
| `cargo test --offline --doc` | 0 | 20 | 0 | 0 | — |
| `cargo test --offline --doc --features internals` | 0 | 20 | 0 | 0 | — |
| CI 清單一（10 個無 feature `--test`） | 0 | 34 | 0 | 1 | `dump_py_bitwise_contract_hashes`（`py_contract_dump.rs:23`，確認基準 `f7dc8df` 即為 `#[ignore]`） |
| CI 清單二（8 個 `--features internals` `--test`） | 0 | 44 | 0 | 1 | `silence_throughput_within_20pct_of_sine`（`stream_contract.rs:232`，確認基準 `f7dc8df` 即為 `#[ignore]`） |
| `cargo test --offline --example cli` | 0 | 6 | 0 | 0 | — |

- **測試清單不變（`--lib -- --list`）**：
  - 預設 feature：`f7dc8df` 143 個 vs `c21368f` 143 個，集合完全相等（新增 0、移除 0）。
  - `--features internals`：`f7dc8df` 143 個 vs `c21368f` 143 個，集合完全相等（新增 0、移除 0）。

### 1.4 CI 紀錄核對（Run `46678243006`）

- **17 個 job 結論**：全部 `completed / success`——`test`（4 平台）、`ffi`（4 平台）、`py`（4 平台）、`coverage-aarch64`、`arch`、`semver`、`tools`、`contracts`。
- **Rust `hash_gate` 原文**：
  - `test (ubuntu-latest)`（L8970）：`hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]`（斷言）。
  - `test (ubuntu-24.04-arm)`（L10716）：`hash gate: asserted ["scalar", "scalar mosqito_tail"]`（斷言）。
  - `test (windows-latest)`（L6085）與 `test (macos-15)`（L7167）：`hash gate: dump only, not asserted (no frozen snapshot for this environment, or HASH_GATE_DUMP_ONLY=1)`（只印出，設計如此，不作證據）。
- **Python 雜湊斷言（`py` job，每平台皆 47 passed）**：
  - `py (ubuntu-latest)`（`HASH_GATE_DUMP_ONLY: 0`，L2344–2345, L2392, L2395–2396）：`test_bitwise_contract_n_and_time_axis` 與 `test_bitwise_contract_mosqito_tail_init` 皆 `PASSED`，輸出 `(asserted on ('linux', 'x86_64'))`，非 dump only。
  - `py (ubuntu-24.04-arm)`（`HASH_GATE_DUMP_ONLY: 0`，L8044–8045, L8092, L8095–8096）：兩項皆 `PASSED`，輸出 `(asserted on ('linux', 'aarch64'))`，非 dump only。
  - `py (windows-latest)`（L11649–11653）與 `py (macos-15)`（L9902–9906）：皆為 `(dump only, not asserted, ...)`（設計如此，不作證據）。
- **四平台串流核心測試數（全部 > 0，無 0 測試）**：

| 平台 | `--lib` | `stream_contract` | `stream_scalar` | `stream_alloc` | `ffi` (`ffi.rs` + `quality_v1.rs` + C smoke) | `py` (`test_smoke` + `test_stream` + `test_quality_v1`) |
|---|---:|---:|---:|---:|---|---|
| `ubuntu-latest` (x86_64) | 143 | 10 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + gcc smoke ok | 47 passed |
| `windows-latest` (x86_64) | 143 | 10 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + MSVC smoke ok | 47 passed |
| `ubuntu-24.04-arm` (aarch64) | 118 | 9 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + gcc smoke ok | 47 passed |
| `macos-15` (aarch64) | 118 | 9 passed, 1 ignored | 1 passed | 1 passed | 17 + 6 passed + cc smoke ok | 47 passed |

### 1.5 對照 `prereg.md` 第一節 11 格逐格判定

| # | 格子摘要 | 證據來源 | 斷言／只印出 | 判定 |
|---|---|---|---|---|
| 1 | 本機 Windows x86_64 `hash_gate`（scalar＋AVX2 × 兩種初始狀態） | `commands/v1_hash_gate.log`（exit 0，asserted 四組原文） | 斷言 | **PASS** |
| 2 | CI `ubuntu-latest` `hash_gate`（`test` job 與 `arch` job） | `run-46678243006.log` L8970（asserted 四組原文）；L12344–12345, L12567–12572（`arch` 以 `REQUIRE_AVX2=1`、`HASH_GATE_DUMP_ONLY=0` 跑 1 passed） | 斷言 | **PASS** |
| 3 | CI `ubuntu-24.04-arm` `hash_gate`（`test` 與 `coverage-aarch64`） | `run-46678243006.log` L10716（asserted 兩組原文）；L469, L661（`coverage-aarch64` 以 `HASH_GATE_DUMP_ONLY=0` 跑 1 passed） | 斷言 | **PASS** |
| 4 | CI `windows-latest`、`macos-15` `hash_gate` | `run-46678243006.log` L6085, L7167 | 只印出（`HASH_GATE_DUMP_ONLY=1`，不算通過證據） | N/A（設計如此，不計證據） |
| 5 | CI `ubuntu-latest`、`ubuntu-24.04-arm` Python 雜湊契約 | `run-46678243006.log` L2392–2396 (`linux/x86_64`)、L8092–8096 (`linux/aarch64`) | 斷言 | **PASS** |
| 6 | CI `windows-latest`、`macos-15` Python 雜湊契約 | `run-46678243006.log` L11649–11653、L9902–9906 | 只印出（不算通過證據） | N/A（設計如此，不計證據） |
| 7 | 四 CI 平台＋本機串流對批次（`stream_contract`、`stream_scalar`、`--lib`） | CI 四平台全過（上表）；本機 `commands/v1_test_lib_*.log`（143）、`v1_test_ci_list2_internals.log`（10+1） | 斷言（逐位元） | **PASS** |
| 8 | 四 CI 平台 Rust 對 C（`ffi`）與 Rust 對 Python（`py`） | CI 四平台 `ffi` 17+6 passed + C smoke ok；`py` 47 passed（含 `test_stream.py`、`test_quality_v1.py`） | 斷言 | **PASS** |
| 9 | 四 CI 平台其餘兩串測試（`stream_alloc`、`stream_no_rayon`、`stream_fault_rt`、`simd_parity`、`simd_dispatch`、`fp_environment` 等） | CI 四平台全過（全部 > 0）；本機 `commands/v1_test_ci_list{1,2}_*.log` 全過 | 斷言 | **PASS** |
| 10 | 使用者本機 `data/` 相關既有測試（ISO 材料） | AI 不得執行 | 斷言（待執行） | **待使用者執行**（見「待使用者執行」） |
| 11 | 測試清單不變（`--lib -- --list` 兩組）＋`contracts` 111/111 | `commands/v1_list_*.log`（143 == 143 集合相等）；CI `contracts` L13228–13229（`matched 111/111`, `ok (111 tests)`） | 斷言 | **PASS** |

---

## 2. V2：行數有空間且既有閘門全過（PASS）

### 2.1 `arch_check.py` 行數與檔案分類

以 `python tools/arch_check.py --skip-crap --json ...` 分別於 `c21368f` 與 `f7dc8df` 實跑（結束碼皆為 **0**，`commands/v2_arch_check_new.log`、`commands/v2_arch_check_base.log`），`info.code_lines` 中 `zwtv/stream/` 全檔如下：

| 檔案（`soneflow/src/` 相對） | 基準 `f7dc8df` | 受驗 `c21368f` | 門檻 |
|---|---:|---:|---|
| `zwtv/stream/mod.rs` | 614 | **230** | ≤ 350（通過） |
| `zwtv/stream/checked.rs` | — | **127** | ≤ 550（通過） |
| `zwtv/stream/fast_x86.rs` | — | **183** | ≤ 550（通過） |
| `zwtv/stream/push_hooks.rs` | — | **89** | ≤ 550（通過） |
| `zwtv/stream/sink.rs` | — | **17** | ≤ 550（通過） |
| `zwtv/stream/emitter.rs` | 437 | 437 | ≤ 550（通過） |
| `zwtv/stream/tol_stage.rs` | 350 | 350 | ≤ 550（通過） |
| `zwtv/stream/diagnostics.rs` | 255 | 255 | ≤ 550（通過） |
| `zwtv/stream/nl_stage.rs` | 180 | 180 | ≤ 550（通過） |
| `zwtv/stream/denormal.rs` | 64 | 64 | ≤ 550（通過） |
| `zwtv/stream/diagnostics/coverage.rs` | 57 | 57 | ≤ 550（通過） |
| `zwtv/stream/reference.rs` | 36 | 36 | ≤ 550（通過） |
| `zwtv/stream/frame.rs` | 30 | 30 | ≤ 550（通過） |
| `test_stream_hooks.rs`、`stream_hooks.rs`、`tests.rs`、`containment_tests.rs` | 未列入 | **未列入** | 不得被判為產品檔（通過） |

### 2.2 模組依賴圖（`module_graph.py`）

實跑 `python tools/module_graph.py soneflow/src`（結束碼 **0**，`commands/v2_module_graph.log`）：
- `modules: 70  edges: 212`、`cycles (strongly connected components > 1): 0`；`arch_check.py` 顯示 `unsupported: PASS`（違規 0）。
- `crate::zwtv::stream -> crate::core::main_loudness, crate::error, crate::numeric_guard, crate::simd, crate::types, crate::zwtv::grid, crate::zwtv::stream::denormal, crate::zwtv::stream::diagnostics, crate::zwtv::stream::emitter, crate::zwtv::stream::frame, crate::zwtv::stream::push_hooks, crate::zwtv::stream::reference, crate::zwtv::stream::sink, crate::zwtv::stream::tol_stage`——**不含 `checked`、`fast_x86`**。
- `crate::zwtv::stream::sink -> crate::zwtv::stream::diagnostics, crate::zwtv::stream::frame`——**無指回 `crate::zwtv::stream`**。
- `crate::zwtv::stream::push_hooks -> crate::zwtv::stream::emitter, crate::zwtv::stream::tol_stage`——**無指回 `crate::zwtv::stream`**。

### 2.3 未放寬規則、無新增豁免

- `tools/arch_rules.toml`：兩版經 `tomllib.loads` 解析後**完全相等**（`tomllib_equal: True`，結束碼 0），僅第 141–142 行註解變更；`tools/` 下無其他檔案變動。
- `soneflow/src/zwtv/stream/` 無新增 `#[allow(...)]` 或 `#[expect(...)]`：由 `move-check/independent_move_check.py` 逐項比對每個搬移項目與全檔屬性多重集，確認 `#[allow(clippy::too_many_arguments)]`（`checked.rs:79`、`fast_x86.rs:198`、`mod.rs:403`）與 `#[cfg_attr(..., expect(clippy::undocumented_unsafe_blocks, ...))]`（`mod.rs:481`）皆為自 `f7dc8df` 原樣搬移或留存，新增數為 **0**。

### 2.4 本機靜態指標、格式、Clippy 與文件建置

| 指令 | 建置目錄 | 結束碼 | 結果尾端 |
|---|---|---:|---|
| `python tools/fnmetrics.py --check` | — | 0 | `functions 1089 product 568 test 521`; `over limits (cc > 15 or ploc > 80): 0` |
| `python tools/doc_pairs.py --check` | — | 0 | `ok` |
| `cargo fmt --check` | — | 0 | （無輸出） |
| `cargo clippy --offline --all-targets -- -D warnings` | `<WORK_DIR>\t-clippy`（全新） | 0 | `Finished dev profile [unoptimized + debuginfo]` |
| `cargo clippy --offline --all-targets --features internals -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished dev profile [unoptimized + debuginfo]` |
| `cargo clippy --offline --target aarch64-unknown-linux-gnu --all-targets -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished`（交叉編譯 lint，非 aarch64 執行證據） |
| `cargo clippy --offline --target aarch64-unknown-linux-gnu --all-targets --features internals -- -D warnings` | `<WORK_DIR>\t-clippy` | 0 | `Finished`（交叉編譯 lint，非 aarch64 執行證據） |
| `RUSTDOCFLAGS=-D warnings cargo doc --offline --no-deps` | `<WORK_DIR>\t-test` | 0 | `Generated ...\doc\soneflow\index.html` |
| `RUSTDOCFLAGS=-D warnings cargo doc --offline --no-deps --features internals` | `<WORK_DIR>\t-doc-int` | 0 | `Generated ...\doc\soneflow\index.html` |

### 2.5 CRAP 與 `source_only`（CI `arch` job，結合 x86_64＋aarch64 LCOV）

查核 `run-46678243006.log` L12302–12328 與 L12880–12939（未於本機重跑 `llvm-cov`/`cargo-crap`，因 CI `arch` 已合併雙架構覆蓋率並完整執行，優於本機單架構）：
- **七類閘門**：`cycles: PASS`、`layers: PASS`、`unruled: PASS`、`unsupported: PASS`、`crap: PASS`、`size: PASS`、`forbid: PASS`。
- **`crap diagnostics`**：`analyzed_files: 71`、`lcov_files: 61`、`matched_files: 60`、`source_only: 11`、`lcov_only: 1`（`tables.rs`）。
- **`allowed unmatched`（11 項）**：全部標記為 `test-only module`——`core/calc_slopes/tests/{analytic,area_domain,cut_clamp,extremes,pieces,targeted,terminal_slice}.rs`、`numeric_guard/c4_tests.rs`、`zwtv/batch_checked/tests.rs`、`zwtv/stream/containment_tests.rs`、`zwtv/stream/tests.rs`。四個新產品檔 `sink.rs`、`push_hooks.rs`、`checked.rs`、`fast_x86.rs` **皆不在** `allowed unmatched` 中，均有覆蓋率對應。
- **最高 CRAP 值**（共計 362 個產品函式，`soneflow: 343`、`soneflow-ffi: 19`；上限 30）：
  - `20.0`：`product_model`（`core/calc_slopes/product.rs:10`，CC 4, cov 0.0%）
  - `13.0`：`run_unit`（`zwtv/batch_checked/nl_unit.rs:50`，CC 13, cov 96.55%）
  - `12.0`：`TolKernel::advance_sample_checked`（`zwtv/stream/tol_stage.rs:388`，CC 12, cov 93.33%）
  - `11.1`：`FrameEmitter::emit`（`zwtv/stream/emitter.rs:445`，CC 11, cov 90.57%）
  - `10.0`：`TolBandState::advance_checked`、`TwState::advance_checked`、`loudness_zwst`
- **`fnmetrics`**：`over limits (cc > 15 or ploc > 80): 0`（最高 CC 14、最高 ploc 78）。

### 2.6 文件與註解一致性

- `mod.rs:1–7` 模組說明新增語句「`checked` holds the checked controller, `fast_x86` the speculative x86 path, `sink` the output buffers, and `push_hooks` the push observation points.」與實際四個新產品檔一致。
- `tools/arch_rules.toml:141–142` 新註解「`stream/mod.rs was the largest file until it was split (checked, fast_x86, sink, push_hooks): split a file, do not raise this.`」與實際配置一致。

---

## 3. V3：介面不變（PASS）

1. **受保護介面檔無差異**：`git diff --exit-code f7dc8df c21368f -- soneflow/public-api.txt soneflow-ffi/include soneflow/src/lib.rs soneflow/src/internals.rs docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` **結束碼 0**。
2. **本機 `public_api.py --check`**：以預設 feature `cargo doc --offline --no-deps` 生成後執行 `python tools/public_api.py --check --doc-dir <WORK_DIR>\t-test\doc\soneflow`，輸出 `public_api: ok (266 lines)`，**結束碼 0**。
3. **CI 紀錄**：
   - `semver`（L2902–2914）：基準 `v0.3.0`，`Checked [0.156s] 229 checks: 229 pass, 31 skip`，`Summary no semver update required`。
   - `ffi` 標頭檢查：`header up-to-date (cbindgen regen + diff)` 於 `ffi (ubuntu-latest)` 執行並通過（L4621–4631，`cbindgen@0.29.4` 再生後 `git diff --exit-code include/soneflow.h` 通過；見更正項 C1，該步驟依 `ci.yml:293` 僅於 `ubuntu-latest` 執行，四平台皆通過 17+6 FFI 測試與 C smoke）。
   - `contracts`（L13228–13229）：`contract_tests: matched 111/111 references`，`contract_tests: ok (111 tests)`。
4. **契約文件引用之 `stream/` 測試**：`git grep -n "stream/" -- docs/BEHAVIOUR-CONTRACTS.md docs/BEHAVIOUR-CONTRACTS.zh-TW.md` 僅引用 `soneflow/src/zwtv/stream/denormal.rs`（L39）與 `soneflow/src/zwtv/stream/containment_tests.rs`（L59）；此兩檔皆未搬動、未改名且 SHA-256 與 `f7dc8df` 完全相同。

---

## 4. V4：效能不退步（PASS）

依 `prereg.md` 第二節於本機 Windows x86_64 獨立前景重量（所有其他代理工作均已停止；方法與與 0.2.1 `method.md` 之差異詳載於 `performance/method.md`）。

- **快照歸檔 SHA-256**：
  - `perf-base.tar`（`f7dc8df`）：`E4783670CED9FC0DDD6F84498E62D87E4FD30ACDCA72A30F951E5EF3F994ADDD`
  - `perf-new.tar`（`c21368f`）：`93C100D0853BD9CFA8F74546621A47CDEDB877962624CCEB615F2B01D77C38BA`
- **第一批時間窗**：`2026-12-02T00:45:27+08:00` 至 `2026-12-02T00:52:04+08:00`（`base1, new1, base2, new2, base3, new3` 皆結束碼 0；自動分派組標籤全為 `avx2`，未出現 `auto_scalar_fallback`）。
- **限制**：無法保證量測期間作業系統背景或使用者端無其他活動；此風險由事前登記之「全距 ÷ 中位數 ≤ 0.05」雜訊門檻控管。第一批 8 個組×版本之最大雜訊比僅 `0.010211`（遠低於 0.05），無需第二批重測。
- **判定式**：四組皆須滿足「新版中位數 − 舊版中位數 ≤ max（舊版全距、新版全距）」（不使用百分比作判定依據）。

### 第一批（Batch 1）量測彙總（`median.point_estimate`，單位 ns）

| 組別 | 版本 | 三輪數值（ns） | 中位數（ns） | 全距（ns） | 全距 ÷ 中位數 | 新 − 舊（ns） | 上限 max(舊全距, 新全距)（ns） | 判定 |
|---|---|---|---:|---:|---:|---:|---:|---|
| `zwtv_10s_t1/scalar/480000` | 舊 (`f7dc8df`) | `182,684,236.508`, `181,877,506.250`, `180,827,060.000` | `181,877,506.250` | `1,857,176.508` | `0.010211` | **`-396,691.250`** | `1,857,176.508` | **PASS** |
| | 新 (`c21368f`) | `182,062,128.571`, `181,343,600.000`, `181,480,815.000` | `181,480,815.000` | `718,528.571` | `0.003959` | | | |
| `zwtv_10s_t1/avx2/480000` | 舊 (`f7dc8df`) | `92,282,907.292`, `91,888,017.411`, `91,459,246.667` | `91,888,017.411` | `823,660.625` | `0.008964` | **`+554,613.839`** | `877,516.042` | **PASS** |
| | 新 (`c21368f`) | `92,442,631.250`, `91,615,997.500`, `92,493,513.542` | `92,442,631.250` | `877,516.042` | `0.009493` | | | |
| `stream_push_10s_480chunk/scalar` | 舊 (`f7dc8df`) | `172,303,800.000`, `172,226,865.714`, `172,987,125.000` | `172,303,800.000` | `760,259.286` | `0.004412` | **`+713,379.365`** | `760,259.286` | **PASS** |
| | 新 (`c21368f`) | `173,017,179.365`, `173,017,739.286`, `172,293,855.000` | `173,017,179.365` | `723,884.286` | `0.004184` | | | |
| `stream_push_10s_480chunk/avx2` | 舊 (`f7dc8df`) | `73,613,330.000`, `73,358,911.111`, `73,762,783.333` | `73,613,330.000` | `403,872.222` | `0.005486` | **`-44,347.014`** | `403,872.222` | **PASS** |
| | 新 (`c21368f`) | `73,568,982.986`, `73,562,418.750`, `73,741,139.286` | `73,568,982.986` | `178,720.536` | `0.002429` | | | |

原檔保留於 `performance/batch1/{base1,new1,base2,new2,base3,new3}/*.json` 與 `bench.log`，統計腳本與輸出見 `performance/summarize_perf.py`、`performance/batch1-summary.{json,txt}`。

---

## 5. 去識別化、ISO 合規與交付完整性

- **去識別化**：
  - 執行 `python repo/tools/redact_paths.py <交付資料夾>`：**結束碼 0**，輸出 `28 file(s) changed`，**0 skipped**。
  - 執行 `python repo/tools/redact_paths.py --check --strict <交付資料夾>`：**結束碼 0**，輸出 `clean`，**0 skipped**（無任何 skipped 檔案需例外豁免）。
  - 另以正則全目錄掃描殘留磁碟代號路徑，僅餘 1 處 Windows 標準系統工具路徑 `C:\Windows\System32\tar.exe`（`performance/method.md:8`），無任何使用者或工作站識別路徑。
- **ISO 材料合規**：本交付不含任何官方程式原始碼或片段、Annex B 測試訊號／工作簿數列、`data/` 內容或 `inputs/` 副本。
- **完整性清單**：`MANIFEST.sha256` 係於去識別化完成後對交付資料夾內所有檔案重算產生（不含清單自身），且放置 `* -text` 之 `.gitattributes` 以防進庫時 CRLF 轉換破壞雜湊。
