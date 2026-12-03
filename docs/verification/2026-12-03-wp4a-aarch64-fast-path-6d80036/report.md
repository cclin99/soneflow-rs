# WP4a 獨立驗收 — FAIL

2026-12-03（Asia/Taipei）。獨立驗收者：GPT-6 Astra。受驗快照 `6d80036dd8ae852b17406bb1c95a436f898abb81`；基準 `48782cd22088a92f9211130e4a7af35ec24a9fe4`。主線固定為 BRIEF 的 V1–V4／U，未變更門檻、測試或產品碼，未推送、未觸發 CI。

| 條件 | 判定 | 理由 |
|---|---|---|
| V1 ARM 快路徑與輸出 | FAIL | B1：預設環境串流缺少「同一測試內 bits 對照＋快路徑計數」的指定證據。未觀察到數值錯誤。 |
| V2 x86 不變 | FAIL | B2：單執行緒批次 AVX2 的配對上界 1.480570 ms 超過 0.897453 ms；其餘三組 PASS。正確性／API 檢查通過。 |
| V3 ARM 變快 | PASS | 兩平台兩組上界皆小於 0；T = 190.741057 ms。 |
| V4 閘門與文件 | PASS | 本機指定閘門、CI 七類架構閘門與 contracts 111/111 通過；更正項如下。 |
| U | 待使用者執行 | 不算失敗，沒有執行或處理受限制材料。 |

## 阻擋項（2）

**B1 — 指定驗收測試證據缺口。** `soneflow/src/zwtv/stream/tests.rs:73` 的 T2/order3 在正常輸入斷言 spec_blocks=3、swaps=3、cold_replays=0、env_fallbacks=0，並核對內部係數／狀態，但沒有 checked 參考輸出的逐位元比較。`stream/env_tests.rs:117` 的 T4 比較 default 參考與 DN fallback 的 frames（包含 `to_bits`），卻只斷言 DN 端的計數，未斷言 reference 走 fast。把兩個測試合看可支持目前實作，不能滿足 BRIEF §3.1.3 要求「同一個測試」同時證明兩件事。第 6 格 FZ=1 的 T3 完整，第 6 格預設 FZ=0 部分缺證，所以 V1 不成立。這不是宣稱輸出錯誤，也未修改測試補洞。

**B2 — 固定 x86 效能門檻未過。** `zwtv_10s_t1/avx2/480000` 的 old/new 平均分別 89.745305／90.547931 ms；dbar=0.802626 ms，s_d=2.185551 ms，SE=0.399025 ms，1.699 SE=0.677944 ms，上界=1.480570 ms，1% 界線=0.897453 ms。上界超線且噪音項不大於界線，按預註冊先後判 FAIL，不能改列無法判斷。30 輪全留，不剔除、不重測、不調門檻、不追查原因或改碼。

## 更正項、停車場與限制

- C1：四個 FFI job 成功，但 `header up-to-date` 僅 ubuntu-latest 實跑成功，另外三個平台是條件式 skipped。標頭受版控檔與基準零差異，V2 的標頭不變契約有證據；不能寫成四平台都重新產生標頭。
- C2：README 兩語仍稱 ARM 速度尚未量測，與本次交付已有量測的時點不一致；保留歷史 0.3.0 實測表正確。共享 `batch_checked/nonlinear.rs:121`、`temporal.rs:114` 仍只講 MXCSR；`numeric_guard` 的 `is_nonnegative_bounded` 說明也有 x86 專用用詞。這些是措辭更正。
- C3：T5（`stream/env_tests.rs:137`）只斷言非 RN 路徑與環境還原，沒有「與預設 RN 輸出相同」斷言。BRIEF 明確豁除的是 T10；第 8 格不能無條件標成整格逐位元通過。非 RN 運算本來可改變捨入結果，T10 的裁定合理，T5 現狀對 V1 的「fallback 仍算出結果」有證據；這個文字／證據差異列更正，不發明非 RN 必須等於 RN 的產品契約。
- 停車場：真實 FEAT_AFP 硬體、逐一刪除遮罩位元／各 replay 呼叫點的突變，以及進一步效能歸因；未擴大本輪主線，也未修產品碼。
- ARM 只能依提供的原始 CI／artifact；本機反組譯是交叉建置 rlib，不是 runner 執行 binary。ARM artifact 原始檔數齊全；CSV 宣告交替順序且 workflow 明確如此，但解壓後 mtime 已被重設、未附該量測 run 的完整 workflow log，無法獨立從時序證明每一輪實際先後。這項限制不冒稱為已驗證。
- 本機量測前沒有 cargo/rustc/rustdoc/clippy/bench 工作，既有 Claude/Codex 程序仍存在；短時 CPU 檢查接近閒置，主代理確認停止工作。無法證明全部既有代理整小時完全無活動，也不能保證使用者未使用機器。未因此取消或選擇性剔除輪次。
- 本機 Rust 1.99.1／LLVM 23.1.1，ARM runner Rust 1.100.1／LLVM 23.1.5。各平台只做同機同工具鏈 old/new 比較，不跨平台比較 hash 或速度。

## 來源與資格判定

獨立 clone 無 remote，受驗前後 clean，`data/`、`private/` 不存在；快照、建置、暫存均在驗收根內，cargo offline。輸入 BRIEF／prereg／plan 的原始 SHA-256 見 `source-review/input-hashes.json`；30 檔範圍、限定路徑 diff 與零差異命令均保留。輸入實作報告只拿來比對宣稱，不作結果證據。

獨立由位元 {22,23,8,9,10,11,12,15,25,1,0,2} 相加得到 `0x02C09F07`；FZ24、FZ16第19位、AHP26均不在內。`unit_qualified` ARM 只讀 FPCR；`capture_unit_env` 讀 FPCR＋FPSR，合格才回 Some；`read_unit_env` 讀兩者但不再判資格；`restore_unit_env` 先 FPSR 再 FPCR。內聯 asm 寫入沒有 `nomem`／`preserves_flags`，冷回放不內聯。unsafe 前提是恢復先前可用的執行緒環境，開 traps 的狀態須由呼叫者承擔；讀取本身沒有修改環境。T1 每一位的純整數真值表覆蓋遮罩含與不含位元，非真實 AFP 硬體證據。

產品呼叫點完整清單見 `commands/call-sites.log`，人工核對如下（路徑均在 `soneflow/src`）：

| 呼叫點 | 動作與執行單位 |
|---|---|
| `zwtv/stream/mod.rs:305` push_impl | 在 DenormalGuard 內且 creation RN 時擷取一次；None 全 checked，Some 進共用 speculative 控制器。 |
| `zwtv/stream/fast.rs:45` push_speculative | 後續 block 重新讀環境供回放，不重新判資格。 |
| `zwtv/stream/fast.rs:207` push_cold_replay_with_env_restore | 先還原再 checked；測試記錄點夾在兩者間。 |
| `zwtv/batch_checked/levels.rs:328` levels_with_backend 的 scalar band closure | 每個 worker band 擷取一次，決定 fast 或 checked。 |
| `zwtv/batch_checked/levels.rs:41` levels_scalar_cold_replay | 先還原再 checked；152、175、218 行其他命中是 cfg(test) 路徑。 |
| `zwtv/batch_checked/nonlinear.rs:122` nl_band | 每個 worker band 只判一次資格；152 行先判 caller 再形成係數。 |
| `zwtv/batch_checked/temporal.rs:115` temporal_with_backend | 每個 temporal 單位先判資格再係數／狀態運算。 |
| `zwtv/slopes.rs:38` slopes_into_d0 fold closure | 每個 frame 工作單位判一次。 |
| `zwtv/batch_checked/avx2.rs:592` | x86 專用；原本 MXCSR 判定只改共用名稱。 |
| `batch_checked/shared.rs` | re-export；不是額外執行的判定。 |

x86 的 A 重構以條件編譯分支、搬檔前後 diff、UnitEnv 型別別名與實際控制流程逐項核對：只改名稱／cfg／搬動；fast 的 `unwrap_or(0)` 改成 `unwrap_or(previous)` 在 x86 不可達（read 永遠 Some）。C 的產品分支只改 aarch64；純 FPCR predicate 在 x86 僅 cfg(test)。兩個 AVX2 kernel 零差異；batch AVX2 僅 import 與 call 兩行改名，完整 diff 見 `avx2-rules.diff`。

既有 x86 lib 名稱兩種 feature 都 143 ⊆ 151，零刪除／改名。19 個受影響既有測試的 assert 巨集數不減，另人工比較斷言運算式與期望值，避免只數量相同卻放寬。FpEnv 的 x86 常數 DEFAULT=0x1f80、FLUSH=0x9fc0、unqualified=0x9f80/0x1fc0、RD/RU/RZ=0x3f80/0x5f80/0x7f80、trap=0x1b80，以及 invalid/underflow 位元均與舊值相同；helper 自身測試亦通過。

## 測試、CI 與回放

候選 CI `46989091493` 的 17 job 全 success；兩台 ARM 的 lib 各 138/138，x86 各 151/151。末尾列出每個 T 名稱與實際 ok 的 log 行、各整合測試實際數量。macOS T6 不會 early-return，trap_enabled 必須成功；T10 的 trap 分支也實際走到。Linux T6 驗證 trap-enable 寫入不生效，未把它冒充真實 enabled-trap 執行。

Linux ARM test 與 coverage-aarch64 均為 `hash gate: asserted ["scalar", "scalar mosqito_tail"]`；Linux x86 test 與 arch、這台 Windows 均 asserted scalar／scalar mosqito_tail／avx2／avx2 mosqito_tail。Python 兩 Linux job 各有兩個指定 PASSED，且 stdout 明寫 `asserted on ('linux', 'aarch64')` 或 x86_64，見 `python-assertions.json`，不是 dump-only。hash_gate.rs 與 test_smoke.py 的凍結值相對基準零差異。Windows CI 與 macOS 的 dump 不作凍結證據。

A 點 `46925639287` 17 job success，兩 ARM lib 118 通過，Linux 雜湊確為 asserted。B 點 `46979582409` 兩 ARM 各 125 passed／12 failed，都是已登記的名稱與檔行斷言失敗，不是編譯失敗；預期綠的 ac2、ac3、batch order5、T4、T5、平台 T6、環境 helper 都綠。T1 在 x86 也紅，符合表列四平台紅的優先裁定，不能寫 B x86 全綠。附表逐列列 B 失敗位置。

T3/T11 用同有限輸入的 DN checked twin，FZ 與捨入條件相同，DN 僅改 NaN 結果而此輸入不產生 NaN，這種參考隔離合理；T10 同一測試核對 default fast 計數與 DN／trap checked 計數及各階段 bits，補足 batch 預設環境證據。T2 缺口見 B1。T7 在 restore 後、checked 前記錄，與已知 entry.status 比較；T7b 的後續區塊保留 caller bits＋先前正常區塊的 inexact、無此次投機 overflow，且 2 spec／1 replay 斷言，能抓到 read_unit_env=None。

本機指定測試所有實際執行皆成功；兩個忽略項為 py_contract_dump 與 stream_contract 各 1，沒有把 ignored 當通過。所有測試完整 counts、exit、tail 在附表與 commands。hash REQUIRE_AVX2=1、HASH_GATE_DUMP_ONLY 未設。contracts 本機只用本輪允許的 Rust 清單，64/111，exit 1；缺 FFI／pytest／ARM-only，不等同產品失敗，也不冒稱重現實作者的 85/111。正式 CI 是 111/111。semver CI 對既有最近 v0.3.0 tag 顯示 no semver update required，不是宣稱獨立對 48782cd 重跑 semver。

## 預註冊 12 格

| # | 判定／證據性質 | 證據 |
|---|---|---|
| 1 | PASS，斷言 | 本機 hash-gate exit 0，四組 asserted。 |
| 2 | PASS，斷言 | A 與候選 Linux x86 test／arch 原始 log。 |
| 3 | PASS，斷言 | A 與候選 ARM test／coverage，兩組 asserted，凍結值零差異。 |
| 4 | 無法判斷（設計為只印出，不算失敗） | Windows CI／macOS dump 不作斷言證據。 |
| 5 | PASS，斷言 | 兩 Linux Python 指定 PASSED＋asserted stdout。 |
| 6 | FAIL，指定斷言證據不完整 | T3 FZ=1 通過；預設 FZ=0 同測試計數＋bits 缺口 B1。 |
| 7 | PASS，斷言 | T9 計數／UFC；T10 預設、T11 FZ=1 同測試四階段 bits＋計數。 |
| 8 | 無法判斷其字面全部 bits 宣稱；fallback PASS | T4/T6 DN／trap 有 bits；T5 無非 RN bits；T10 的非 RN 例外合理，見 C3。 |
| 9 | PASS，斷言 | stream_contract、fp_environment、T3/T7/T7b/T9 的 env/UFC。 |
| 10 | PASS，斷言 | CI 兩串允許清單與 ffi／py 實跑；不採禁止資料測試為證據。 |
| 11 | PASS，集合＋斷言審查 | 本機兩 feature 143 ⊆ 151，加 source 人工期望值核對。 |
| 12 | 待使用者執行 | U，不執行、不評其結果。 |

## 效能與指令順序

x86 依登記量一次 30 輪，奇數 old→new，偶數 new→old，60 次程序 exit 0，240 份原始 estimates；批次開始／結束見 `performance/x86/method.md`。公式完全照登記：各輪 median.point_estimate，d=new-old，樣本 SD 分母29，SE=s_d/√30，upper=dbar+1.699SE。四組完整分布與門檻列後表；B2 不過。

ARM 直接從兩批、四個 artifact 各 120 份 `new/estimates.json` 重算，不用 CSV/summary 當輸入；之後才比對，CSV 值相同、summary 最大浮點差約 6e-8 ns。候選 macOS M1 Virtual（3 CPU、7 GiB、15.8.2）和 Ubuntu Neoverse-N2（4 CPU）兩組皆 PASS。T=190.741057 ms，比 310 ms 少 119.258943 ms；WP3 是否排到 WP4b 之前交使用者決定，不自行改計畫。舊候選批次也全 PASS，但完全不進本輪判定。

workflow old/new 各自 archive、分開建置一次、相同預設 feature／locked／RAYON=1；輪間直接執行且不重編譯，輸入透過 env 並驗證後使用。交替能降低順序偏差，不能消除 runner 負載／熱狀態／虛擬化差異；固定 old-first 奇數設計沒有隨機化。時序證據限制見前節。

反組譯四件事均在本機 release rlib 觀察符合：兩 replay 先 msr FPSR 再 FPCR 才 checked；push_impl 先 mrs 再 fast call；normal guard restore 後只有 epilogue loads／ret；nonlinear／temporal／slopes 在環境敏感算術前讀 FPCR。完整符號、位址與控制流程解讀見 `disassembly/review.md`，只交指令摘錄，不交完整 dump。

## 變異與閘門

兩平台 run1 各 9 caught／1 missed／2 unviable／0 timeout，run2 各 10 caught／0 missed／2 unviable／0 timeout。逐一清單見 `mutants/results.json`，八個 unviable 編譯診斷均 E0277 UnitEnv 未實作 Default，成立。read_unit_env=None 的第一次 missed 是後續區塊 replay 的內部 sticky flags 證據缺口；不改目前算術輸出（演算法不讀旗標）且 outer guard 仍還原公共環境，不能因此稱為等價突變。E 的 T7b 在第二批把它抓到。

判定式恆 true／false、&→|/^、==→!=、restore→() 都 caught。沒有實際生成「刪遮罩某一位」突變，不能把運算子突變冒稱逐位元刪除。把整個 restore 變空能測恢復機制，不能獨立證明每一個 callsite 刪除都會被抓；本輪搭配呼叫點審查、T7/T7b、batch UFC 與反組譯支持實作，留下精細突變範圍限制，不擴大主線。

本機 fmt、全新目錄四組 clippy（x86／交叉 ARM × default/internals）、兩組 rustdoc -D warnings、API 266 lines、arch --skip-crap、module_graph、fnmetrics、doc_pairs、docs 路徑檢查均 exit 0。cross clippy 不是 ARM 執行。最大 zwtv 產品 code_lines=427≤550；push_block ploc=75、CC7，levels_with_backend ploc=58、CC11。arch_rules 只改 fast 檔名註解，沒有放寬；新增 diff 中 allow(too_many_arguments) 是搬動既有屬性，無新增豁免，舊 expect 反而刪掉。

CI arch 下載 lcov-aarch64 並與 x86 合併，cycles/layers/unruled/unsupported/crap/size/forbid 全 PASS。13 個 allowed unmatched 逐項全為 test-only（清單見 ci-executed-tests architecture-detail），numeric_guard.rs、stream/fast.rs、batch_checked/levels.rs 均不在其中。最高 CRAP：20.0 product_model、13.0 run_unit、12.0 TolKernel::advance_sample_checked、11.2 FrameEmitter::emit。四平台 fmt/clippy/doc 步驟 success。README／ROADMAP 中英現行 fast-path 敘述已更新且對等；README 兩語 0.3.0 整節與 CHANGELOG 0.3.0 以下的 git blob 零差異，SHA 證據見 historical-doc-sections.json。

## 待使用者執行（U）

在使用者自己具備合法材料的完整受驗快照上執行；以下只是交辦指令，本輪沒有執行，也沒有讀取資料或輸出。前三條在 crate `soneflow/`，後兩條在 repo 根目錄。

```text
cargo test --locked --offline --test annexb
cargo test --locked --offline --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
cargo test --locked --offline --test annexb_validator -- csv_
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

## 交付完整性

交付為文字、JSON、CSV、diff、Python 腳本與指令摘錄；無 binary、ZIP、完整 Criterion 目錄或 inputs 副本。原始 estimates 保留位元，原始輸入／archive／binary hash 的意義不變；MANIFEST 對去識別化後交付逐檔計算（排除自身）。`.gitattributes` 為 `* -text`。去識別化兩階段與人工覆核結果見 `delivery-audit.md`；指令環境與失敗的輔助讀取亦在 commands 審計說明，不掩飾本機 contracts exit 1。

## Evidence tables / 證據表

All performance values below are ms; all means use 30 per-round Criterion medians. / 以下效能值均為 ms，平均值取自 30 輪各輪 Criterion 中位數。

### x86 — independent 30 rounds / 獨立 30 輪

| Group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 181.577073 | 1.757144 | 181.359246 | 177.639900 | 186.512763 | 181.582522 | 2.387349 | 181.281724 | 175.837322 | 187.924342 |
| zwtv_10s_t1/avx2/480000 | 89.745305 | 1.080269 | 89.881365 | 87.334262 | 93.028269 | 90.547931 | 2.102155 | 90.181689 | 85.860515 | 96.135817 |
| stream_push_10s_480chunk/scalar | 173.300366 | 2.582251 | 172.702131 | 171.499028 | 186.559781 | 173.590873 | 1.527113 | 173.154955 | 171.465685 | 177.806010 |
| stream_push_10s_480chunk/avx2 | 73.787016 | 0.469576 | 73.726482 | 73.229025 | 75.562915 | 74.044461 | 0.581583 | 73.843325 | 73.427150 | 76.142867 |

| Group | dbar | s_d | SE | 1.699 SE | upper | old mean 1% | Result |
|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 0.005450 | 2.564844 | 0.468274 | 0.795598 | 0.801048 | 1.815771 | PASS |
| zwtv_10s_t1/avx2/480000 | 0.802626 | 2.185551 | 0.399025 | 0.677944 | 1.480570 | 0.897453 | FAIL |
| stream_push_10s_480chunk/scalar | 0.290507 | 2.773298 | 0.506333 | 0.860259 | 1.150767 | 1.733004 | PASS |
| stream_push_10s_480chunk/avx2 | 0.257445 | 0.641637 | 0.117146 | 0.199032 | 0.456477 | 0.737870 | PASS |

### ARM — independent raw-estimate recomputation / 原始 estimates 獨立重算

### batch2-6d80036 — decision batch / 判定批次

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | 418.997822 | 49.001917 | 398.039651 | 363.921552 | 548.143198 | 190.741057 | 23.076311 | 181.915072 | 165.808967 | 243.527049 |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | 306.035135 | 35.308026 | 293.570226 | 272.595854 | 397.409875 | 213.180465 | 16.779659 | 209.859059 | 191.822779 | 257.221299 |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | 382.420147 | 1.263720 | 382.337841 | 380.423386 | 384.763587 | 205.449972 | 0.061782 | 205.445706 | 205.332072 | 205.576320 |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | 298.286417 | 1.820067 | 298.350352 | 295.121261 | 302.728422 | 203.603167 | 0.293659 | 203.635658 | 202.768310 | 204.062163 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | -228.256765 | 39.165234 | 7.150561 | -216.107962 | PASS |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | -92.854670 | 28.189222 | 5.146624 | -84.110555 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | -176.970175 | 1.288538 | 0.235254 | -176.570479 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | -94.683250 | 1.895746 | 0.346114 | -94.095202 | PASS |

### batch1-6ad23c9 — excluded from decision / 不進判定

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | 394.050899 | 50.596158 | 382.767922 | 344.563094 | 558.298698 | 185.330230 | 21.898332 | 178.167441 | 162.960110 | 235.425308 |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | 294.619874 | 38.874187 | 284.223156 | 259.518757 | 431.170687 | 206.981822 | 16.106946 | 203.673773 | 186.719047 | 242.485201 |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | 383.304703 | 1.740101 | 383.076848 | 380.387173 | 386.765745 | 205.497628 | 0.116739 | 205.472724 | 205.320122 | 205.880552 |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | 298.760001 | 1.959118 | 298.541061 | 296.222922 | 304.915237 | 203.907156 | 0.312975 | 203.969412 | 203.077142 | 204.563597 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | -208.720669 | 40.341183 | 7.365259 | -196.207094 | PASS |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | -87.638052 | 31.543400 | 5.759011 | -77.853493 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | -177.807074 | 1.736467 | 0.317034 | -177.268433 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | -94.852845 | 1.945693 | 0.355233 | -94.249304 | PASS |

### Candidate CI jobs / 候選 CI 工作

| Job | Result |
|---|---|
| tools | success |
| coverage-aarch64 | success |
| py (windows-latest) | success |
| test (windows-latest) | success |
| ffi (ubuntu-latest) | success |
| ffi (ubuntu-24.04-arm) | success |
| test (ubuntu-24.04-arm) | success |
| py (macos-15) | success |
| semver | success |
| test (ubuntu-latest) | success |
| py (ubuntu-latest) | success |
| ffi (macos-15) | success |
| test (macos-15) | success |
| ffi (windows-latest) | success |
| py (ubuntu-24.04-arm) | success |
| arch | success |
| contracts | success |

### T1–T11 and T7b: actual candidate execution / 實際執行

Raw log: `inputs/ci/run-46989091493.log`. Platform-specific T6 uses different tests; no zero-test result is accepted.

| ID | Full test name | Linux ARM log line (ok) | macOS log line (ok) |
|---|---|---|---|
| T1 | numeric_guard::tests::fpcr_qualification_predicate_truth_table | 5353 | 9937 |
| T2 | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | 5419 | 10002 |
| T3 | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | 5413 | 9997 |
| T4 | zwtv::stream::env_tests::default_nan_caller_falls_back_with_unchanged_bits | 5411 | 9994 |
| T5 | zwtv::stream::env_tests::directed_rounding_at_call_or_creation_falls_back | 5412 | 9995 |
| T6 | zwtv::stream::env_tests::enabled_trap_falls_back | not compiled on this platform | 9996 |
| T6 | zwtv::stream::env_tests::trap_enable_bit_is_not_writable | 5414 | not compiled on this platform |
| T7 | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | 5410 | 9993 |
| T8 | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | 5423 | 10003 |
| T8 | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | 5421 | 10004 |
| T8 | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | 5422 | 10005 |
| T8 | zwtv::stream::tests::ac2_d1_catches_post_last_emission_tol_fault | 5417 | 10000 |
| T8 | zwtv::stream::tests::ac3_downstream_restart_discards_trailing_nonfinite_before_earlier_frame | 5418 | 10001 |
| T9 | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | 5382 | 9951 |
| T9 | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | 5390 | 9965 |
| T9 | zwtv::batch_checked::tests::order5_batch_hooks_snapshots_due_cd_and_ie_case1 | 5368 | 9964 |
| T9 | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | 5370 | 9952 |
| T10 | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | 5369 | 9950 |
| T11 | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | 5365 | 9945 |
| T7b | zwtv::stream::env_tests::cold_replay_in_a_later_block_starts_from_that_block_entry_flags | 5409 | 9992 |

### B red-stage failures / B 點預期紅燈逐項對照

Raw log: `inputs/ci/run-46979582409.log`; all 24 entries match the preregistered names and assertion locations in report B.

| Platform | Failed test | B source location | Raw log line |
|---|---|---|---|
| test (ubuntu-24.04-arm) | numeric_guard::tests::fpcr_qualification_predicate_truth_table | soneflow/src/numeric_guard.rs:537:9 | 9106 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | soneflow/src/zwtv/batch_checked/tests.rs:232:17 | 9111 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 9118 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | soneflow/src/zwtv/batch_checked/tests.rs:1048:17 | 9125 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | soneflow/src/zwtv/batch_checked/tests.rs:435:17 | 9132 |
| test (ubuntu-24.04-arm) | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 9139 |
| test (ubuntu-24.04-arm) | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | soneflow/src/zwtv/stream/env_tests.rs:233:13 | 9146 |
| test (ubuntu-24.04-arm) | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | soneflow/src/zwtv/stream/env_tests.rs:102:5 | 9153 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | soneflow/src/zwtv/stream/tests.rs:109:9 | 9160 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | soneflow/src/zwtv/stream/tests.rs:325:17 | 9167 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | soneflow/src/zwtv/stream/tests.rs:593:9 | 9172 |
| test (ubuntu-24.04-arm) | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | soneflow/src/zwtv/stream/tests.rs:754:9 | 9179 |
| test (macos-15) | numeric_guard::tests::fpcr_qualification_predicate_truth_table | soneflow/src/numeric_guard.rs:537:9 | 2266 |
| test (macos-15) | zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 2271 |
| test (macos-15) | zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence | soneflow/src/zwtv/batch_checked/tests.rs:232:17 | 2278 |
| test (macos-15) | zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore | soneflow/src/zwtv/batch_checked/tests.rs:435:17 | 2285 |
| test (macos-15) | zwtv::batch_checked::tests::order6_batch_d0_nl_slopes_tw_dispatch_and_seed_entry | soneflow/src/zwtv/batch_checked/tests.rs:1048:17 | 2292 |
| test (macos-15) | zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit | soneflow/src/zwtv/batch_checked/env_tests.rs:143:9 | 2300 |
| test (macos-15) | zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags | soneflow/src/zwtv/stream/env_tests.rs:233:13 | 2307 |
| test (macos-15) | zwtv::stream::env_tests::flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly | soneflow/src/zwtv/stream/env_tests.rs:102:5 | 2314 |
| test (macos-15) | zwtv::stream::tests::order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch | soneflow/src/zwtv/stream/tests.rs:109:9 | 2321 |
| test (macos-15) | zwtv::stream::tests::order4_downstream_restart_flush_and_due_ab | soneflow/src/zwtv/stream/tests.rs:325:17 | 2328 |
| test (macos-15) | zwtv::stream::tests::order5_stream_hooks_and_due_rule_c | soneflow/src/zwtv/stream/tests.rs:593:9 | 2333 |
| test (macos-15) | zwtv::stream::tests::order6_stream_d0_dispatch_due_flush_and_levels_dedup | soneflow/src/zwtv/stream/tests.rs:754:9 | 2340 |

### Local commands / 本機測試

Each command JSON has its exit code and last 25 lines; matching .log retains the complete output.

| Command record | Results (passed/failed/ignored, filtered retained in logs) |
|---|---|
| environment |  |
| lib-default | ok. 151 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.49s |
| lib-internals | ok. 151 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 8.76s |
| doc-default | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 98.28s |
| doc-internals | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 33.53s |
| hash-gate | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.33s |
| integration-default | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.01s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.13s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s; ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.43s; ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 25.84s; ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.20s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.49s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.19s |
| integration-internals | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.84s; ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.50s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.28s; ok. 10 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 4.08s; ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s; ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.03s |
| example-cli | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.07s |
| new-list-default |  |
| new-list-internals |  |

### ARM data-free integrations / ARM 不讀資料整合測試

| Job | Binary | Actual result | Raw log line |
|---|---|---|---|
| test (ubuntu-24.04-arm) | tests/hash_gate.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s | 5573 |
| test (ubuntu-24.04-arm) | tests/api_errors.rs | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s | 5613 |
| test (ubuntu-24.04-arm) | tests/fp_environment.rs | ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.82s | 5623 |
| test (ubuntu-24.04-arm) | tests/l4_batch_fault.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.03s | 5632 |
| test (ubuntu-24.04-arm) | tests/nl_zero_init.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.03s | 5644 |
| test (ubuntu-24.04-arm) | tests/output_grid.rs | ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.30s | 5657 |
| test (ubuntu-24.04-arm) | tests/py_contract_dump.rs | ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5665 |
| test (ubuntu-24.04-arm) | tests/simd_dispatch.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5672 |
| test (ubuntu-24.04-arm) | tests/stream_alloc.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.27s | 5679 |
| test (ubuntu-24.04-arm) | tests/stream_fault_rt.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.50s | 5686 |
| test (ubuntu-24.04-arm) | tests/stream_no_rayon.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.26s | 5693 |
| test (ubuntu-24.04-arm) | tests/core_characterization.rs | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s | 5743 |
| test (ubuntu-24.04-arm) | tests/determinism.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 4.68s | 5750 |
| test (ubuntu-24.04-arm) | tests/low_freq_correction.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.68s | 5762 |
| test (ubuntu-24.04-arm) | tests/main_loudness_rounding.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5769 |
| test (ubuntu-24.04-arm) | tests/simd_parity.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.12s | 5776 |
| test (ubuntu-24.04-arm) | tests/stream_contract.rs | ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 3.65s | 5792 |
| test (ubuntu-24.04-arm) | tests/stream_scalar.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.55s | 5799 |
| test (ubuntu-24.04-arm) | tests/zup_eps.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s | 5808 |
| test (ubuntu-24.04-arm) | examples/cli.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 5880 |
| test (macos-15) | tests/hash_gate.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.26s | 10155 |
| test (macos-15) | tests/api_errors.rs | ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s | 10196 |
| test (macos-15) | tests/fp_environment.rs | ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.34s | 10205 |
| test (macos-15) | tests/l4_batch_fault.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s | 10214 |
| test (macos-15) | tests/nl_zero_init.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.18s | 10226 |
| test (macos-15) | tests/output_grid.rs | ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.06s | 10239 |
| test (macos-15) | tests/py_contract_dump.rs | ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10247 |
| test (macos-15) | tests/simd_dispatch.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10254 |
| test (macos-15) | tests/stream_alloc.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.19s | 10262 |
| test (macos-15) | tests/stream_fault_rt.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.32s | 10268 |
| test (macos-15) | tests/stream_no_rayon.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.15s | 10275 |
| test (macos-15) | tests/core_characterization.rs | ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s | 10325 |
| test (macos-15) | tests/determinism.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.75s | 10332 |
| test (macos-15) | tests/low_freq_correction.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.66s | 10344 |
| test (macos-15) | tests/main_loudness_rounding.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10351 |
| test (macos-15) | tests/simd_parity.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s | 10359 |
| test (macos-15) | tests/stream_contract.rs | ok. 9 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 2.53s | 10375 |
| test (macos-15) | tests/stream_scalar.rs | ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.32s | 10381 |
| test (macos-15) | tests/zup_eps.rs | ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s | 10390 |
| test (macos-15) | examples/cli.rs | ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s | 10462 |

### Added x86 lib tests / x86 新增 lib 測試

- `numeric_guard::test_env::x86_words_match_the_former_hand_written_values`
- `numeric_guard::tests::fpcr_qualification_predicate_truth_table`
- `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly`
- `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit`
- `zwtv::stream::env_tests::cold_replay_in_a_later_block_starts_from_that_block_entry_flags`
- `zwtv::stream::env_tests::cold_replay_starts_from_the_block_entry_flags`
- `zwtv::stream::env_tests::directed_rounding_at_call_or_creation_falls_back`
- `zwtv::stream::env_tests::enabled_trap_falls_back`

### Changed-file scope / 變動檔案範圍

```text
 .github/workflows/bench-ab.yml                    | 362 ++++++++++++++++++
 CHANGELOG.md                                      |   6 +
 README.md                                         |   2 +-
 README.zh-TW.md                                   |   2 +-
 docs/ROADMAP.md                                   |  12 +-
 docs/ROADMAP.zh-TW.md                             |  12 +-
 soneflow/src/numeric_guard.rs                     | 173 ++++++++-
 soneflow/src/numeric_guard/test_env.rs            | 444 ++++++++++++++++++++++
 soneflow/src/zwtv/batch_checked/avx2.rs           |   4 +-
 soneflow/src/zwtv/batch_checked/env_tests.rs      | 244 ++++++++++++
 soneflow/src/zwtv/batch_checked/levels.rs         |  85 ++---
 soneflow/src/zwtv/batch_checked/mod.rs            |   2 +
 soneflow/src/zwtv/batch_checked/nonlinear.rs      |   6 +-
 soneflow/src/zwtv/batch_checked/shared.rs         |   7 +-
 soneflow/src/zwtv/batch_checked/temporal.rs       |   4 +-
 soneflow/src/zwtv/batch_checked/test_counters.rs  |  11 -
 soneflow/src/zwtv/batch_checked/tests.rs          | 186 ++++-----
 soneflow/src/zwtv/slopes.rs                       |   3 +-
 soneflow/src/zwtv/stream/emitter.rs               |  10 -
 soneflow/src/zwtv/stream/env_tests.rs             | 298 +++++++++++++++
 soneflow/src/zwtv/stream/{fast_x86.rs => fast.rs} |  42 +-
 soneflow/src/zwtv/stream/mod.rs                   |  47 +--
 soneflow/src/zwtv/stream/nl_stage.rs              |   3 +-
 soneflow/src/zwtv/stream/push_hooks.rs            |  18 -
 soneflow/src/zwtv/stream/stream_hooks.rs          |  15 -
 soneflow/src/zwtv/stream/test_stream_hooks.rs     |  30 +-
 soneflow/src/zwtv/stream/tests.rs                 | 128 +++----
 soneflow/src/zwtv/stream/tol_stage.rs             |  31 +-
 soneflow/src/zwtv/third_octave_levels/scalar.rs   |   8 +-
 tools/arch_rules.toml                             |   2 +-
 30 files changed, 1792 insertions(+), 405 deletions(-)
```
