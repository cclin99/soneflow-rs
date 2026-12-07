# CI 防漏網階段一：第四輪獨立驗收

**總判定：FAIL——獨立驗收尚未成立。** 固定 commit `6beda5efd34b3598522e49c3ec9c40a31a058349`；交辦日期 2026-12-06（Asia/Taipei）；驗收者 GPT-6 Astra。**已證實的範圍內靜默繞過：0；未解驗收項目 R4-U1：1。** 這是驗收不完整，不是已證實的產品缺陷。

先前「已確認 R4-B1」結論撤回。Cargo 的 package-root 工作目錄使原 repository-root Python 示範不足以證明變異 CI 行為。提出的 GITHUB_WORKSPACE 修正版沒有寫入、沒有執行。協調代理回報工具／模型 cybersecurity-risk flag 中斷該延伸，之後沒有繼續開發或執行 payload；詳見 `retraction.md`。沒有代修、commit、push 或變異 CI dispatch。

| 項目 | 結果 | 證據邊界 |
|---|---|---|
| R4-V1 MSRV | PASS 回歸 | supplied run 47666744080 兩個 Linux Rust 1.88 job，四條 check 均 Finished；1.87 失敗金絲雀沿用；本機為使用者回報，未重跑。 |
| R4-V2 測試清單 | PARTIAL | baseline exit 0；本機 62/62；舊 mutation 30/30 拒絕；新 3 案 exit 2、2、0。第三案只證實 checker 接受，未證實 CI 靜默漏跑。 |
| R4-V3 依賴 | PASS 回歸 | 本輪 cargo-deny 0.20.2 四項 ok、exit 0；BSD-2-Clause／numpy 失敗金絲雀沿用。 |
| R4-V4 產品／CI | PASS 回歸 | 六受保護路徑對 615d65b 零差異；對 9ba105e 僅一 commit、三指定檔。19 jobs 成功，21 個條件 skipped step 集合與前輪相同，無新增豁免。arch/contracts annotations 空，無 Node.js 20 警告。 |
| R4-V5 文件 | PARTIAL | C1/C2 已處理，C3 計數筆誤記錄；逐句核對已交付。同步驟混合命令的執行保證尚未解，不宣稱已被反證。 |
| 完成條件 5 | 未成立 | R4-U1 未解，不能簽 PASS；依交辦二元總判定記 FAIL。 |

## R4-U1：混合命令的實際效果尚未證明

靜態可確認：`require_plain_step` 接受首 token 為 cargo（`tools/ci_test_lists.py:423-424`）；直接計入 test／coverage 才走參數白名單（`:509`、`:553`）；tools 的 unittest parser 使用一般步驟驗證（`:569-574`）。已收集的 `new-mixed-cargo-runner-mutation.diff` 把未計入 Cargo 與計入 unittest 放在同一步驟，checker exit 0。

純 Python runner 示範在 archive 的 **repository root** 執行，只改 archive 測試模組；接著該模組 unittest 為 **Ran 0 tests / OK**、exit 0；gate 仍 exit 0，檔案已還原。這只證明所記錄 cwd 的行為。Cargo 官方文件指出 unit／integration test 在 **package root** 執行，因此變異的相對路徑尚未對實際 CI 驗證；若路徑出錯會使 CI 紅燈，屬交辦排除範圍。沒有執行 Cargo test 或變異 workflow。baseline host／Python／library job 不能補足此缺口。

因此撤回 R4-B1 的已確認缺陷與文件反證宣稱。不存在修正版結果。R4-U1 是驗收限制，不是已證實靜默繞過；不宣稱使用者預定「找到繞過即停止」條件已成立，也未代使用者決定收窄模型。後續探針因風險旗標及協調指示停止。

## 已完成項目

前三輪 30 案全部於 `git archive 6beda5e` 獨立重放，均 exit 1 或 2。5 個文字 metadata 空檔案例依原名手動建立；25 個 patch apply 成功。每案來源 hash、diff、命令與結束碼均保留。新 3 案為重複惡意 defaults（2）、--test 接選項值（2）、混合 Cargo 未解案（0）；沒有第四案或修正版執行。

舊 R3-B1 inline defaults/env 與 R3-B2 --no-run 已拒絕；job 固定寫法／深度規則及直接計入 Cargo 白名單對已測形式有效。不以此冒稱所有執行語意皆封閉。

CI tools 主組 296 tests，含本檔 62；另組 10，皆 OK，且 ci_test_lists: ok。兩 MSRV 四條 check Finished。證據為 supplied exports 並記原始 hash，非重新 dispatch 或即時 API 刷新；.github、deny.toml、Cargo.lock 對 0608a70 不變，歷史金絲雀與 immutable action metadata 明確沿用。

## 更正、停車場、限制

C1 已區分 literal 整行註解與 inline/folded；C2 inline env 已拒絕；C3 為歷史計數筆誤，30 = 24 + 6。C4（驗收者更正）：撤回因 cwd 假設錯誤而過早作出的已確認繞過結論。

P1 維持既有：Buffer DEP0005 非 Node.js 20 警告；duplicate syn 警告伴隨 cargo-deny 四項成功；21 個平台／功能條件 skipped step 與前輪相同。未擴查停車場。

沒有處理 ISO 材料、執行讀 data/ 的工具／測試、iso_material_check、本機 cargo check/test、pytest、代修、commit、push 或 CI dispatch。私人材料檢查若需要，交使用者：`python private/tools/iso_material_check.py --check`。PyYAML 不存在（exit 1），未安裝；annotation 檔首次被誤當單一 JSON 解析失敗，已按兩個帶標籤空陣列正確讀取。前兩次 redaction check 揭露 evidence writer 重寫路徑，僅修正本輪證據寫入器，失敗日誌保留。

風險旗標與未執行修正版列為限制，不當作漏洞證據。前三輪與舊 DONE／tracked 檔案未變。SHA256SUMS.json 遞迴涵蓋本輪所有檔案、僅排除自身；來源 hash 保留原義。superseded 明確保留歷史草稿，以本終版及 retraction.md 為準。
