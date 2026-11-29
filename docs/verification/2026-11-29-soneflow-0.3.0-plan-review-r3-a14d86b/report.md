# r3 計畫審查：完善建議

2026-11-29（Asia/Taipei），GPT-6 Astra。產品證據基準 `a14d86b33610be835c9f02cb58fae46e59965672`；工作HEAD `36fba8192e8312ae5c05b9bd0569aec94184af55`只有文件變動。

**結論：r3可作為分階段規劃與交辦骨架。前輪主要漏項已修正或排入各工作包前置決策，不需重新設計主線。剩四項驗收文字建議。** D2/D3在WP3前定案是合理分期，不是整體阻擋。

| 建議 | 可採用的改善 | 完成時間 |
|---|---|---|
| 1. 明確P3比較集合與歸因 | 固定參考端、零值及0.1閾值mask；列每fixture裁前／裁後／有效點數與排除原因，空集合不能通過，完整未裁序列另報。相同輸入公式吻合只能定位差異在上游輸入／對齊，不能證明全部來自某個已知斜率差異。採公式層單獨作門檻仍需使用者確認適用範圍。 | P3執行前；政策在WP3前 |
| 2. 區分WP1的兩個gate | P2重現只對相同環境、backend、init及既有測試；D1新增FPCR/FPSR、捨入／還原及拒絕政策以事前定案契約驗收。新增測試的TDD紅燈不等於推翻P2；預期不變的輸出仍不得重凍結掩蓋。 | D1及WP1交辦前 |
| 3. 統一成本上界與統計 | 10%可作使用者確認的事前成本需求，沒有決策依賴結果就不另開探針；刪除「量後再提門檻」矛盾文字。未啟用路徑不求尖銳度且通過既有不退步門檻是要驗證的要求，不由frame凍結推導。引用既有x86判定式，新增成本與NEON列各固定比值／雜訊規則。 | 計畫定案；各效能WP開工前 |
| 4. 把逐位元矩陣分成可執行格子 | 同OS/arch、實際backend、FP條件及正常共同輸入下做跨語言比較；批次/串流用Zero從首幀到flush。fault與錯誤依各自契約驗證；不要求跨平台hash相同。逐格記命令、責任人、assert/dump/skip與選路證據。 | WP1 scalar格子；WP3介面格子；WP4b NEON格子 |

0.2.1的x86無回歸門檻並非固定百分比。既有[效能方法](../2026-11-28-soneflow-0.2.1-acceptance-ddbe9e2/performance/method.md)第7–13行使用base1,new1,base2,new2,base3,new3，每次取median.point_estimate後各算三輪中位數；判定為 `median_new - median_base ≤ max(range_base, range_new)`。任一同版range/median>0.05則整批重做一次，第二批仍吵則uncertainty；保留單執行緒batch/stream × scalar/AVX2四臂。這項方法由協作主代理本輪唯讀核對，未執行量測。

已修正項目包括：legacy ARM串流描述、P2測試排除及統計證據界線、舊剖析、質心前提、三介面與CI閘門。D2狀態表已有WP3前完成期限；D5保留backend/init及NEON凍結也已明列，不再報為漏項。數值／串流依據沿用 `soneflow/src/zwtv/processor.rs:48–61,80–96`、`stream/emitter.rs:492–505`、`stream/mod.rs:556–580`、`soneflow/tests/hash_gate.rs:9–27`。

下一步先處理WP1停止條件及自己的D1/D5格子；WP0合併保留使用者授權。P3與D2/D3可在WP3前完成，不阻止其他已定案工作包。沒有改五項完成條件，也沒有新增產品工作。

本輪完整閱讀r3，只做靜態審查與必要唯讀核對；沒有產品測試、benchmark、CI、受限材料或私有ISO檢查器執行。原報告及計畫不動。詳細行號與可貼入條款留於私有報告；公開檔不複製計畫全文。新檔皆UTF-8文字，redact與strict檢查無skipped／warnings，SHA256清單於最後處理後產生。這是計畫審查，不是產品驗收通過。
