# WP4b 步驟 E 獨立驗收

總判定：**FAIL**。受驗快照 `16425cc266e31c6804b55827d0357fda22ca85d7`，基準 `b71c7cc`。本輪未發現產品或交辦範圍阻擋；MSRV 有 **3 個環境阻擋 cell**，不能以其他閘門 PASS 沖抵。依 ASTRA-BRIEF-E §3，環境阻擋也使總判定 FAIL。這不是 WP4b 全包、ARM 實機、效能、ISO 符合性或發版認證。

交辦日期 2026-12-09（Asia/Taipei）；實際執行時間見每個命令紀錄。五份 inputs SHA-256 前綴全部相符，完整值在 [input-hashes.json](input-hashes.json)。本機 Windows x86_64、stable rustc 1.99.1，MSRV 1.88；沒有推送、觸發 CI 或 commit。來源與輸入 hash 是原檔意義，交付清單是去識別化後位元。

## V1–V9

| 項目 | 判定 | 本輪證據與邊界 |
|---|---|---|
| V1 範圍與逐 commit | PASS | 恰為 `98f03e7`、`76b3952`、`16425cc` 三個 commit、六個允許檔案。產品、.github、既有 docs/tools/API/Cargo.lock 的 commit diff 為空。c1/c2 各三平台兩 feature 的 all-targets clippy 6/6 PASS；c1 hash、c2 normal/dump/py_compile PASS。見 logs/commits.log、scope.log、forbidden-paths.log 與 c1-/c2- 紀錄。 |
| V2 凍結值 | PASS | [凍結值比較](frozen-values.md)及 JSON：Rust 三組、Python N/S 與提供的 CI 摘錄逐位元一致；新舊 Python 常數均留在 Rust。所有其他 Rust 常數與 Python 鍵不變、NEON 是獨立字面值。 |
| V3 hash_gate 流程 | PASS（靜態） | Linux ARM scalar 先斷言，再由 require_neon_or_skip 守衛進入 NEON 響度與尖銳度斷言；macOS 提早 dump-only。unfrozen 不改合理：Linux scalar sharpness 已凍結，NEON 自有判斷；其他 ARM OS 在 dump_only 提早返回。REQUIRE_NEON=1 且不可用仍 panic，沒有新增跳過。 |
| V4 py_contract_dump | PASS（本機與靜態） | Mutex 為兩支切換測試的第一個可執行動作並持有到結束；常數宣告不執行。ForceScalar Drop 在正常離開與 unwind 都還原 false。新測試只在 Linux aarch64 編譯，非 ignored，鎖後守衛、dump-only return、兩後端 use_neon/time/time_tail/500 frames/N/S 全有斷言。本機 normal 1 passed/1 ignored，dump 1 passed/1 filtered out；[六行數值](windows-py-dump.md)。未在 ARM 執行新測試。 |
| V5 Python | PASS（語法與 diff） | py_compile exit 0；[完整 Python diff](logs/python-diff.log)僅兩個 Linux ARM tuple 與允許註解（含 test_sharpness.py:22）。沒有改測試邏輯、斷言或 dump-only 行為。未執行 pytest。 |
| V6 bench 標籤 | PASS（靜態與編譯） | 兩檔均 avx2_available → avx2，否則 neon_available → neon，否則 auto_scalar_fallback；x86 名稱/標籤不變。三平台 all-targets clippy 涵蓋；未跑 bench。aarch64 實際列表待 E2.4。 |
| V7 本機與交叉閘門 | FAIL | stable clippy 12/12、fmt、rustdoc、允許的測試與工具均 PASS；MSRV 環境阻擋見下表。riscv64 all-targets 預期 exit101，完整診斷與基準一致；lib 兩組 exit0。[測試集合](test-list-comparison.md)、[診斷比較](riscv-comparison.md)、[x86 hash](x86-hash-comparison.json)。 |
| V8 推送後預測 | PASS（程式碼預測） | 真實本機 308 inventory，130/164 matched；34 missing=28 Python+6 ARM-only，exit1 符合本輪預期，0 ambiguous/ignored。每條均已分類與定位；[逐條表](contract-reference-classification.md)。尚未有受驗快照 CI 結果。 |
| V9 停車場 | PASS（阻擋性判讀） | P-1–P-5 非 E 阻擋；P-6 的三組 hash 已由提供的同輪 debug/release+llvm-cov 摘錄消除該項未證前提，仍不是受驗快照的新 ARM 執行證據。 |

## 六個證明項的本輪與完整完成邊界

下表的 PASS 只指本輪指定的本機／靜態子範圍，**六項皆未取得其完整平台證明**；不是把 CI 待證項當成完成，也沒有將未完成項改成不適用。

| 證明項 | 本輪子範圍判定與已證到哪裡 | 尚待證明 |
|---|---|---|
| E2.3 | PASS：兩 bench 的分派標籤程式碼與交叉編譯；x86 名稱不變 | aarch64 真實 bench 列表／neon filter 待 E2.4 正式量測。 |
| E3.3 | PASS：Linux ARM scalar 常數、產品碼與控制流程不變 | 推送後 ARM hash_gate 強制 scalar 斷言實際通過。 |
| E3.4 | PASS：新舊常數、cfg、鎖、drop guard、完整斷言靜態成立；Windows 同次 auto/scalar dump 通過 | 同一輪 Linux ARM 的 auto/scalar dump 與新測試實際斷言；coverage-aarch64 的 release/instrumented 執行。 |
| E4.4 | PASS：凍結字面值與來源、Linux/macOS cfg、asserted 路徑及 x86 迴歸 | Linux ARM Rust/Python 真正斷言通過；macOS dump-only 實機 CI。 |
| E4.5 | PASS：中英 164 參照一致，本機 130 條機械核對＋34 條靜態補足，無 ambiguous/ignored | 推送後 contracts 真實下載全部 runner 清單並 exit0；本機 exit1 不能稱為 contracts job PASS。 |
| E1.14 Python | PASS：Rust auto 新常數與 Python Linux ARM 新字面值及舊 CI 摘錄一致；Python diff/語法檢查 | 新快照 ARM Python wheel 執行與 Rust 同輪對照，其他 py runner 的回歸；本機沒有 Python runtime 證據。 |

## V7 實測摘要與環境阻擋

| 測試群 | passed | failed | ignored |
|---|---:|---:|---:|
| lib-default | 191 | 0 | 0 |
| lib-internals | 191 | 0 | 0 |
| doc-default | 29 | 0 | 0 |
| doc-internals | 29 | 0 | 0 |
| cli | 6 | 0 | 0 |
| integration | 37 | 0 | 1 |
| internals | 48 | 0 | 1 |
| ffi-tests | 29 | 0 | 0 |
| py-normal | 1 | 0 | 1 |
| py-dump | 1 | 0 | 0 |

兩組 rustdoc `-D warnings` 通過；public_api 299 行不變；工具 unittest 334 通過。arch_check 的 CRAP 明確為 `SKIPPED (--skip-crap)`，本輪沒有重新量測覆蓋率或 CRAP，待 CI。py dump 與 stream_contract throughput 的 ignored 是既有設計，非契約參照。doc 測試的「running over 60 seconds」是進度訊息，最後通過。riscv 每組 14 筆既有診斷：fp_environment 13 個 E0433、lib-test env_tests 一個 frames dead_code；完整物件含行號/子診斷相同，不只是錯誤數量相同。

| MSRV cell | exit | 判讀 | 證據 |
|---|---:|---|---|
| msrv-native-default | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/msrv-native-default.log) |
| msrv-native-internals | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/msrv-native-internals.log) |
| msrv-linux-arm-default | 0 | PASS | [log](logs/msrv-linux-arm-default.log) |
| msrv-linux-arm-internals | 0 | PASS | [log](logs/msrv-linux-arm-internals.log) |
| msrv-mac-arm-default | 0 | PASS | [log](logs/msrv-mac-arm-default.log) |
| msrv-mac-arm-internals | 0 | PASS | [log](logs/msrv-mac-arm-internals.log) |
| ffi-msrv-native | 101 | ENVIRONMENT BLOCKED (os error 5) | [log](logs/ffi-msrv-native.log) |
| ffi-msrv-linux-arm | 0 | PASS | [log](logs/ffi-msrv-linux-arm.log) |

native default 初次在沙箱內無法啟動 rustc -vV（os error 5）；獲准升權後可啟動 rustc，但 crossbeam-utils build-script 執行被拒。再以 Git Bash 正斜線路徑升權重試同一 cargo 指令，link/copy 至 build-script-build.exe 仍被拒，exit101。[升權紀錄](logs/msrv-native-default-escalated.log)、[Git Bash 紀錄](logs/msrv-native-default-bash.log)。沒有自動審核拒絕；沒有將此判為產品編譯缺陷。原升權程序在嘗試 Stop-Process 前已自然退出101，兩個 PID 均不存在，沒有實際終止。剩餘 cells 按原命令各自執行，未修改產品或放寬閘門。

## V8 預測核對

| job / runner | 程式碼預測 | 尚未執行的部分 |
|---|---|---|
| test / ubuntu-24.04-arm、coverage-aarch64 | 綠；響度 asserted `[scalar, scalar mosqito_tail, neon, neon mosqito_tail]`，尖銳度 `[scalar, neon]`；新 py_contract 斷言測試執行 | 真實 ARM debug/release+llvm-cov 結果 |
| test / ubuntu-latest | 綠；AVX2 asserted 不變；auto Python-contract dump 是 Linux x86_64 凍結值，scalar 只印出（無 repo 凍結可推得） | Linux runtime |
| test / windows-latest、macos-15 | 綠；hash dump-only；新 Linux ARM 測試不編譯 | CI 實機 |
| py / ubuntu-24.04-arm | 三個原失敗測試改用摘錄中實際 NEON 值，預測轉綠 | wheel/pytest 實際執行 |
| py / 其他三 runner | x86 Linux 字面值不變，Windows/macOS dump-only，預測維持綠 | 各 runner py job |
| contracts / ubuntu-latest | needs test/ffi/py 全綠後執行，預測 matched164/164、exit0 | 真實 inventories 與 job |
| msrv / 兩 Linux runner | ARM check 編譯新測試但不執行；無靜態新錯誤，預測綠 | 本機 MSRV 阻擋不代表 CI 紅，但使本輪驗收 FAIL |
| ffi / 四 runner；arch、semver、tools / ubuntu-latest | 產品/API/workflow/tool inputs 未變，未發現 E 導入新紅燈機制，預測維持綠 | CI、semver、C smoke/header、覆蓋率、依賴稽核沒有在本輪重做 |

實作者第5節的實質預測與程式碼一致，預測新紅燈 0；這是有限範圍預測，不是現成 CI 綠燈。新測試只在 Linux aarch64；六個既有缺失 Rust 參照則是 aarch64（含 macOS），不能混為一談。ignore 搜尋包含 cfg_attr 形式，仍只有四個既有命中；兩個重名參照由互斥 cfg 保證同平台/步驟最多一個實例。

## 更正、停車場與程序

- C-1：實作回報 §3.1 的舊 scalar 尖銳度來歷行號 `104–112` 應為受驗檔 `107–114`；內容保留，非阻擋。
- C-2：P-6「未直接證實」已由 inputs CI 摘錄 §4 的三行補足；只證明舊 D-final 來源 debug 與 release+llvm-cov 相同，新的 E 測試仍待 CI。
- C-4（執行設定）：public_api.py 原命令 exit1，因 build_docs 遵循獨立 CARGO_TARGET_DIR、collect 卻預設 repo/target/doc；以工具既有 --doc-dir 指向本輪剛重建的 default-feature rustdoc 後 exit0、299行不變。原失敗保留於 logs/public-api.log，修正結果見 logs/public-api-doc-dir.log；沒有改工具或產品。
- C-3（驗收程序）：工具 unittest 首輪使用系統預設 Temp 建立暫時 fixture，334 PASS；之後將 TEMP/TMP 固定本輪 tmp/runtime，保留首輪 log 並重跑334 PASS。沒有操作其他驗收區或 ISO 材料。已啟動的早期 Cargo 批次繼承原環境；後續新批次均固定本輪 TEMP/TMP。tmp/astra-e-run.log 未主動寫入或覆蓋；它不是凍結來源，沒有開工 hash，不宣稱期間位元未變。
- P-1、P-2：舊 scalar-only 註解留給 F（E4.8）；P-3：重凍文件可明示取 auto；P-4：現有組態不可達的 per-backend 未凍結分支；P-5：ignored 理由只提 smoke。皆非 E 阻擋，留使用者裁決；沒有修正受驗碼。
- 命令由 PowerShell 啟動 Python subprocess；REQUIRE_AVX2、HASH_GATE_DUMP_ONLY、RUSTDOCFLAGS 在各 child env 中設定，下一個指令重新建 env 並先移除，沒有跨指令洩漏。Git Bash只用於上述單次MSRV重試。各快照 CARGO_TARGET_DIR 分離；只有同一快照共用 build cache，未借用舊輪 binary。初始繼承 CARGO_NET_OFFLINE=true、MSYSTEM=MINGW64。

## 交使用者執行及未做事項

環境阻擋的逐 cell 精確命令見 [user-actions.md](user-actions.md)；在沙箱外取得成功輸出前，本輪仍 FAIL。ISO/data、annexb_validator（含 skip/list）、golden、MoSQITo parity、私有 ISO checker 一律沒有執行；bench/maturin/pytest/venv、推送/CI/commit 也沒有執行。這些依範圍排除的項目不是本輪環境阻擋。

交付包含 [commands.jsonl](commands.jsonl)、[命令與退出碼](commands.md)、完整 logs、比較表、原始 inventory 與逐條分類、驗收分析腳本。`SHA256SUMS.json` 不列自己，對應最終去識別化版本。交付 finalization 記錄兩次 redaction、strict check、全 docs strict check、UTF-8/格式與完整性檢查；沒有 commit，沒有以 git blob hash 冒稱交付副本 hash。最後 inputs 五份 hash 與受追蹤內容不變，僅本輪交付目錄 untracked。
