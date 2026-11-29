# soneflow WP1 D1 獨立複驗

**D1：PASS；對 `7105241b030372372a681ddc4b567c888a2b8c16` 的 WP1 總判定：PASS（保留既定限制及待使用者執行項目）。** 四項均成立：差異範圍 PASS、雙語改句與同列敘述 PASS、三工具 PASS、live CI metadata PASS。驗收者 Astra（gpt-6-astra）；2026-11-29（Asia/Taipei）。本輪只複驗指定四項，沒有重做上一輪數值、反組譯、突變或逐檔 CI 檢查。

| 本輪項目 | 判定與新證據 |
|---|---|
| 1 差異範圍 | PASS。父 commit 是 d2219079c5167a3c8801c814280e2ce121446cd6；完整 diff 僅 README.md、README.zh-TW.md 各第 39 行 1 刪除/1 新增。沒有產品碼、測試、CI 或其他文件差異。見 evidence/snapshot.stdout.txt、diff-numstat.stdout.txt、diff.stdout.txt。 |
| 2 雙語與同列 | PASS。英文「and its speed has not been measured」與中文「速度也還沒有量測」意思一致，撤除了無據的跨架構速度排序。依目前 WP1 產品快照的驗收語境，尚無該快照的 ARM 效能測量；本輪也未量測。下表保留舊探針與其他句子的證據界線。 |
| 3 指定工具 | PASS。本輪在受驗 repo 執行 doc_pairs --check：ok；contract_tests：ok (111 tests)；redact_paths --check docs：clean，全部 exit 0。它們只證明各工具實際檢查範圍，contract_tests 沒有執行這 111 個測試。 |
| 4 live CI | PASS。自行以 gh api 唯讀取得 run 46266355960 與 jobs；完整 head SHA 相符，workflow_dispatch、attempt 1、completed/success，15/15 jobs completed/success。見 evidence/jobs-summary.md 及兩份原始 metadata。沒有下載 logs/artifacts，沒有觸發 CI。 |

## 第 39 行逐句判讀

| 敘述 | 證據與界線 |
|---|---|
| ARM 批次與串流走 checked scalar | 沿用上一輪 C2、F2、F4、F5 的程式碼、編譯與執行證據；本輪證明產品碼完全不變。 |
| Linux ARM 與 Apple Silicon macOS 都在 CI | 本輪 live jobs 確認 test/ffi/py 都含 ubuntu-24.04-arm、macos-15；同名 runner 的架構與實際執行內容沿用上一輪 C1/C2，不從 metadata 猜測測試數。 |
| 沒有 ARM fast path、NEON | 沿用 F4；這次改句不改此事實。缺少最佳化不能推出普遍效能排序。 |
| 速度尚未量測 | 指本次驗收產品快照；上一輪 report 與 documentation-review 明記未量 ARM 效能。設計計畫 §8.2 曾有較早 temporary patch、特定共享 runner 的歷史探針；不能把新句解讀為史上從沒做過任何 ARM 探針，也不能將舊探針冒充本快照測值。本輪未重新讀取或處理其測量材料。 |
| Linux ARM frozen hashes bitwise assert | 沿用 C3/C4 的原始 Rust/Python log 與常數證據，並以本輪零程式/CI 差異維持有效。 |
| macOS 無凍結值、hash 只印出；libm 不同 | 沿用 C3 與上一輪文件判讀；只限 frozen-value hash 檢查，不表示 macOS 其他測試沒有斷言。平台 libm 來源不同是既有設計理由，不是本輪證明所有位元差異只由 libm 造成。 |

因此同列其他句子沒有因這次改寫變成不成立；雙語均維持上述界線。

## 上一輪結果逐項沿用

以下每列都是對 d221907 所做的舊結果，因本輪確認僅兩行 README 變更而沿用到 7105241；不是本輪新執行。來源：[上一輪 report](../2026-11-29-soneflow-0.3.0-wp1-acceptance-d221907/report.md) 與 [文件逐句證據](../2026-11-29-soneflow-0.3.0-wp1-acceptance-d221907/evidence/root/documentation-review.md)。D1 由本輪取代；D2 的三工具已新跑，但契約測試語意審查沿用。

| 項目 | 判定 | 證據種類 | 理由 |
|---|---|---|---|
| C1 | PASS | CI 原始 metadata | 受驗 SHA 相符；test/ffi/py 各四平台，加 tools、coverage-aarch64、arch，共 15 jobs 全綠。 |
| C2 | PASS | CI 原始紀錄 | 允許的 ARM 測試檔均有實跑；FFI 17+6、Python 34+8+5、C smoke 均成功；忽略逐一列明。 |
| C3 | PASS | CI 紀錄＋程式碼 | Linux ARM Rust/Python 明印斷言；macOS 明印 dump；coverage/arch 的模式僅由環境與程式碼推論。 |
| C4 | PASS | 常數差異＋兩輪 CI dump | x86 常數不變；ARM Rust scalar 各存一份且同值；Python ARM 值與兩輪獨立 dump 相符。 |
| C5 | PASS | CI release 紀錄 | coverage-aarch64 的允許清單逐檔通過；FFI 14+6（未開 test-panic）。 |
| C6 | PASS | live artifact＋本機重算 | 兩份 LCOV 前綴相同；ARM 專屬函式均有正命中；區分真執行與缺資料被算 100%。 |
| X1 | PASS | 本機執行 | debug/release 四組 Rust 雜湊、internals SIMD parity、乾淨 venv 的兩組 Windows Python 雜湊皆實際斷言成功。 |
| X2 | PASS | 本機執行＋來源差異 | 允許測試、FFI、wheel、doctest、CLI、公開 API 均過；標頭及錯誤 enum/code 不變。標頭原始比較的換行差異另記。 |
| X3 | PASS | 兩快照 release 展開 | 三 crate 預設與 core internals 的完整展開逐位元相同；沒有刪除 token。 |
| X4 | PASS | 依 X3 豁免 | 產品碼相同，未量測；不是新的效能測值。 |
| X5 | PASS | 逐檔測試 diff | 既有 x86 斷言未刪除、改弱或被排除；新增 ARM 測試與 black_box 順序保護。 |
| F1 | PASS | 本機交叉編譯 | ARM 預設/internals Clippy -D warnings、FFI all-targets check 均 exit 0。 |
| F2 | PASS | 受驗 release rlib 反組譯 | 批次與 quality 呼叫執行期讀 FPCR，遮罩為 bits 22–23。 |
| F3 | PASS | rlib 控制流程＋來源 | 防護內設 FZ；正常/早退/unwind 路徑符合還原；未見還原後浮點算術。限已檢視工具鏈產物。 |
| F4 | PASS | 來源差異＋本機工具 | 無 ARM 快路徑/NEON；版號、實測表與上限不變；arch/fnmetrics 通過。 |
| F5 | PASS | 測試語意＋兩 ARM CI | WP1 契約逐條對到兩平台成功測試；WP4a 項目排除。 |
| F6 | PASS（既定限制） | 本機只列清單＋CI 突變原始 log | A 14 caught/1 unviable；C 2 missed。12 個有整合層失敗，2 個僅單元抓到，依使用者既定接受處理。 |
| D2 | PASS | 本機文件工具＋語意檢查 | doc_pairs、contract_tests、redact_paths --check docs 通過；新增契約測試確實檢查對應承諾。 |
| D3 | PASS | 新增公開文字/註解/commit 審查 | 新增內容只談本專案行為與程序，未見官方材料的發現或評論。 |

## 限制、交付與停車場

F6 仍依使用者既定決定 PASS：A 14 caught/1 unviable、C 2 missed；12 個有整合失敗，2 個 FZ 突變僅單元測試抓到，沒有冒稱全部具整合層覆蓋。C ABI 拒絕/旗標測試的三個一律拒絕突變由同層正常路徑抓到；不補測。X4 仍是依 X3 免量，沒有新效能測值。F3 仍限上一輪所檢視工具鏈產物；macOS 無凍結 hash；沒有 ARM 快路徑/NEON。上一輪完整限制及 12 項停車場繼續適用，本輪無新增範圍外發現，也未修任何項目。

ISO 材料及 data 測試、Python parity、私有 ISO checker 仍是 **交使用者執行，pending，不計失敗**；本輪未讀 data/、未開啟 ISO 材料、未執行 checker，也未處理其輸出。具體指令見 [user-only.md](user-only.md)。本結論不是 ISO 符合性、完整材料驗證或發版授權。

三工具在執行前已讀取來源，另核對 contract 所引用的測試來源路徑無 data/private；見 evidence/tool-safety.txt。repo 前後 porcelain 皆空；未改產品碼/測試/文件、未 commit/push/tag/merge 或觸發 CI，沒有改動原始工作 repo 或上一輪交付。命令、stdout/stderr 與退出碼見 commands.json、evidence/；交付 QA 見 delivery-qa.md。SHA256SUMS.txt 僅對應最終去識別化交付版本（不包含自身）；輸入身分 hash 見 input-identities.json。
