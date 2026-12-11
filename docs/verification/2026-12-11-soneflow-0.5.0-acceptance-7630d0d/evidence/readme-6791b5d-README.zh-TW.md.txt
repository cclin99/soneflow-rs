23: ## 目前提供的能力
24: 
25: - ISO 532-1 穩態響度（`loudness_zwst`）
26: - ISO 532-1 時變響度（`loudness_zwtv`）
27: - 總響度 **sone** 與比響度 **sone/Bark**
28: - sone 轉 phon
29: - DIN 45692 尖銳度（單位 **acum**），穩態、時變與串流：與 MoSQITo 1.2.1 一致的 DIN 45692 尖銳度實作
30: - 48 kHz、有狀態、2 ms 輸出網格的串流處理
31: - 執行期偵測、自動 SIMD 分派：x86-64 用 AVX2+FMA，aarch64 用 NEON；CPU 都不支援時回退 scalar
32: - Rust、C ABI 與 Python 介面
33: - 一個已校準 WAV 的簡易 CLI 範例
34: - API、SIMD、確定性、C ABI 與 Python 檢查，並以 MoSQITo 1.2.1 作為相容性基準
35: 
36: 引擎輸入是**已校準、單位為 Pa 的聲壓取樣**，不是原始 dBFS。它用來補充 dBFS／LUFS／dB SPL 的觀測面，不是取代這些儀表。
37: 
38: ## 現階段限制
39: 
40: - 輸入取樣率必須恰為 **48,000 Hz**；重採樣應在上游完成。
41: - 數位 full scale 到 Pa 的校準由整合端負責。
42: - Rust 串流熱路徑在建立後通過零配置測試且不初始化 Rayon；Python `push()` 仍會配置 NumPy 輸出。
43: - 串流演算法延遲為 24 個輸入 samples，前 580 個輸出 frames 會標記為 warm-up。
44: - main loudness 階段裡與輸入無關的因子，每個 process 只算一次，由第一個在 round-to-nearest 下執行的呼叫算好；在 round-to-nearest 下建立串流也算這樣的呼叫。在其他捨入模式下建立的串流不會先算，之後若改在 round-to-nearest 下使用，而先前沒有任何呼叫算過，就由它的第一次 `push` 來算。那一次 `push` 會比較久。
45: - Batch ZWTV 使用 Rayon 增加吞吐量；batch benchmark 不能直接當作 audio callback deadline 證據。
46: - 本 repo 尚未提供完成的 VST／DAW plugin 或可觀測面板。
47: - aarch64（Linux，以及 Apple Silicon 的 macOS）上，批次函式與串流裡的時變濾波器組與非線性衰減自動用 NEON 後端（執行期偵測；`soneflow::simd::set_force_scalar(true)` 可強制改用 scalar 後端）；兩個平台都在 CI 裡（`ubuntu-24.04-arm`、`macos-15`）。浮點環境合格時（也就是預設的環境：捨入到最近、沒有開啟浮點陷阱、沒有設 default-NaN 或其他替代處理模式；flush-to-zero 開或關都可以），批次函式與串流走快路徑，與 x86-64 相同；其他環境照舊走檢查路徑。走哪一條路徑都不影響輸出。在 `simd_parity` 的測試訊號上，NEON 與 scalar 的響度差異落在與 AVX2 相同的容差內。下方的實測結果只有 x86-64。凍結的輸出雜湊在 Linux aarch64 上逐位元斷言，scalar 與 NEON 兩個後端都有；macOS 沒有凍結值（系統的 libm 與 glibc 不同），雜湊檢查在那裡只印出。
48: - 已實作 ISO 532-1 響度與 DIN 45692 尖銳度；roughness、tonality 及其他標準不在範圍內。
49: 
294: ## 實測結果（0.4.0）
295: 
296: 2026-12-05 以 0.4.0 的產品程式碼（tag `v0.4.0`）量測：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。換一台機器時間會不同；重現指令列在表格下方。各列都是 x86-64；aarch64 的耗時還沒量。在 round-to-nearest 下，0.4.0 在 x86-64 的響度計算結果與同一台機器上建置的 0.3.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：同一天輪流量單執行緒 AVX2 批次那一列各 30 次，0.3.0 平均 90.9 ms（它自己的表是 89.7 ms），0.4.0 是 90.8 ms；沒有改動的 MoSQITo 這次是 6.69 s，2026-12-01 是 6.71 s。
297: 
298: ### 速度
299: 
300: | 量測 | 結果 |
301: |---|---|
302: | ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 8.04 ms（標準差 0.48 ms），MoSQITo 6.687 s（標準差 0.018 s）：約快 832 倍；即時倍率 373 倍對 0.45 倍 |
303: | ZWTV，10 秒訊號，Rust 批次，12 執行緒 | scalar 40.9 ms，AVX2 28.0 ms |
304: | ZWTV，10 秒訊號，Rust 批次，單執行緒（`RAYON_NUM_THREADS=1`） | scalar 183.6 ms，AVX2 91.5 ms |
305: | 三分之一倍頻程濾波器組，10 秒訊號，12 執行緒 | scalar 12.9 ms，AVX2 5.38 ms |
306: | 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 172.4 ms，AVX2 74.2 ms（平均每 10 ms 區塊約 74 µs） |
307: | 串流加尖銳度（`push_with_sharpness_din`），訊號與分塊同上，單執行緒 | scalar 175.2 ms，AVX2 76.3 ms；同一次量的 `push_with_quality`：scalar 173.1 ms，AVX2 74.3 ms |
308: 
309: Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那一列各量三次，取中間那一次（單執行緒那一列是各 backend 各取中間那一次）；其餘各列只量一次。批次吞吐量不等於 callback 延遲；要放進音訊 callback 前，請在目標主機上量串流。
310: 
315: ### 與 MoSQITo 1.2.1 的一致性
316: 
317: | 路徑與 fixture | 總響度 | 比響度 |
318: |---|---|---|
319: | ZWST，4 個合成 fixture（正弦、白雜訊） | 最大 4.7e-4 sone（相對最大 6.2e-5） | 最大 1.5e-4 sone/Bark |
320: | ZWTV，3 個合成 fixture（正弦、音調脈衝、60→80 dB 階躍），初始狀態與 MoSQITo 相同（`nl_init="mosqito_tail"`） | 最大 1.7e-4 sone，階躍例外，為 3.9e-3 | 最大 2.2e-2 sone/Bark |
321: | ZWTV，3 秒測試訊號，預設零狀態，Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |
322: 
323: 比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都為 0.4.0 重新量過，數值與 0.3.0 相同。
324: 
325: | 尖銳度（DIN 45692），訊號由 `tools/compare_sharpness_mosqito.py` 產生 | 尖銳度 |
326: |---|---|
327: | 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.1e-5） |
328: | 時變，4 個合成訊號（1、8 kHz 正弦，音調脈衝，60→80 dB 階躍），`nl_init="mosqito_tail"` | 最大 5.8e-3 acum（相對最大 6.8e-4） |
329: | 同一份響度結果分別交給兩邊的尖銳度公式 | 相對最大 2.6e-15 |
330: 
331: 尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。
332: 
333: ### 重現
334: 
335: ```powershell
336: cargo bench -p soneflow --bench loudness
337: $env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
338: cargo bench -p soneflow --features internals --bench core -- filter_bank
339: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
340: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
341: .venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
342: .venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
343: cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
344: ```
345: 
346: MoSQITo golden 測試需要 `data/`（見 [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)）。上面的數字只來自合成 fixture。
347: 
348: `compare_mosqito.py` 在 `tools/setup_env.sh` 依 `tools/requirements.lock` 建立的 `.venv` 裡執行。用自己的環境時，除了 MoSQITo 1.2.1 也要裝 matplotlib（lock 裡是 3.11.0）：MoSQITo 沒有把它列為依賴，但部分模組會 import 它。
349: 