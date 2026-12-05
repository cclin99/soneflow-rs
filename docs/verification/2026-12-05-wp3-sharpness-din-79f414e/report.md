# WP3 尖銳度獨立驗收 — 2026-12-05

**總判定 FAIL。** V5 有一項阻擋文件缺漏；V4 為 PASS，六組數值判定原樣列於下方。授權的獨立驗證工作已完成，本輪不代修產品。U 僅交使用者本人執行，不算失敗。

| Gate | Verdict | Evidence |
|---|---|---|
| V1 | PASS | Rust/C/Python local assertions; four-platform CI; source construction |
| V2 | PASS | Independent wheel T13 + independent direct-call check |
| V3 | PASS (U separate) | Existing hashes, API diff, source and collection preservation |
| V4 | PASS | 30 paired rounds per row, no discarded round |
| V5 | FAIL | Required named-document omissions; other gate outcomes below |
| U | USER PENDING | Licensed-material suites and private material checker not run |


## 阻擋項 B1：V5 指定文件缺少必寫內容

BRIEF.md:60 明文指定 README、BEHAVIOUR-CONTRACTS 中英兩版與 CHANGELOG Unreleased 寫明模型性質與平台限制。BEHAVIOUR-CONTRACTS.md:71 及 BEHAVIOUR-CONTRACTS.zh-TW.md:71 的新 §7（並已搜尋兩份全文）沒有起音尖峰、MoSQITo 穩態低響度差異，以及 x86_64/aarch64 以外串流尖銳度回 UnsupportedEnvironment 的說明。CHANGELOG.md:9 的 Unreleased 已寫起音尖峰、低響度為零與穩態差異，卻漏了尖銳度平台限制。README 已寫這些事實，不能代替其他指定文件的明文要求。未修改任何文件。BRIEF.md:63 與 DOCUMENTATION-LANGUAGE-POLICY.md:36 允許 CHANGELOG 只有英文，語言不是阻擋項。

V4 六組均通過原登記不等式，無須重測。

## 固定範圍與方法

Source `79f414e43084f429e5e583e90081b706feaf6ee3`; baseline `9c0a43b63a7ff17a088010cd8872dea207ec6949`. BRIEF SHA-256 `26aa425d51780b8b5e243befced6ec34def01de1e0e0e9ba924de04a36d837be`; prereg SHA-256 `1002c80751e02262fcbb801fff72e7ec8c3ca91c263841dae5dae5075a45fbfe`. Initial HEAD matched; status and remotes were empty.

範圍為 43 檔、6,754 行新增、68 行刪除。開工前固定五個完成條件；以短路徑 git archive 快照、各自建置目錄、離線 Cargo 執行，TEMP/TMP 都在驗收根。沒有修改產品、操作 remote、觸發 CI、執行 mutants、處理 ISO 材料或執行禁止測試。七個受保護路徑零差異。完整讀碼、行號清單、舊測試原文保留方法與決策紀錄見 [source review](source-review/review.md)。

`soneflow-0.3.0-cp39-abi3-win_amd64.whl` SHA-256 `016935ba637c5085a6adc58e6584d36ce4911915d5985f7bab6278a5163c67aa`, built independently from the frozen source with release maturin, explicit Python and cleared VIRTUAL_ENV.

MoSQITo 原始 tar SHA-256 為 `50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f`，21 個 lock 套件版本全相符；兩個既有環境只另外安裝本輪自建 wheel。版本：`{"soneflow": "0.3.0", "source": "79f414e43084f429e5e583e90081b706feaf6ee3", "mosqito": "1.2.1", "numpy": "2.4.6", "scipy": "1.17.1", "python": "3.11.9"}`。本機 Rust 與 targets 見 commands/rustc、commands/targets。初次工具錯誤及僅調整驗證環境的後續指令均保留。

## V1、V3：介面、既有行為與測試

Windows hash_gate exit 0，既有 scalar、scalar mosqito_tail、avx2、avx2 mosqito_tail，以及尖銳度 scalar/avx2 全部明確 asserted。Linux Rust 凍結值對上 47344417192 凍結前 dump；Python Linux 凍結值對上 47368528170 的 Rust dump。Windows Python 的三個 asserted 值也與本輪 Rust dump 一致。證據在 source-review/frozen-provenance.json、commands/hash、pytest、py-contract-rust。

Linux CI test/coverage 的既有與尖銳度雜湊均有斷言，x86 包含 AVX2；Linux Python 兩個既有 N 與新 S 雜湊也有斷言。Windows/macOS CI 的 dump-only 不算斷言證據。四個 Python job 各 84 passed；四個 FFI job 都實跑六支 T11 與兩支原生 C smoke。本機亦透過既有 VS BuildTools 的環境執行 MSVC smoke，沒有只因目前 PATH 找不到 cl 就判不可用。

prereg 逐格：1–2 本機 asserted 雜湊；3–4 Linux asserted Rust；5 Windows/macOS CI 只印出，依設計不算證據；6 Linux Python 既有雜湊斷言；7 T5；8 T6 的切塊、flush/reset、快／檢查路徑；9 T7 故障與復原保留；10 T7b 零次／每 frame 一次計數；11 六支 T11 與 C smoke；12 Python 功能與跨語言核對。macOS 第7–12格分別實跑 1／6／1／1／6／37 個測試，完整名稱在 source-review/macos-prereg-cells.json；37 個 Python 尖銳度案例中的雜湊測試只印出，不冒稱斷言。直接委派同一 Rust 計算的讀碼與其餘功能斷言補充構造證據。

下表依每個測試執行檔順序列 passed／failed／ignored／filtered，或該工具摘要。0-test lib/doc 與 ignored 不算實測通過；原本 ignored 的 Python Rust 錨點後續已顯式執行。

| Command evidence | Exit | passed/failed/ignored/filtered by binary, or summary |
|---|---|---|
| hash | 0 | 1/0/0/0 |
| lib | 0 | 186/0/0/0 |
| lib-internals | 0 | 186/0/0/0 |
| doc | 0 | 29/0/0/0 |
| doc-internals | 0 | 29/0/0/0 |
| example | 0 | 6/0/0/0 |
| integration | 0 | 10/0/0/0; 3/0/0/0; 3/0/0/0; 6/0/0/0; 7/0/0/0; 1/0/1/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0 |
| internals | 0 | 20/0/0/0; 1/0/0/0; 6/0/0/0; 1/0/0/0; 2/0/0/0; 10/0/1/0; 1/0/0/0; 3/0/0/0 |
| ffi-test | 0 | 0/0/0/0; 17/0/0/0; 6/0/0/0; 6/0/0/0; 0/0/0/0 |
| pytest | 0 | ============================= 84 passed in 14.60s ============================= |
| t13-unit | 0 | Ran 22 tests in 0.579s; OK |
| unit-tools | 0 | Ran 244 tests in 11.727s; OK |
| c-smoke | 0 | sharpness ok: st=1.393466 tv[499]=0.925118; PASS native C ABI sharpness: stream, batch parity, atomic rejection |


舊／新名稱集合（所有 removed 為空，所有新增名稱另存）：

| Suite | Old | New | Removed | Added |
|---|---|---|---|---|
| lib-internals-False | 151 | 186 | 0 | 35 |
| lib-internals-True | 151 | 186 | 0 | 35 |
| integration | 81 | 83 | 0 | 2 |
| pytest | 47 | 84 | 0 | 37 |
| tools | 209 | 244 | 0 | 35 |


公開 API +31/−0；C 標頭 +102/−0。既有錯誤 enum 與響度凍結常數不變。核對原有完整期望值與程式行，不只計算 assert 數量，所以期望值／閾值改鬆也會被抓到。當前 Linux/Windows CI 實跑名稱含全部舊 x86 lib 名稱。T7 比較所有 frame 欄位、品質與診斷，包含故障與復原；T11/T12 的位元組比較也已讀碼追蹤。

## V2：獨立 MoSQITo 比對

T13 exit 0，判定 **PASS**；公式層最大相對差 `2.616065224087066e-15`，判定用有效點違反總數 `0`，五類皆有有效點。獨立短程式直接呼叫兩家產品函式，對 pulse_1k_70（tail、裁100）與穩態 sine_1k_60 重算，點數、最大差與位置和工具 JSON 完全一致；另逐位元檢查低響度輸出為正零，包含脈衝389個低於門檻的公式點、兩端皆檢查。完整輸出、排除原因、最大差位置、整段／裁後與版本見 t13/result.json。

| Category | Valid | Violations | Formula max relative |
|---|---|---|---|
| sine | 403 | 0 | 2.616043901e-15 |
| white_noise | 1 | 0 | 1.64708717e-16 |
| tone_pulse | 111 | 0 | 1.606999473e-15 |
| step | 400 | 0 | 2.616065224e-15 |
| high_frequency | 401 | 0 | 1.0667822e-15 |


| Signal | Judged path | Points | Valid | Mismatch | Max abs acum | Max relative | Violations |
|---|---|---|---|---|---|---|---|
| sine_1k_60 | ST | 1 | 1 | 0 | 2.707610944e-05 | 2.689127585e-05 | 0 |
| sine_1k_60 | TV tail / trim100 | 400 | 400 | 0 | 7.404334893e-05 | 7.304971118e-05 | 0 |
| sine_250_80 | ST | 1 | 1 | 0 | 2.53471985e-05 | 5.975964865e-05 | 0 |
| sine_4k_60 | ST | 1 | 1 | 0 | 0.0002301090421 | 8.146904926e-05 | 0 |
| white_60 | ST | 1 | 1 | 0 | 9.22237888e-05 | 3.420380868e-05 | 0 |
| pulse_1k_70 | TV tail / trim100 | 400 | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| step_60_80 | TV tail / trim100 | 400 | 400 | 0 | 0.0007434464089 | 0.0002719455311 | 0 |
| sine_8k_60 | ST | 1 | 1 | 0 | 0.0005244657805 | 8.099154702e-05 | 0 |
| sine_8k_60 | TV tail / trim100 | 400 | 400 | 0 | 0.0002659529836 | 4.082406792e-05 | 0 |


Zero 初始狀態只報告，包括其中的超差，不影響判定：

| Signal | Zero report only | Valid | Mismatch | Max abs acum | Max relative | Violations |
|---|---|---|---|---|---|---|
| sine_1k_60 | whole | 499 | 0 | 0.9421923431 | 0.05684164303 | 4 |
| sine_1k_60 | trimmed | 400 | 0 | 8.069916153e-05 | 7.731716868e-05 | 0 |
| pulse_1k_70 | whole | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| pulse_1k_70 | trimmed | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| step_60_80 | whole | 499 | 0 | 3.719475498 | 0.2695573365 | 15 |
| step_60_80 | trimmed | 400 | 0 | 0.0007461747287 | 0.0002719457041 | 0 |
| sine_8k_60 | whole | 499 | 0 | 0.2157280074 | 0.005495472907 | 2 |
| sine_8k_60 | trimmed | 400 | 0 | 0.0002749656923 | 4.096405026e-05 | 0 |


工具限制原樣保留：signed zero 用數值相等而非位元檢查；空類別 JSON 為 FAIL 但理由寫無法判斷；公式層排除 N<0.1，因參考在此刻意不同。本輪公式零參考點0、判定用分類不一致0。未暗中替換較嚴的登記規則。產品 T3 與獨立短程式守住正零位元，實測類別與公式零參考點數可由 JSON 核對。22 個邊界測試通過；經授權的 82ac0a7 只修測試資料構造，斷言未動，正確用容許界本身的一個 ULP 建構超界點。七個不同訊號涵蓋登記列出的九條路徑，「八個」是用字更正項。

## V4：x86 登記效能

起 `2026-12-05T11:22:05.538760+08:00`；訖 `2026-12-05T12:50:45.559516+08:00`。兩版獨立 archive 建置、codegen-units=1、RAYON_NUM_THREADS=1，直接執行預先建好的 bench，每輪每臂各自 CRITERION_HOME。每列30輪，奇數 A/B、偶數 B/A；沒有額外暖機輪、不剔除任何輪。不退步列只配四組既有 bench；成本每臂分開一次執行，只配該臂的兩後端組；自動分派標籤皆為 AVX2。方法、指令、360 份原始 estimates 見 performance/x86。機器並非保證完全閒置：最後 preflight 的 Chrome PID 22132 約占一個核心101%，另有其他瀏覽器活動。兩個高CPU Vite服務（PID 28924／6844）僅在使用者明確授權、完整身分核對後停止，命令與exit 0結果均保留；沒有停止其他程序。依 BRIEF 將此列為限制，不另加瀏覽器CPU門檻、不改登記統計；詳見 method.md 與三份 preflight。

不退步成對值為新−舊（ns）、界線是舊平均1%；成本為開÷關、界線1.10。樣本 SD 分母29，SE=SD/√30；判定先後完全依登記，未改門檻或估計量。

| Row | Group | paired mean | paired sd | SE | 1.699 SE | Upper | Limit | Verdict |
|---|---|---|---|---|---|---|---|---|
| regression | stream_push_10s_480chunk/avx2 | 355130.8671 | 1024197.243 | 186991.9778 | 317699.3703 | 672830.2373 | 732816.1109 | PASS |
| regression | stream_push_10s_480chunk/scalar | 370699.662 | 1228927.72 | 224370.478 | 381205.4421 | 751905.1041 | 1723349.388 | PASS |
| regression | zwtv_10s_t1/avx2/480000 | -40626.1078 | 1073793.172 | 196046.9141 | 333083.7071 | 292457.5993 | 907183.2258 | PASS |
| regression | zwtv_10s_t1/scalar/480000 | 259216.8829 | 2953741.806 | 539277.0055 | 916231.6323 | 1175448.515 | 1839586.311 | PASS |
| cost | avx2 | 1.030517597 | 0.00229815975 | 0.0004195846454 | 0.0007128743125 | 1.031230471 | 1.1 | PASS |
| cost | scalar | 1.012948662 | 0.005862807723 | 0.001070397347 | 0.001818605092 | 1.014767267 | 1.1 | PASS |


| Row | Group | Arm | n | Mean ns | SD ns | Median ns | Min ns | Max ns |
|---|---|---|---|---|---|---|---|---|
| regression | stream_push_10s_480chunk/avx2 | old | 30 | 73281611.09 | 413358.769 | 73186581.53 | 72838987.5 | 74518428.12 |
| regression | stream_push_10s_480chunk/avx2 | new | 30 | 73636741.96 | 1032345.216 | 73305117.5 | 72940041.67 | 78546213.75 |
| regression | stream_push_10s_480chunk/scalar | old | 30 | 172334938.8 | 1424997.266 | 171798636.9 | 170839700 | 176138758.3 |
| regression | stream_push_10s_480chunk/scalar | new | 30 | 172705638.5 | 1160506.044 | 172398571.5 | 171152286.7 | 176257253.3 |
| regression | zwtv_10s_t1/avx2/480000 | old | 30 | 90718322.58 | 1764256.923 | 90170331.99 | 88837902.78 | 94541755.21 |
| regression | zwtv_10s_t1/avx2/480000 | new | 30 | 90677696.47 | 1491196.252 | 90338166.67 | 88769137.95 | 94460208.33 |
| regression | zwtv_10s_t1/scalar/480000 | old | 30 | 183958631.1 | 3331608.036 | 183049940.8 | 179894285.7 | 192683910 |
| regression | zwtv_10s_t1/scalar/480000 | new | 30 | 184217848 | 3532690.013 | 183025146.4 | 179502755 | 192305572.2 |
| cost | avx2 | off | 30 | 73096690.93 | 97420.88584 | 73078715.94 | 72962587.5 | 73306058.33 |
| cost | avx2 | on | 30 | 75327337.8 | 156522.9077 | 75273180.56 | 75119212.5 | 75777525.71 |
| cost | scalar | off | 30 | 172693963 | 606145.24 | 172653326.4 | 171523151.7 | 173955233.3 |
| cost | scalar | on | 30 | 174927696.3 | 723891.712 | 174860688.8 | 173639598.3 | 176785070 |


## ARM：獨立重算，只報告

47457599698：macos-15、Apple M1 Virtual、3 CPU。47457603297：ubuntu-24.04-arm、Neoverse-N2、4 CPU。兩台 rustc 1.100.1；workflow 來源9c0a43b，舊／新 commit、30輪與 scalar 篩選均符登記。每台01–30輪完整，120筆舊／新組觀測無缺漏或重複，順序已核對。計算起點為每份原始 estimates.json 的 median.point_estimate，沒有把 supplied summary 當輸入。結果與 rounds.csv、summary.json 以及 summary.md 顯示精度一致。保留原始檔名與雜湊，未複製輸入 artifact。

| ARM run | Group | Arm (n=30) | Mean ns | SD ns | Median ns | Min ns | Max ns |
|---|---|---|---|---|---|---|---|
| 47457599698 | stream_push_10s_480chunk/scalar | old | 171510891 | 14010667.42 | 167696014.9 | 159720797.9 | 231692849.7 |
| 47457599698 | stream_push_10s_480chunk/scalar | new | 171031652.9 | 12687064.38 | 167136166.8 | 158567676.8 | 217344109.2 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | old | 194568091.2 | 12593852.93 | 190141209.7 | 181145411 | 231750923.7 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | new | 195028416.3 | 12970886.12 | 190290312.6 | 181305471.4 | 240500562.5 |
| 47457603297 | stream_push_10s_480chunk/scalar | old | 205711232.2 | 110896.497 | 205678660.9 | 205568689.3 | 205993755.9 |
| 47457603297 | stream_push_10s_480chunk/scalar | new | 205751559.9 | 67912.22963 | 205740915.9 | 205655775.4 | 206039193.4 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | old | 203620986 | 317628.0992 | 203706438.6 | 202993027.2 | 204025685.2 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | new | 203695038.6 | 267382.9789 | 203731222.8 | 203018757.3 | 204145706.9 |

| ARM run | Group | dbar ns | sd ns | SE ns | Upper ns; report only |
|---|---|---|---|---|---|
| 47457599698 | stream_push_10s_480chunk/scalar | -479238.0721 | 10882837.99 | 1986925.285 | 2896547.987 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | 460325.0527 | 8050649.659 | 1469840.807 | 2957584.584 |
| 47457603297 | stream_push_10s_480chunk/scalar | 40327.723 | 115645.3594 | 21113.85734 | 76200.16662 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | 74052.59384 | 236129.7507 | 43111.19698 | 147298.5175 |


## V5：B1 以外的閘門

受驗 jobs 清單實際 **17 個成功 job**，不是 brief 的18：12個矩陣實例加 coverage-aarch64、arch、semver、tools、contracts。四平台 fmt/clippy/doc、semver 與 C smoke 步驟在原始日誌成功。semver 用 default features、patch 類型與前一個 release tag。arch 七類 PASS，CRAP 合併 x86_64/aarch64 coverage；最高記錄為 product_model 20.0、run_unit 13.0、FrameEmitter::emit 12.2、TolKernel::advance_sample_checked 12.0。contracts 159/159；tools 234個，加另組 list_tests 10個。

本機 arch_check --skip-crap、module graph、fnmetrics、weights、fmt、六種 clippy、兩種 rustdoc、public API、doc_pairs、strict docs 路徑掃描各有獨立命令記錄。aarch64 clippy 是交叉目標 lint，不是原生執行。架構上限／豁免未動，只新增三個模組依賴規則。stream 每個產品檔 code_lines ≤550，emitter.rs 為498行；各閘門摘要見 arch.json、commands/arch。獨立權重事實：82點超過15.8，最大1.4643534508538172、總和55.79105687945899，線性段位元相符，本機指數段重算相對差0。

新增產品函式 CC 最高三個：

| Function | File:line | CC | ploc |
|---|---|---|---|
| snf_stream_push_with_sharpness_din_v1 | soneflow-ffi/src/lib.rs:456 | 14.0 | 59.0 |
| sharpness_din_from_loudness | soneflow-py/src/lib.rs:314 | 13.0 | 45.0 |
| <anonymous> | soneflow-ffi/src/lib.rs:470 | 13.0 | 44.0 |


README Rust 尖銳度範例在 scratch crate 執行 cargo check；Python 範例實跑。中英文件已核對行為對等且 doc_pairs 通過；既有量測／一致性章節與已發布 CHANGELOG 不變。至少八列契約追到有意義的斷言，§引用已更新。兩行依推論不可達的溢位處理均有註解；T9 只抽查前提，不冒稱窮盡證明。

## 更正項、停車場、限制、待使用者執行

更正項：17而非18 jobs；七訊號／九路徑而非「八個」；工具 signed-zero 與空類別判定用語；T7b 無條件計數文字應限定正常計算的 frame（tainted frame 可能略過比響度計算）。它們與阻擋B1分開。既有命名、變異測試及後續最佳化建議留停車場，未擴增本輪矩陣。未做額外原因調查或代修。

本機證據只涵蓋這台 Windows；其他平台依提供的 CI／artifact 原始記錄，CI 綠燈不取代本機斷言。U 未由代理執行。未開啟或處理官方程式、標準本文、Annex訊號、工作簿或衍生Annex golden。交付只有公開產品碼審查、合成訊號結果與效能估計；不含 wheel、建置產物、輸入副本。初次錯誤及驗證端調整有留存：README標題定位、CI should-panic名稱解析、程序唯讀權限、preflight腳本執行原則／inline方式、public API的外置doc路徑；MSVC有C4819字碼頁警告，但兩個smoke執行成功。初次失敗指令原樣保留。量前曾因Chrome負載暫候，後依BRIEF限制條款更正，沒有新增CPU門檻；全部已記錄結束碼見 source-review/command-outcomes.json。

以下只由使用者在自己有授權資料的 checkout 執行，不能在此無資料 clone 由代理執行：

Only the user runs these in their own licensed-data checkout (not this data-free clone):

```powershell
# User only, from the licensed checkout's soneflow directory
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, from that checkout's root with its Python environment
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```


最終去識別化結果見 redaction.md：寫入處理、--check --strict 與後續 strict 檢查實際皆 exit 0，skipped／警告／非UTF-8／binary 都為0；另外手動處理工具未涵蓋的三個服務路徑前綴，逐一核對所有變更檔的 diff；MANIFEST.sha256 覆蓋去識別化與報告寫完後的全部交付檔，排除自身。來源／archive／wheel／輸入雜湊保留原始輸入的意義。
