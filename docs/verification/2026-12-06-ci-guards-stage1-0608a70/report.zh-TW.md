# CI 防漏網階段一獨立驗收

日期：2026-12-06（Asia/Taipei）。驗收者：Astra，獨立於實作者。**總判定：FAIL；阻擋 1 項 B1。** 受驗程式未修改、未 commit、未推送。

受驗 `0608a70e1ba3449cf3f2a7c0a2e208717f41f020`；基準 `615d65bd66900285a5e3196ae94608ba2532d203`。供驗 CI `47649905412`；MSRV 金絲雀 `47649908798` / `29ac2ecc8209bef3b18e3a43e1ebbfec92c91919`。金絲雀 Git diff 已獨立確認只有工具鏈 1.88.0 → 1.87.0。

BRIEF 的 SHA-256 為 `819d906e45e6776aee9b65d73cb73622e3c654578b74729e31cc59f5fef42f2c`。其他原始輸入 hash 見 `input-sha256.json`；原始檔未改動。execution-log 僅作待核對說法，本報告依原始 CI metadata/log、固定 Git 物件與新執行結果判定。

## 固定完成條件及結果

完成條件維持 brief 原文意義：1. Linux x86_64/aarch64 的 MSRV 1.88 兩條 locked checks 綠、1.87 金絲雀紅；2. 三類測試清單防漏並拒絕未列新檔；3. permissive 授權 allowlist 現況過、移除 BSD-2-Clause 因 numpy 失敗；4. 六個產品路徑不變、既有 CI 全綠、不加豁免、Node 20 警告消失；5. 獨立驗收無阻擋 PASS。未放寬條件。

| 驗證 | 結果 | 主要證據與界線 |
|---|---|---|
| V1 MSRV | CI 完成條件成立；本機兩項 BLOCKED | 兩個 Linux job 的工具鏈為 1.88.0，兩條 check 各有 Finished。1.87 兩 job 因 rust-version 拒絕而 exit 101，其餘 17 jobs 成功。本機 1.88 的兩條原命令均 exit 101，原因是 Windows os error 5；不是本機通過。1.87 ignore-rust-version 確認 E0658，未忽略則宣告拒絕。 |
| V2 清單防漏 | **FAIL，B1** | 現況 checker exit 0，15/15 單元測試通過。既定金絲雀正確拒絕，但 Python 命令識別把 echo 的字串當成實跑，未執行的新測試可靜默通過。 |
| V3 依賴授權 | PASS | cargo-deny 0.20.2 四項 exit 0；移除 BSD-2-Clause 的副本金絲雀 exit 4，唯一 rejected 為 numpy 0.30.0。CI 也執行四項並成功。 |
| V4 產品及既有 CI | PASS | 僅 6 個預期檔變動；六個保護路徑各 diff --exit-code 為 0 且空白。19/19 jobs success，沒有新增 if/continue-on-error 等豁免。兩份舊 annotations 有 Node 20 警告，兩份受驗 annotations 為空。 |
| V5 文件 | 有更正項，非獨立阻擋 | 四條 CHANGELOG 的 MSRV/授權/v7 接線有證據；清單敘述受 B1 限制。CONTRIBUTING 的 tools 白名單敘述需縮限（C1）。 |

完成條件 2 的基本新增檔金絲雀成立，但 brief 將「檢查可能靜默通過」明列為阻擋；B1 命中此既定規則，因此條件 5 不成立，總判定 FAIL。環境 BLOCKED 不冒稱產品失敗，也不由 CI PASS 代替本機 PASS。

## B1：echo 字串被誤算為 unittest / pytest 實跑清單

位置：`tools/ci_test_lists.py:217–223` 的 `module_args` 搜尋任意位置的 `-m <module>`，未辨識實際執行的命令；`parse_ci:293–304` 把結果合併，R6 在 `373–377`、R7 在 `379–388` 依這份誤判清單通過。

最小重現是在 `tmp` 的 `git archive 0608a70` 副本新增空檔 `tools/test_zz_astra_unexecuted.py`，並只在 tools job 新增一行：

```yaml
- run: echo python -m unittest tools/test_zz_astra_unexecuted.py
```

既有 Rust、coverage、unittest、pytest 清單及本機白名單全部未動。新檔不在任何實際 unittest 命令，也不在白名單；echo 只印字串。checker 卻 exit **0**，輸出 `ci_test_lists: ok`、`tools unittest: 13`。這直接違反 R6 與解析失敗應 fail-closed 的既定契約。證據：`canary-r6-minimal-echo.txt` 與相鄰 `-mutation.diff`。

兩個同根因的對照金絲雀也 exit 0：把兩條 unittest 命令前加 echo（`canary-echo-unittest.*`）；把唯一 pytest 命令前加 echo（`canary-echo-pytest.*`）。後者命中 R7。它們不是新增三個 blocker；B1 為同一個解析根因。未修受驗碼，也未替實作者挑選新策略。

決策紀錄：問題是 Python 模組清單解析是否 fail-closed；事先規則為「若 echo-only 被計入則列既定 R6/R7 靜默通過阻擋，否則排除」；共 3 支副本探針，分析與執行少於 10 分鐘；選擇 B1 阻擋，未翻案。

## V1 的 MSRV 證據邊界

`.github/workflows/ci.yml:256–280` 的 matrix 為 ubuntu-latest / ubuntu-24.04-arm，toolchain 固定 1.88.0，兩條命令均帶 --locked。CI 原始 log 的兩個 host 分別為 x86_64-unknown-linux-gnu / aarch64-unknown-linux-gnu；兩條命令各有 Finished，見 `ci-47649905412-excerpts.txt`。供驗 run 對固定 head SHA 的關係見 `ci-summary.json`。

1.87 CI 金絲雀完成「會變紅」條件，但只證明 Cargo 宣告下限生效，不證明 CI 曾遇到 slice_as_chunks 編譯錯誤；兩個 internals 後續 step 因前一步失敗而 skipped。未加 ignore 的本機命令同樣 exit 101 且列出 rust-version 要求。

本機 `cargo +1.87.0 check --workspace --all-targets --locked --ignore-rust-version` exit 101，實際 E0658 在 `soneflow/tests/common/mod.rs:78:31` 的 slice_as_chunks；這補上「略過 manifest 門檻後，受驗 workspace/all-targets 在本機 Windows 1.87 仍無法編譯」的證據。它不改寫 CI 的失敗原因，也不證明 Linux 兩平台都已獨立走到同一錯誤，不證明產品 library 本身必須 1.88，不建立所有更早 Rust 版本的完整下限曲線。未執行任何測試二進位。

本機 1.88 workspace check：exit 101，crossbeam-utils build-script-build 無法執行（os error 5）；internals check：exit 101，crossbeam-utils 已產生的 exe 無法 link/copy 成 build-script-build.exe。限定診斷確認帶 hash 的 exe 存在、目標檔不存在、工具鏈 host 正確，未發現 RUSTC/target overrides。未改 ACL、防護設定或工具鏈，也未重跑以覆蓋原失敗。這兩項是 **BLOCKED（環境）**；CI 的 Linux 成功仍獨立成立。證據 `msrv188-*.txt`、`local-environment-diagnostic.txt`、`rustc188.txt`。

## V2 規則對照與金絲雀

| 契約 | 靜態對照 | 執行結果 |
|---|---|---|
| R1 Rust 每檔恰在 CI 或白名單 | 334–343 | 未列 Rust 空檔 exit 1，R1 |
| R2 required-features 分組 | 308–311、345–352 | 單元測試覆蓋 internals 被搬入 integration 及反向違規，均通過預期拒絕斷言 |
| R3 run/collect 相同 | 354–358 | 刪 collect 的 api_errors，exit 1，R3 |
| R4 coverage 與 test union 相同 | 360–365 | 只刪 arch coverage 的 api_errors，exit 1，R4 |
| R5 白名單存在且不入 CI | 367–371 | 單元測試覆蓋不存在與誤入 CI，均拒絕 |
| R6 tools 全列 | 373–377 | 單純未列新檔 exit 1；echo 假命令漏洞 B1 |
| R7 pytest / local-only | 379–388 | 單純未列新檔 exit 1；echo 假命令漏洞 B1 |
| 解析失敗 / 重複 | 226–305、324–332 | 改語義 --step hash-gate → renamed，exit 2；collect 重複 api_errors，exit 1 |

現況統計：integration 12、internals 8、hash-gate 1、annexb_validator 1；兩 coverage 各 22；local-only Rust 6；tools unittest 12；pytest 4、local-only Python 1。只解析檔名及 CI 文字，不執行這些測試。CI tools job 原始 log 含新 15 個測試結果，整批 249 tests OK，另 checker 顯示 ok。

## V3、V4、V5 核對

`deny.toml` 採 cargo-deny 0.20.2 可接受的 v2 allow 語法；允許 MIT、Apache-2.0、Apache-2.0 WITH LLVM-exception、BSD-2-Clause、Unicode-3.0，無 GPL 系，沒有 exclude-dev。第 1 行與實際四項命令一致。四項都顯示 ok；既有 syn 重複版本警告未被隱藏，列停車場 P1。`canary-license.txt` 僅有 numpy 0.30.0 的 rejected，未增加第六項允許授權。venv 的 numpy 2.4.6 / scipy 1.17.1 是 Python 套件；此授權金絲雀針對 Rust crate numpy 0.30.0，兩者不可混淆。

受保護路徑依序見 `protected-1.txt` 至 `protected-6.txt`：soneflow/src、soneflow-ffi/src、soneflow-py/src、soneflow/public-api.txt、soneflow-ffi/include、Cargo.lock。`diff-stat.txt` 僅 ci.yml、CHANGELOG、CONTRIBUTING、deny.toml 與兩支新 checker/test 檔；`diff-ci-docs.txt` 沒有新增豁免或條件跳過。既有條件 step 的平台 skip 不算新增豁免。

CHANGELOG Unreleased Tools 四條逐項：MSRV 接線成立且 Linux CI 通過；清單接線存在、普通漏列會失敗，但不能視為不存在 B1；依賴 permissive allowlist 成立；download-artifact v7/Node24 成立。CI 解析的 action SHA 為 `37930b1c2abaa49bbe596cd826c3c89aef350131`，以官方該 SHA 的 action.yml 確認 `using: 'node24'`，原始 bytes SHA-256 在 `action-runtime.json`，未把動態 tag 當固定證據。[官方 action metadata](https://raw.githubusercontent.com/actions/download-artifact/37930b1c2abaa49bbe596cd826c3c89aef350131/action.yml)。

新增 CI 註解核對：三個 crate 的 rust-version 均 1.88；其他 Rust jobs 使用 stable；兩條 cargo check 覆蓋指定 all-targets 與 internals，且不執行 tests；Linux 兩架構成立；target_os=macos 僅出現在測試模組，見 `platform-cfg.txt`；PyO3 的 Python interpreter setup 有接入。Windows「release 時本機確認」是流程敘述，本輪無歷史發版確認證據，不能用作此次 Windows 1.88 通過證明。防漏註解應按本輪三類清單的範圍閱讀，且受 B1 限制。

**C1（更正項）**：`CONTRIBUTING.md:69–74` 對三類檔一律給「列 CI 或加入 local-only」二選一，但本快照僅有 LOCAL_ONLY_RUST / LOCAL_ONLY_PY；tools 沒有白名單，R6 強制列入。請文字明列 tools 測試必須進 unittest 清單；這是文件不精確，不使目前正確列出的測試被跳過。CHANGELOG 的概括說法也應避免使人誤以為 tools 已支援本機例外。

**P1（停車場）**：cargo-deny 現存 syn 兩版本 warning；不屬授權 allowlist 失敗，未改 bans 政策。**P2（停車場）**：R3 明確排除 annexb_validator 與 cli example 的 collect，其他未納入這三類清單的測試範圍不在此次契約；未擴張矩陣。

**P3（停車場）**：供驗 CI cargo-deny 輸出另有 `warning[yanked]`，指向 pin-project-lite 0.2.17；這輪本機 deny 未重現此警告。兩次 CI 四項仍為 ok，且 Cargo.lock 與基準零差異，故保留為既有依賴觀察，不宣稱它目前仍被 yanked，也不在本輪更新依賴。

## 執行與交付界線

`commands.json` 逐一保存主要命令、cwd、exit code、耗時；`additional-commands.json` 為 Git 與 toolchain 補充；每份命令輸出首行亦帶 exit code。金絲雀皆在 tmp 的 archive 副本。`status-initial.txt` 與 `status-after-gates.txt` 為空的 porcelain；交付後只新增本輪 docs/verification 目錄，受驗 tracked 內容不動。

沒有讀 ISO 官方材料、data、private 或舊 docs/verification；沒有執行 cargo test、pytest、annexb/annexb_validator 二進位（含 --list）、golden 測試或任何資料產生器；沒有執行 iso_material_check。一般 AGENTS 的私人工具交付檢查在 brief 明確交使用者：於有私人工具的本機 repo 執行 `python private/tools/iso_material_check.py --check`；這個隔離 clone 沒有 private，代理不得代跑。本輪未聲稱 ISO 符合性、數值正確性或 runtime 驗收。

所有交付只含 UTF-8 文字（md/json/txt/diff），無二進位、ZIP、工作簿或官方程式片段；編譯錯誤中自己的 Rust 測試 helper 不是官方程式。去識別化、skipped/警告檢視與人工補查記錄於 `delivery-audit.json`。`SHA256SUMS.json` 為去識別化後的交付檔 hash，刻意不對自身循環雜湊；candidate-source-sha256 記錄固定 checkout 工作檔 bytes（含本機換行），不是 Git blob object ID；原始輸入/action metadata hash 保留原始 bytes 的意義。沒有把副本宣稱與原始日誌位元相同。
