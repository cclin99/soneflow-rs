# WP4b 步驟 D 獨立驗收

**總判定 FAIL：必要的 V3 native MSRV 證據受 Windows 執行環境阻擋。** native core 兩組 feature 與 native FFI 共三組尚未取得通過證據；ARM MSRV 五組均已通過。這是一類驗收阻擋（涵蓋三命令），不是已證實產品缺陷。V1/V2/V4–V9 在所列本機／靜態範圍通過。這不是全部 WP4b 完成，也不是 ARM 實機驗收。固定受驗 commit：`7fc9834772d546db5857fb873a4d004b2d08ce08`；基準：`6b4ff5d`；日期：2026-12-09（Asia/Taipei）。Astra 執行命令矩陣，另兩名獨立 Astra 交叉審查靜態項目；實作者回報僅作待核對說法。

## V1–V9 結果

| 項目 | 判定 | 證據與範圍 |
|---|---|---|
| V1 | PASS | 恰三個 commit；保護路徑無差異；最後才開分派。D1/D-pre 各通過兩組x86 lib與四組ARM clippy。 |
| V2 | PASS | x86 fmt、四組clippy、兩組doc/lib/doctest、CI12+8清單、CLI、FFI、API及工具通過；數字逐字不變、測試清單無增刪。 |
| V3 | FAIL／native MSRV blocked | 兩ARM target全部clippy、ARM core四組及ARM FFI一組MSRV、FFI cross通過；native三組遭build-script存取拒絕。RISC-V完整診斷同基準，all-targets預期101，lib為0。 |
| V4 | PASS（靜態） | NEON/AVX2控制流程、環境時點、計數點與算術對稱；五個hook函式CC相同，最大18。 |
| V5 | PASS | 七處產品自動分派全接use_simd；測試意圖不變；共用x86語義不變，API/警告閘門實跑通過。 |
| V6 | PASS（預測審查） | 23支、26呼叫點完整核對；D-pre13紅10綠、D-final23綠的預測成立；ARM執行待CI。 |
| V7 | PASS | 獨立x86突變恰四支預期失敗，exit101；ARM計數點對稱；E4.9零新增豁免。 |
| V8 | PASS | 新產品最大CC7/ploc46；指定三函式11/58、10/72、14/38；15檔指標符合，最大非測試347行。 |
| V9 | PASS（範圍判讀） | PD1–PD7完整判讀，未見本輪D阻擋；覆蓋／CRAP及後續工作仍待驗。 |

完整繁中附錄：[V4/V5/V8](static-kernel.zh-TW.md)、[V6/V7靜態/V9](static-predictions.zh-TW.md)。[命令exit表](command-exits.md)、[完整argv/cwd/env/時間](commands.jsonl)、[自日誌解析的摘要](command-results-summary.json)、[輸入hash](input-hashes.json)、[環境失敗與重跑紀錄](execution_notes.md)。英文總報告另含相同證明項對照與範圍。

## V1 固定快照與未變更範圍

三個完整commit依序為 `0d63bc522a9209852800601f96ef93bb0b0e6cf6`（批次NEON）、`ac3d7611517dc8fba1959e1659c35d49c38de40b`（D-pre分派接線）、`7fc9834772d546db5857fb873a4d004b2d08ce08`（執行期偵測）。最後只改simd/mod.rs偵測與直接相關文件，use_neon不變；前兩點neon_available仍false。docs/.github/tests/public API/Cargo.lock/FFI/Python/tools/benches與三個AVX2檔的保護diff全空。九份輸入hash符合固定值；初始無追蹤修改，最後另驗來源與輸入未變，只新增本輪交付目錄。

## V2 清單與數值

兩組lib各191支通過、0失敗、0 ignored；工具unittest334支、OK。其餘數量與所有ignored逐條保留在機器解析摘要；既有手動Python dump與串流throughput ignored不算已執行。必須有AVX2的守衛沒有靜默跳過。

| 清單組態 | 基準 | 候選 | 消失 | 新增 |
|---|---:|---:|---:|---:|
| lib-default | 191 | 191 | 0 | 0 |
| lib-internals | 191 | 191 | 0 | 0 |
| ci-default | 38 | 38 | 0 | 0 |
| ci-internals | 49 | 49 | 0 | 0 |

以binary＋測試名為鍵，涵蓋兩組lib與授權12+8清單，未列annexb_validator。[完整集合](v2-test-list-comparison.json)。兩行hash asserted與指定基準逐字相同；C的六行E1.3與B2兩行串流比響度亦逐字相同（只移除C表格粗體標記）。[比對](v2-numeric-comparison.json)：

```text
hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]
sharpness hash gate: asserted ["scalar", "avx2"]
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
stream n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
```

## V3 交叉檢查與完整診斷

每個快照使用獨立target；MSRV保持--locked。沙箱內+1.88與+1.88.0兩輪皆在rustc啟動前遭拒；兩安裝的rustc.exe/cargo.exe SHA-256各自相同，版本為1.88.0（6b00bc388）。Auto-review允許升權後原樣+1.88重跑：tmp/target-final的ARM core四組與ARM FFI一組均通過（retry2），native三組在產生的crossbeam-utils build script啟動／移除／連結時遭拒。再獲允許以全新tmp/target-msrv-clean跑native default，仍在產品編譯前遭同樣os error 5（retry3），因此停止同因重跑。沒有推斷Windows確切機制，也未改全域設定、ACL或安全設定。ARM只check/clippy，未執行。原樣的人讀RISC-V命令加上補充JSON命令均保留。

阻擋B1是soneflow的`cargo +1.88 check --all-targets --locked`、其`--features internals`組，以及soneflow-ffi的相同default命令，缺少必要exit0證據。先前失敗沒有豁免或抹除；[復原詳情](execution_notes.md)及日誌把它們與預期的RISC-V／突變exit101明確區別。

| feature | 基準診斷出現數 | 候選出現數 | 完整集合 |
|---|---:|---:|---|
| default | 15 | 15 | identical / 相同 |
| internals | 15 | 15 | identical / 相同 |

比較target、錯誤碼、level、完整訊息、所有主／次file:line:column與子診斷，不只數量。[完整比較](v3-riscv-diagnostics-comparison.json)。all-targets的101符合預期，診斷無增刪；兩feature的lib皆0。成功組態無新增未使用警告。

## V7 計數器突變與E4.9

只在tmp/mutation移除產品levels_fast的記錄呼叫及其不再附著的cfg(test)，保留hook呼叫。[差異](v7-mutation.diff)。獨立target、REQUIRE_AVX2=1 cargo test --lib，exit101，恰四支失敗：

- `zwtv::batch_checked::env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly`
- `zwtv::batch_checked::env_tests::worker_environment_decides_each_batch_unit`
- `zwtv::batch_checked::tests::order1_batch_tol_dispatch_counters_and_precedence`
- `zwtv::batch_checked::tests::order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore`

四支都讀simd_fast_blocks；正常群組／block計數變0，hook計數仍可達，沒有額外失敗或dead_code警告。這只證明x86記錄有效；ARM位置由靜態審查證明。[結果](v7-mutation-results.json)。

E4.9新增15個unsafe區塊及15註解、1個unsafe fn及1段Safety，新增allow/expect皆0。清舊債另列：3個既有unsafe補註解、刪2個舊expect。15個變更檔皆低於550非測試行；逐函式／檔案數據見附錄。

## 更正與停車場

未修受驗碼。六類更正不影響紅綠預測：

1. AVX2原已有BatchTolAvx2Snapshot，NEON差在整包傳參。
2. G1–G6守衛呼叫實際為260/348/367/392/411/443，各比回報多1行。
3. annexb_validator也在test job，不只coverage/arch。
4. 首次自動後端理由應含api_errors有效輸入與low_freq/nl_zero容差pin。
5. TOL為7×4無尾帶；NL才是5×4加1個scalar尾帶。
6. CC8達CRAP30所需覆蓋約29.949%；30.5%足夠但不是精確最低值。

PD1重建路徑覆蓋保留為後續E1.12問題；PD2 ARM NL due測試缺口、PD3交F的舊文件、PD4等價測試寫法、PD5實際合併CRAP、PD6受限validator證據、PD7 Option::expect與豁免的區別，都保留原停車場，由使用者裁決。另記arch_rules註解與arch_check跳過test-classifier行為不一致。沒有豁免E1.12的每函式非零覆蓋要求，也不宣稱已做到。

## 證據邊界

本輪沒有執行 ARM 二進位；交叉 check/clippy 只證明編譯。23 支紅綠結果、ARM 數值容差與串流／批次逐位元一致、Python 新數值、每函式非零覆蓋及合併 CRAP 仍待後續 ARM CI。`arch_check --skip-crap` 明確略過 CRAP；沒有量效能，也沒有執行後續 E/F 工作。Linux ARM Python 預期只在 `test_bitwise_contract_n_and_time_axis`（test_smoke.py:89→59）、`test_bitwise_contract_mosqito_tail_init`（97→59）、`test_cross_language_sharpness_hashes`（test_sharpness.py:367）三項舊 scalar 雜湊斷言失敗，`contracts` 因此跳過；保留已授權的 E4.5 與 E1.14 Python 順延。Rust NEON 凍結值仍為 `(0,0,0)`，不宣稱已建立 NEON 凍結雜湊閘門；D 要保留的拋棄式 workflow 也未刪。

沒有開啟或處理 ISO 材料。`annexb_validator` 連 `--list` 都排除；它在 CI 的 test／coverage／arch 都有呼叫。沒有執行受限測試、讀資料的生成器／setup、ISO checker、soneflow／workspace 裸 cargo test、benchmark、commit 或 push。唯一不帶測試選擇器的 test 命令是在 FFI crate 執行交辦明確授權的命令。


## 證明項對照

| 證明項 | 本輪狀態 |
|---|---|
| E1.1–E1.5、E1.8–E1.10、E1.14 FFI | 本機x86回歸與ARM靜態預測已驗；ARM實跑依本輪範圍待CI。 |
| E1.6、E1.7、E1.13 | 保留既有設定與kernel測試，跑本機安全測試；未把舊ARM證據冒充新跑。 |
| E1.11–E1.12 | 後續ARM突變、逐函式覆蓋／CRAP待驗；V7僅指定x86計數器實驗。 |
| E2.1–E2.4 | 效能登記、工具、標籤與正式量測不在本輪，未跑bench。 |
| E3.1–E3.2 | 範圍不變與當輪x86測試／hash確認；不冒稱重跑A歷史證據。 |
| E3.3–E3.4 | ARM scalar/NEON雜湊及E凍結待驗。 |
| E3.5 | 授權本機安全清單全跑；使用者限定／ARM CI另列。 |
| E3.6 | x86效能屬後續，未量。 |
| E4.1–E4.3 | public API檢查與未變更API/FFI；不宣稱跑semver CI或cbindgen。 |
| E4.4 | E階段凍結保持未改。 |
| E4.5 | 依授權順延E；本機雙語／references工具通過。 |
| E4.6 | 本機metrics/arch子集通過；合併ARM覆蓋/CRAP待驗。 |
| E4.7–E4.8 | 全CI、workflow刪除與F文件屬後續，保護路徑未改。 |
| E4.9 | D diff安全／豁免與交叉clippy已驗；ARM五組MSRV通過，必要native三組MSRV被阻擋（B1）。 |
| E5.1–E5.2 | 本輪雙語獨立驗收與去識別化交付。 |
| E5.3 | ISO checker與受限檢查交使用者，代理未跑。 |

## Blocked native MSRV follow-up / native MSRV 阻擋後續

After the Windows execution environment is resolved, rerun these three required checks. They were not rerun after the failed clean-target attempt. Replace `<workspace>` with this acceptance workspace root; the local ASTRA-DONE.md supplies the concrete path. This does not authorize changing ACL or security settings. Keep the frozen candidate and retain each exit code.

Windows 執行環境排除後，重跑以下三組必要檢查；本輪乾淨target仍失敗後未再重試。`<workspace>`替換成本輪工作目錄（本機ASTRA-DONE.md已填具體路徑）。不要求修改ACL或安全設定；保持固定候選與各命令exit紀錄。

```powershell
Set-Location '<workspace>'
$taskRoot = (Get-Location).Path
$env:CARGO_BUILD_JOBS = '1'
$env:REQUIRE_AVX2 = '1'
$env:HASH_GATE_DUMP_ONLY = '0'
$env:CARGO_TARGET_DIR = Join-Path $taskRoot 'tmp/target-msrv-user-rerun'
$env:TEMP = Join-Path $taskRoot 'tmp/process-temp'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
Set-Location (Join-Path $taskRoot 'repo/soneflow')
cargo +1.88 check --all-targets --locked
Write-Output "native-default exit=$LASTEXITCODE"
cargo +1.88 check --all-targets --locked --features internals
Write-Output "native-internals exit=$LASTEXITCODE"
Set-Location (Join-Path $taskRoot 'repo/soneflow-ffi')
cargo +1.88 check --all-targets --locked
Write-Output "native-ffi exit=$LASTEXITCODE"
```

## User-only ISO checks / ISO 交使用者執行

These were **not executed**. Run only in your licensed, material-complete checkout. The audit clone has no private ISO checker/materials. Paths below are relative to that checkout; `Set-Location` states the working directory. These checks are not silently counted as PASS in D's local verdict.

以下均**未執行**，交使用者本人在具授權材料的完整工作副本執行；本驗收 clone 沒有 private checker／材料。路徑相對該副本，先以 `Set-Location` 固定工作目錄；不把未執行結果算成本輪通過。

```powershell
Set-Location '<licensed-checkout>\soneflow'
cargo test --test annexb
cargo test --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
Set-Location '<licensed-checkout>\soneflow-py'
python -m pytest tests/test_parity_mosqito.py
Set-Location '<licensed-checkout>'
python private/tools/iso_material_check.py --check
```

The excluded CI-specific command, also user-only, is `cargo test --test annexb_validator -- --skip csv_` from `soneflow/`; this review did not run or list that binary. `tools/gen_golden.py`, `tools/golden_manifest.py` and `tools/setup_env.sh` were prohibited and not needed for this local review; no regeneration is requested. Official program/Annex B/text inspection and every other data reader remain outside the agent's permitted work. Future ARM CI collection and performance need their own authorized later phase; this delivery starts neither.

被排除的 CI 專用命令亦交使用者執行：在 `soneflow/` 跑 `cargo test --test annexb_validator -- --skip csv_`；本輪沒有執行或列出該二進位。`tools/gen_golden.py`、`tools/golden_manifest.py`、`tools/setup_env.sh` 都禁跑且本輪不需要，不要求重新生成資料。官方程式／Annex B／標準本文與其他資料讀取程式仍在代理權限外。ARM CI 取證及效能量測另屬後續授權階段，本交付不啟動。


## 執行偏差

初次平行乾淨建置耗盡記憶體，改CARGO_BUILD_JOBS=1串行重跑；原始失敗與中斷命令均保留。public_api初次因工具硬寫doc路徑與隔離target不一致而exit1，保留原錯誤與兩種更正檢查。初次工具unittest的tempfile使用workspace外的Windows預設暫存目錄，測試context已清除；另設定workspace內TEMP/TMP/TMPDIR完整重跑通過。這是已揭露的流程邊界偏差，不宣稱全程零越界；詳見execution_notes.md。

## 交付驗證

去識別化寫入pass、交付資料夾strict pass及全部docs strict pass均exit0，完整輸出在logs/delivery-*.txt，無skipped或編碼警告。每份交付檔另以UTF-8完整解碼；沒有二進位／壓縮檔。人工檢查另替換保留診斷中的標準MSVC安裝前綴與commit作者識別，manual-path-audit.json列出處理且無殘留絕對磁碟路徑。輸入hash保留原檔含義；SHA256SUMS.json對應最終去識別化交付位元組且不列自己。來源tracked/cached diff皆空，九份輸入hash仍相同。未commit、未push。
