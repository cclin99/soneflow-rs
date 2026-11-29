# 整合計畫 r1 增補審查

2026-11-29（Asia/Taipei），GPT-6 Astra。

**結論：r1 已補上多項原漏列工作；B1、B2、B3 均部分封閉，沒有新增獨立阻擋。不需要重新設計主線；剩餘決策在各自工作包開工前定案。**

本輪完整閱讀修訂計畫，沿用上一輪固定基準 `a14d86b33610be835c9f02cb58fae46e59965672` 的查證。沒有重查repo／遠端、跑產品測試或探針；修訂稿敘述別人的新量測不是本輪新驗證。原輪報告不覆寫，其舊計畫行號不適用r1。完整計畫與詳細增補留在私有區。

| 項目 | 已補 | 相關工作包前仍需定案 |
|---|---|---|
| B1：數值與對照，部分封閉 | 低響度singleton例外、時間處理、Zero/MosqitoTail分層、值域／溢位、加權表、對照範圍需使用者確認 | 固定init/time-grid/skip、singleton與零值域、abs+rel或精確零、corpus；質心測試加N等於specific積分前提。 |
| B2：串流與三介面，部分封閉 | C/Python測試、容量不部分寫、panic、shape/type/error、切塊/reset/fault、原frame/quality位元不變、CI/header/架構閘門 | D2狀態表：啟用與新舊API混用、quality、flush尾幀與重複flush、fallback/recovery、replay覆寫、失敗不消耗輸入或改狀態。 |
| B3：驗收，部分封閉 | FPCR/FPSR共用決策、ARM捨入測試、NEON選路與force-scalar、交錯效能、共同閘門、Windows本機hash、user-run材料、停止條件 | 各WP固定基準/backend/init/corpus/統計與比較式；探針X→甲/Y→乙、預算；D5保留backend/init並分別凍結scalar/NEON。 |

依據沿用基準 `soneflow/src/zwtv/processor.rs:48–61,80–96`（初始化與時間處理）、`stream/emitter.rs:492–505`（fault可使可見N歸零）、`stream/mod.rs:556–580`（mutation前usage檢查）、`soneflow/tests/hash_gate.rs:9–27`（backend/init維度）。r1已加入的工作不再列為完全缺漏。

事實更正狀態：MoSQITo時間處理與singleton事實已封閉；舊剖析在現況表已標過時，但風險段仍沿用約5%的成本推估，僅部分封閉；「所有ARM串流呼叫都回UnsupportedEnvironment」仍需更正，legacy Rust new/push與quality方法不同（基準 `stream/mod.rs:464–481,546–606`）；P2「全過」需限定未跳過測試，歷史console估計不能未查統計就稱中位數。這些是更正，不新增阻擋群。

下一步：保留WP0合併的使用者授權與D1前置，完成WP1自己的三策／門檻後即可開工，不必等WP3所有細節。WP3前封閉B1及D2；WP4b前封閉D5與NEON效能判準。「可繼續規劃」與「可以正式實作／驗收」分開判定。沒有要求改五項完成條件。

歷史證據沿用[上一輪精簡遠端證據](../2026-11-29-soneflow-0.3.0-plan-review-a14d86b/probe-remote-evidence.md)。本輪未處理受限材料；原輪交付保留。新交付為UTF-8純文字，redact及check --strict無skipped／warnings；完整性清單於去識別化後產生。未改產品碼、未提交／推送／觸發CI。
