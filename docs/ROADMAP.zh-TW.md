# soneflow 專案 Roadmap
> 對照／Pair: [English](ROADMAP.md) · 來源：zh · 同步 2026-12-13

目前狀態（0.6.0）：`soneflow` crate（ISO 532-1:2017 Zwicker 響度，Rust + AVX2／NEON），含批次與串流 API、phon 轉換、C ABI v1 與 Python binding。0.2.0 把公開 Rust API 收窄到 crate 根層與 `soneflow::simd`，並重整內部結構，所有輸出都不變。0.2.1 是維護版，並把 `main_loudness` 裡與輸入無關的因子改成快取；在 round-to-nearest 下輸出不變。0.3.0 讓 aarch64（Linux 與 Apple Silicon）以 checked scalar 路徑運算並進 CI，Python binding 改用 PyO3 0.30。0.4.0 新增 DIN 45692 尖銳度（批次與串流，Rust／C／Python）；aarch64 的批次與串流在合格浮點環境走與 x86-64 相同的 scalar 快路徑，輸出逐位元不變。0.5.0 新增 aarch64 的 NEON 後端（時變濾波器組與非線性衰減，批次與串流；執行期偵測，自動分派）。0.6.0 新增 Rust 串流入口，可逐格取得 240 點比響度。

以下為後續方向（2026-07-03 記錄，2026-11-28 修訂範圍與順序）。**均不在 0.6.0 的範圍內**，但列出對現行實作的架構影響，避免之後重工。

## 1. 專案範圍與其他標準

soneflow 只放 Zwicker 模型的指標：響度與尖銳度。其他聽覺模型另開獨立專案，不做成 soneflow 的模組。

```text
本專案：soneflow（Zwicker 模型）
  響度（ISO 532-1:2017）-> N(t) sone、N'(z) sone/Bark、響度位準 phon
    `-- 尖銳度（DIN 45692，acum）   由比響度 N' 算出；批次與串流，0.4.0 已發布

獨立專案（尚未開始）：Sottek 聽覺模型（ECMA-418-2）
  響度、調性、粗糙度、波動度

附加：物理與廣播量表（量「訊號本身」）
  dBFS、dB SPL（需校準）、LUFS（ITU-R BS.1770 / EBU R128）、true peak
```

- phon 是響度引擎輸出的一部分（響度位準，由 sone 換算），不是附加量表。
- 粗糙度與波動度不在 soneflow 內，由 ECMA-418-2 專案提供。這是 2026-11-28 的決定，取代先前「`soneflow` 當總包、用 feature 重新匯出其他引擎」的規劃。
- 兩個專案互不依賴，各自綁定自己的標準版本。呼叫端（例如面板）可以只接其中一個，也可以兩個都接；兩邊的介面風格保持一致（推入一段音訊、取回 frame）。
- ECMA-418-2 的範圍是聽覺模型、調性、粗糙度、響度與波動度，不含尖銳度；需要尖銳度時由 soneflow 取得。
- 心理聲學煩擾度需要粗糙度與波動度，soneflow 不做。
- 其他模型（例如 Moore-Glasberg 響度，ISO 532-2）若要做，同樣另開獨立專案。文件中引用標準時寫完整編號，例如「ISO 532-1:2017」。
- 附加量表放在核心 crate 之外（例如 `soneflow-meters` crate 或面板）。LUFS 與 true peak 可直接沿用現成的 `ebur128` crate，不另行實作。
- `dsp/`（sosfilt、filtfilt、SIMD filter bank kernel）不綁任何單一標準；它是內部模組，不是對外的共用介面。
- 批次的尖銳度直接由 `LoudnessStationary` / `LoudnessTimeVarying` 的 `n_specific`（完整 240 點比響度）算出（`.sharpness_din()`）。串流的 `StreamFrame` 仍只帶總響度，尖銳度由 `push_with_sharpness_din`／`flush_with_sharpness_din` 另外輸出，每個 frame 一個值；批次與串流都已支援。Rust 也可用 `push_with_specific_loudness` / `flush_with_specific_loudness` 逐格取得 240 點比響度。

## 2. 64 軌 VST 插件（即時響度量測）

本節要求的串流 API 已在 0.1.0 完成（`ZwtvStream`）。插件本身另開專案（2026-11-28 決定），目標平台包含 Apple Silicon。

**對現行實作的要求（影響最大）：**
- **串流 API**：目前 API 是整段訊號批次計算。即時 VST 需要 chunk-by-chunk 處理與持續濾波器狀態。現行 kernel 內部本來就是逐樣本推進 + 顯式狀態（biquad z0/z1、平滑、nl uo/u2），之後抽出 `struct LoudnessStream { push(&mut self, chunk: &[f64]) -> ... }` 是重構而非重寫——**實作時避免把狀態埋死在函式區域變數以外的全域**（目前計畫已符合）。
- **效能目標**：64 軌 × 48 kHz 即時 = 每秒處理 3.07M 樣本；zwtv 熱點約 28 頻帶 × 6 IIR/樣本。Phase 5 的 benchmark 結果要對照這個目標評估（單軌 10 s 訊號應遠快於 10 s wall-clock；64 軌可跨軌 rayon 平行——每軌一 thread 天然平行，屆時再加）。
- 注意 zwst 的 `sosfiltfilt`（零相位、需完整訊號）**無法串流**——即時場景只用 zwtv 路徑，不是問題。
- VST 框架屆時評估（nih-plug 為主要候選）。

## 3. dB SPL 與 Sone 顯示面板

phon 換算已在 0.1.0 完成（`sone2phon`）。面板本身另開專案（2026-11-28 決定）。

- Rust 公開介面提供總響度（sone 與 phon）及比響度（sone/Bark），串流可逐格取得。
- 各頻帶的 `third_octave_levels` 僅在 `internals` 功能下提供。顯示工作由面板專案負責。

## 4. C-ABI 與 Python 對接

已在 0.1.0 完成（C ABI v1 與 Python binding）。

- **C-ABI**：獨立 `soneflow-ffi` crate（`cdylib` + `#[no_mangle] extern "C"`），扁平 f64 陣列 + 長度參數。現行輸出已刻意用扁平 row-major `Vec<f64>`（`n_specific` 為 `bark_idx * n_frames + frame`），就是為此鋪路——**不要改成巢狀 Vec**。
- **Python**：pyo3 + maturin，回傳 numpy array；驗證直接複用 golden（Python 端跑 mosqito 與 Rust binding 互比）。
- 錯誤處理：`SoneflowError` 已是可枚舉的具名錯誤，FFI 映射為錯誤碼即可。

## 5. 跨平台：Linux (Ubuntu) 與 Apple M 系列

**四個平台都在 CI 內：Windows 與 Linux 的 x86-64，以及 Linux aarch64 與 macOS（Apple M）。** aarch64 上讀 FPCR 的捨入模式，批次與串流都能運算，時變的濾波器組與非線性衰減自動用 NEON（執行期偵測）：浮點環境合格時走快路徑，與 x86-64 相同，否則走檢查路徑。以下是設計上與平台無關的部分：

- 純 Rust + 純 Rust 依賴（thiserror、hound、criterion），無平台專屬系統呼叫。
- AVX2 kernel 只在 `#[cfg(target_arch = "x86_64")]` 下編譯；分派的呼叫點則是 x86_64 與 aarch64 共用：自動選擇由 `soneflow/src/simd/mod.rs` 的 `use_simd()` 決定（x86_64 上是 `use_avx2()`，aarch64 上是 `use_neon()`，其他架構是 `false`），各階段在 `#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]` 下呼叫以 `cfg` 選定的 kernel 別名：批次的濾波器組（`zwtv/batch_checked/levels.rs`）用 `simd_kernel`，批次的非線性衰減（`zwtv/batch_checked/nonlinear.rs`）用 `simd_nonlinear`（x86_64 上是同檔包住 `avx2::nonlinear` 的函式，aarch64 上是 `neon::nonlinear` 的別名），單一階段的入口（`third_octave_levels/mod.rs`、`nonlinear_decay/mod.rs`）用 `third_octave_levels_simd`、`nl_loudness_simd`；串流在建立時讀 `use_simd()`（`zwtv/stream/mod.rs`），再由 `stream/tol_stage.rs`、`stream/nl_stage.rs` 使用這兩個模組經 `simd_kernel` 匯出的群組型別（`TolGroupState`、`NlGroupState`）。`avx2_available()` 在非 x86_64 編譯期回 `false`。aarch64（Apple M）上整個 AVX 模組不參與編譯；NEON kernel 在 `#[cfg(target_arch = "aarch64")]` 下編譯，執行期偵測到 NEON（`neon_available()`）後自動分派。
- golden `.bin` 為 f64 little-endian——x86-64 與 Apple M（aarch64）皆為 LE，測試資料跨平台共用。
- 工具鏈腳本（`setup_env.sh`、`gen_golden.py`、`gen_tables.py`）為 bash/Python，Linux/macOS 原生可跑。
- 後續 C-ABI（cdylib）與 VST（nih-plug 支援 Win/macOS/Linux）在三平台皆成立。

**各平台狀態：**

| 平台 | 編譯/正確性 | SIMD 加速 |
|---|---|---|
| Windows / Linux x86-64 | ✅（CI） | AVX2+FMA（runtime 偵測） |
| Linux aarch64、Apple M 系列 | ✅（CI），自動用 NEON（`set_force_scalar(true)` 可強制 scalar）：浮點環境合格時走快路徑，否則走檢查路徑；凍結雜湊（scalar 與 NEON）在 Linux 斷言、在 macOS 只印出 | NEON（runtime 偵測） |

**aarch64 進 CI 時補上的：**

- 捨入模式讀 FPCR 的 RMode；不是 round-to-nearest 時，批次與帶品質紀錄的串流呼叫回傳既有的 `UnsupportedRounding`／`UnsupportedRoundingMode`，與 x86-64 相同。
- 串流的 denormal 防護在 `push` 與 `flush` 期間設 FPCR 的 FZ，結束時還原 FPCR 與 FPSR。
- 單元測試、`simd_parity` 與 `clippy -D warnings` 在 aarch64 上都乾淨；`simd_parity` 在 aarch64 斷言自動分派就是 scalar。（NEON 之後：自動分派是 NEON，見下。）
- `hash_gate` 的凍結值依（作業系統，架構）分組：Linux aarch64 斷言 scalar 的兩組，macOS 沒有凍結值、只印出。（NEON 之後：Linux aarch64 另外斷言 NEON 的兩組與 NEON 的尖銳度。）
- Linux aarch64 的 Python N 雜湊已從那個 runner 的 dump 凍結並斷言；macOS 沒有凍結值、只印出。（NEON 之後：Linux aarch64 的 Python 雜湊改凍 NEON 的值，並涵蓋尖銳度；原本的 scalar 值移到 Rust 的 `py_contract_dump`，在強制 scalar 下斷言。）

**之後補上的（0.4.0）：**

- scalar 快路徑：浮點環境合格時（FPCR 設為捨入到最近、所有陷阱關閉、default-NaN 與替代處理模式關閉；flush-to-zero 開或關都可以），批次與串流走與 x86-64 相同的 scalar 快路徑；其他環境照舊走檢查路徑。走哪一條路徑，輸出都逐位元相同。

**0.5.0 已發布：aarch64 NEON kernel**

- 兩個 `float64x2_t` 組成一個 4 寬的 `F64x4`，與 AVX2 一樣 4 個頻帶一組：濾波器組 28 頻帶分 7 組，非線性衰減 21 頻帶分 5 組加 1 個 scalar 尾頻帶。`F64x4` 定義在 `third_octave_levels/neon.rs`，經 `third_octave_levels/mod.rs` 給三個 `neon.rs` 共用。運算與 AVX2 kernel 逐一對應，用到的 NEON 指令有 `vfmaq_f64`、`vfmsq_f64`、`vmulq_f64`、`vaddq_f64`、`vsubq_f64`、比較（`vcgeq_f64`、`vcgtq_f64`、`vcleq_f64`、`vcltq_f64`）與選擇（`vbslq_f64`）。
- 有執行期偵測：`soneflow::simd::neon_available()`（`is_aarch64_feature_detected!("neon")`）與 `use_neon()`；`set_force_scalar(true)` 優先於偵測。
- 時變的濾波器組與非線性衰減，批次（快路徑與檢查路徑）與串流都有 NEON 版。
- `simd_parity` 在 aarch64 比較 NEON 與 scalar（濾波器組、非線性衰減，以及端到端的批次與串流），容差與 AVX2 對 scalar 相同，只在這些測試訊號上驗證；設了 `REQUIRE_NEON` 時，沒有 NEON 會失敗，不會 skip。

**CI：** `windows-latest`、`ubuntu-latest`（x86-64，驗 AVX2 路徑）之外，`ubuntu-24.04-arm` 與 `macos-15` 驗 aarch64 的 NEON（自動後端）與強制 scalar；`coverage-aarch64` 以 release 建置加 llvm-cov 斷言同樣的 NEON 雜湊。

## 執行順序建議

1. 0.1.0 已完成：批次 ZWST／ZWTV（AVX2）、C ABI v1 + Python binding、串流 API + phon 轉換；0.2.0：公開 API 收窄、可維護性重構、行為契約；0.2.1：維護項目、快取 main loudness 階段裡與輸入無關的因子；0.3.0：aarch64（checked scalar）可運算並進 CI；0.4.0：尖銳度（DIN 45692，批次與串流，Rust／C／Python）；aarch64 合格環境走 scalar 快路徑；0.5.0：aarch64 的 NEON kernel。0.6.0 新增 Rust 串流每格 240 點比響度。
2. 獨立專案：Sottek 聽覺模型（ECMA-418-2），含粗糙度與波動度
3. 獨立專案：VST 插件與面板
