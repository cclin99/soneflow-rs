# WP4b 步驟 B 第二輪獨立驗收

日期：2026-12-08（Asia/Taipei）。驗收者：Astra（gpt-6-astra）。受驗 `46071f745e82dc5c697222ffbbf5463d3d8f1980`；基準 `ba5c85c`。本輪總判定 **FAIL：1 阻擋、0 更正、0 新停車場項**。所有指定檢查已做完，沒有因已知 FAIL 省略其餘矩陣。未修產品、未 commit／push、未量效能。

## 判定

| Gate | Result | Evidence |
|---|---|---|
| R2-V1 | PASS | New test both features, both counter mutants killed at the specified final assertion; source review and metrics |
| R2-V2 | FAIL | Requested Linux ARM/macOS/x86 order is correct; new P6 unused_mut violates the any-configuration prohibition |
| R2-V3 | PASS | All five execution steps and five list steps match the comment; setup steps match; YAML noncomment text identical |
| R2-V4 | PASS | G7 paths and new R13 match source; 10 guard + 3 type 2a + 10 type 2b = 23; lib 12 per feature |
| R2-V5 | PASS (specified regression matrix) | Four-file scope; no product/API/lock/header change; fmt, 12 clippy checks, 2 lib suites, 2 CI lists, 5 Python checks pass |

## 阻擋 B2-1：非 x86_64／aarch64 新增 unused_mut

`soneflow/tests/hash_gate.rs:328-329` 的非 aarch64 分支新增 `let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);`。此後 push 只有 x86_64（:330-334）或 aarch64（:335-343）分支；其他架構只讀此變數，因此 mut 冗餘。基準在同一處先建空 Vec、無條件 push scalar，mut 有用途。本輪把 push 移到 helper，卻保留 caller 的 mut，故是本輪新引入。

`p6-base-projection.rs`／`p6-projection.rs` 將該架構條件選出的局部程式投影到獨立 Rust；前者 `rustc --emit=metadata -D warnings` exit 0，後者 exit 1，診斷 `variable does not need to be mutable`／`unused_mut`。這是 **host 編譯的分支投影佐證，不是第三架構完整 crate 交叉編譯**；最終判讀同時依據原始 cfg、無其他 mutation、baseline diff。BRIEF-B §1 明定「任何組態下都不得出現未使用警告」，R2-V2 明確要求對 P6 依此分類。CI 未涵蓋該架構不能豁免，因此實作者列為停車場不成立，應為阻擋。

## R2-V1：B1 修正成立

- 新測試 :1133 起首先呼叫硬體能力守衛，無 SIMD 時遵循既有 require 規則。明確各跑 false／true backend；沒有新增 `set_force_scalar` 呼叫。原本通過的全域旗標規則不擴重驗。
- 三個複製訊號函式的內容，扣除模組縮排與 end_to_end_signals 可見性後逐字相同；FS 都是 48000。全部端到端訊號正是 bursts、onset；synthetic_signals 內其他訊號不是 end_to_end 清單，不漏列。
- `run_api` 以 480 樣本 push，最後 `flush_with_sharpness_din`；每 backend 先 reset recorder/counter。斷言兩邊非空及筆數相等，逐框逐一比較 `[f64;240]`；scalar 為參考，rtol=1e-10／atol=1e-12，NaN 差值也會失敗。
- 每訊號先印三個差值、比值門檻檢查完成，兩訊號全做完後才在 :1170 斷言快路徑數 > 0。
- SharpnessRecord 新 spec 欄位只在 cfg(test) 模組內；emitter.rs:442 未改或移動，沒有新增產品記錄點。T9 保留原來完整結構相等比較與 take 後清空斷言，新增 spec 陣列相等約束。此差異符合本輪 brief 明示可判斷的範圍。
- x86 兩組 feature 新測試各 1 PASS。兩個 tmp 突變各只跑一次：移除 SIMD 記錄點；將 SIMD 那次改為 false。各 exit 101，均執行到同一個新測試的 :1170，panic 明確為 bursts 的「SIMD backend ran no SIMD fast-path block」，不是用任意 exit 101 代替有效性。突變一因刻意拔除唯一呼叫點而產生 record_simd_fast_block dead_code 警告，僅屬突變副本，不是受驗來源警告。
- aarch64 上測試 cfg 開啟，硬體 NEON 守衛會通過，B 點 `TolKernel::new_pair` 的非 x86 路徑忽略 simd 旗標、用 Scalar；寫入 SIMD 計數點僅 x86 存在。故兩訊號 scalar 對 scalar 預期三差值全零，紀錄非空且相等，末尾 bursts 計數為零而失敗。兩 ARM target、兩 features 的 clippy 測試目標都編譯成功；**ARM 執行與零差值是源碼推演，未冒稱實機已測**。這正是 R13 type 2b（D 轉綠；若 C 接後端及計數可提早）。

### E1.3 本輪實測（總響度／比響度分列）

`new-test-0/1` 分別為 default／internals；integration-internals 為本輪 CI 整合測試回歸，非沿用實作者數字。

| Run | Quantity and signal | Max abs | Max relative | Worst diff/tol |
|---|---|---:|---:|---:|
| new-test-0 | stream n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| new-test-0 | stream n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| new-test-1 | stream n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| new-test-1 | stream n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| integration-internals | batch n bursts | 3.082e-13 | 5.251e-14 | 5.240e-4 |
| integration-internals | batch n_specific bursts | 3.512e-13 | 7.742e-11 | 7.208e-2 |
| integration-internals | stream n bursts | 3.082e-13 | 5.251e-14 | 5.240e-4 |
| integration-internals | batch n onset | 2.061e-13 | 8.975e-15 | 8.971e-5 |
| integration-internals | batch n_specific onset | 5.063e-14 | 8.494e-13 | 6.012e-3 |
| integration-internals | stream n onset | 2.061e-13 | 8.975e-15 | 8.971e-5 |

## R2-V2：P1 本身與 x86 輸出

Linux aarch64（dump=0，REQUIRE_NEON=1）先印 scalar／tail／sharpness，:277、:279-282 斷言 scalar／tail，:299 → :193-196 斷言 scalar sharpness，然後 :301 → :207 → common/mod.rs:157 的 NEON 守衛失敗。三項常數與訊息未改。macOS dump 分支則 :269 → :207 → common/mod.rs:157，位於 return 之前，不漏掉守衛。這些是靜態推演，未以交叉 clippy 冒充 ARM runtime。

x86 斷言集合與順序保持 scalar、scalar tail、avx2、avx2 tail，印 loudness asserted，再 scalar sharpness／avx2 sharpness、印 sharpness asserted。四次本機 hash_gate（baseline／HEAD × dump=0／1）全 PASS。兩種模式的所有程式輸出逐字相同；非 dump 模式兩行 asserted 亦相同。原始 Cargo 輸出因來源／target／編譯耗時不同並不逐字相同，保留 `hash-raw-*.diff`；只剔除 Cargo Compiling/Finished/Running/build-lock-wait metadata、替換 harness elapsed 秒數後，全輸出逐字相同（空 `hash-normalized-v2-*.diff`）。未排序或忽略任何程式輸出／數值。`hash-program-*.txt` 保留抽出的程式原文，hash-comparison.json 記明比較規則。所有凍結常數區與 baseline 完全相同，EXPECTED_NEON* 仍未凍結。

## R2-V3／V4：文字與紅燈清單

workflow 5 個實際測試步驟同時具 continue-on-error 與 --no-fail-fast；5 個 --list 步驟只有 continue-on-error、不執行測試；checkout／toolchain／cache 無上述選項，setup 失敗會停止正常後續步驟。刪除整行註解後 YAML 文字逐字相等。測試清單仍是 ci.yml 子集，不含禁止資料測試。

G7 新呼叫鏈與行號逐項吻合；R13 :1170-1173、bursts 首先失敗、兩 features 的 --lib 各一次均吻合。原 22 支中其餘來源未改，T9 的資料結構擴充不改它們的判斷。修訂後 23 支是**唯一測試數**，不是將 feature／runner 次數相加：守衛 10、2a 3、2b 10；lib 每 feature 為 12。新增 ARM 預測通過測試為零；既有 T9 加欄位照樣通過，extreme 測試原四欄不變。P6 不屬此兩種 ARM runner 紅燈集合，另依任何組態契約判阻擋，不改紅燈分類。

## R2-V5：指定回歸

四檔差異恰好符合 brief；soneflow/src 僅兩個 cfg(test) 檔改動。產品計算路徑、public-api.txt、Cargo.lock、FFI include 無差。新增行無 allow／expect lint 豁免、無 unsafe（Option::expect 不是 lint 豁免）。fmt exit 0；host／Linux ARM／macOS ARM × default/internals × all-targets/lib 的 12 組 clippy -D warnings 全 exit 0；兩組 lib 各 191 PASS；CI 兩串整合測試分別 37 PASS＋1 ignored、48 PASS＋1 ignored。ignored 是既有顯式 ignored 測試：dump_py_bitwise_contract_hashes（手動凍結）與 silence_throughput_within_20pct_of_sine（效能）；不算執行通過。simd_parity 的跨 Linux 架構 filter-bank hash 在 Windows 僅印出、沒有斷言；log 的 not Linux 訊息與數值不同不是本輪失敗，也不構成 Linux 跨架構 hash 通過證據。public_api、module_graph、arch_check --skip-crap、fnmetrics、ci_test_lists 全 exit 0。CRAP 依指定 skip，無聲稱 coverage／CI／性能驗收。

## 邊界、保存與交付

只重跑 brief 指定的 R2 矩陣。P5／P7／P8 未重驗、未處理；無新增停車場。禁止 ISO 測試與 checker 均未執行，沒有讀 data／官方材料；下列只提供使用者本人命令，**不是本輪 PASS 證據**。生成器、setup_env 與 parity 相關其他工具未執行。未 ARM 實機、未 CI、未 doc/FFI/全面 unittest 擴項。

```powershell
# User only, from soneflow; not run by the agent:
cargo test --test annexb --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, from repository root; not run by the agent:
python private/tools/iso_material_check.py --check
# User only, from soneflow-py; not run by the agent:
python -m pytest tests/test_parity_mosqito.py
```


7 份輸入前綴核對全符，完整輸入／受驗來源 SHA-256 分別在 initial-hashes.json、source-hashes.json；它們表示原始輸入／來源，不是去識別化副本 hash。R1 全檔與 receipt 初末比對 unchanged，輸入與 repo tracked content 同樣未改。每快照與兩突變用獨立 target；沒有重用首輪 target。命令、exit、日期、工作目錄、環境在 commands.jsonl／exit-codes.md，各次 log 分開。原始 sandbox 寫入失敗與升權重試載於 environment-note.txt。

交付先 redact_paths，再 --check --strict；所有交付均為 UTF-8 文字，無 binary／ZIP，skipped/warnings 必須為 0 並另人工檢查未知路徑。最終 integrity-manifest.json 收錄去識別化後全部交付檔及外部 receipt，唯一排除 manifest 本身。詳見 delivery-audit.md 與 final-preservation.json。READY-FOR-RECEIPT 只表示交付完成，**產品判定仍為 FAIL**。
