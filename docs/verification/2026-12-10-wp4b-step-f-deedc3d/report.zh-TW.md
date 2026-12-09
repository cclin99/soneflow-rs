# WP4b 步驟 F 獨立驗收
> 對照／Pair: [English](report.md) · 來源：zh · 同步 2026-12-10

**總判定：PASS。E4.8：PASS（本輪本機範圍）。阻擋 0、環境阻擋 0、更正 1；PF-1～PF-7 保留由使用者裁決。**

受驗固定快照 `deedc3d60b9ded6dc4ecf61bbf69d544c2b5eb55`，基準 `2d40746`。日期依交辦為 2026-12-10（Asia/Taipei）。本報告由指定 Astra 獨立核對當輪來源與當輪執行結果；實作者回報只用作待核對清單。沒有修改受追蹤內容、inputs、交辦檔，沒有 commit/push，也未處理 ISO 材料。

| 項目 | 結果 | 新證據與範圍 |
|---|---|---|
| V1 範圍與逐commit | PASS | 4 commits、13個允許檔案；保護路徑diff空。Rust/Python只改註解，Cargo只改description，CHANGELOG歷史不變。base/c1/c2/c3/final使用不同target目錄。c1/c2/c3各自fmt、clippy、rustdoc -D warnings、doctest、doc_pairs通過；c1額外internals三項、c2額外兩個ARM all-targets clippy、py_compile及hash_gate通過。見commands.json、logs/scope-*.txt、structural-checks.json。 |
| V2 事實1–10 | PASS | V2-facts.md逐條列來源。NEON確有批次快/檢查及串流兩階段；容差僅測試訊號，串流只總響度、批次另比比響度。C/Python沒有強制scalar開關。 |
| V3 各處改動 | PASS | V3-changes.md及完整before/after diff。中英對等、日期2026-12-10、source未變；README實測節、ROADMAP指定歷史、RELEASE第16行均保留。斷言順序註解基準305–308對應最終309–313。 |
| V4 宣稱稽核 | PASS | V4-claims.md共109逐句列，含internals.rs:41；NEON變體確實由internals模組匯出。F64x4共用路徑及intrinsic逐項核對；沒有未驗速度、任意輸入容差、NEON/scalar逐位元相同或未查證差異成因宣稱。 |
| V5 舊說法掃描 | PASS | V5-old.md、V5-avx.md、V5-independent.md逐筆分類；原始輸出保留。沒有範圍外現行文件仍宣稱aarch64僅scalar或NEON未完成。內部註解豁免按BRIEF第2節處理。 |
| V6 本機閘門 | PASS | final兩feature check/clippy（host+兩ARM target）/rustdoc/doctest、fmt、hash_gate、public_api、doc_pairs、redact、ci_test_lists、fnmetrics、arch --skip-crap、tools unittest、py_compile、references全部完成。完整命令、環境、cwd、exit code與stdout/stderr在commands.json與logs；修正執行記在completion-commands.json。 |
| V7 推送後預測 | PASS（程式判斷） | V7-prediction.md核對§5在bd666f1的預測與末尾deedc3d延續。19jobs矩陣、原hash輸出、164references、semver與MSRV判斷未與程式矛盾。尚未取得最終遠端CI結果。 |
| V8 停車場 | PASS（無阻擋） | V8-parking.md逐項PF-1～PF-7。只記錄，未擴大修正或測試矩陣。 |

## E4.8 證明項

| 計畫指定方法／門檻 | 結果 | 證據 |
|---|---|---|
| doc_pairs.py --check通過 | PASS | 各commit doc-pairs及最終doc-pairs-final日誌 |
| redact_paths.py --check docs通過 | PASS | 交付先實際redact，再strict檢查本資料夾及整個docs；strict比計畫門檻更嚴格。delivery-redaction-commands.json與對應logs。 |
| 所列每處不再說aarch64只有scalar | PASS | V3逐處表、V4逐句表、V5三份逐筆分類；BEHAVIOUR-CONTRACTS已明寫NEON且本步驟未動。 |
| diff為文件/註解/description且Unreleased記錄 | PASS | 五個scope logs、完整diff、結構比較；13檔清單見structural-checks.json。 |

本機hash_gate基準、c2、最終的6組synthetic hash輸出及2行asserted逐字一致（hash-comparison.json）。所有doctest每組29通過；tools unittest 334項通過，public_api比對299行一致。這是Windows主機的當輪證據；aarch64 clippy只證交叉編譯，沒有冒充ARM執行。`references`為164且中英一致，不等同本機執行164條契約。

## 更正、原始失敗與工具邊界

更正C-1：ROADMAP中英第65行保留的AVX2「dispatch call sites全在cfg(x86_64)」措辭不精確（PF-2）；實際共用分派在cfg(any(x86_64,aarch64))下。交辦明令保留AVX2句；新增NEON句正確，因此不是本輪阻擋。沒有改來源。

public_api原始命令因CARGO_TARGET_DIR使工具預設doc路徑找不到而失敗；既有runner第一次fallback亦指到doc而不是doc/soneflow。兩次原始結果保留。最後在internals文件之後重新建置default features rustdoc，再以正確doc/soneflow執行既有--doc-dir選項通過；沒有拿internals輸出驗公開API。

首次整個docs的strict檢查看到本輪尚未整理的cargo原始日誌路徑，並非來源新增識別資料；按第4節去識別化後重新檢查本交付資料夾及整個docs通過。原始失敗保留，不冒稱首次即通過。git grep的兩個exit1表示指定範圍無set_force_scalar／stationary SIMD匹配，不是工具失敗。arch的CRAP明確按--skip-crap略過；未把它宣稱為完整CRAP驗證。沒有環境阻擋或需要升權的必要閘門失敗。

## 交付與未執行範圍

全部證據、逐命令exit清單、檔案清單、去識別化後SHA-256在此資料夾。SHA256SUMS.json不列自己；source-hashes.json與input-hashes.json保留原始來源／輸入的hash含義。所有交付檔均是可讀UTF-8文字，去識別化無skipped／警告，人工確認沒有未涵蓋二進位、ZIP或表格材料。

ISO/data測試、private ISO checker、Python材料parity交使用者執行，精確指令與cwd列於scope-and-deferred.md；MSRV、推送後CI待指定後續環境。bench、maturin、pytest、venv與資料生成工具未執行。這些依交辦排除，不算環境阻擋。run48345679523只來自BRIEF-F背景；本輪未看遠端CI原始紀錄，只核對程式與本機結果，不以IMPLEMENTATION-REPORT當證據。
