# Soneflow 0.6.0 串流比響度獨立驗收（階段D）
> 對照／Pair: [English](REPORT.md) · 來源：en · 同步 2026-12-13

**技術結論：PASS。最終結論：PENDING。** 本輪由使用者指定Astra取代計畫中的Claude獨立驗收。CI、非ISO本機檢查與正式30輪十組效能皆通過；未執行使用者專屬E5.5，不以技術通過代替最終驗收。未改產品碼、未推送。

- Candidate C: `cfe0950dfc9fb7dabbadb78771ebb8b13791d56b`
- Baseline: `77729f1bc8ec444b5c2708e4950872c0eded6f1a`
- [Candidate CI 49045622365](https://github.com/cclin99/soneflow-rs/actions/runs/49045622365): 19/19 successful jobs.
- Preregistration SHA-256 (original input): `7c06161ceb4339d24c7234a158a92975a6a468ea7dea772e90c3c4bf43d6cf28`.

平台：本機Windows 10 build19045、AMD Ryzen 5 3600、12邏輯處理器、scalar與AVX2；rustc/cargo 1.99.1、LLVM23.1.1。四平台CI為Windows x86-64、Linux x86-64、Linux aarch64、macOS aarch64，各自scalar及自動SIMD；跨平台數字未自行推算。Unknown環境與斜率後失敗的證據界線見靜態紀錄。

## 方法與證據界線

兩臂各自完整git archive、獨立target、各建一次；B開/關共用候選exe。設定CODEGEN_UNITS=1與RAYON_NUM_THREADS=1，直接執行Criterion `--bench --noplot`；每臂獨立CRITERION_HOME。30輪奇偶交錯，600個median、180次執行全留，無剔除或重量。正式期間2026-12-13 08:56:46至11:23:21（台北）；量前CPU負載5%，程序清單已保留。每個full_id、順序、無重疊、原始值到清單及第二次獨立公式計算皆通過。Criterion部分6秒目標不足10個樣本的警告依既定設定延長實際採樣，未修改設定或刪樣本。

A：每對新減舊，樣本標準差分母29，SE=s/√30，上緣=平均差+1.699×SE，須不超過舊平均1%。B：逐對開/關比值，同式上緣須<=1.10。下表A顯示占舊平均百分比，B顯示比值。

| Group | Old/off mean ms | New/on mean ms | Mean difference % / ratio | Upper % / ratio | Limit | Result |
|---|---:|---:|---:|---:|---:|---|
| A `zwtv_10s_t1/scalar/480000` | 185.550509 | 184.805116 | -0.401720 | -0.130244 | 1% | PASS |
| A `zwtv_10s_t1/avx2/480000` | 92.817635 | 92.751470 | -0.071285 | 0.235098 | 1% | PASS |
| A `stream_push_10s_480chunk/scalar` | 174.964008 | 174.810608 | -0.087675 | 0.129171 | 1% | PASS |
| A `stream_push_10s_480chunk/avx2` | 74.363386 | 74.018913 | -0.463229 | -0.202712 | 1% | PASS |
| A `stream_push_quality_10s_480chunk/scalar` | 174.938711 | 175.032806 | 0.053788 | 0.298097 | 1% | PASS |
| A `stream_push_quality_10s_480chunk/avx2` | 74.174899 | 74.008527 | -0.224296 | -0.043997 | 1% | PASS |
| A `stream_push_sharpness_10s_480chunk/scalar` | 177.155482 | 176.807347 | -0.196514 | -0.014376 | 1% | PASS |
| A `stream_push_sharpness_10s_480chunk/avx2` | 76.482618 | 76.277169 | -0.268622 | -0.092674 | 1% | PASS |
| B `avx2` | 73.944242 | 76.561695 | 1.035415 | 1.037323 | 1.10 | PASS |
| B `scalar` | 174.864392 | 177.724386 | 1.016363 | 1.019060 | 1.10 | PASS |

### 先後順序分組（各15對）

| Group | Old/off first | New/on first | Unit |
|---|---:|---:|---|
| A `zwtv_10s_t1/scalar/480000` | -0.689552841 | -0.801233933 | ms difference |
| A `zwtv_10s_t1/avx2/480000` | -0.130517361 | -0.001813012 | ms difference |
| A `stream_push_10s_480chunk/scalar` | -0.180437438 | -0.126363656 | ms difference |
| A `stream_push_10s_480chunk/avx2` | -0.513703191 | -0.175241696 | ms difference |
| A `stream_push_quality_10s_480chunk/scalar` | 0.710195697 | -0.522004693 | ms difference |
| A `stream_push_quality_10s_480chunk/avx2` | -0.200496649 | -0.132246680 | ms difference |
| A `stream_push_sharpness_10s_480chunk/scalar` | -0.046481829 | -0.649787983 | ms difference |
| A `stream_push_sharpness_10s_480chunk/avx2` | -0.104491792 | -0.306406722 | ms difference |
| B `avx2` | 1.034497872 | 1.036331610 | ratio |
| B `scalar` | 1.014675222 | 1.018051750 | ratio |

## 證明項逐項裁決

| Item | Status | Platform/scope | Evidence | Finding |
|---|---|---|---|---|
| E1.1 | PASS | CI + Win | T1; checks/t1-numbers.log; ci/*-tests.txt | 同後端批次逐位元一致；280列數字皆無不一致；四個尾長的總格數50/51/51/51、首次flush為0/1/1/0。 |
| E1.2 | PASS | CI + Win | T1; checks/t1-numbers.log | 五種切塊與reset，逐格全域索引連續且位元一致。 |
| E1.3 | PASS | CI + Win | T8; checks/t8-numbers.log | SIMD/scalar最大絕對差3.512e-13，最差差值/容差0.07208；兩個aarch64 CI通過。 |
| E1.4 | PASS | CI + Win | T3a-d; checks/lib.log; SCOPE-AND-STATIC.md | 備援為正零，非零恢復格對複製前計算紀錄；故障有命中斷言。斜率後失敗只用直接建構驗寫出規則。 |
| E1.5 | PASS | CI + Win | T1 20dB; checks/t1-numbers.log | 斷言至少一格n < 0.1且比響度非零。 |
| E1.6 | PASS | CI + Win/static | T2; checks/lib.log; SCOPE-AND-STATIC.md | 動態拒絕、原子性及未寫尾段哨兵；同碼順序與Unknown另列靜態證據。 |
| E1.7 | PASS | CI + Win | T5 mixed/reset; checks/lib.log | 四種flush與兩種reset、session遞增及建立環境保留。 |
| E1.8 | PASS | CI + Win | T9; checks/lib.log | 極端輸入的列皆有限且非負。 |
| E1.9 | PASS | CI + Win | checks/doc.log; checks/doc-internals.log | 兩個新入口範例皆執行通過。 |
| E2.1 | PASS | CI + Win | checks/hash-gate.log; static/protected-diff.txt | 明確移除HASH_GATE_DUMP_ONLY；Windows scalar/AVX2及尖銳度凍結斷言確實執行；凍結來源不變。 |
| E2.2 | PASS | CI + Win | candidate-ci.json; checks-summary.json; test-inventory.json | 候選CI 19/19成功含MSRV；本機兩種lib各212通過，既有201個名稱全保留。 |
| E2.3 | PASS | CI + Win | T1/T3; checks/lib.log; checks/t1-numbers.log | 正常與故障期間frame、品質、尖銳度與診斷皆同尖銳度入口。 |
| E2.4 | PASS | CI + static | static/public-api.txt; checks/public-api.log; candidate-ci.json | 恰增兩個方法，完整簽章核對；既有公開宣告不變；semver CI通過。 |
| E2.5 | PASS | static | static/protected-diff.txt | C ABI與Python差異為空。 |
| E3.1 | PASS | Win | analysis-batch-1.json; raw-audit.json; criterion/ | 八組完整30對第一批均通過。 |
| E3.2 | PASS | Win | analysis-batch-1.json; raw-audit.json; criterion/ | AVX2上緣1.037323018、scalar 1.019059963，皆<=1.10。 |
| E3.3 | DEFERRED | aarch64 | plan r5 section 6 | 移至發版R，只報告，不列D驗收。 |
| E4.1 | PASS | CI + Win | checks/integration.log; ci/*-tests.txt | 含首次呼叫、恢復及真正尾格，配置計數為零。 |
| E4.2 | PASS | CI + Win/static | checks/integration.log; SCOPE-AND-STATIC.md | 全域池未初始化；串流、checked、回放與finish可達呼叫鏈不進Rayon。 |
| E4.3 | PASS | CI + Win/static | T4 and T3; checks/lib.log; SCOPE-AND-STATIC.md | 按session/tick逐筆比對0/1次及總數交叉檢查通過。 |
| E5.1 | PASS | CI + Win | candidate-ci.json; checks/doc-pairs.log | CI contracts/tools及本機文件配對通過。 |
| E5.2 | PASS | static | static/documents-diff.txt; SCOPE-AND-STATIC.md | 雙語涵蓋計畫4.1、5.1；實測例子未寫成誤差保證。 |
| E5.3 | PASS | static | static/documents-diff.txt | 兩版ROADMAP更正third-octave公開範圍及phon說法。 |
| E5.4 | PASS | CI + Win/static | checks/arch.log; checks/fnmetrics-check.log; metrics-summary.md; static/protected-diff.txt | 無新增豁免或調高上限；本機明列略過CRAP，CI arch含CRAP通過。 |
| E5.5 | PENDING | user only | User report required against V | 須由使用者對V回報；本驗收未處理ISO材料、衍生golden或材料檢查輸出。 |
| E5.6 | PASS pre-commit / PENDING final | delivery | redaction-audit.json; SHA256SUMS | 交付文字去識別化並檢視；進庫blob核對與證據CI的最終結案記於庫外。 |
| E5.7 | Technical PASS / Final PENDING | D / later closure | REPORT.md; REPORT.zh-TW.md | D技術驗收通過；最終仍待E5.5、V證據核對及V的CI。 |
| E5.8 | PASS | static | static/documents-diff.txt | CONTRIBUTING標題與crate README方法清單已更新。 |

## 靜態與文件核對

同碼容量順序、Unknown映射、新入口到fast/checked/回放/finish的呼叫鏈、FAULT_FALLBACK寫零條件與T4記錄位置，均見 `SCOPE-AND-STATIC.md` 的候選行號。T3d直接建構不能當成實際觸發斜率後故障。架構實算emitter為451行、mod為318行，低於550；完整函式數據見 `function-metrics.json` 與 `metrics-summary.md`，無CC>15或ploc>80。CI日誌只擷取具名測試與結果，原始日誌hash另保留；CI與本機證據不混稱。

雙語README及契約涵蓋Rust限定、逐格排列/批次索引、Bark順序、與時間加權n的關係、備援與恢復、低響度及非有限輸入、容量/先後/拒絕原子性、未寫尾段、混用/reset/首次與重複flush、即時性；契約第7與8節已納入新入口。4.5%、十倍及1.2%明列為例子，非保證。ROADMAP兩版、CONTRIBUTING與crate README符合清單。

## 交付與尚待事項

全部交付檔都是可檢視文字，沒有binary、ZIP或ISO資料。`redaction-audit.json`記錄兩次去識別化、skipped/警告與額外格式檢視；`SHA256SUMS`對應處理後檔案，排除自身，清單以V的blob ID定位。原始登記、來源archive、exe與CI原始log的hash仍表示原始檔，不表示去識別化副本相同。庫外結案紀錄將綁定C與V，保留E5.5、證據CI與最終裁決PENDING。使用者對V回報通過並另行授權前，不推送V；不合併、不發版。E3.3留R。停車場：本輪沒有新增主線外工作。

交付副本在hash前統一LF，以對應Git blob；庫外原始證據不變。保存的diff中空白context標記維持原樣。
