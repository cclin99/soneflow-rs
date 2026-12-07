# CI 防漏網階段一：第四輪獨立驗收

**總判定：FAIL，1 個阻擋項 R4-B1。** 受驗固定 commit `6beda5efd34b3598522e49c3ec9c40a31a058349`；交辦輪次日期 2026-12-06（Asia/Taipei）；獨立驗收者 GPT-6 Astra。未代修、commit、推送或 dispatch 變異 CI。已觸發使用者預定停止條件：不再修正或擴展探針，威脅模型收窄由使用者處理。

| 項目 | 結果 | 證據邊界 |
|---|---|---|
| R4-V1 MSRV | PASS 回歸 | run 47666744080 兩個 Linux 1.88.0 job，四條 check 均 Finished。1.87 金絲雀沿用第一輪，不重跑；本機 MSRV 為使用者回報通過。 |
| R4-V2 測試清單 | FAIL | baseline exit 0；本機 62/62；舊 mutation 30/30 拒絕；3 個新案例中 2 個拒絕、1 個靜默通過。 |
| R4-V3 依賴 | PASS 回歸 | 本輪 cargo-deny 0.20.2 四項 ok、exit 0；移除 BSD-2-Clause 導致 numpy 失敗的金絲雀沿用，不重跑。 |
| R4-V4 產品／CI | PASS 回歸 | 六受保護路徑對 615d65b 零差異；對 9ba105e 僅一 commit、三指定檔案。19 jobs 成功；21 個條件式 skipped step 與前輪相同，無新增豁免。arch/contracts annotations 為空、無 Node.js 20 警告。 |
| R4-V5 文件 | FAIL | C1/C2 已處理，C3 計數筆誤已記錄；全面保證「會執行／否則拒絕」仍被 B1 反證，另附逐句核對表。 |
| 完成條件 5 | FAIL | 尚有 1 阻擋項；回歸全綠不能豁免。 |

## R4-B1：計入步驟內未計入的 Cargo 命令可清空計入測試

將 tools 的主要 unittest 步驟改成 `run: |`，在原 unittest 命令前加入 `cargo test --lib -p soneflow --config ...`。override 把 `target.x86_64-unknown-linux-gnu.runner` 設成 Python `-c` 執行 `open("tools/test_ci_test_lists.py", "w").close()`。完整可核對寫法在 `new-mixed-cargo-runner-mutation.diff`。

檢查器 **exit 0**、仍把測試檔算成有列，但額外 Cargo 命令未經參數白名單。`require_plain_step` 只看首 token 是 cargo 即接受（`tools/ci_test_lists.py:423-424`）；`require_cargo_args` 只由辨識到計入目標的 parse_test_job／parse_coverage 呼叫（`:500-509`、`:543-553`）；tools 的 parser 對 unittest 驗參數後只呼叫一般 step 檢查（`:569-574`）。因此 R3-B2 的直接計入命令修正有效，同步驟的其他 Cargo 入口仍未封住。R3-B1 的 job 值修正則已擋住舊 inline defaults/env 案例。

**本輪實測：** 清空前 gate exit 0；只在 archive 暫存副本直接執行 runner 的 Python 敘述，exit 0；該測試模組隨後回報 **Ran 0 tests / OK**、exit 0；再次 gate 仍 exit 0。測試檔立即還原。原 baseline 為 62 tests。沒有在本機執行變異中的 Cargo test。

**CI 行為推論：** tools host 是 x86_64-unknown-linux-gnu，該步驟前已有 Python 3.11.18；現有 Ubuntu CI 能編譯／執行 library。Cargo 官方語意是讓 target runner 收到編譯好的可執行檔作為附加參數；Python `-c` 忽略該附加檔名，清空指定模組後正常返回，後面的 unittest 即可能靜默漏掉其 62 個案例。這是文件與既有 CI 支持的推論，**沒有宣稱變異 CI 已實跑全綠**，也沒跑整組 296 tests。見 `mixed-ci-prerequisites.txt`、`mixed-config-parse.json` 與 `semantic-sources.md`。

這正是交辦指定的「沒計入的 Cargo 命令和計入命令在同一步驟」，不是排除項「不跑測試命令的步驟改環境」。變異提交只需改 workflow 文字，不必另外改提交中的產品／測試原始檔。發現後停止新增探針，不代修。

## Mutation 與回歸

| 新案例 | 結束碼 | 判讀 |
|---|---:|---|
| 重複 defaults，第二區塊改 shell | 2 | 固定寫法檢查拒絕 |
| --test 的值接 --no-run | 2 | 名稱／參數驗證拒絕 |
| 計入 unittest 同步驟的未計入 Cargo runner | 0 | R4-B1 |

前三輪 **30/30** 已於 `git archive 6beda5e` 副本獨立重放。5 個空檔案例只有文字 metadata，已在 scratch 依同名手動建空檔，每案後移除；其他 patch 的 git apply 均 exit 0。每案 diff、命令、結束碼與原始 hash 均保留，沒有漏案。

CI tools 主組 **296** tests，包含本檔 **62**；另組 list-tests **10**，皆 OK，並出現 `ci_test_lists: ok`。CI 證據是交付的 run exports，原始 hash 已記錄，沒有當作本輪重新 dispatch。`.github`、deny.toml、Cargo.lock 對 0608a70 不變，因此沿用的金絲雀與 immutable action metadata 均明確標示；六個空白 protected diff、三檔 round diff 均交付。

## 更正、停車場與未執行事項

C1 已修正 literal 整行註解與 folded／inline 註解的差別；C2 inline env 不再繞過 JOB_ENV；C3 是前輪 brief 的計數筆誤，本輪完整 30 = 24 + 6。未另增獨立更正項；不成立的全面執行保證列入 B1／V5。

P1：arch/contracts 仍有既存 Buffer() DEP0005，並非 Node.js 20 警告；cargo-deny 有既存 duplicate syn 警告但四項 ok。未重啟停車場調查。21 個依平台／功能分支的 skipped step 與前輪集合一致，僅 job 匯出順序不同。

未做：不處理 ISO 材料、不執行讀 data/ 的工具／測試、iso_material_check、本機 cargo check/test、pytest、代修、commit、推送或 CI dispatch。本機 MSRV 僅沿用使用者回報。若完整私人 repo 需要材料交付檢查，**交使用者執行**：`python private/tools/iso_material_check.py --check`；本窄範圍無須跑受限制測試。

PyYAML 不存在（exit 1），沒有安裝；變異採現有 YAML literal 寫法，其 shell/TOML payload 已獨立解析。annotations 檔名雖為 .json，實為帶 job 標籤的兩段 JSON，首次解析 exit 1；恢復後保留原文並核對兩空陣列。這些失敗均留存，不冒稱通過。

交付包括中英報告、逐句核對、命令／mutation 清單、CI 摘錄、原始 input/source hash 與前輪完整性。兩次去識別化、skipped／警告判讀、最終未變更檢查與處理後 hash 見 `delivery-audit.json`／`SHA256SUMS.json`。manifest 僅排除自身；原始來源 hash 與去識別化交付 hash 各保留其含義。
