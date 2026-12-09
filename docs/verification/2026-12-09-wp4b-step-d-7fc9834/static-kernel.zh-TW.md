# V4／V5／V8 獨立靜態審查 — 7fc9834

審查者：受委派的 Astra。基準 `6b4ff5d`；受驗版本 `7fc9834772d546db5857fb873a4d004b2d08ce08`。日期：2026-12-09（Asia/Taipei）。範圍：V4、V5 靜態接線、V8。本審查者未執行或讀取任何 cargo 命令、效能測試、受限測試、data 檔案、官方 ISO 程式或 ISO 檢查工具。原始碼檢視使用明確指定的路徑及 git grep/diff。實際建置、測試、公開 API 結果與最後整合判定由主驗收者負責。

**結果：V4 PASS；V5 靜態部分 PASS；V8 PASS。沒有阻擋項。一項回報更正（C-S1），一項交辦已指定的停車場項目（P-S1）。** 本報告不是 ARM 執行、覆蓋率、CRAP、效能或機器碼的證據。

## 輸入與方法

已讀 `inputs/ASTRA-BRIEF-D.md`、BRIEF-D、C／補遺中本輪沿用的相關規則、計畫的證明方法／索引，以及 IMPLEMENTATION-REPORT-D 第 3–5、7–9 節。交辦列出的八個支援輸入 SHA-256 前綴均相符：9e30927c、e868bbd6、905ed444、764d3ca0、e99199ad、74710a87、ad9cd101、ef3e80a9。`repo/AGENTS.md` 不存在；本輪採用驗收交辦末尾逐字附上的 AGENTS 規則。嘗試讀取該不存在檔案的命令結束碼為 1，已記錄，不列為閘門失敗。

以未修改的 `repo/tools/fnmetrics.py --check --out ...` 分別對 `repo` 與 `tmp/base` 獨立產生指標，兩次結束碼都是 0。兩者均採用 rust-code-analysis 的 `cyclomatic.sum`；閉包會計入外層函式，也會另列一筆。`arch_check.code_lines` 以詞法方式移除測試項目與註解；它是指定的大小計算口徑，不是整份檔案的實體總行數。腳本設定 `PYTHONDONTWRITEBYTECODE=1`，避免在受驗原始碼內寫入快取檔。

證據檔：`static-kernel-commands.jsonl`、`static-kernel-final-fnmetrics.log`、`static-kernel-base-fnmetrics.log`、完整的 `static-kernel-final-metrics.json` 與 `static-kernel-base-metrics.json`、`static-kernel-metrics-comparison.json`、`static-kernel-metrics-comparison.log`，以及可重現的 `static-kernel-metrics.py`（全部位於 `tmp/`）。

## V4：levels 控制流程與運算

下表 N 代表 `soneflow/src/zwtv/batch_checked/neon.rs`，A 代表未修改的 `.../avx2.rs`。

| 段落 | AVX2 證據 | NEON 證據 | 獨立判讀 |
|---|---|---|---|
| 分組與輸出配置 | 共用呼叫端依 `4*n` 分塊分派 | `levels.rs:311–328`、N:373–385 | `28*n` 的輸出按 `4*n` 分塊，恰為七組，每組四個依 lane 排列的 row。沒有尾帶。`shared.rs:27–29` 在輸出為空時先回傳，避免零大小分塊；非空的每組恰有 `4*n` 個元素。 |
| checked 初始化／每個輸入樣本 | A:22–25 | N:24–29 | 相同的 `TolGroupState::new(group)`，每個樣本呼叫一次 `advance_checked(sample)`，錯誤映成 `(i, group*4+lane, reason)`。 |
| 降採樣、轉換、故障座標 | A:26–37 | N:30–38 | 相同的 sample modulo DEC_FACTOR、lane 順序 0..4、intensity_to_db、有限值檢查、NonFinite 座標與 `out[lane*n+i/DEC_FACTOR]`。只有向量轉陣列的實作不同。 |
| 產品快路徑初始化 | A:68–75 | N:69–77 | 計數器在初始化之前；相同的狀態、歸零累積器及四個輸出 row slice。 |
| 產品快路徑區塊 | A:76–103 | N:78–104 | chunk／row zip、split_first 守衛、推進第一個樣本、依 lane 順序執行四次 dB 轉換、四個非有限值 mask 的逐位 OR、寫入四個 row，接著推進每個尾段樣本，全部相同。D 沒有引入算術重結合。 |
| 快路徑結尾／冷回放 | A:105–108；53–56 | N:106–110；54–57 | 相同的短路非有限值符號測試 OR 狀態驗證，之後回放。計數器、環境還原與非內聯 checked 呼叫的順序相同。 |
| 入口環境擷取 | A:394–398 | N:388–391 | AVX2 擷取 MXCSR 後過濾；NEON 的 capture_unit_env 讀取並判定 FPCR／FPSR。兩者都在收集 hook 範圍與算術前擷取。NEON 的合格判定位於輔助函式內，沒有內嵌在入口閉包。 |
| 入口路徑與計數器 | A:399–417 | N:392–414 | 合格路徑先記錄 true，再選 hook／一般快路徑；不合格路徑先記錄 false，再選 hook／一般 checked。順序相同。 |
| checked hooks | A:130–155 | N:133–157 | 在推進每個樣本之前消耗全部相符 hook；lane offset、executed-write 計數、hook 索引、錯誤映射及輸出時點均相同。 |
| checked 快照回放 | A:162–196 | N:164–199 | 沿用的 state／start／phase／emission 值、樣本 offset、錯誤映射、輸出索引與 phase 重設相同。NEON 接收並解構一個 snapshot struct，取代八個獨立參數。 |
| 冷快照回放 | A:210–224 | N:213–216 | checked 回放前的計數器與還原相同；只有參數打包與 target-feature 呼叫語法不同。 |
| 冷重建 | A:238–242 | N:230–240 | 相同的計數器、建立全新狀態前還原，然後從 sample／phase／emission 均為零開始 checked 回放。NEON 將新狀態與三個零打包進 snapshot。 |
| hook 分隔的快區塊 | A:257–381 | N:255–369 | 下節逐一對照每個分支與錯誤傳遞；NEON 沒有增加分支。 |

### 浮點環境的時點

`numeric_guard.rs:215–307` 定義 UnitEnv：x86 為 u32 MXCSR，aarch64 為 `{fpcr,fpsr}`。`capture_unit_env`（242–257）讀取 FPCR／FPSR 一次，然後套用整數合格判定；`read_unit_env`（266–282）重新讀取但不重新判定合格；`restore_unit_env`（297–306）在 ARM 先寫 FPSR，再寫 FPCR。AVX2 對應項為 `read_unit_mxcsr`（189–191）、`is_mxcsr_qualified`（315–317）、`restore_mxcsr`（336 起）。兩個架構的合格條件刻意不同，但負責相同的快路徑／checked 決策。

兩個版本都在 group 入口、狀態建構之前擷取。hook 區塊的再次擷取，位於最後一次 hook 注入及 hook 後狀態複製之後（A:285–286、N:285–286），並在試算區塊的算術之前。unwrap_or 的 fallback 都是原始入口環境。一般冷回放在建立 checked 狀態前還原；快照冷回放在恢復算術前還原；重建在 `new` 前還原。兩個架構的 entry-due 失敗都刻意直接使用 checked-from-snapshot，不先還原：從快照之後尚未執行試算區塊。沒有新增成功路徑的還原。checked／cold 函式保留非內聯，維持先還原、再算術的邊界。

### hook 快路徑函式：逐分支對照

兩個函式的 rust-code-analysis CC 都是 18；其中包含一筆一般 map_or 閉包及 Result 傳遞。下表也比較巨集中的守衛斷言，即使分析器沒有把巨集內部語法算成一般控制流程。

| 決策／傳遞 | A 行號 | N 行號 | 比較 |
|---|---:|---:|---|
| 外層 `while pos < signal.len()` | 265 | 264 | 相同 |
| hook 入口 `if h_idx < hooks.len() && hooks[h_idx].sample == pos` | 267 | 266 | 兩個條件與短路相同 |
| 消耗相符 hook 的 `while ... && ...` | 268 | 267 | 相同 |
| 選下一個 hook 或結尾 `map_or(..., \|h\| h.sample)` | 289 | 289 | 相同閉包，CC 1 |
| 區塊守衛 `assert!(end > pos && end <= signal.len())` | 290 | 290 | 相同；沒有弱化 |
| due 狀態 `if due_tol` | 293 | 293 | 相同 |
| 入口狀態無效 `validate_numeric().is_err()` | 294 | 295 | 相同 |
| 入口回放守衛 `is_none_or(\|h\| h.sample >= end)` | 295–300 | 296–301 | 相同條件；只有 panic 標籤 AVX2→NEON |
| 入口快照存在性 `.expect(...)` | 301 | 302 | 相同不變條件；這是 Option::expect，不是 lint 豁免 |
| checked 快照回放 `?` | 302–313 | 303 | 相同的結果傳遞，接著相同的 pos／phase／emission 重設、due=true、continue |
| 逐一走過區塊內樣本 | 328 | 318 | 相同 |
| work_phase == 0 時輸出 | 330 | 321 | 相同 |
| work_phase == DEC_FACTOR 時重設 | 350 | 338 | 相同 |
| 最終非有限值累積器 `<0 \|\| validate_numeric().is_err()` | 355 | 344 | 短路與驗證時點相同 |
| 冷回放區間斷言 | 356–361 | 345–350 | 相同條件；只有 panic 標籤不同 |
| 快照 `if let Some(snap)`／重建 else | 362–372 | 351–359 | 相同選擇 |
| 快照冷回放 `?` | 363–365 | 352 | 相同結果傳遞 |
| 重建守衛 pos==0 | 367–370 | 354–357 | 相同不變條件；只有 panic 標籤不同 |
| 重建冷回放 `?` | 371 | 358 | 相同結果傳遞 |
| 失敗／成功後續處理 | 373–380 | 360–367 | 冷回放依 end 重算 phase／emission，並設 due=true；成功保留 work_phase／work_emission。狀態轉移相同。 |

共通的非分支操作也相符：初始化 pos／phase／emission／h_idx=0、due=false；依相對 lane 索引注入 hook；每個事件增加 executed-write 計數；標記 due 後立即 record_due；精確複製 hook 後的狀態與索引；只有入口驗證成功後才記錄 fast-block 計數器；按 lane-major 順序寫輸出；只在 cold 輔助函式還原環境。

### 每個新增 cfg(test) 函式與閉包

| 函式 | NEON 行號 | NEON CC／ploc | AVX2 行號 | AVX2 CC／ploc | 結果 |
|---|---:|---:|---:|---:|---|
| levels_checked_with_hooks | 125 | 9／32 | 122 | 9／35 | CC 相等；分支相同 |
| 內嵌 map_err 閉包 | 145 | 1／1 | 140 | 1／1 | 相等 |
| levels_checked_from_snapshot | 164 | 8／35 | 162 | 8／35 | CC 相等；只有 struct 打包差異 |
| 內嵌 map_err 閉包 | 181 | 1／1 | 175 | 1／1 | 相等 |
| levels_cold_replay_from_snapshot | 205 | 1／13 | 202 | 1／24 | CC 相等 |
| levels_cold_replay_reconstruct | 223 | 1／18 | 231 | 1／13 | CC 相等；四欄位 struct 增加行數，沒有增加分支 |
| levels_fast_with_hooks | 246 | 18／112 | 248 | 18／128 | CC 相等；完整分支比較見上表 |
| 內嵌 map_or 閉包 | 289 | 1／1 | 289 | 1／1 | 相等 |

snapshot 型別不是函式。插入的 levels 區段下方，既有 NEON NL 測試函式沒有改動。沒有新增的 cfg(test) 函式超過其 AVX2 對應函式。五個具名函式加三筆閉包，解釋完整指標輸出中測試列增加 8 筆。

### 與 stream／reference 共用的算術

D 沒有另建一套濾波遞迴：N 匯入 `third_octave_levels::TolGroupState`（14），而 `third_octave_levels/mod.rs:27–39` 由目標架構的 `simd_kernel` 再匯出它。在 aarch64，這就是 C 的 NEON 狀態。D 在 `third_octave_levels/neon.rs` 只改五個 cfg 屬性；狀態實作、F64x4 與遞迴均未改動。

一般批次路徑每組呼叫一次 `new`，每個輸入樣本恰呼叫一次 `advance`。checked 路徑呼叫相同的 `advance_checked`。stream 使用相同的 `new`（stream/tol_stage.rs:349–367）、`advance`（132–169）與 `advance_checked`（393–430）。兩者都按相同的逐 lane 順序，對輸出值使用 `intensity_to_db`。stream 在 ARM 的 `store4` 轉呼叫 `F64x4::to_array`（third_octave_levels/neon.rs:524–529），正是批次使用的陣列轉換；to_array 把 lane 0–1、接著 lane 2–3 存入四元素陣列（54–65）。批次按 group-major、stream 按 sample-major 排程，對獨立群組採不同交錯方式，但保留每組的樣本序列、初始狀態、逐樣本遞迴與輸出 phase。離線 reference kernel 也使用相同狀態的 advance，並在 `i % DEC_FACTOR == 0` 輸出（536–552）。

新狀態的初值與係數都在相同函式（342–374）建構。C 的 checked 與 unchecked 遞迴在 D 沒有重寫。因此，stream／batch 逐位元相等的靜態前提成立；實際 ARM 逐位元相等仍是 CI／執行期的宣稱，本報告不將它當成已量測結果。

### 安全性、檔案位置、註解與允許的差異

N 新插入的區段有 15 個 unsafe 區塊，位於第 25、28、72、85、101、107、134、144、180、235、256、280、295、320、344 行。每一個都有直接對應的 SAFETY 註解；它們都在外層函式的 `#[target_feature(enable="neon")]` 下，呼叫既有 TolGroupState 方法。這些方法的安全契約是 CPU feature 可用，由外層函式滿足。新增的 unsafe 入口函式 `levels`（381）在 378–379 有 `# Safety`，且只經有守衛的 SIMD 分派呼叫。其他新增函式是安全的 target-feature 函式；驅動沒有新增原始記憶體 intrinsic 或指標算術，也沒有用多餘的 unsafe 包算術 intrinsic。`to_array` 既有的兩次 store 都有合法、已初始化的四個 f64 儲存空間。

分派建立的 out slice 恰有四個 row，每個 n 元素；group 索引為 0..7。checked 索引受 ceil(signal.len()/DEC_FACTOR) 限制；hook 快照沿用與 AVX2 相同的 phase／emission 索引。驅動中的所有索引都是一般受檢查索引，沒有 unchecked load／store。新增安全註記沒有依賴未驗證的指標大小承諾。

N 包含非內聯的產品函式（16／45／60 的 `#[inline(never)]` levels_checked、levels_cold_replay、levels_fast）以及產品入口。因此，它不是已否決的「只有內聯函式的獨立輔助檔」配置。沒有新檔，也沒有 arch_rules 變更。這是該檔能在 ARM 覆蓋率中有紀錄的結構依據；最終 LCOV／CRAP 對應仍須 CI，本機未量測。

`batch_checked/mod.rs:1–2` 現在描述所有階段都支援兩個架構。N:1–7 描述 levels、nonlinear kernel 與 UnitEnv 介面，移除了過時的 scalar-only 說法。

名稱以外的差異都有合理依據：NEON target-feature 簽名；安全 target-feature 輔助呼叫取代 unsafe AVX2 輔助呼叫；F64x4::to_array 取代 _mm256_storeu_pd；UnitEnv 擷取／還原取代 MXCSR 原語；整包 snapshot 傳參及解構；SAFETY／文件新增；NEON panic 標籤。snapshot 打包避免複製 AVX2 的 `allow(clippy::too_many_arguments)`。未發現新演算法、新分支、弱化守衛、計數器位置偏移、算術順序改變或 lint 豁免。

## V5：分派接線與 x86 語義保留

### 基準自動後端呼叫點的完整 grep

`git grep -n 'use_avx2()' 6b4ff5d -- soneflow/src` 找到下列七個自動後端呼叫點，另有函式定義及測試用途。final grep 確認七處都已改用 use_simd。沒有漏掉其他產品自動呼叫點。

| 基準位置 | 受驗位置 | 角色／受驗結果 |
|---|---|---|
| batch_checked/levels.rs:361 | :366 | levels 自動入口 → use_simd |
| batch_checked/nonlinear.rs:248 | :248 | nonlinear 自動入口 → use_simd |
| batch_checked/nonlinear.rs:259 | :259 | validated-core 自動入口 → use_simd |
| nonlinear_decay/mod.rs:49 | :44 | internals／測試的 nl_loudness_with → use_simd 及 cfg 函式別名 |
| stream/mod.rs:137 | :137 | ZwtvStream::new → use_simd |
| stream/reference.rs:17 | :17 | reference 選擇相同 SIMD 家族 → use_simd |
| third_octave_levels/mod.rs:69 | :66 | with_mode 自動入口 → use_simd |

`simd/mod.rs:76–89` 宣告的是 `pub(crate) fn use_simd()`，不是公開 API。互斥的 cfg 分支在 x86_64 回 use_avx2、aarch64 回 use_neon、其他架構回 false。`use_neon` 在 68–69 仍是 `neon_available() && !FORCE_SCALAR.load(Relaxed)`。因此 force-scalar 行為保留。D-final 的 neon_available（33–42）在 aarch64 偵測 NEON，其他架構仍回 false。diff 沒有改動 avx2_available、use_avx2、set_force_scalar、atomic ordering 與 use_neon 本體。

### 單一分支與別名可達性

`levels_with_backend`（levels.rs:304–363）只有一個 SIMD 分支，由 any(x86_64,aarch64) 保護；4–7 的模組 import 將 simd_kernel 對應到 AVX2 或 NEON。不支援的架構明確忽略 use_simd，繼續走 scalar 分派。scalar 分支未修改。CC／ploc 維持 11／58。

`third_octave_levels/mod.rs:22–32` 提供兩個完整 filter 函式的私有 cfg 別名；55–59 的單一分支使用該別名。`nonlinear_decay/mod.rs:23–30` 提供對應的 nl_loudness 別名；43–47 的單一分支使用 use_simd。兩者都有 any(test,internals) 呼叫端。TOL 的 AVX2 公開再匯出由 any(test,internals) 收窄為 internals；預設單元測試改用私有別名，不再需要沒有讀者的公開 import。Internals 匯出仍保留。NL 的 AVX2 公開再匯出保留 any(test,internals)，因為 AVX2 專用單元測試會使用。

五處 TOL NEON 與四處 nonlinear NEON 的 cfg 變更，恰好供應新增的 test／internals 呼叫端。共用的 `tol_levels_shell` 與 scalar `nl_groups_shell` 採用 all(any(x86_64,aarch64),any(test,internals))；x86 上的真值與原式相同。`stream/reference.rs:15–35` 讀一次 use_simd，傳給 TOL reference 與 NlStage::new，保留各階段及 stream／batch 的共同後端選擇。沒有新增警告豁免；各組態實際無警告的證據由主驗收者的 clippy／check 矩陣提供。

### 測試呼叫點與未改動的斷言

stream/containment_tests.rs 的六處替換，只把後端列舉 `[false,use_avx2()]` 改成 `[false,use_simd()]`。ARM 現在會跑 scalar 加 NEON；x86 仍與之前相同。

| 行號 | 測試目的 | 依精確原始碼 diff 確認保留的斷言 |
|---:|---|---|
| 5 | pending_fault_placeholder_covers_all_sample_phases_and_both_apis | 96 個故障位置；不同 chunk 與 legacy／quality API 一致性；故障零占位值；恢復階段轉換；確認同時觀察到 fault 與 recovery |
| 42 | same_transaction_all_observed_reasons_and_stages_are_unioned_once | incident=1、reason 聯集 1\|2\|4、stage 聯集、第一個座標、quality／summary 一致性 |
| 65 | poisoned_held_nl_and_dormant_tw_are_visible_on_flush | 相同的 stage／band／field 及無效值矩陣；一個 frame、零 fallback、incident、first-stage 與健康狀態檢查 |
| 165 | finite_overflow_has_numeric_quality_without_input_sanitation_flag | 相同的有限值溢位輸入、incident／stage／sample 座標、有限輸出、沒有輸入清理旗標、fallback 與 frame 索引斷言 |
| 193 | fault_trace_is_chunk_invariant_and_recovers_without_ack | 六種 chunk 大小的 trace 完全相等、incident 下限、恢復已清除、最後 quality 健康、保留歷史旗標 |
| 208 | sanitized_input_bits_match_explicit_zero_and_never_start_numeric_recovery | 相同的無效輸入位置和值、沒有 incident／quality fault、與明確歸零輸入逐位元比較 |

兩個 AVX2 專用用途正確保留：batch_checked/tests.rs:72–84 在 cfg(x86_64) 加 use_avx2 保護下，直接比較 avx2::nonlinear 的產品／hook 輸出；nonlinear_decay/mod.rs:141–165 在相同架構／feature 守衛下，比較 scalar 與 nl_loudness_avx2。兩者都不應泛化。stream/tests.rs:21、41 已使用 use_avx2() || use_neon()，在支援與其他架構都與 use_simd 等價；因此未改。此 diff 沒有刪斷言、改容差、增加 skip 或新增 feature gate。

### 每個被改的共用檔：x86 判讀

| 檔案 | diff 段落及 x86 行為不變的理由 |
|---|---|
| batch_checked/levels.rs | 檔頭只有註解；AVX2 import 改名為 simd_kernel；擴大的 cfg 在 x86 仍為 true，ignore 分支仍為 false；別名以相同參數呼叫完全相同的 AVX2 levels；自動入口的 use_simd 解析為未改動的 use_avx2；其餘只有 SAFETY 註解。 |
| batch_checked/nonlinear.rs | 恰有兩個呼叫以 x86 等價的 use_simd 取代 use_avx2；沒有 kernel、初始化、驗證或分派變更。 |
| batch_checked/mod.rs | 只有檔頭註解。 |
| batch_checked/test_counters.rs | 三個 cfg 表達式增加 aarch64；x86 上仍都成立；函式本體與 thread-local 計數器寫入不變。 |
| simd/mod.rs | 新的私有分派器在 x86 回原本的 use_avx2。neon_available 的非 ARM 分支仍為 false。AVX2 偵測、force scalar 與 use_* 本體未改；文件反映新增 ARM 能力。 |
| third_octave_levels/mod.rs | 私有別名指向相同 AVX2 函式；擴大的單一分支仍呼叫它；自動 flag 等價。Internals 公開匯出保留；單元測試 import 改私有，避免 unused import。刪 expect 與加 SAFETY 不改變執行。 |
| nonlinear_decay/mod.rs | 經別名呼叫相同 AVX2 函式，經 use_simd 取得相同 use_avx2 決策；移除外層 block 不改控制流程。AVX2 測試的公開匯出保留。其餘只有測試 SAFETY 註解與 expect 移除。 |
| nonlinear_decay/scalar.rs | 布林 cfg 改寫在 x86 有相同真值：any(test,internals)。函式本體不變。 |
| simd_common.rs | 同樣的 cfg 等價關係；本體不變。 |
| stream/mod.rs | 建構函式以不變的 x86 布林值呼叫 with_backend。 |
| stream/reference.rs | 相同的 x86 布林值傳給 TOL 與 NL；算術／控制流程不變。 |
| stream/containment_tests.rs | 只有六個後端清單替換；x86 清單與所有斷言不變。 |
| 三個 NEON 檔 | x86 因架構 cfg 不編譯；兩個底層 kernel 只擴大內部 cfg，batch 檔新增 ARM levels。沒有啟用 x86 原始碼路徑。 |

三個 AVX2 kernel 檔在此範圍沒有 diff。兩個移除的 undocumented-unsafe expects 都是舊有檔案層級豁免。三個新增註解覆蓋既有 unsafe 呼叫：TOL 分支由支援的 simd 守衛保護，NL 分支由 use_simd 保護，AVX2 專用測試由 use_avx2 保護。這些註記符合被呼叫函式的 CPU-feature 契約。靜態語義保留成立；主驗收者另提供數值／測試驗證。不宣稱機器碼不變。

## V8：獨立實測指標

兩次完整 fnmetrics 檢查均回傳 0，沒有產品函式超過 CC 15 或 ploc 80。完整 repository：基準 1429 筆／707 product／722 test；受驗版本 1443／713／730。增加 6 筆 product（5 個具名函式加 1 個閉包），以及 8 筆 test（5 個具名函式加 3 個閉包）。

| 新增產品函式 | 受驗版本行號 | CC | ploc |
|---|---:|---:|---:|
| batch_checked/neon.rs::levels_checked | 18 | 7 | 23 |
| 其 map_err 閉包 | 29 | 1 | 1 |
| batch_checked/neon.rs::levels_cold_replay | 47 | 1 | 12 |
| batch_checked/neon.rs::levels_fast | 62 | 6 | 46 |
| batch_checked/neon.rs::levels | 381 | 4 | 36 |
| simd/mod.rs::use_simd | 76 | 1 | 14 |

新增產品函式最大值為 **CC 7／ploc 46**。AVX2 levels 入口為 CC5／ploc33，NEON 為 CC4／ploc36：合格判定閉包位於 capture_unit_env 中，沒有內嵌在入口；功能決策仍相同。

| 指定／受影響函式 | 基準 CC／ploc | 受驗版本 CC／ploc |
|---|---:|---:|
| levels_with_backend | 11／58 | 11／58 |
| nonlinear_with_backend | 10／72 | 10／72 |
| tol_stage::advance_sample_checked | 14／38 | 14／38 |
| third_octave_levels_with_mode_and_backend | 2／13 | 2／13 |
| nl_loudness_with | 2／9 | 2／7 |
| neon_available | 1／3 | 1／10 |

每個變更檔案的實測非測試程式行數與產品函式列數，都與 IMPLEMENTATION-REPORT-D §9.7 完全相符。沒有新檔。變更檔案最大程式行數為 347，低於 550。

| soneflow/src/ 下的檔案 | 非測試行數 前 → 後 | 產品函式列數 前 → 後 |
|---|---:|---:|
| simd/mod.rs | 28 → 50 | 5 → 6 |
| zwtv/batch_checked/levels.rs | 98 → 100 | 10 → 10 |
| zwtv/batch_checked/mod.rs | 15 → 15 | 0 → 0 |
| zwtv/batch_checked/neon.rs | 149 → 249 | 15 → 20 |
| zwtv/batch_checked/nonlinear.rs | 213 → 213 | 21 → 21 |
| zwtv/batch_checked/test_counters.rs | 266 → 266 | 0 → 0 |
| zwtv/nonlinear_decay/mod.rs | 48 → 43 | 3 → 3 |
| zwtv/nonlinear_decay/neon.rs | 244 → 244 | 22 → 22 |
| zwtv/nonlinear_decay/scalar.rs | 197 → 197 | 18 → 18 |
| zwtv/simd_common.rs | 32 → 32 | 4 → 4 |
| zwtv/stream/containment_tests.rs | 24 → 24 | 0 → 0 |
| zwtv/stream/mod.rs | 289 → 289 | 23 → 23 |
| zwtv/stream/reference.rs | 36 → 36 | 4 → 4 |
| zwtv/third_octave_levels/mod.rs | 59 → 55 | 3 → 3 |
| zwtv/third_octave_levels/neon.rs | 347 → 347 | 35 → 35 |

詞法 code-lines 輔助函式不是依模組脈絡分類的工具：例如 test_counters 與 containment 檔仍可能顯示部分程式行數，而 fnmetrics 正確把它們全部函式列標為 test。指定方法與實作回報採用相同定義；這不是函式數互相矛盾的發現。

## 發現與限制

- **C-S1 — 僅回報更正：** IMPLEMENTATION-REPORT-D §3.1 說新增 BatchTolNeonSnapshot 沒有 AVX2 對應型別（AVX2 用八個參數）。`batch_checked/avx2.rs:111–117` 已定義 BatchTolAvx2Snapshot，欄位同樣有四個。真正差異是 AVX2 在呼叫 levels_checked_from_snapshot 時把快照展開成八個參數，NEON 則整包傳入／解構。不影響程式行為與驗收結果。建議將該格更正為：`BatchTolAvx2Snapshot（avx2.rs:111–117）；checked 回放目前將其欄位展開成八個參數`。
- **P-S1 — 交辦已列的既有停車場項目：** arch_rules.toml:139–144 宣稱產品檔案中的 cfg(test) 函式會計入 cc_max=17，但 arch_check.py:292–293 在 307–308 的 cc_max 檢查前就跳過 TestClassifier.is_test。兩個對應函式在 fnmetrics 下都量到 CC18；本輪驗收標準是兩者相等，因此此不一致不是 D 阻擋項。沒有修改工具／規則，也沒有擴大矩陣。
- 沒有發現新的 V4／V5／V8 阻擋項。本靜態審查不提供實際 ARM 執行、合併覆蓋率、CRAP 值或效能結果。既有文件不能當成執行期證據。
