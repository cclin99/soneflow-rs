# WP3 尖銳度獨立驗收第二輪 — 2026-12-05

**總判定 PASS。** R1、R2、R4 成立，R3、R5 無新阻擋；B1 已封閉，C4 新措辭核對成立。阻擋項0，非阻擋措辭釐清C1一項，前輪停車場仍保留。V1–V4 為「沿用第一輪（R2 成立）」，不重判數字。U 交使用者本人，未由本輪獨立驗證。

| Item | Result | Evidence |
|---|---|---|
| R1 | PASS | B1 closed; five properties across five documents |
| R2 | PASS | 2 commits, 3 documentation files, +16/-2; product inputs unchanged |
| R3 | PASS, no new blocker; C1 clarification | C4 matches input-taint and computed-frame/fallback distinction |
| R4 | PASS | 17/17 CI jobs success; 159 references; local documentation gates exit 0 |
| R5 | PASS, no new blocker | Equivalent bilingual wording; no new measured number or DIN conformity claim |
| V1-V4 | Carried forward from round 1 (R2 established) / 沿用第一輪（R2 成立） | No new numerical judgment |
| U | User only, not independently verified / 待使用者本人 | No restricted test/material processing |


## 固定範圍與證據邊界

Candidate / 受驗：`e52e65872d7ee93dcbfa50942d52ad2bd3291ed1`；previous / 前輪：`79f414e43084f429e5e583e90081b706feaf6ee3`；baseline / 基準：`9c0a43b63a7ff17a088010cd8872dea207ec6949`。BRIEF-r2 SHA-256：`309e1d10e2f29e81a1e1fad1ce69eea967204d4d11fc5b055c0e207cfb892493`。Prereg SHA-256：`1002c80751e02262fcbb801fff72e7ec8c3ca91c263841dae5dae5075a45fbfe`。

HEAD 相符，初始 status/remotes 空白。五項固定結果是 R1 文件封閉、R2 沿用依據、R3 計算次數措辭、R4 當前 CI／文件閘門、R5 新文字。範圍只有 204de6700992bd9480f6d7876ed514550d11d530 與 e52e65872d7ee93dcbfa50942d52ad2bd3291ed1 兩個 commit、CHANGELOG.md 與 BEHAVIOUR-CONTRACTS 中英三檔，+16/−2。逐位元內容比較與行號都取 LF Git blob。本輪沒有改產品、操作 remote，沒有任何 cargo、bench、wheel 建置、pytest、T13、mutants 或 ISO 材料檢查器執行。只用既有 venv-py Python 跑允許文件／驗證腳本；讀兩份公開 MoSQITo 原始碼而未執行。未使用舊建置或 wheel。

## R1、R5：B1 封閉

下表為受驗 commit 的行號；逐句原文見 source-review/property-matrix.json：

| Property / 性質 | README EN | README ZH | CONTRACTS EN | CONTRACTS ZH | CHANGELOG Unreleased |
|---|---|---|---|---|---|
| Onset peaks / 起音尖峰 | 240 | 240 | 91 | 91 | 35, 36, 37 |
| N < 0.1 -> S = 0 / 低響度正零 | 239 | 239 | 77, 90 | 77, 90 | 31, 32 |
| MoSQITo stationary difference / 穩態差異 | 239 | 239 | 90 | 90 | 33, 34 |
| DIN implementation and MoSQITo agreement / 對外說法 | 236 | 236 | 71, 97 | 71, 97 | 13, 14, 15 |
| Unsupported target / 平台限制 | 253 | 253 | 98 | 98 | 38, 39 |


CONTRACTS EN/ZH 是 docs/BEHAVIOUR-CONTRACTS.md 與 docs/BEHAVIOUR-CONTRACTS.zh-TW.md。對外說法一列合看第71行 DIN 章名與第97行 MoSQITo 一致性敘述，沒有宣稱經驗證符合 DIN。CHANGELOG 只有英文，符合 DOCUMENTATION-LANGUAGE-POLICY.md:36。

兩份契約在 §7 表格之後第88–91行補模型性質，在 §8 第98行補平台限制；CHANGELOG Unreleased 第38–39行補平台限制。B1 所缺內容已在每個指定文件補齊。

低響度對上 core/sharpness.rs:26–35：n<0.1 在除法前回正零。公開 MoSQITo 的 sharpness_din_st.py:115–121 呼叫公式，sharpness_din_from_loudness.py:140–146 先除以N，S.size==1 時不執行低N歸零。因此合法穩態0<N<0.1照公式，合法穩態零響度以0/0得到NaN。這是讀碼結論，沒有重跑數值。起音尖峰說明對上 README:240，以及串流先計比響度、總響度再時間加權的順序。

平台方面，numeric_guard.rs:303–316 在 x86_64/aarch64 以外回 None，126–131轉 Unknown，stream/mod.rs:384–399轉 UnsupportedEnvironment。尖銳度push／flush在362／556行呼叫同一檢查，quality push 在251行亦然；既有引數錯誤仍依文件順序先回報。本輪不宣稱在不支援架構上實跑。

新增中英句子語意對等；數字是既有0.1 sone門檻、架構名稱與參考版本，不是新耗時或量測結果。未發現新增DIN符合性宣稱或與行為矛盾的文字。R1、R5成立，無新增阻擋；R3的非阻擋措辭釐清C1另列下方。

## R2：V1–V4 沿用

指定受保護路徑diff exit 0：三crate、測試、工具、workflow、Cargo manifests/lock、README與ROADMAP兩語都沒變。逐commit檔名確認第一個改三份文件，第二個只改契約兩語。include_str/include_bytes搜尋只找到無關的自有fixture，沒有把變更文件嵌入crate。文件名稱引用只有PR checklist及contract checker；Cargo／pyproject設定沒有將變更文件當成數值或wheel輸入。文件閘門預期會讀／檢查文件，已在R4核對。

因此 V1–V4 **沿用第一輪（R2 成立）**，保留原證據邊界與限制。前輪 `2026-12-05-wp3-sharpness-din-79f414e` 完全未改；其878檔清單集合與每筆雜湊已唯讀核對。前輪MANIFEST SHA-256：`f575395a90a4c987966f4662c77552fa30af33de2a4b1ce66f2db5aabfe0c284`。本輪沒有新效能、T13、雜湊凍結或wheel身分結果；前輪瀏覽器／使用者活動限制仍隨證據保留。

## R3：C4 計數措辭

兩語第82行的新句子對上 emitter.rs:400–421：只有要求尖銳度的輸出tick才要求比響度，該slopes分支算一次。emit_d0:467–473與emit:547–562在輸入已tainted時略過計算、n=0，再由frame_sharpness使S=0。

FAULT_FALLBACK 是另一層可見性決定：492–505及585–601行會因該降採樣區間含故障，將已計算的輸出tick之可見n強制為0；比響度可能已算一次，S仍為0。新句子將它歸於有計算的frame，沒有說所有fallback都略算。checked計算若在advance_checked／validate_core失敗（518–522行），尚未到slopes，沒有產生該frame的總響度值，因此不是「響度有計算」而各算一次的集合；錯誤分支將其污染化並寫n=S=0。若slopes已完成而後續TW／phon檢查失敗，總響度及比響度已算一次；它是計算後失敗，不是進入時已tainted的略算分支。「由受污染數值寫出」對應進入時的tainted分支，不能由最後的fallback/taint旗標或n==0反推沒計算。

既有T7b在sharpness_tests.rs:861–885用乾淨tone，對legacy/quality斷言0次，對尖銳度斷言計數等於寫出frame數，兩種路徑都涵蓋；與新文字相容。沒有新增或重跑測試。R3無新阻擋，完整分支推導見source-review/review.md。

## R4：當前CI與本機文件閘門

原始來源為inputs2/ci/run-47482796209-e52e658.log及同名.jobs.txt；另存其雜湊與原始行號。**17/17 jobs全部success**，每個job日誌都有受驗checkout SHA。判定不採claude-check-r2.md自述。

| Raw CI evidence | Result | Original log lines |
|---|---|---|
| contracts | matched 159/159 references | 13964 |
| tools | 234 tests + 10 tests | 5827, 5918 |
| arch | cycles/layers/unruled/unsupported/crap/size/forbid PASS | 13630-13636 |
| semver | 229 pass, 31 skip; no semver update required | 4955-4956 |
| py macOS / Windows / ARM Linux / x86 Linux | 84 passed each | 9621 / 10883 / 11594 / 12307 |
| test ubuntu-latest, arch | old scalar+AVX2 x Zero/MosqitoTail asserted; sharpness scalar+AVX2 asserted | 4147, 4152 / 13418-13419 |
| test ubuntu-24.04-arm, coverage-aarch64 | old scalar x Zero/MosqitoTail asserted; sharpness scalar asserted | 1779, 1781 / 867, 869 |


上述原始行的 asserted 清單原文：

```text
x86 old: hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
x86 new: sharpness hash gate: asserted ["scalar", "avx2"]
ARM old: hash gate: asserted ["scalar", "scalar mosqito_tail"]
ARM new: sharpness hash gate: asserted ["scalar"]
```


semver的31個skip不算pass。四平台Python數量只代表提供的CI證據，本輪沒有在本機跑Python測試。

只import contract_tests.references()，對前／後commit×中／英文Git blob得到四組**159**引用，集合完全一致。本機doc_pairs --check exit 0、`ok`；redact_paths --check --strict docs exit 0、`clean`。限定路徑節號grep僅有正確的開頭§8／§9引用；git diff --check exit 0。每條指令、exit與tail見commands/。未開repo/docs/verification既有檔案；明文授權的docs掃描僅看退出碼與摘要。

## 更正、停車場、限制與待使用者執行

新增阻擋0；非阻擋釐清C1：文件第82行「響度有計算」應理解為已到達slopes而產生總響度，不是僅進入calculate函式。文字沒有明說失敗階段，讀者可能混淆；本報告將此解讀與各分支證據寫清楚，不把「最多一次」拿來取代「各一次」命題。此為可讀性歧義，沒有改變產品輸出、既有測試或效能契約，未代修，由使用者決定是否另行澄清。前輪停車場原樣保留：18／17 jobs用字、七個訊號／九路徑對「八個」、T13 signed-zero與空類別措辭；未代修、未加進本輪矩陣。不需要另開決策探針或產品實作。

本輪是依固定來源、前輪保留證據及當前原始CI紀錄所做的針對性複驗，不是重新驗數值或實跑不支援架構。交辦者有代述使用者已跑授權資料測試，但不是本輪獨立證據；U仍由本人處理。以下明示cwd／manifest，僅交使用者執行。代理沒有讀或執行ISO標準本文、官方程式、Annex訊號／工作簿、衍生Annex golden或禁止測試。

```powershell
# USER ONLY: replace <licensed-checkout> with the user's own licensed-data checkout.
# Rust command may run from any cwd because the manifest path is explicit.
cargo test --manifest-path "<licensed-checkout>/soneflow/Cargo.toml" --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# Python commands: cwd must be the licensed checkout root; use its own Python environment.
Set-Location -LiteralPath "<licensed-checkout>"
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```


去識別化及完整性實際結果見redaction.md；最終MANIFEST涵蓋處理後全部檔案、排除自身。原始輸入／來源／前輪清單雜湊保留原義；上層SUMMARY另存SHA-256。前輪交付目錄保持不變。

最終交付檢查：去識別化寫入與 --check --strict 實際 exit 0；skipped／警告／非UTF-8／binary：0。每個變更檔diff均符合官方替換，兩語表格與最終來源身分一致。
