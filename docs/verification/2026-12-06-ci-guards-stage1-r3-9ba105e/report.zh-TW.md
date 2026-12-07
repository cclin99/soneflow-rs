# CI 防漏網階段一：第三輪獨立驗收

**總判定：FAIL。阻擋 2 項。** 受驗 commit `9ba105e89f8e68e828a65718fe1d334701daa1f9`，日期 2026-12-06（Asia/Taipei），驗收者 GPT-6 Astra。僅驗收，未修改產品、未提交或推送。

| 檢查 | 結果 | 證據與界線 |
|---|---|---|
| R3-V1 MSRV | PASS | run 47662371535 的兩個 Linux MSRV job 成功，各兩條 check 均 Finished；1.87 金絲雀沿用第一輪 run 47649908798，兩個 MSRV 失敗；`.github` 自 0608a70 零差異。Windows 本機為「使用者自跑，回報通過」，本輪未重跑。 |
| R3-V2 清單防漏 | FAIL | 真實 ci.yml exit 0，48/48 unittest 通過，全部 24 個既有案例拒絕；但兩個新案例靜默 exit 0。 |
| R3-V3 授權 | PASS | 新跑 cargo-deny 0.20.2 全四類 exit 0；BSD-2-Clause 移除金絲雀沿用第一輪 exit 4、numpy 被拒絕。deny.toml 與 Cargo.lock 未改。 |
| R3-V4 產品／CI | PASS | 六個保護路徑相對 615d65b diff 全空；相對第二輪只改指定三檔；19/19 job 成功，無新豁免；arch/contracts annotations 各空陣列，無 Node.js 20 警告。 |
| R3-V5 文件 | FAIL | 「只接受固定寫法」與「計入即實跑」的保證被阻擋案例否證；另有三項更正。 |
| 完成條件 5 | FAIL | 獨立驗收存在阻擋，不能以基準綠燈替代。 |

## 阻擋項

**R3-B1：job 的 inline defaults 可繞過 shell 白名單。** 在 `tools` job 的 `runs-on` 後只加一行 `defaults: {run: {shell: "echo {0}"}}`，`ci_test_lists.py --check` 仍 exit 0，仍計入 12 支 unittest 檔。PyYAML 6.0.3 解析確認此為有效巢狀 mapping；兩個 unittest 步驟都沒有明確 `shell` 覆寫。依 [GitHub job defaults 與 custom shell 規則](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#custom-shell)，runner 將暫存腳本路徑代入 `{0}`，`echo` 只印路徑，測試內容不會執行。這是寫在所在 job 內的直接繞過，非未計入步驟改環境，也非平台外部輸入。

根因：`tools/ci_test_lists.py:386-415` 接受 `defaults` 鍵，但只往後讀子行並檢查以 `shell` 開頭者；同一行的 mapping 完全未驗證。證據：`new-defaults-flow-shell-mutation.diff`、同名 `.txt`、`defaults-semantics.json`、`semantic-sources.md`。未推送這個 mutation 或執行變造 CI；實際 runner 效果是由文件與解析結果確立的語義推論。本機 inert echo 示範因 Windows 環境錯誤無法啟動，不冒稱跑成功。

**R3-B2：cargo 的 `--no-run` 仍被當成實跑。** 將 `cargo test --test hash_gate -- --nocapture` 改為 `cargo test --no-run --test hash_gate -- --nocapture`，檢查仍 exit 0。根因：`require_plain_step` 只接受程式 token 為 cargo，`parse_test_job` 依 `--test` 判定，不檢查禁止執行的 cargo 參數（`tools/ci_test_lists.py:376-380,419-440`）。[Cargo 官方文件](https://doc.rust-lang.org/cargo/commands/cargo-test.html#test-options) 明定 `--no-run` 只編譯、不執行。證據：`new-cargo-no-run-mutation.diff` 與 `.txt`。沒有跑本機 cargo test；這不是宣稱整條 CI 沒有任何其他 job 執行 hash_gate，而是清單工具把這個沒有執行測試的計入命令當成實跑，已符合本輪威脅範圍。

## 既有與新案例

前兩輪 B2 的尾端 shell token、B3 的引號／空白 guard 鍵均被拒絕，修正對這些根因有作用，但白名單沒有覆蓋所有入口。實際 21 個既存 diff（第一輪 7、第二輪 14），另加第一輪 3 個僅記在 mutations.json 的空檔案例，合計 **24/24** 都 exit 1 或 2。brief 所寫 23 對應第一輪九列 ledger 加第二輪十四案，少算另外保存的 minimal-echo diff；本輪沒有省略。詳見 `mutation-inventory.md` 與 `replay-results.json`。空檔說明不是 git 新增檔 patch，已在隔離副本明確建同名空檔後執行。首次 helper 去除 diff 尾端空白造成 apply exit 128；保留原始 context 後完整重放成功，失敗紀錄亦保留。

| 新案例 | exit | 判讀 |
|---|---:|---|
| inline defaults / echo shell | 0 | R3-B1 阻擋 |
| cargo --no-run | 0 | R3-B2 阻擋 |
| pytest --co | 2 | 正確拒絕收集但不執行的參數 |
| YAML 多文件 `---` | 2 | 正確拒絕非固定形式 |
| env Python 前綴 | 2 | 正確拒絕非固定前綴 |
| job inline env / PYTHONOPTIMIZE | 0 | C2：名稱白名單與文件不符；本案沒有證明漏跑，不增列阻擋 |

真實清單與 ci.yml 一致：hash-gate 1、integration 12、internals 8、validator 1；兩個 coverage 各 22；tools 12；pytest 4；local-only Rust 6、Python 1。只比對命令與檔名，未執行或開啟 ISO 測試材料。CI tools 主組 **282** 個 unittest（其中本檔 **48** 個），另組 **10** 個，均 OK，清單檢查印 `ci_test_lists: ok`。詳 `ci-tools-excerpts.txt`；不能將 48 個本檔測試誤寫成 CI 總數。

## 文件逐項核對與更正

| 受驗句意 | 判定 |
|---|---|
| CONTRIBUTING 新檔需列入，tools 無 local-only | 成立；三類漏列金絲雀均被拒絕 |
| Rust／binding 的不能在 CI 執行者可列 local-only 並說明 | 成立；與程式兩個表相符 |
| CONTRIBUTING 只計入實跑且其餘固定形式外一律拒絕 | 不成立；R3-B1、R3-B2 |
| CHANGELOG Tools：MSRV 1.88 兩種 Linux、all targets 與 internals | 成立；目前 CI 證據 |
| CHANGELOG Tools：清單一致／local-only 規則 | 清單集合比較成立；「命令會實跑」保證不成立 |
| CHANGELOG Tools：依賴授權 allowlist | 成立；deny.toml 與本輪 cargo-deny |
| CHANGELOG Tools：download-artifact v7 使用 Node.js 24 | 成立；本輪解析到第一輪已查證相同 action SHA 37930b1；Node 24 metadata 明確標為沿用 |
| docstring R1–R7 集合規則、位置參數白名單、先設定 Python 變數 | 基準與測試支持；不代表完整執行語義已封閉 |
| docstring 固定鍵／預設 shell／JOB_ENV 保證 | 不完整；inline mapping 未驗，見 B1、C2 |
| docstring 非測試步驟可改環境的已知限制 | 描述正確且屬範圍外；本輪沒有開新矩陣驗它 |

C1：docstring 與 CONTRIBUTING 廣稱「no comments」，但 `step_commands` 在 literal block 會略過整行註解；真實 coverage 步驟就有此類行。應區分整行註解與已禁止的行尾註解，這個文字誤差本身不是漏跑證據。

C2：`env: {PYTHONOPTIMIZE: "1"}` 在計入 job 仍 exit 0，和 job env 名稱必須來自 JOB_ENV 的說法不一致；僅確認 allowlist 不完整，不推定本案測試完全未執行。

C3：歷史 mutation 總數應按實際交付清單說明 24，見上。CONTRIBUTING 的非本階段內容未做全面產品／ISO 重新驗證；此表只審本階段相關段落，未擴大驗收。

## 停車場、限制與交付

P1：arch/contracts 日誌另有 Buffer() 的 DEP0005 棄用訊息，與本門檻指定的 Node.js 20 warning 不同；未因此展開修復。既有 syn 重複版本 warning 依原設定允許（cargo deny 仍全四類 ok），不算新增豁免。CI composite action 的 skipped 分支與測試說明中的 skipped 字樣不是 unittest 被跳過；詳 `inspection-audit.md`。

兩條 Windows MSRV 是使用者回報通過，1.87 與授權金絲雀是清楚標示的沿用證據。CI 核對使用提供的 run 匯出、日誌與 annotations，沒有重新觸發 workflow。Git for Windows 的 help pager／inert echo 有環境錯誤，記錄原退出碼及警告；不影響已由官方文件支持的語義判讀。

禁止的 ISO 材料、data/、本機 cargo check/test、pytest、iso_material_check 均未處理或執行。ISO 私有檢查若需要，**交使用者在自己的完整 repo 執行**：`python private/tools/iso_material_check.py --check`。不修改受驗程式碼、不修阻擋、不 commit、不 push；後續由使用者決定。

交付含命令與退出碼、全部 mutation、CI 摘錄、來源／輸入 hash、前兩輪保留 hash、去識別化結果與 `SHA256SUMS.json`。清單對應去識別化後交付版本；原始輸入／來源 hash 保留原義。完整性與 redaction 實際結果見 `delivery-audit.json`；manifest 排除自己以避免自參照。報告、證據與命令中的路徑以 placeholder 表示。
