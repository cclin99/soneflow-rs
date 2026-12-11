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
47: - aarch64（Linux，以及 Apple Silicon 的 macOS）上，批次函式與串流裡的時變濾波器組與非線性衰減自動用 NEON 後端（執行期偵測；`soneflow::simd::set_force_scalar(true)` 可強制改用 scalar 後端）；兩個平台都在 CI 裡（`ubuntu-24.04-arm`、`macos-15`）。浮點環境合格時（也就是預設的環境：捨入到最近、沒有開啟浮點陷阱、沒有設 default-NaN 或其他替代處理模式；flush-to-zero 開或關都可以），批次函式與串流走快路徑，與 x86-64 相同；其他環境照舊走檢查路徑。走哪一條路徑都不影響輸出。在 `simd_parity` 的測試訊號上，NEON 與 scalar 的響度差異落在與 AVX2 相同的容差內。下方的實測結果含兩個 runner 上 NEON 對 scalar 的量測。凍結的輸出雜湊在 Linux aarch64 上逐位元斷言，scalar 與 NEON 兩個後端都有；macOS 沒有凍結值（系統的 libm 與 glibc 不同），雜湊檢查在那裡只印出。
48: - 已實作 ISO 532-1 響度與 DIN 45692 尖銳度；roughness、tonality 及其他標準不在範圍內。
49: 
294: ## 實測結果（0.5.0）
295: 
296: 2026-12-11 以 0.5.0 的產品程式碼（tag `v0.5.0`）量測。x86-64 的表來自同一台機器：Windows 10（build 19045）、AMD Zen 2 CPU（family 23 model 113，12 個邏輯核心）、rustc 1.99.1、Python 3.11.9、NumPy 2.4.6、MoSQITo 1.2.1。aarch64 的表來自兩個 GitHub 代管的 CI runner，環境寫在那張表前面。換一台機器時間會不同；重現指令列在表格下方。在 round-to-nearest 下，0.5.0 在 x86-64 的響度與尖銳度計算結果與同一台機器上建置的 0.4.0 逐位元相同。不同天量的時間會差幾個百分點，所以不要拿這張表和舊表相減來看版本差異：2026-12-10 在這台機器上輪流量單執行緒 AVX2 批次那一列各 30 次，0.4.0 的產品程式碼與後來成為 0.5.0 的程式碼平均都是 89.2 ms（`docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/`），這張表是 87.3 ms，0.4.0 的表是 91.5 ms；沒有改動的 MoSQITo 這次是 6.77 s，2026-12-05 是 6.69 s。
297: 
298: ### x86-64 的速度
299: 
300: | 量測 | 結果 |
301: |---|---|
302: | ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 7.76 ms（標準差 0.51 ms），MoSQITo 6.765 s（標準差 0.045 s）：約快 871 倍；即時倍率 386 倍對 0.44 倍 |
303: | ZWTV，10 秒訊號，Rust 批次，12 執行緒 | scalar 38.5 ms，AVX2 25.0 ms |
304: | ZWTV，10 秒訊號，Rust 批次，單執行緒（`RAYON_NUM_THREADS=1`） | scalar 179.0 ms，AVX2 87.3 ms |
305: | 三分之一倍頻程濾波器組，10 秒訊號，12 執行緒 | scalar 13.2 ms，AVX2 5.46 ms |
306: | 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 174.6 ms，AVX2 74.9 ms（平均每 10 ms 區塊約 75 µs） |
307: | 串流加尖銳度（`push_with_sharpness_din`），訊號與分塊同上，單執行緒 | scalar 177.4 ms，AVX2 76.9 ms；同一次量的 `push_with_quality`：scalar 176.0 ms，AVX2 74.8 ms |
308: 
309: Rust 的時間是 Criterion 中位數。Python 那一列與單執行緒批次那一列各量三次，取中間那一次（單執行緒那一列是各 backend 各取中間那一次）；其餘各列只量一次。批次吞吐量不等於 callback 延遲；要放進音訊 callback 前，請在目標主機上量串流。
310: 
311: ### aarch64 的速度（GitHub 代管的 CI runner）
312: 
313: 2026-12-11 以同一個 commit、用手動觸發的 workflow `bench-ab.yml` 與 `compare-mosqito.yml` 在兩個 GitHub 代管的 runner 上量測：`ubuntu-24.04-arm`（Linux、Neoverse-N2、4 核心、rustc 1.100.1、Python 3.11.18）與 `macos-15`（macOS 15.8.3、Apple M1 (Virtual)、3 核心、rustc 1.100.1、Python 3.11.9）。兩者都是共用的機器，CPU 也不同：兩欄不要互相比較，也不要拿任何一欄和 x86-64 的表比較。
314: 
315: | 量測 | `ubuntu-24.04-arm` | `macos-15` |
316: |---|---|---|
317: | ZWTV，10 秒訊號，Rust 批次，單執行緒 | scalar 203.6 ms，NEON 116.0 ms（1.75 倍） | scalar 235.3 ms，NEON 87.1 ms（2.70 倍） |
318: | 串流，10 秒訊號以 480 樣本（10 ms）一塊推入，單執行緒 | scalar 205.5 ms，NEON 94.8 ms（2.17 倍） | scalar 206.5 ms，NEON 72.5 ms（2.85 倍） |
319: | ZWTV，10 秒訊號，Rust 批次，用 runner 的全部核心 | 4 執行緒：scalar 69.4 ms，NEON 49.2 ms（1.41 倍）；成對差的標準誤 0.078 ms | 3 執行緒：scalar 102.0 ms，NEON 50.4 ms（2.02 倍）；成對差的標準誤 3.0 ms；雜訊大，僅供參考 |
320: | ZWTV，3 秒測試訊號，Python binding 對 MoSQITo 1.2.1（各 30 次，先暖機一次） | soneflow 10.8 ms（標準差 0.83 ms），MoSQITo 3.602 s（標準差 0.011 s）：約快 333 倍 | soneflow 30.1 ms（標準差 23.6 ms），MoSQITo 4.152 s（標準差 0.471 s）：約快 138 倍；雜訊大，僅供參考 |
321: 
322: 三列 Rust 的量法和 x86-64 各列不同。每個數字是 30 輪的平均，每輪取 Criterion 中位數；每一輪兩個 backend 都用同一份建置，先後順序逐輪交換。兩列單執行緒在兩個 runner 上，NEON 都比 scalar 快，而且超出雜訊：成對差的平均加 1.699 倍標準誤小於零。多核心那一列沒有設通過門檻。`macos-15` 各輪之間差異很大：每一列 Rust 的 30 輪樣本標準差是平均的 9% 到 17%，`ubuntu-24.04-arm` 則不超過 1.2%，所以那一欄只供參考。
323: 
328: ### 與 MoSQITo 1.2.1 的一致性
329: 
330: | 路徑與 fixture | 總響度 | 比響度 |
331: |---|---|---|
332: | ZWST，4 個合成 fixture（正弦、白雜訊） | 最大 4.7e-4 sone（相對最大 6.2e-5） | 最大 1.5e-4 sone/Bark |
333: | ZWTV，3 個合成 fixture（正弦、音調脈衝、60→80 dB 階躍），初始狀態與 MoSQITo 相同（`nl_init="mosqito_tail"`） | 最大 1.7e-4 sone，階躍例外，為 3.9e-3 | 最大 2.2e-2 sone/Bark |
334: | ZWTV，3 秒測試訊號，預設零狀態，Python binding | 5.8e-3 sone | 3.2e-2 sone/Bark |
335: 
336: 比響度的差異是預期的：斜率在 0.1 Bark 格內結束時，本 crate 寫入主響度，MoSQITo 則延伸斜率。用預設的零初始狀態時，訊號開頭的差異會更大（階躍 fixture 最多 5.6e-2 sone），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值。三個響度表 `ZUP`、`RNS`、`USL` 與 MoSQITo 完全相同（`tools/compare_mosqito.py --check-tables`）。fixture 各列來自 MoSQITo 的 golden fixture。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同。兩列 fixture 只在 x86-64 量；第三列另外在 `ubuntu-24.04-arm` 與 `macos-15` 量過，兩邊的兩個數字都相同。
337: 
338: | 尖銳度（DIN 45692），訊號由 `tools/compare_sharpness_mosqito.py` 產生 | 尖銳度 |
339: |---|---|
340: | 穩態，5 個合成訊號（250 Hz、1、4、8 kHz 正弦，白雜訊） | 最大 5.2e-4 acum（相對最大 8.1e-5） |
341: | 時變，4 個合成訊號（1、8 kHz 正弦，音調脈衝，60→80 dB 階躍），`nl_init="mosqito_tail"` | 最大 5.8e-3 acum（相對最大 6.8e-4） |
342: | 同一份響度結果分別交給兩邊的尖銳度公式 | 相對最大 2.6e-15 |
343: 
344: 尖銳度的差異來自上面的響度差異：給同一份比響度，兩邊公式只差捨入（最後一列；Bark 位置的算法不同，見 `docs/BEHAVIOUR-CONTRACTS.zh-TW.md` §7）。任一邊總響度低於 0.1 sone，或 MoSQITo 的尖銳度為 0 的點，不比較。用 `nl_init="mosqito_tail"` 時，每個比較點與 MoSQITo 的差都在 `1e-3·|S| + 1e-4` acum 內，也就是工具的 PASS 界。用預設的零初始狀態時，開頭幾個 frame 差得更多（最多 3.7 acum），因為 MoSQITo 用訊號最後一幀當非線性衰減的初值；前 100 個 frame 之後，差異與 `mosqito_tail` 大小相當（最大 5.8e-3 acum）。三列都在 x86-64 那台機器上為 0.5.0 重新量過，數值與 0.4.0 相同；`ubuntu-24.04-arm` 量到相同的數字，`macos-15` 前兩列相同、最後一列是 2.8e-15。
345: 
346: ### 重現
347: 
348: ```powershell
349: cargo bench -p soneflow --bench loudness
350: $env:RAYON_NUM_THREADS = 1; cargo bench -p soneflow --bench loudness -- zwtv_10s
351: cargo bench -p soneflow --features internals --bench core -- filter_bank
352: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 30
353: .venv\Scripts\python.exe tools\compare_mosqito.py --iterations 5 --nl-init mosqito_tail
354: .venv\Scripts\python.exe tools\compare_mosqito.py --check-tables
355: .venv\Scripts\python.exe tools\compare_sharpness_mosqito.py --out sharpness.json
356: cargo test --release --features internals --test golden_zwst --test golden_zwtv -- --nocapture
357: ```
358: 
359: MoSQITo golden 測試需要 `data/`（見 [`docs/GOLDEN-REGEN-SOP.md`](docs/GOLDEN-REGEN-SOP.md)）。上面的數字只來自合成 fixture。
360: 
361: `compare_mosqito.py` 在 `tools/setup_env.sh` 依 `tools/requirements.lock` 建立的 `.venv` 裡執行。用自己的環境時，除了 MoSQITo 1.2.1 也要裝 matplotlib（lock 裡是 3.11.0）：MoSQITo 沒有把它列為依賴，但部分模組會 import 它。
362: 
363: aarch64 那張表來自兩個手動觸發的 workflow。用 GitHub CLI，在能跑這些 Actions 的 repo 裡：
364: 
365: ```sh
366: gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=1 -f runner=ubuntu-24.04-arm -f filter=zwtv_10s_t1/scalar/480000 -f new_filter=zwtv_10s_t1/neon/480000
367: gh workflow run bench-ab.yml -f old=<commit> -f new=<commit> -f rounds=30 -f threads=all -f runner=ubuntu-24.04-arm -f filter=scalar/480000 -f new_filter=neon/480000
368: gh workflow run compare-mosqito.yml -f commit=<commit> -f iterations=30 -f runner=ubuntu-24.04-arm
369: ```
370: 
371: `old` 與 `new` 是同一個 commit。串流那一列的兩個 filter 是 `stream_push_10s_480chunk/scalar` 與 `stream_push_10s_480chunk/neon`；另一欄把 `runner` 改成 `macos-15`。每個 run 會把原始輸出（每一輪的 Criterion 估計值與摘要，或三條比對指令的輸出）上傳成 artifact。
372: 