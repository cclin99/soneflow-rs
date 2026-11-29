# soneflow WP1 獨立驗收

**總判定：FAIL。** 受驗 `d2219079c5167a3c8801c814280e2ce121446cd6`，基準 `1d0cd5b`，交付日 2026-11-29（Asia/Taipei）。唯一不成立項為 D1：README 的未限定跨架構效能敘述缺乏足夠證據。C1–C6、X1–X5、F1–F5、D2–D3 均 PASS；F6 依使用者已接受的單元測試限制 PASS。ISO/資料檢查仍交使用者執行，不計 FAIL，也不冒稱已完成條件 3 的全部材料驗證。各專項由獨立 Astra 驗收者檢查，主代理彙整與交付，未修改受驗產品、測試或文件。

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
| D1 | FAIL | 文件逐句對照 | README 兩語第 39 行「所以比 x86-64 慢」未限定硬體/工作負載，證據不足支持一般效能排序。 |
| D2 | PASS | 本機文件工具＋語意檢查 | doc_pairs、contract_tests、redact_paths --check docs 通過；新增契約測試確實檢查對應承諾。 |
| D3 | PASS | 新增公開文字/註解/commit 審查 | 新增內容只談本專案行為與程序，未見官方材料的發現或評論。 |

## D1 的失敗範圍

`README.md:39` 與 `README.zh-TW.md:39` 把「沒有快路徑與 NEON」直接接成「所以比 x86-64 慢」。它可解釋潛在成本，不能保證不同硬體、工作負載與後端間的效能排序。設計計畫 §8.2 的舊探針是較早暫時 patch 在特定共用 runner 的測值；本輪未把實作者摘要當作證據，也未量 ARM 效能。這是 D1 要求「每句有根據」未成立，並非已量得產品效能回退。依 §2.6 保持 FAIL；只記錄、不修文、不另開探針。

逐句 mapping 見 [文件審查](evidence/root/documentation-review.md) 與 [Astra 複核](evidence/local/docs-crosscheck.md)。最後三個 commit 的範圍已獨立核對：只有 workflow、Python smoke 測試與四份契約/roadmap 文件，無產品碼。

## CI、突變與覆蓋率證據

所有用來判定的 CI logs、metadata、mutation artifacts 均重新從 GitHub 讀取；不是只沿用交辦人的備份。crap-report 三個檔案另核對與備份逐位元相同。原始輸入 hash 只描述原檔，與最後去識別副本的 SHA256SUMS 含義不同。

[CI 中詳述](evidence/ci/findings.zh.md)、[八輪 SHA/job 表](evidence/ci/runs-table.md)、[逐檔統計](evidence/ci/ci-test-counts.csv)、[突變逐項表](evidence/ci/mutation-table.md) 都保留 run/job/原始行號或檔名。ARM 正常執行：核心單元 118；19 個允許整合檔均非零；doctest 每 feature 20；CLI 6；FFI 17+6；Python 47。release coverage FFI 14+6 因未開 test-panic。空的 FFI lib/doctest harness 沒有測試定義，並非測試檔被 cfg 排空。dump utility 與手動吞吐測試的 ignored 原因逐一記錄。禁止的 annexb_validator 即使 CI 執行過，也不採其結果。

F6 原始「每個 caught 都需整合層失敗」並未全數滿足：兩個 FZ 突變只被單元測試抓到；本輪明確依交辦 §3 的使用者既定決定接受，不把它說成整合層全滿足。A 無非等價 missed，C 兩個 x86 分支對照均 missed。舊 B 作廢，未使用禁項基準輸出；補跑 B 基準 23 成功、14 diff 都編過、8 caught/6 missed，只供報告。指定環境測試在 5 個捨入突變失敗，另外 3 個一律拒絕由同層正常路徑抓到。不在本機執行突變；本機只 --list --diff，集合 17 項相符，無追加 patch 提案。

[C6 覆蓋率審查](evidence/root/coverage-review.md) 附實際 ARM 行命中與 x86-only/merged 重算。工具把未編入函式算 100% 的盲點有重現；ARM 專屬函式的通過依據是 ARM 的正 DA 紀錄，而非分數本身。

## 本機、反組譯與限制

本機 x86_64 記錄見 [命令清單](evidence/local/commands.jsonl) 與 logs。Rust 核心單元 143、兩組 doctest 各 20、CLI 6、FFI 23、Python wheel 47 通過；Python Rust lib 的 0 tests 僅屬編譯成功，不冒稱額外功能測試。實際 Python 驗證在乾淨 venv 中使用本受驗來源建出的 wheel。C smoke 實印成功；MSVC C4819 字碼頁警告保留為非失敗診斷。

公開 API 266 行相符，基準到受驗的 public-api.txt/C header/錯誤宣告差異為空。cbindgen 0.29.4 初次 raw byte 比對因 Windows config 的兩個 CRLF 不同而失敗；僅正規化 CRLF→LF 即與提交 blob 同 hash，沒有刪除宣告或放寬語意，原始失敗日誌保留。再從受驗 commit 取原始 LF config 至驗收工作區，以相同 cbindgen 重生標頭，已與提交 blob 逐位元相同（header-lf-regen.log，三步 exit 0）。[逐檔斷言審查](evidence/local/review.md) 說明 X5 與 D2 測試語意。

[ARM/X3 詳細報告](evidence/arm/arm-findings.md) 附 F3 每條返回與 unwind 路徑、F5 測試對照及原始反組譯節錄。反組譯的是本機 rustc 1.99.1 / LLVM 23.1.1 交叉建出的受驗 release rlib，並非直接執行 ARM 或反組譯 CI rustc 1.100.1 的產物。結論限該已檢視產物；兩 ARM runner 的執行另以 CI 證明。未見 guard 還原後的浮點算術。

X3 三 crate 預設與 core internals release expansion 原始 bytes 相同，不需去除 token；X4 因此依規免量。建立 baseline clone 遇 Git sh 主機錯誤，改用只匯出三 crate 與 root manifests/lockfile 的隔離 archive；失敗嘗試保留，判定只用成功終輪。所有建置、暫存、venv、輸出均在本工作目錄。

## 交付檢查與待使用者執行

[delivery-qa.md](delivery-qa.md) 記錄來源工作樹、去識別化、工具 skipped/警告與額外格式檢查；[SHA256SUMS.txt](SHA256SUMS.txt) 對應處理後的交付版本（不含清單自身）。完整大型 CI 原始 logs、wheel、binary、archive 留工作區，不納入公開交付。命令的每個驗收步驟都有結束碼；失敗 fallback 未被刪除。未 commit、push、觸發 CI、tag、合併，未改 <REPO>。

待使用者執行的精確指令見 [user-only.md](user-only.md)：資料測試、Python parity、私有材料檢查。未處理 ISO 材料、不讀 data/、不執行私有 ISO checker。其未執行狀態與 D1 的 FAIL 分開。

## 停車場（只記錄，不修）

1. 編譯器日後可能把僅在暫存器內的浮點算術移出環境防護；本輪產品反組譯未見此情況。
2. 多個 --test 的 CI 命令未加 --no-fail-fast。
3. 允許測試清單在 test、arch、coverage-aarch64 三處重複。
4. quality_v1_smoke.c 尚未被任何流程編譯。
5. 部分測試只用 is_err，未辨識錯誤原因。
6. Linux 工作執行緒繼承浮點環境與逐單位資格檢查留待 WP4a。
7. 兩種架構都不是的空 DenormalGuard 仍可被工具算成 100%。
8. numeric_guard 模組說明「不改浮點模式」與已有寫暫存器函式的措辭。
9. ROADMAP 執行順序文字留待後續核對。
10. FZ 存活期間只有單元測試守護；使用者已決定不補整合測試。
11. C ABI 環境測試只測拒絕/旗標，三個一律拒絕突變靠同層正常路徑抓到；使用者已決定不補。
12. ROADMAP 保留「無 AVX2 時 simd_parity skips」的舊句，未精確描述新增的 ARM scalar 測試。
