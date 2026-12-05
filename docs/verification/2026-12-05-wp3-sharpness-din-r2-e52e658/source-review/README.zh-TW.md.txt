README.zh-TW.md:234: ## 尖銳度（DIN 45692）
README.zh-TW.md:235: 
README.zh-TW.md:236: soneflow 由自己的 ISO 532-1 比響度，以 DIN 45692 的加權算出尖銳度：與 MoSQITo 1.2.1 一致的 DIN 45692 尖銳度實作。
README.zh-TW.md:237: 
README.zh-TW.md:238: - **單位與權重。** 尖銳度的單位是 acum。加權是 DIN 45692 的加權（15.8 Bark 以上提高）。240 個權重對應 0.1、0.2、…、24 Bark 的每一個比響度值，是編譯期的常數表，由 `tools/gen_sharpness_weights.py` 產生並檢查，所以在每個平台上位元都相同。
README.zh-TW.md:239: - **響度很低時。** 總響度 `N` 低於 0.1 sone 的點，`S = 0`，穩態與時變相同。這裡與 MoSQITo 不同：MoSQITo 的穩態在 `0 < N < 0.1` 時照公式給值，`N = 0` 時回 `NaN`。soneflow 一律給 0，輸出一定是有限值。
README.zh-TW.md:240: - **起音的尖峰。** 時變的分母是經過時間加權的總響度 `n`，分子用的比響度沒有時間加權（與 MoSQITo 相同）。所以聲音剛開始的幾個 frame，`S` 會出現遠高於穩態值的尖峰。這是模型的性質，不是錯誤。
README.zh-TW.md:241: - **沒有 `skip`。** 沒有 MoSQITo 的 `skip` 參數。要裁掉開頭，對回傳的陣列取切片。
README.zh-TW.md:242: - **批次。**
README.zh-TW.md:243:   - Rust：`sharpness_din_st` 與 `sharpness_din_tv`（非線性衰減從零狀態開始，`NlInit::Zero`），以及 `LoudnessStationary`、`LoudnessTimeVarying` 結果上的 `.sharpness_din()`。要 `NlInit::MosqitoTail` 時用 `ZwtvProcessor::new().process_with(…)?.sharpness_din()`。
README.zh-TW.md:244:   - C：`snf_sharpness_din_st`、`snf_sharpness_din_tv`。
README.zh-TW.md:245:   - Python：`sharpness_din_st`、`sharpness_din_tv`（可指定 `nl_init`）、`sharpness_din_from_loudness`。
README.zh-TW.md:246:   - 錯誤：由響度結果算尖銳度時，輸入不合法（形狀不對、負值或非有限值、結果不是有限值）回報為 `SharpnessInputError`（Python 是 `ValueError`）。由訊號算時，錯誤與響度函式相同。
README.zh-TW.md:247: - **串流。**
README.zh-TW.md:248:   - Rust：`push_with_sharpness_din` 與 `flush_with_sharpness_din`；C：`snf_stream_push_with_sharpness_din_v1` 與 `snf_stream_flush_with_sharpness_din_v1`；Python：同名的方法，回傳六個陣列。
README.zh-TW.md:249:   - 每寫出一個 frame 就寫一個 `S`。寫出的 frame 與品質紀錄和 `push_with_quality` 相同。
README.zh-TW.md:250:   - 從第一個 frame 到 `flush` 寫出的尾端，數值與同一段訊號的批次時變尖銳度（`NlInit::Zero`）逐位元相同。
README.zh-TW.md:251:   - 品質紀錄帶有故障備援位元（`FAULT_FALLBACK`；C 是 `SNF_QUALITY_FAULT_FALLBACK`，Python 是 `QUALITY_FAULT_FALLBACK`）的 frame，`S = 0`，與它的 `n` 為 0 相同；要靠品質紀錄才能和安靜的 frame 區分。
README.zh-TW.md:252:   - 可以與其他 push 方法混用。不要求尖銳度的呼叫不會多算任何東西。
README.zh-TW.md:253: - **平台。** 在 x86-64 與 aarch64 以外的目標上，串流尖銳度回傳 `UnsupportedEnvironment`，與 `push_with_quality` 相同。
README.zh-TW.md:254: 