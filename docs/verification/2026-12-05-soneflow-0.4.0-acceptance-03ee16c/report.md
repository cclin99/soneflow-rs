# soneflow 0.4.0 獨立驗收

**總判定：FAIL；阻擋項 1（B1，README 尖銳度數字未正確四捨五入）。**

受驗 commit：`03ee16cddbeb6ff00334cb4b11566c5cf069cee6`。基準：`v0.3.0`（`ab4b6dfd1163f71d975bab0eb101ad9b64c0083d`）。CI run：`47519577160`。驗收者：Astra（獨立驗收；未改產品碼）。日期：2026-12-05，Asia/Taipei。

五項完成條件固定為：版本、文件與發布；輸出不變；介面不破；只核對既有效能紀錄；CI 與驗收。未改門檻、凍結常數或快照。所有工作限指定獨立驗收根目錄及既有 Cargo 工具／快取；未讀原 repo、ISO 材料或既有驗收報告。未推送、觸發 CI、打 tag、建立 release 或進行新的效能量測。

停止依據：`BRIEF.md:87` 要求「四捨五入要正確，中英兩版相同」；`:188` 規定「任一項不成立是 FAIL」。BRIEF 導入的 `inputs/reports/plan-excerpt.md:142`（§8）明列停止條件：「金絲雀出現未被抓到的非等價突變（D-M 採甲或丙時），或驗收有阻擋項。」確認 B1 後停止剩餘驗收，只完成報告、證據及完整性處理。這是文件驗收條件失敗，並非已觀測到響度／尖銳度運算回歸。

## 1. 版本、文件與發布 — FAIL

B1：`README.md:320` 與 `README.zh-TW.md:320` 均列 stationary sharpness 的相對最大差為 `8.2e-5`。獨立 T13 與提供的 T13（除 versions 外完全相同）在 `/signals/sine_4k_60/stationary/end_to_end/max_rel_diff` 的值是 `8.146904925861459e-5`。直接取兩位有效數字應為 **`8.1e-5`**。先取三位為 8.15，再取兩位為 8.2，是二次四捨五入；README 沒有宣告向上取整。8.2 的保守大小不構成豁免。證據：`evidence/finding-B1.json`、`finding-readme-lines.log`、`t13.json`、`t13-comparison.json`。

其他已完成核對：

- 三個 crate、Cargo.lock 的工作區套件與 CITATION 都為 0.4.0；外部 cast 0.3.0 不動。剩餘 0.3.0 引用為歷史／比較基準，另有明確排除的外部 cast。`cf4e0a7..03ee16c` 三組產品 src 差異為空（exit 0）。
- CHANGELOG Tools 三條與 `cf4e0a7` 逐字相同；Rust/C/Python 新入口、0.1 sone 門檻、Bark 軸、串流寫入與 checked slopes 前失敗的描述已對照原始碼。MSRV 敘述的本輪實測因停止未完成，不能由舊實作者回報補成通過。
- ROADMAP 兩語為 0.4.0，下一主線為 NEON；RELEASE-CHECKLIST 兩語的兩半版本名稱一致。套件描述、CITATION keywords 與 crate README 提及 DIN 45692 sharpness，未宣稱標準符合性。契約測試引用對 `cf4e0a7` 未變，兩語新增段語意一致；`doc_pairs.py --check` exit 0，`ok`。
- wheel 從受驗快照以 maturin 1.16.0、明確 Python 3.11.9 建置，exit 0；安裝進兩個指定 venv，均 exit 0。MoSQITo venv 除受驗 wheel 外未增改套件。tarball SHA-256 為 `50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f`。
- T13 指令 `python tools/compare_sharpness_mosqito.py --out <delivery>/evidence/t13.json --source 03ee16c`：exit 0，`PASS formula_max_rel=2.616e-15 violations=0`。JSON 除 versions 外逐項相同。stationary 最大絕對差 0.0005244657804821529 acum；TV tail 最大絕對／相對差 0.005808081624216754／0.0006817898956110787；公式層 2.616065224087066e-15。zero 全序列最大差 3.7194754979726774，trim 100 frame 後與 tail 的最大差相同。zero 全序列 21 個 tolerance violations 只作說明，不屬工具預先固定的 PASS 判定集合；tail 全序列與 trim 均 0 violations。排除規則（任一 N < 0.1 或 MoSQITo S = 0）與 README 一致。MoSQITo 在零分母產生的 RuntimeWarning 已保留，非 T13 FAIL。
- `sharpness_din_from_loudness(10**400, numpy.zeros(240))` 實測 exit 0，捕獲 `TypeError: n must be a number or a C-contiguous 1-D float64 ndarray`，符合兩語契約。

來源／指令詳見 `commands.md`、`static-audit.json`、`release-metadata-diff.log`、`t13*.json`。tag 與 GitHub release 不在本輪範圍。

## 2. 輸出不變 — PASS（本輪授權範圍）

`cargo test --offline --test hash_gate -- --nocapture` 與 release 版本皆 exit 0；`HASH_GATE_DUMP_ONLY` 未設。兩次都明確印出 `hash gate: asserted [scalar, scalar mosqito_tail, avx2, avx2 mosqito_tail]` 及 `sharpness hash gate: asserted [scalar, avx2]`（原始引號見日誌）。Windows 凍結值僅代表這台機器。

`python -m pytest tests/test_smoke.py tests/test_sharpness.py tests/test_stream.py tests/test_quality_v1.py -v -rP`：exit 0，84 passed；zero、mosqito_tail、sharpness 都印 `asserted on ('win32', 'x86_64')`。`simd_parity` 在 internals 白名單中執行，2 passed，整組 exit 0。

推論鏈：對 v0.3.0 的既有 Rust 凍結雜湊值未改／未刪、Python test_smoke 零差異；增加的是尖銳度常數與斷言；本機 debug/release/Python 與 Linux x86-64/aarch64 CI 都有實際斷言；release 文件 commit 對 cf4e0a7 的產品碼零差異。這支持指定凍結輸出契約，不能外推為所有輸入的數學等價證明。

CI 原始紀錄：Linux x86-64 的 Rust 斷言在 log:11389/11391，aarch64 在 :10037/10038；Python 兩類在 :4703–4710、:2516–2523。macOS/Windows CI 的 Rust dump-only 會先印 sharpness 值，再由 hash_gate.rs:214–222 的 early return 離開，沒有 sharpness hash gate 行是設計；Python 兩者亦 dump-only。不是缺失或斷言通過。

兩份提供的合成 fixture `MSTAT` 行逐行相同；compare_mosqito 的最大差行亦相同。未執行需要 data 的統計程式。證據：`hash-debug.log`、`hash-release.log`、`hash-constants-diff.log`、`python-contract.log`、`rust-internals-tests.log`、`static-audit.json`。

## 3. 介面不破 — PARTIAL（停止後未完成全部本機閘門）

已成立：CI semver 明確以 v0.3.0 對 v0.4.0、patch 模式檢查，229 pass／31 skip，0 破壞項；不是自己比自己。public-api.txt 對基準 +31／−0。標頭 +103／−1，唯一刪除是第 1 行 em dash → `--`，其餘全為新增。cbindgen 0.29.4 以 Git blob 的 LF 設定重產，exit 0，與固定標頭逐位元相同；ASCII、無 CR，SHA-256 `6e3bcc01672e8afa6ddc188e5f1d194e91fc40e2b0d352d2466ad9b3154349d5`。`Skip ...::_ (not pub)` warning 不影響同一性。

Python requires-python、abi3-py39 對 v0.3.0 未變；CI 四個 py job 成功。本機 `pytest tests --ignore=tests/test_parity_mosqito.py -v -rP` exit 0，84 passed。三 crate 的 rust-version 都宣告 1.88。

未完成：`cargo +1.88.0 check --offline --workspace --all-targets --locked` 在 B1 確認後被終止，無自然結束碼，不能判失敗或通過；外層執行器終止碼 1、停止命令 exit 0。1.88 internals、1.87 預期失敗檢查、本機 public_api.py --check、本機 FFI test-panic 尚未開始。既有 CI／實作者陳述不取代這些本輪結果。證據：`api-diff.log`、`header-diff.log`、`cbindgen-comparison.json`、`python-all-allowed.log`、`commands.md`。

## 4. 效能紀錄核對 — PASS

依 D-P 甲，只核對原始紀錄，不另設發版效能閘門，不重新量測。採用每份 Criterion JSON 的 median.point_estimate；t1 scalar／AVX2 各取三次中間值。兩語 README 速度列與來源的直接四捨五入相符。Python 三次 soneflow 平均 8.042／7.952／8.378 ms，中間一次為 run 1，對應 831.54 倍與 373.0565／0.4486 倍即時速度。

| 四組 | 新值 ms | v0.3.0 README ms | 變化 |
|---|---:|---:|---:|
| 批次 t1 scalar | 183.599895833 | 181.2 | +1.32445% |
| 批次 t1 AVX2 | 91.519178125 | 89.7 | +2.02807% |
| 串流 scalar | 172.402194048 | 173.3 | −0.51806% |
| 串流 AVX2 | 74.179819097 | 73.6 | +0.78780% |

四組皆未超過 3%。提供紀錄以未圓整舊值算出的 +1.328／+2.074／−0.535／+0.837% 也低於門檻。第二組 t1 AVX2 92.9522525 ms 對 89.660 ms 為 +3.672%，與觸發紀錄相符，未隱藏被丟棄的前兩組。

30 輪 ab.csv 自行重算：old 平均 90.947377400 ms，new 90.833046961 ms，d̄ −0.114330439 ms，sample s_d 0.428092198 ms，SE 0.078158585 ms，d̄ + 1.699·SE = 0.018460996 ms，即 +0.020298547%。小於既定 3%，支持當時繼續的決策。60 筆、30 對完整、無重複輪號，奇數 old-new／偶數 new-old。提供腳本讀 median.point_estimate；未見挑輪或重跑紀錄，但本輪沒有每輪原始 estimates/log，不能超出提供檔案證明不存在未留紀錄的執行。README 無 aarch64 耗時或未量測的跨架構效能數字。證據：`static-audit.json`、`input-integrity.json`。

## 5. CI 與驗收 — PARTIAL；總判定仍為 FAIL

CI JSON 的 headSha 為受驗 SHA，workflow_dispatch，17/17 job success。arch_rules 與 workflow 對 cf4e0a7 零變更；CRAP 上限 30、zwtv 檔案上限 550，CI 七類 arch gate PASS。CRAP 的 unmatched 警告在後續逐一列為 test-only 模組，未視為產品豁免。contracts 159/159，tools 的 redact --check --strict docs 印 clean；本輪沒有對既有 docs 執行整棵去識別化。

本機已完成（皆 exit 0）：fmt；default/internals clippy -D warnings；--lib 186 passed；兩組 --doc 各 29 passed；CLI 6 passed；default integration 36 passed／1 ignored；internals integration 44 passed／1 ignored；tools unittest 244 tests OK；doc_pairs ok；gen_tables 601 項零差異；gen_sharpness_weights 240 項零差異。ignored 分別為手動凍結用 dump_py_bitwise_contract_hashes 與 silence_throughput_within_20pct_of_sine，未冒稱執行。兩份必要 feature 的 release rlib 皆有 20 pow 重定位；wheel 額外產生的另一份 default rlib 也為 20，三次 llvm-objdump 均 exit 0。

突變：僅完成專用 mut 快照、62 候選到 60 的事前選取、同一白名單的 --list，以及未突變 hash 基準（exit 0；兩類 asserted）。省略兩個重複負常數整函式替換，保留該函式 0／1 替換、所有運算與邊界候選；未依結果選取。工具沒有為 assignment-only sharpness 寫入分支產生候選，範圍限制與這項生成器限制照實記錄。--list 不執行測試，也未印實際 cargo test 命令，因此尚無真正突變測試命令或 caught/missed/unviable/timeout 結果；未建立 mutants.out，未虛構空結果。安靜環境確認仍待回覆時已遇 B1 停止。mut git status/diff 乾淨。

THIRD_PARTY_NOTICES、CITATION、SECURITY、社群模板與 golden SOP 已作本機文字核對；未驗遠端設定。README 無草稿詞（git grep exit 1，代表無命中）。受版控且排除歷史驗證目錄的 211 路徑無 data/private、二進位／封存／憑證名稱候選；路徑掃描命中只在去識別化工具與其測試字串。這不是官方材料掃描或完備憑證證明。受驗 repo 最終只多本輪交付目錄，產品 diff 為空。

## 發現

- **阻擋項 B1（1 件）**：上述 README 正確四捨五入完成條件不成立。不得以其為保守上界直接改判 PASS。本輪未修正任何產品／README。
- **更正項（驗收環境／腳本，非產品缺陷）**：初始 venv-py 缺 SciPy（import exit 1），由驗收根內既有 venv-mosq 的鎖定 1.17.1 複製補齊並保留逐檔來源 hash，再首次執行 tools suite；MoSQITo venv 未變。統計腳本初次用錯副本檔名、JSON 檢視初次把 mapping 當 list、rlib 摘要初次假設恰有兩份，都有記錄；僅修正驗收整理，未重跑測試或丟棄結果。rlib 的三個底層命令均成功，不把摘要的 exit 1 說成產品失敗。
- **停車場**：本輪未新增產品停車場；BRIEF 已登記的項目維持原狀。

## 待使用者執行

在使用者本人持有合法材料的受驗快照工作目錄執行；本輪未執行、未處理其輸出，這些 U 項不計為失敗：

1. `cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`
2. `python -m pytest soneflow-py/tests/test_parity_mosqito.py -v`
3. `python private/tools/iso_material_check.py --check`
4. 正常啟用防毒時建置並掃描 release DLL／靜態庫／wheel，記錄產品、版本、產物 SHA-256 與建置指令。

## 沒能驗證的項目與交付邊界

MSRV 三條（第一條遭停止，其餘未開始）、本機 public_api.py --check、本機 FFI test-panic、實際 60 個突變及其命令／結果均未完成。不得把這輪當作完整發布驗收或 PASS。B1 修正後需另行固定快照與驗收決策；本輪不續改、不重測。

Linux/aarch64/macOS 僅依提供的 CI 原始紀錄；遠端設定、tag/release、官方材料與防毒未驗。未開既有驗收內容，因此不對它們的二進位或封存內容作新聲明。交付只含本輪文字與 JSON，不含 wheel/exe/obj/rlib、輸入副本或 ISO 材料。`input-integrity.json` 與 `wheel-provenance.json` 是原始輸入／二進位的 hash；`MANIFEST.sha256` 是去識別化後交付檔 hash，兩者不混用。

交付收尾執行 redact_paths.py，再 --check --strict；實際結束碼與輸出見 commands.md／delivery-checks.json。所有交付檔逐一以 UTF-8 解碼檢查，確認無未涵蓋二進位、ZIP 或非 UTF-8 檔，無 skipped／警告後才產生 MANIFEST。
