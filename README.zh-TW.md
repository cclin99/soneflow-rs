# soneflow

**即時串流心理聲學引擎**

[![Release](https://img.shields.io/github/v/release/cclin99/soneflow-rs?color=blue)](https://github.com/cclin99/soneflow-rs/releases/latest)
[![License](https://img.shields.io/github/license/cclin99/soneflow-rs)](LICENSE)
[![Rust 1.88+](https://img.shields.io/badge/Rust-1.88%2B-CE422B?logo=rust&logoColor=white)](soneflow/)
[![C ABI](https://img.shields.io/badge/C-ABI-555555?logo=c&logoColor=white)](soneflow-ffi/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](soneflow-py/)
[![Listed in LISQM](https://img.shields.io/badge/listed_in-LISQM-25c59b?labelColor=0f7d60)](https://zhenxianli.github.io/LISQM/projects/soneflow.html)

繁體中文 | [English](README.md)

這是一個以 AI 協作開發的 ISO 532-1:2017 Zwicker 響度 Rust 引擎，希望在 dBFS、LUFS 與 dB SPL 之外，增加一個描述聽感響度的可觀測面向。


## 為什麼製作這個專案

我是一名 infra 工程師，不是專業聲學、DSP 或底層軟體工程師。製作這個引擎的起點很單純：希望幫助教會在既有 dBFS、LUFS、dB SPL 儀表之外，用更容易理解的方式觀察目前的聽感狀況，例如 **sone**、**phon**，以及 Bark 頻帶上的**比響度**。

本專案由人主導需求、判斷與驗證，並透過 AI 協作、測試優先、參照實作比對及多輪程式碼審查完成。使用 AI 不代表結果天然正確，也不代表這套實作具有權威性。誠摯邀請聲學研究者、DSP 工程師、Rust／C／Python 開發者、量測專家、現場音響工程師與各路先進，一起檢查假設、重現證據、指出錯誤並協助完善。

## 目前提供的能力

- ISO 532-1 穩態響度（`loudness_zwst`）
- ISO 532-1 時變響度（`loudness_zwtv`）
- 總響度 **sone** 與比響度 **sone/Bark**
- sone 轉 phon
- DIN 45692 尖銳度（單位 **acum**），穩態、時變與串流：與 MoSQITo 1.2.1 一致的 DIN 45692 尖銳度實作
- 48 kHz、有狀態、2 ms 輸出網格的串流處理
- 執行期偵測、自動 SIMD 分派：x86-64 用 AVX2+FMA，aarch64 用 NEON；CPU 都不支援時回退 scalar
- Rust、C ABI 與 Python 介面
- 一個已校準 WAV 的簡易 CLI 範例
- API、SIMD、確定性、C ABI 與 Python 檢查，並以 MoSQITo 1.2.1 作為相容性基準

引擎輸入是**已校準、單位為 Pa 的聲壓取樣**，不是原始 dBFS。它用來補充 dBFS／LUFS／dB SPL 的觀測面，不是取代這些儀表。

## 現階段限制

- 輸入取樣率必須恰為 **48,000 Hz**；重採樣應在上游完成。
- 數位 full scale 到 Pa 的校準由整合端負責。
- Rust 串流熱路徑在建立後通過零配置測試且不初始化 Rayon；Python `push()` 仍會配置 NumPy 輸出。
- 串流演算法延遲為 24 個輸入 samples，前 580 個輸出 frames 會標記為 warm-up。
- main loudness 階段裡與輸入無關的因子，每個 process 只算一次，由第一個在 round-to-nearest 下執行的呼叫算好；在 round-to-nearest 下建立串流也算這樣的呼叫。在其他捨入模式下建立的串流不會先算，之後若改在 round-to-nearest 下使用，而先前沒有任何呼叫算過，就由它的第一次 `push` 來算。那一次 `push` 會比較久。
- Batch ZWTV 使用 Rayon 增加吞吐量；batch benchmark 不能直接當作 audio callback deadline 證據。
- 本 repo 尚未提供完成的 VST／DAW plugin 或可觀測面板。
- aarch64（Linux，以及 Apple Silicon 的 macOS）上，批次函式與串流裡的時變濾波器組與非線性衰減自動用 NEON 後端（執行期偵測；`soneflow::simd::set_force_scalar(true)` 可強制改用 scalar 後端）；兩個平台都在 CI 裡（`ubuntu-24.04-arm`、`macos-15`）。浮點環境合格時（也就是預設的環境：捨入到最近、沒有開啟浮點陷阱、沒有設 default-NaN 或其他替代處理模式；flush-to-zero 開或關都可以），批次函式與串流走快路徑，與 x86-64 相同；其他環境照舊走檢查路徑。走哪一條路徑都不影響輸出。在 `simd_parity` 的測試訊號上，NEON 與 scalar 的響度差異落在與 AVX2 相同的容差內。下方的實測結果含兩個 runner 上 NEON 對 scalar 的量測。凍結的輸出雜湊在 Linux aarch64 上逐位元斷言，scalar 與 NEON 兩個後端都有；macOS 沒有凍結值（系統的 libm 與 glibc 不同），雜湊檢查在那裡只印出。
- 已實作 ISO 532-1 響度與 DIN 45692 尖銳度；roughness、tonality 及其他標準不在範圍內。

## 架構圖

```mermaid
flowchart TB
    SRC["音訊或量測來源"]
    CAL["上游校準：數位 samples 轉 Pa"]
    API["Rust API、C ABI、Python 或 WAV CLI"]

    SRC --> CAL --> API

    API --> ZS["穩態 batch：ZWST"]
    ZS --> ZS1["三分之一倍頻程 RMS"]
    ZS1 --> ZS2["主響度與 Bark 積分"]

    API --> ZT["時變 batch：ZWTV"]
    ZT --> ZT1["28 頻帶三分之一倍頻程濾波器"]
    ZT1 --> ZT2["主響度與非線性時間衰減"]
    ZT2 --> ZT3["Bark 積分與時間加權"]

    API --> ST["有狀態串流：ZwtvStream"]
    ST --> ST1["因果濾波與時間狀態"]

    ZS2 --> OS["Sone 與比響度"]
    ZT3 --> OT["Sone 時間序列與 Bark 資料"]
    ST1 --> OR["Sone、phon、frame index 與 flags"]

    OS --> USE["分析、遙測或使用者介面"]
    OT --> USE
    OR --> USE
```

穩態前端刻意維持與 MoSQITo 相容的頻譜路徑；時變路徑則包含 1/3 倍頻程濾波、非線性衰減、Bark 積分與時間加權。Scalar、AVX2、NEON、Rayon、binding 與 streaming 版本共用同一套核心方程，並以 parity tests 看守。

## Repo 與資料結構

```text
soneflow/
|-- soneflow/                Rust core、examples、integration tests、benchmarks
|   |-- src/dsp/             filters 與可重用 DSP primitives
|   |-- src/core/            主響度與 Bark slope 方程
|   |-- src/zwst/            穩態流程編排
|   `-- src/zwtv/            batch 與有狀態 streaming 流程
|-- soneflow-ffi/            C ABI crate 與產生完成的 public header
|-- soneflow-py/             PyO3/NumPy binding 與 Python tests
|-- tools/                   開發、比較及 benchmark 工具
|-- docs/                    設計文件與專案政策
|-- Cargo.toml               workspace manifest
`-- Cargo.lock               固定的 Rust dependency graph
```

公開數值 API 的資料契約如下：

| 路徑 | 輸入 | 輸出 |
|---|---|---|
| ZWST batch | 一維 48 kHz `f64`／`float64` Pa 聲壓 samples，加上 `free` 或 `diffuse` 聲場 | sone 單位的總響度 `N: f64`、`N_specific[240]` sone/Bark，以及 `bark[240]` |
| ZWTV batch | 相同的聲壓陣列與聲場 | `N[frames]`、Bark-major 的 `N_specific[240, frames]`、`bark[240]`，以及精確 2 ms 的 `time[frames]` |
| Stream | 依時間順序輸入的已校準 48 kHz chunks | 零或多筆包含 sone、phon、frame index、status flags 的 frames；`flush()` 取回尾端 |
| C ABI | Caller-owned input/output pointers 與明確 lengths | 相同 layout 攤平成 caller-owned buffers；詳見 `soneflow-ffi/include/soneflow.h` |

輸出格線：長度為 `L` 個 samples 的輸入，ZWTV batch 與 stream 產生 `ceil(ceil(L/24)/4)` 個點（`zwtv_out_frames`、本函式庫 C ABI 的 `snf_zwtv_out_frames`）。第 `j` 點位於 `96j/48000` 秒，從零開始；每點只取決於不晚於其時間點的樣本，保留前綴因果性。

## 快速使用

使用前請先確認輸入為 48 kHz、mono、contiguous `float64`，且數值是單位為 Pa 的已校準聲壓。除非已有可追溯的 sample-to-Pa 校準，否則不要直接傳入 normalized digital samples。`"free"`／`"diffuse"` 必須依量測配置選擇，library 無法自行判斷聲場條件。

從原始碼建置（Rust crate、C ABI 與 Python 擴充模組）需要 Rust 1.88 或更新的版本；每個 crate 都以 `rust-version` 宣告這個下限。

### Rust

在 repo 根目錄建置：

```powershell
cargo build --release
```

穩態響度：

```rust
use soneflow::{loudness_zwst, FieldType};

fn main() -> Result<(), soneflow::SoneflowError> {
    // 請換成已校準、48 kHz、單位 Pa 的聲壓 samples。
    let pressure_pa = vec![0.0_f64; 48_000];
    let result = loudness_zwst(&pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{:.3} sone", result.n);
    Ok(())
}
```

時變響度：

```rust
use soneflow::{loudness_zwtv, FieldType};

fn analyze(pressure_pa: &[f64]) -> Result<(), soneflow::SoneflowError> {
    let result = loudness_zwtv(pressure_pa, 48_000.0, FieldType::Free)?;
    println!("2 ms 網格上共有 {} frames", result.n.len());
    Ok(())
}
```

**串流比響度**

僅 Rust 提供 `push_with_specific_loudness` 與 `flush_with_specific_loudness`。兩者和尖銳度入口寫出相同的格、品質紀錄及 DIN 尖銳度，最後一個參數 `n_specific: &mut [[f64; 240]]` 每格接收一列比響度（sone/Bark）。 本次呼叫的第 `k` 列對應全域格號 `j = out[k].t_frame_index`。欄號 `i` 依批次 `bark_axis` 由 0.1 排到 24 Bark。`n_specific[k][i]` 對應 `batch.n_specific[i * frames + j]`，其中 `frames` 是整段訊號的總格數。

最終品質帶 `FAULT_FALLBACK`（品質值 3）時，`n` 為佔位零，240 點全寫 `+0.0`，涵蓋同一輸出間隔較早的故障與尾格故障。只有 `RECOVERING`（值 2）仍輸出當格計算值。即使 `n < 0.1` sone 也可能有非零點，靜音則可能自然全零。

240 點未經時間加權。點值加總乘 0.1 Bark 近似引擎分段積分所得的未加權總響度，輸出的 `n` 則經過時間加權。在測試訊號中，這個近似值與未加權總響度最多差 4.5%，起音時約達 `n` 的十倍，停音後遠低於 `n`，穩定純音暖機後約低於 `n` 1.2%。這些觀察值僅供舉例，無誤差上限保證。

尖銳度（DIN 45692，acum）：

```rust
use soneflow::{sharpness_din_st, sharpness_din_tv, FieldType};

fn main() -> Result<(), soneflow::SoneflowError> {
    // 請換成已校準、48 kHz、單位 Pa 的聲壓 samples。
    let pressure_pa = vec![0.0_f64; 48_000];
    let s = sharpness_din_st(&pressure_pa, 48_000.0, FieldType::Free)?;
    let s_over_time = sharpness_din_tv(&pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{s:.3} acum；2 ms 網格上共有 {} frames", s_over_time.len());
    Ok(())
}
```

### Python

使用 Maturin 建立本機 extension：

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install maturin numpy
.venv\Scripts\maturin.exe develop --release -m soneflow-py\Cargo.toml
```

Batch API：

```python
import numpy as np
import soneflow

pressure_pa = np.zeros(48_000, dtype=np.float64)  # 已校準 Pa，且 contiguous
n, n_specific, bark, time_s = soneflow.loudness_zwtv(
    pressure_pa, 48_000.0, "free"
)
```

Streaming API：

```python
stream = soneflow.ZwtvStream("free")
n, n_phon, frame_index, flags = stream.push(pressure_pa[:480])
tail = stream.flush()
```

尖銳度（DIN 45692，acum）：

```python
s = soneflow.sharpness_din_st(pressure_pa, 48_000.0, "free")  # float
s_t, time_s = soneflow.sharpness_din_tv(pressure_pa, 48_000.0, "free")

# 由響度結果算：與上面 sharpness_din_st 的結果逐位元相同。
n, n_specific, bark = soneflow.loudness_zwst(pressure_pa, 48_000.0, "free")
assert soneflow.sharpness_din_from_loudness(n, n_specific) == s

stream = soneflow.ZwtvStream("free")
n, n_phon, frame_index, flags, quality, s_frames = stream.push_with_sharpness_din(
    pressure_pa[:480]
)
tail = stream.flush_with_sharpness_din()
```

Python 輸入契約為 contiguous `float64`。批次函式（`loudness_zwst`、`loudness_zwtv`）遇到 NaN 或無限大 sample 會拒絕並丟出 `ValueError`（核心錯誤 `NonFiniteInput`，C ABI 錯誤碼 `SNF_ERR_NONFINITE_INPUT` = 4），不寫任何輸出；串流則將該 sample 歸零並以 `NONFINITE_INPUT` flag 回報，因為音訊執行緒上不能失敗。兩種語意是刻意分開設計的。

### 本函式庫的 C ABI

建置 shared library，並使用產生完成的 header：

```powershell
cargo build -p soneflow-ffi --release
```

穩定的 v1 宣告與 buffer 契約位於 [`soneflow-ffi/include/soneflow.h`](soneflow-ffi/include/soneflow.h)，主要 API 包含：

- `snf_loudness_zwst`
- `snf_loudness_zwtv`
- `snf_stream_new` / `snf_stream_push` / `snf_stream_flush` / `snf_stream_free`
- `snf_sharpness_din_st` / `snf_sharpness_din_tv`
- `snf_stream_push_with_sharpness_din_v1` / `snf_stream_flush_with_sharpness_din_v1`

Batch 輸出 buffers 全部由 caller 配置；stream handle 是單執行緒物件，不可被多執行緒同時呼叫。

### WAV CLI 範例

```powershell
cargo run -p soneflow --example cli -- path\to\mono-48k.wav --calib 0.632455532
```

`--calib` 是「正規化 WAV sample 轉換成 Pa」的線性倍率，**不是 dB 數值**。範例會把多聲道 WAV downmix 成 mono，目前只計算自由場穩態響度。

## 尖銳度（DIN 45692）

soneflow 由自己的 ISO 532-1 比響度，以 DIN 45692 的加權算出尖銳度：與 MoSQITo 1.2.1 一致的 DIN 45692 尖銳度實作。

- **單位與權重。** 尖銳度的單位是 acum。加權是 DIN 45692 的加權（15.8 Bark 以上提高）。240 個權重對應 0.1、0.2、…、24 Bark 的每一個比響度值，是編譯期的常數表，由 `tools/gen_sharpness_weights.py` 產生並檢查，所以在每個平台上位元都相同。
- **響度很低時。** 總響度 `N` 低於 0.1 sone 的點，`S = 0`，穩態與時變相同。這裡與 MoSQITo 不同：MoSQITo 的穩態在 `0 < N < 0.1` 時照公式給值，`N = 0` 時回 `NaN`。soneflow 一律給 0，輸出一定是有限值。
- **起音的尖峰。** 時變的分母是經過時間加權的總響度 `n`，分子用的比響度沒有時間加權（與 MoSQITo 相同）。所以聲音剛開始的幾個 frame，`S` 會出現遠高於穩態值的尖峰。這是模型的性質，不是錯誤。
- **沒有 `skip`。** 沒有 MoSQITo 的 `skip` 參數。要裁掉開頭，對回傳的陣列取切片。
- **批次。**
  - Rust：`sharpness_din_st` 與 `sharpness_din_tv`（非線性衰減從零狀態開始，`NlInit::Zero`），以及 `LoudnessStationary`、`LoudnessTimeVarying` 結果上的 `.sharpness_din()`。要 `NlInit::MosqitoTail` 時用 `ZwtvProcessor::new().process_with(…)?.sharpness_din()`。
  - C：`snf_sharpness_din_st`、`snf_sharpness_din_tv`。
  - Python：`sharpness_din_st`、`sharpness_din_tv`（可指定 `nl_init`）、`sharpness_din_from_loudness`。
  - 錯誤：由響度結果算尖銳度時，輸入不合法（形狀不對、負值或非有限值、結果不是有限值）回報為 `SharpnessInputError`（Python 是 `ValueError`）。由訊號算時，錯誤與響度函式相同。
- **串流。**
  - Rust：`push_with_sharpness_din` 與 `flush_with_sharpness_din`；C：`snf_stream_push_with_sharpness_din_v1` 與 `snf_stream_flush_with_sharpness_din_v1`；Python：同名的方法，回傳六個陣列。
  - 每寫出一個 frame 就寫一個 `S`。寫出的 frame 與品質紀錄和 `push_with_quality` 相同。
  - 從第一個 frame 到 `flush` 寫出的尾端，數值與同一段訊號的批次時變尖銳度（`NlInit::Zero`）逐位元相同。
  - 品質紀錄帶有故障備援位元（`FAULT_FALLBACK`；C 是 `SNF_QUALITY_FAULT_FALLBACK`，Python 是 `QUALITY_FAULT_FALLBACK`）的 frame，`S = 0`，與它的 `n` 為 0 相同；要靠品質紀錄才能和安靜的 frame 區分。
  - 可以與其他 push 方法混用。不要求尖銳度的呼叫不會多算任何東西。
- **平台。** 在 x86-64 與 aarch64 以外的目標上，串流尖銳度回傳 `UnsupportedEnvironment`，與 `push_with_quality` 相同。

## 對接工具

| 使用情境 | 建議介面 | 注意事項 |
|---|---|---|
| Rust service 或離線分析器 | `soneflow` crate | 可用 batch ZWST／ZWTV 或 `ZwtvStream` |
| C、C++、Go、.NET 或其他 FFI host | `soneflow-ffi` | caller-owned buffers；C ABI v1 已凍結 |
| Python 分析、notebook、驗證 | `soneflow-py` | NumPy batch／stream；核心 batch 計算期間會釋放 GIL |
| Shell／WAV 快速檢查 | `examples/cli.rs` | 僅供示範，必須提供校準倍率 |
| Prometheus／遙測服務 | Rust stream 或 C stream | 可匯出 sone、phon、flags、frame index；高 cardinality 前先聚合 |
| 監測使用者介面 | Rust 或 C stream API | sone／phon 應與 dBFS、LUFS、dB SPL 並列；顯示前先做時間聚合 |

建議的面板資料流：

```text
音訊介面 -> 已知 gain／麥克風靈敏度校準 -> 48 kHz 聲壓 Pa
         -> soneflow stream -> sone／phon／flags -> 時間聚合 -> dashboard
```

沒有可追溯的麥克風／介面校準時，不可直接由 dBFS 猜測 Pa；校準錯誤會讓所有響度結果產生系統性偏移。若整條量測鏈尚未由專業單位獨立驗證，也不應把 sone 或 phon 包裝成聽力安全或法規合規判定。

## 效能量測

批次吞吐量與串流 callback 延遲回答不同問題。請在目標 CPU 上，以預期的聲道數與區塊大小分別量測，並記錄建置設定、SIMD 分派、執行緒數、暖機方式及確切來源快照。

```powershell
cargo bench -p soneflow --bench loudness
cargo bench -p soneflow --features internals --bench core -- filter_bank
.venv\Scripts\python.exe tools\compare_mosqito.py
```

比較工具量測目前設定的本機 Rust／Python 環境。比較版本時應交錯執行，並一併回報分布與數值差異。效能結果須對應實際受測的版本與環境。

## 實測結果（0.6.0）

### x86-64 的速度

2026-12-13 在 AMD Zen 2（12 個邏輯處理器）上量測 Windows 版 0.6.0。環境為 Windows 10 build 19045、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6 與 MoSQITo 1.2.1。處理 3 秒訊號，各暖機一次後執行 30 次，Python 綁定平均耗時 8.031 ms（樣本標準差 0.503 ms），MoSQITo 平均 6.722 秒（標準差 0.047 秒），耗時比約 1 比 837。

下表是 Rust 處理 10 秒音訊的 Criterion 中位數，單位為毫秒。每列每個後端各量一次。串流以單執行緒每次送入 480 個樣本。音訊回呼延遲仍需在目標機器上測量。

| 操作 | Scalar | AVX2 |
|---|---:|---:|
| ZWTV 批次，12 執行緒 | 40.28 | 27.29 |
| ZWTV 批次，1 執行緒 | 179.23 | 88.94 |
| 三分之一倍頻程濾波器組，12 執行緒 | 12.80 | 5.37 |
| `push` | 171.30 | 73.07 |
| `push_with_quality` | 171.25 | 73.17 |
| `push_with_sharpness_din` | 173.46 | 75.43 |
| `push_with_specific_loudness` | 173.96 | 75.55 |

### aarch64 的速度

2026-12-13 在 [Linux ARM64](https://github.com/cclin99/soneflow-rs/actions/runs/49072315343)（Neoverse-N2）與 [macOS 15](https://github.com/cclin99/soneflow-rs/actions/runs/49072317565)（虛擬 Apple M1）用 rustc 1.100.1 單執行緒量測既有路徑。每格依序列出 0.5.0（`77729f1`）→ 0.6.0 實作（`cfe0950`）處理 10 秒音訊的毫秒數。兩版逐輪交替先後，取 30 輪 Criterion 中位數的平均。共享主機數據僅供觀察，未設通過門檻。

| 操作 | 後端 | Linux | macOS |
|---|---|---:|---:|
| `ZWTV` | scalar | 204.18 → 204.15 | 196.71 → 195.72 |
| `ZWTV` | neon | 116.52 → 116.37 | 65.73 → 65.69 |
| `push` | scalar | 205.64 → 205.77 | 174.05 → 174.29 |
| `push` | neon | 94.79 → 94.83 | 60.84 → 60.21 |
| `push_with_quality` | scalar | 205.61 → 205.72 | 173.06 → 174.64 |
| `push_with_quality` | neon | 94.79 → 94.83 | 59.90 → 60.93 |
| `push_with_sharpness_din` | scalar | 207.60 → 207.71 | 174.77 → 176.39 |
| `push_with_sharpness_din` | neon | 96.77 → 96.83 | 61.57 → 63.32 |

### ISO 532-1 Annex B

測試裡有對照 ISO 532-1 Annex B 的檢查。Annex B 的測試訊號與參考值隨標準授權，所以這些檢查只能用你自己取得授權的副本執行（見「驗證範圍」），結果不在這裡公布。

### 與 MoSQITo 1.2.1 的一致性

| 路徑與 fixture | 總響度 | 比響度 |
|---|---|---|
| ZWST，4 個合成 fixture（正弦、白雜訊） | 最大 4.7e-4 sone（相對最大 6.2e-5） | 最大 1.5e-4 sone/Bark |
| ZWTV，3 個合成 fixture（正弦、音調脈衝、60→80 dB 階躍），初始狀態與 MoSQITo 相同（`nl_init="mosqito_tail"`） | 最大 1.7e-4 sone，階躍例外，為 3.9e-3 | 最大 2.2e-2 sone/Bark |
| ZWTV，3 秒測試訊號，預設零狀態，Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |

比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。前兩列 fixture 沿用 0.5.0 的量測。Python 列在 Windows 以 0.6.0 重測。同一段 3 秒訊號改用 `mosqito_tail` 時，最大差分別為 1.16e-4 sone 與 1.86e-3 sone/Bark。

| 尖銳度（DIN 45692），訊號由 `tools/compare_sharpness_mosqito.py` 產生 | 尖銳度 |
|---|---|
| 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.1e-5） |
| 時變，4 個合成訊號（1、8 kHz 正弦，音調脈衝，60→80 dB 階躍），`nl_init="mosqito_tail"` | 最大 5.8e-3 acum（相對最大 6.8e-4） |
| 同一份響度結果分別交給兩邊的尖銳度公式 | 相對最大 2.6e-15 |

尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列尖銳度皆以 Windows 版 0.6.0 重測。

### 重現

```powershell
cargo bench -p soneflow --bench loudness
$env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
Remove-Item Env:RAYON_NUM_THREADS
cargo bench -p soneflow --features internals --bench core -- filter_bank
.venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
.venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
.venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
.venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
```

MoSQITo golden 測試需要 `data/`（見 [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)）。上面的數字只來自合成 fixture。

`compare_mosqito.py` 在 `tools/setup_env.sh` 依 `tools/requirements.lock` 建立的 `.venv` 裡執行。用自己的環境時，除了 MoSQITo 1.2.1 也要裝 matplotlib（lock 裡是 3.11.0）：MoSQITo 沒有把它列為依賴，但部分模組會 import 它。
使用 GitHub CLI 在兩個 aarch64 平台重現量測。

```sh
for runner in ubuntu-24.04-arm macos-15; do
  gh workflow run bench-ab.yml -f old=77729f1bc8ec444b5c2708e4950872c0eded6f1a \
    -f new=cfe0950dfc9fb7dabbadb78771ebb8b13791d56b -f runner="$runner" \
    -f rounds=30 -f threads=1 \
    -f 'filter=zwtv_10s_t1|stream_push_10s_480chunk|stream_push_quality_10s_480chunk|stream_push_sharpness_10s_480chunk'
done
```

## 驗證範圍

API 檢查以已知輸入檢查輸出形狀、時間軸與 Bark 軸、輸入驗證、狀態重設及區塊處理。Rust、C ABI 與 Python 之間的比對，檢查各介面是否提供預期的資料契約。數值比較應記錄輸入如何構造、校準、初始化模式、平台與受測來源版本。

合成輸入檢查涵蓋特定行為，不代表已確立每項測試的先決條件，也不代表完整符合 ISO 532-1。本概述不宣稱完整測試套件能在沒有外部資料時執行；略過的檢查必須明列為略過。

MoSQITo 1.2.1 是另行使用的相容性基準。比較時應交代設定與比對的量，不能由單一數值吻合推論全部函式庫行為。

ISO 532-1 Annex B 的測試訊號與參考值隨標準授權，不在本 repo 裡。要跑 Annex B 測試，請從你自己取得授權的副本，把 [`tools/golden.sha256`](tools/golden.sha256) 中 `annexb/` 底下列出的檔案複製到 `data/annexb/`，再用 `python tools/golden_manifest.py --verify` 核對雜湊。CI 不跑這些測試。

## 致謝與引用

本專案由衷感謝 **MoSQITo**、歷來維護者與貢獻者、Eomys，以及持續支持該專案的組織。MoSQITo 提供了容易取得、具文件、經驗證且可重現的參照實作，為本次原生 Rust 實作與比較提供了依據。本專案使用的參照基準版本為 MoSQITo 1.2.1。

- [MoSQITo repository](https://github.com/Eomys/MoSQITo)
- [MoSQITo 文件](https://mosqito.readthedocs.io/en/latest/)
- [MoSQITo 時變 Zwicker 響度 API](https://mosqito.readthedocs.io/en/latest/source/reference/mosqito.sq_metrics.loudness.loudness_zwtv.loudness_zwtv.html)
- Green Forge Coop. *MOSQITO*（software）。[https://doi.org/10.5281/zenodo.10629475](https://doi.org/10.5281/zenodo.10629475)
- R. San Millán-Castillo et al., “MOSQITO: an open-source and free toolbox for sound quality metrics in the industry and education,” INTER-NOISE 2021。[https://doi.org/10.3397/IN-2021-1767](https://doi.org/10.3397/IN-2021-1767)
- [ISO 532-1:2017 catalogue entry](https://www.iso.org/standard/63077.html)

研究或衍生驗證工作若使用 MoSQITo，請依其官方文件與 repository citation metadata 正確引用。本專案與 MoSQITo 無隸屬關係，也未獲其背書。

也感謝 Zhenxian Li 維護的 **LISQM**（List of Implementations of Sound Quality Metrics）收錄 soneflow。LISQM 依標準版本整理開源心理聲學與音質指標的實作，並列出各實作公開的驗證，方便使用者比較。本專案與 LISQM 無隸屬關係。

- [LISQM 上的 soneflow](https://zhenxianli.github.io/LISQM/projects/soneflow.html)
- [LISQM repository](https://github.com/ZhenxianLi/LISQM)

## 敬邀協作與專家審查

特別期待下列領域的具體建議：

- 響度模型解讀與可重現的 API 檢查
- 濾波器設計、狀態初始化、數值分析與 SIMD 等價性
- 麥克風／介面到 Pa 的聲學校準
- Real-time callback P99／P99.9、denormal 與 host 整合
- C ABI、Python wheels、可攜性與 ARM／NEON
- Sone、phon、Bark 分布、warm-up 與量測可信度的易懂視覺化
- 教會／現場音響的操作流程與使用者理解

回報結果時，請盡量附上輸入來源、校準鏈、取樣率、field type、CPU／OS、確切 commit 與執行命令。帶有可重現 fixture 的反例，遠比無法驗證的安心說法更有價值。

參與前請先閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 與
[Code of Conduct](CODE_OF_CONDUCT.md)。安全性問題請依
[SECURITY.md](SECURITY.md) 使用私密管道回報。

## 授權

本 repository 使用 [Apache License 2.0](LICENSE)。第三方名稱、論文、標準、測試資料與軟體仍分別受其權利與授權條款約束。
