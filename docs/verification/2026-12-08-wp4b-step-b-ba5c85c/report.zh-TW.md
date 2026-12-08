# WP4b 步驟 B 獨立驗收

**總判定：FAIL；阻擋 1 項（B1）、更正 1 項（C1）。**

受驗快照 `ba5c85c31dbf341070acbde64316fae86f2734d4`；基準 `65b0edd`。日期：2026-12-08（Asia/Taipei）。驗收者：Astra，獨立於實作者。本輪依 ASTRA-BRIEF.md 驗 B 的本機範圍，不代表整包 WP4b／NEON 最終驗收或 ARM 執行結果。

B1 是約定測試維度缺漏，不是已觀察到數值回歸：E1.3 串流測試只驗總響度，未依定案計畫驗比響度。本輪仍完成要求的本機執行、交叉編譯、突變檢查；沒有修補產品碼或放寬斷言。

## 身分與範圍

四份輸入 SHA-256 前綴全部符合：BRIEF-B 85aba0d5、plan-excerpt-B 25a19852、prereg e10452cf、IMPLEMENTATION-REPORT-B e99199ad。完整原始輸入雜湊（含 ASTRA-BRIEF）見 input-sha256.json；它們代表原始輸入，不是去識別化副本。結尾另核對輸入及受驗來源未改。

建立本輪證據前工作樹乾淨；之後只有本輪證據目錄未追蹤。基準到 HEAD 恰為五筆提交（2318b3c、9e84f2a、b877997、fa0c316、ba5c85c），34 個變動檔均在允許範圍。公開 API、Cargo.lock／manifests、C ABI／標頭、Python、bench、bench workflow、README／CHANGELOG、分派模組與 lib/internals 入口未改。三個 AVX2 核心的產品運算／控制邏輯未改；只有授權的 cfg(test) 記錄點／輔助與轉呼叫 scalar 的 ARM 編譯空殼，未打開 NEON 分派。證據見 logs/commits.txt、stat.txt、protected-diff.txt、source-diff.txt。

## V1–V7

| 檢查 | 結果 | 證據與邊界 |
|---|---|---|
| V1 範圍／不可動路徑 | PASS | 固定身分、五筆提交、只含允許改動；不可動 diff 為空且受追蹤來源未改。 |
| V2 x86 本機閘門 | 授權範圍內 PASS | 指定安全測試／建置／工具均通過；ISO 測試排除，歷史 docs 全域掃描交使用者。 |
| V3 ARM 編譯 | PASS | Linux GNU 與 Apple Darwin、兩 feature、all-targets/lib clippy -D warnings；all-targets check；FFI GNU ARM all-targets check。沒有 ARM 執行。 |
| V4 測試完整性／紅綠清單 | FAIL（B1）；紅綠預測子檢查 PASS | 守衛 10、2a 3、2b 9 均與碼相符；24→26 呼叫點逐點歸屬，未找到額外預期紅燈。B1 是缺少串流比響度測試，不是紅燈清單列錯。 |
| V5 搬移／計數器 | PASS | 10 支斷言不變弱且 x86 搬移前後通過；四支正反計數器測試通過；兩個單點突變各使指定 >0 斷言失敗。 |
| V6 安全註記 | PASS | 6 個新增 unsafe fn、28 個區塊均有說明；唯一新豁免為明示允許的 tests/common dead_code。 |
| V7 文件／CI | PASS | 164 個雙語引用一致且名稱存在；REQUIRE_NEON 位置與工具接受／拒絕測試通過。ARM 實際收集與 contracts CI 待後續。 |

## 發現

**B1（阻擋）：缺少 E1.3 串流比響度比較。** inputs/plan-excerpt-B.md 的 E1.3 要求串流／批次 scalar 與 SIMD 的總響度與比響度比較，分列最大絕對差、最大相對差、最差差／容差比。soneflow/tests/simd_parity.rs:390–405 只收集 frame.n，未觀察或斷言比響度向量；:409–425 的 n_specific 僅屬批次。StreamFrame（src/zwtv/stream/frame.rs:42–48）沒有該向量，普通串流呼叫依現有契約也不計算比響度。這不能在未經事前同意下由批次比響度或串流總響度代替（計畫 §0.4）；凍結輸入未載此例外。B 要交付約定測試，故即使所有非突變實測閘門通過，整體仍不能 PASS。

**C1（更正、不阻擋）：workflow「每步／每條 cargo test」的說法不精確。** .github/workflows/wp4b-neon-red.yml:1–4 與 brief 的概括文字，並不逐字符合實際選項。五個執行測試步驟都有 continue-on-error 與 --no-fail-fast；五個 --list 步驟缺 --no-fail-fast，三個 setup action 缺 continue-on-error。--list 不執行預期失敗斷言，而且目標均編譯通過，因此不妨礙本輪所需紅燈收集，列更正而非阻擋。應釐清文字或對齊選項；本輪未修。

沒有新增主線外停車場項。實作者 P1–P4 未另開矩陣重驗、未擅自升格為本輪門檻；先前使用者裁決保持原意。

## B 階段證明項

| 證明項 | B 階段判定 |
|---|---|
| E1.1 | PASS：ARM scalar 容差測試與六訊號跨架構雜湊存在，門檻／常數符合交辦；Windows 只印雜湊，Linux 常數待 CI。 |
| E1.2 | PASS：ARM nonlinear 保留 Zero／MosqitoTail 與 1e-12／1e-14。 |
| E1.3 | FAIL（B1）：bursts／onset 與 1e-10／1e-12 存在；批次總／比響度、串流總響度本機通過；串流比響度缺漏。 |
| E1.4 | B 測試交付 PASS：ARM 分派關閉對應預期紅燈；x86／強制 scalar 斷言通過。 |
| E1.5 | PASS：批次／串流自動後端正計數與明確 false 的零計數通過，突變驗出敏感度。 |
| E1.6 | B 設定 PASS：硬體與分派守衛區別、ARM 環境、工具正反例、收集命令俱在；ARM 收集待實機。 |
| E1.7 | B 測試交付 PASS：ARM predicate true 空殼對應 R1／R2，TwState 前置故障測試在 ARM 可達。 |
| E1.8 | B 測試交付 PASS：TOL／NL lane 隔離及兄弟 lane 位元斷言保留並要求 SIMD 計數，對應 R7。 |
| E1.9 | B 測試交付 PASS：26 個呼叫點、FZ／DN／cold replay、浮點環境與分架構對齊已判讀。 |
| E1.10 | B 測試交付 PASS：尖銳度 scalar／NEON 分支保留位元斷言，對應 G8／G10。 |
| E1.13 | PASS：10 支搬移後斷言不變弱且前後通過；B 故意只在 x86 編譯。 |
| E4.4 | 僅 B 空殼 PASS：NEON 未凍結常數與局部只印機制存在，既有 scalar 常數及 dump_only 不變。E 才凍結 NEON；B 的守衛先阻止 ARM scalar 斷言，為實作者既有 P1。 |
| E4.5 | 本機文件改寫／引用一致 PASS；完整 contracts CI 依 brief 延到 D。 |
| E4.6／E4.9 | 本機架構／度量／安全 PASS；CRAP 依 B 交辦明確略過。 |

其餘 E 項依反向索引屬 A、C–F 或整包最終驗證；本輪沒有把它們豁免、替代或宣稱完成。沒有 ARM 執行、效能、NEON mutation／coverage、發版 semver、封裝或完整 CI 驗收結論。

## 重現、偏離與交付完整性

commands.jsonl 記錄驗證 argv、工作目錄、額外環境、開始時間、退出碼及日誌。共通環境為 CARGO_NET_OFFLINE=true，TMP/TEMP 指向本輪 tmp；對應主機測試設 REQUIRE_AVX2=1、HASH_GATE_DUMP_ONLY=0。scripts/ 保留驗收腳本，重現需設定 WP4B_ACC_ROOT 並使用新授權目錄。第一批共用 target 的 secondary 證據因 HEAD 清單出現 baseline binary 而作廢；原日誌與失敗集合分析保留在 rejected-shared-cache IDs，替代命令對照見 cache-evidence-rejection.json。最終採用的 baseline、HEAD 清單／差值、batch 突變與 stream 突變各用獨立 target（共四個）。主 V2/V3 矩陣在 baseline 建置之前完成，不受影響。

一個初始冷建置曾中止（4294967295）；改成即時檔案日誌及明確 offline／temp 環境後重啟，後續成功結果取代中止項。doctest 的 >60 秒提示期間仍有子進程完成，既非編譯警告也不是效能量測。arch_check --skip-crap 的 CRAP SKIPPED 是交辦範圍；工具 unittest 的故意負向 fixture 會印錯誤／skip 字樣，但整體測試套件通過。py_contract_dump 的普通 CI 清單仍有預期 ignored 的 dump-only 測試；stream_contract::silence_throughput_within_20pct_of_sine 也依 CI 保持 ignored，效能不在 B 範圍，沒有執行。兩組整合分別 37／48 passed，各 1 ignored；ignored 未計入通過。

沒有執行任何 ISO/data 讀取、annexb_validator（含 --list／--skip）、parity_mosqito、golden generator／setup 或 private checker。為避免處理歷史 ISO 證據，docs 全域路徑掃描交使用者；本輪檢查兩份變更契約及全部新交付。user-only.md 列出所有排除／延後命令與邊界。

去識別化執行、strict 檢查、格式／手動路徑檢視及變動稽核見 redaction-audit.json 與日誌。交付全部為 UTF-8 文字，沒有 binary／ZIP。integrity.json 對最終去識別化檔案逐檔 SHA-256，並另外涵蓋去識別化後的 delivery/ASTRA-DONE.md；排除清單本身以避免遞迴 hash。原始輸入／來源雜湊保留原意。使用者專用 ISO 材料檢查仍待本人執行。

## Measured local evidence / 本輪本機實測

| Gate / 閘門 | Result / 結果 |
|---|---|
| lib, default / internals | 190 / 190 passed each |
| doctest, default / internals | 29 / 29 passed each |
| integration default / internals | 37 / 48 passed; one ignored in each |
| FFI test-panic | 29 passed |
| tools unittest discover | 334 passed |
| relocated kernels on baseline | 10 passed |
| host hash gate | Both exact asserted lines match baseline; exit 0 |
| two counter mutations | Each exit 101 at the intended > 0 assertion; source restored |

| Test inventory / 測試集合 | Baseline | HEAD | Missing after declared renames / 改名後缺漏 |
|---|---:|---:|---:|
| lib-0 | 186 | 190 | 0 |
| lib-1 | 186 | 190 | 0 |
| plain | 37 | 38 | 0 |
| internals | 45 | 49 | 0 |
| hash | 1 | 1 | 0 |

E1.3 host metrics / 本機差值（only emitted observables; no stream-specific row exists / 僅既有觀察量，串流比響度沒有結果）：

```text
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
```

The stream mutation leaves its now-unused test-only recorder and can emit a dead_code warning; this belongs only to the deliberate mutation copy, not to candidate clippy. / 串流突變移除讀者後可出現測試記錄函式 dead_code 警告，僅屬突變副本，不是受驗候選的 clippy 警告。
