# CI 防漏網階段一：第二輪獨立驗收

**總判定：FAIL。原 B1 的三個既有案例已關閉；C1 文件更正已關閉。新增兩個阻擋：B2 shell 命令邊界、B3 第一層 YAML guard 鍵辨識。** 不修改受驗碼、不 commit、不推送。

日期：2026-12-06（Asia/Taipei）；驗收者：Astra。固定受驗 `127633a56e2144be3fbd30d4eaee931e2f181613`；首輪 `0608a70e1ba3449cf3f2a7c0a2e208717f41f020`；產品基準 `615d65bd66900285a5e3196ae94608ba2532d203`。新供驗 CI：`47656528270`，head SHA 已獨立核對。BRIEF-r2 SHA-256：`b4372899159359c80e521df2945c17cd007d807802ea64297b8bc6768041e4fd`。execution-log-r2 僅作待驗說法。

五個完成條件未變：MSRV、三類測試清單防漏、permissive 依賴授權、產品與 CI 不變、無阻擋的獨立驗收。開工前已寫於 `scope-and-decisions.md`。本輪只驗 brief 的修正與回歸；不以新增停車場項目擴張矩陣。

## 各項結果

| 項目 | 判定 | 新證據與界線 |
|---|---|---|
| R2-V2 | **FAIL：B2、B3** | 22/22 單元測試及真實 ci.yml exit 0；首輪三份 echo mutation 原樣重放皆 exit 2。六個預先列出的同類探針中，五個違規被錯誤接受。普通抽樣回歸正確拒絕。 |
| R2-V5 | **C1 已關閉** | CONTRIBUTING 69–76 與 CHANGELOG Tools 已寫明 tools 無 local-only 選項，只有 Rust/binding tests 可依原因入白名單。其執行政策文字清楚，但宣稱只計實跑／無 guard 的實際強制力仍受 B2/B3 阻擋，不另重列 C1。 |
| R2-V1 | **CI PASS；本機 BLOCKED** | 新 CI 兩個 Linux job 的兩條 check 都 Finished；本機兩條 1.88 初試及各自換新 target 的一次重試皆 exit 101，Windows os error 5。未把 CI 成功冒稱本機成功。 |
| R2-V3 | PASS（回歸範圍） | cargo-deny 0.20.2 四項 exit 0；deny.toml / Cargo.lock 未改。BSD-2-Clause 金絲雀沿用首輪證據，未在本輪重跑。 |
| R2-V4 | PASS | 相對首輪僅四個指定檔變動；六個保護路徑對產品基準皆空 diff、exit 0；新 CI 19/19 jobs success，workflow 無新差異/豁免，arch/contracts annotations 皆空。 |

完成條件 2 的「不可靜默通過」被 B2/B3 違反，條件 5 因此不成立。兩個本機環境 BLOCKED 不另冒稱產品缺陷，但仍是未完成的指定本機驗證。

## 原 B1：三個既有案例已關閉

直接取首輪交付的三份 mutation diff，以 `git apply --ignore-space-change` 原樣套入 `git archive 127633a` 的各自新副本；三次 apply exit 0。必要的新空檔依原案例建立，其他清單不改。重放結果：

| 原案例 | 新結果 |
|---|---|
| canary-r6-minimal-echo | exit 2，拒絕 echo 後的 unittest |
| canary-echo-unittest | exit 2，拒絕 echo 後的 unittest |
| canary-echo-pytest | exit 2，拒絕 echo 後的 pytest |

`module_args:227–237` 現在確實要求 Python token 與 `-m` 在開頭；`is_collect:240–249` 同樣要求直譯器開頭。新增的 echo collect 及一般 if/continue-on-error 案例在 22 個單元測試中通過。此結論只關閉原三個具體案例，不將單一前綴檢查視為完整 shell 語義證明。

## B2：合法 Python 前綴後的 shell 命令被一併算入

新位置：`tools/ci_test_lists.py:158–161`、`165–195`、`227–235`；計入點 `344–361`。`shlex.split` 的輸出沒有被依 shell 控制運算子分成命令，`module_args` 看到合法前綴後將其後非旗標 token 全部收作測試清單。

最小例：新增空的 `tools/test_zz_r2_unexecuted.py`，只把既有單行改為：

```yaml
- run: python -m unittest -v tools/test_list_tests.py ; echo tools/test_zz_r2_unexecuted.py
```

新檔只在 echo 中，unittest 只跑原本 test_list_tests.py。checker 卻 exit **0**，輸出 `tools unittest: 15`，連分號與 echo token 都被算入。證據：`d1-semicolon-tail.txt`、`d1-semicolon-tail-mutation.diff`。

同一根因在既有 `|` pytest 區塊也重現：在 pytest 命令後接 `&& echo tests/test_zz_r2_unexecuted.py` 並新增該空檔，checker exit **0**，pytest 計數由 4 變 5；新檔沒有傳入真正的 pytest 命令。`d1-and-tail-pytest.*` 保存證據。反向對照 `false && python -m unittest <新檔>` 正確 exit 2（`d1-and-before.txt`）。因此修正能擋命令前綴，不會擋尾隨的另一個 shell 命令。這屬 brief 明列的 `;`/`&&` 與單行/`|` 寫法，不是擴張規格。

## B3：第一層 YAML guard 的合法鍵寫法漏判

新位置：`tools/ci_test_lists.py:252–259`，呼叫點 `262–277`。`guards` 的縮排比較在一般結構中只看第一層，能避免將正常更深層 env 或 run block 內容當成 guard；但是只用 startswith("if:", "continue-on-error:")，沒有解讀鍵的 YAML 字串或冒號前空白。

| 變形 | 實際第一層設定 | checker |
|---|---|---|
| 新增測試 step 使用 `'if': false` | 新測試 step 被略過 | **exit 0**，tools 計數 13 |
| tools job 使用 `"continue-on-error": true` | 允許計入 job 失敗 | **exit 0** |
| tools job 使用 `if : false` | 整個 tools job 被略過 | **exit 0** |

最小新增 step：

```yaml
- 'if': false
  run: python -m unittest tools/test_zz_r2_unexecuted.py
```

這不是把字串放在註解或深層 env。為排除無效 YAML 誤報，對這三份既有 mutation 用只安裝於 tmp 的 PyYAML 6.0.3 讀取，結果明確得到 step `if=False`、job `continue-on-error=True`、job `if=False`（`yaml-guard-semantics.json`）。這只確認 YAML 第一層語義，不宣稱曾推送或執行這些 mutation 的 GitHub Actions。沒有修改產品依賴；venv 的 pip freeze 仍只有 numpy/scipy。

這違反本輪明定「計入的命令所在 step/job 有 if 或 continue-on-error 就解析失敗」的契約。三個 B3 變形皆有各自 mutation diff 與輸出，名稱以 `d2-` 開頭。

## 回歸、文件與 CI

普通金絲雀抽樣：R1 新 Rust 檔、R6 新 tools 檔、R3 collect 少 api_errors、collect 重複 api_errors，皆 exit 1；語義 --step hash-gate 改名 exit 2。現況清單仍為 integration 12、internals 8、hash-gate 1、annexb_validator 1、兩 coverage 各 22、Rust local-only 6、tools 12、pytest 4/local-only 1。這些只是檔名解析，沒有執行上述 Rust/binding 測試。

新 CI 原始 log 顯示：tools job 包含本工具 22 個測試，整批 256 tests OK；獨立 checker 輸出 ok，另一批 test_list_tests 10 tests OK。新 CI 與 annotations 見 `ci-summary.json`、`ci-excerpts.txt`。全部 19 jobs 成功不是新金絲雀的成功證據；金絲雀在本機副本單獨驗證。

C1 的白名單說明已與 `LOCAL_ONLY_RUST`、`LOCAL_ONLY_PY`、R6 無 tools whitelist 的實作相符。CHANGELOG Tools 其餘三條：MSRV 有新 CI 證據；permissive allowlist 有本機/CI 回歸；download-artifact v7/Node24 沿用首輪固定 action SHA metadata，因本輪 workflow 無差異。新的「only runs / no if / no continue-on-error」語句是明確政策，但 B2/B3 證明 enforcement 尚不完整；沒有將文件文字當證據。

本機 MSRV 環境：PYO3_PYTHON 指向隔離 venv；首次 target 為 tmp/astra-r2-msrv-target，唯一重試 target 為 tmp/astra-r2-msrv-retry-target。兩次 workspace 命令無法執行 crossbeam-utils build script；兩次 internals 命令無法 link/copy build-script executable；全部 exit 101 / os error 5。未改 ACL/防護設定，也未繼續第三輪重試。完整結果與耗時見 `msrv188-*.txt`、`commands.json`、`msrv-target-policy.json`。

1.87 金絲雀仍引用首輪固定 run `47649908798` 的 declared-rust-version 拒絕；本輪未重跑 1.87，也沒有重新產生遠端分支。第一輪 ignore-rust-version 的本機 E0658 不冒稱本輪或 Linux 新結果。產品源碼、Cargo.lock 與 MSRV workflow 在兩輪之間無差異，保留既有證據界線。

## 判定、停車場與交付保護

阻擋：**B2、B3**。已關閉：原 B1 三個案例、C1。沒有新的獨立文字更正項。首輪 P1–P3 不展開重驗：本輪必跑 deny 自然仍印 syn duplicate warning，供驗 CI 自然仍含 pin-project-lite yanked warning，原樣保留且四項皆 ok；不因此更新依賴或擴張矩陣。P2 的既定排除不變。

決策 D1 與 D2 各預先列三支探針、各未超過三支；兩者合計分析/執行少於半天。結果分別支持 B2/B3，未翻案、未改產品碼。既有案例重放與普通回歸是 brief 要求的驗收，不是追加新策略。

第一輪交付的 72 payload、manifest 與 `delivery/ASTRA-DONE.md` 在本輪開始及結束唯讀 hash 核對完全相同，見 `prior-integrity-start.json`、`prior-integrity-end.json`、`prior-round-unchanged.json`。首輪 manifest SHA-256 保持 `c4219d58a673bd9473831f91008fc1fa9ae03ba86e087efd04e6e347e07f230e`。沒有讀其他既有 verification 目錄。

未做：未跑 cargo test、pytest、annexb/annexb_validator（含 --list）、任何 ISO/data 工具或 iso_material_check，未讀官方材料/data/private，未修程式、commit/push/重跑遠端 CI。若要完成私人工具檢查，交使用者在含該工具的本機 repo 執行 `python private/tools/iso_material_check.py --check`；本 clone 不具該工具。本輪不宣稱數值、ISO 或 runtime 驗收。

交付 `commands.json` 與每份輸出首行均記命令/cwd/exit code；探針及重放有 mutation/原始 diff hash。所有新交付為 UTF-8 文字，無 binary/ZIP/工作簿；PyYAML binary 只留 tmp，不進交付。去識別化 pass/check/strict、skipped/警告與補查見 `delivery-audit.json`。`SHA256SUMS.json` 對去識別化後版本雜湊，不自我循環；原始輸入與固定 checkout 工作檔 hash 另標意義，不混稱為 redacted 副本的原始 hash。
