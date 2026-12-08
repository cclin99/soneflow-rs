# WP4b 步驟 B — 第三輪獨立驗收

總判定 **PASS**，阻擋項 0。本結論只涵蓋兩個未使用項修正及本輪指定回歸，採用使用者 R3 裁決；不宣稱 riscv 的 all-targets 已能成功編譯，也不重判本輪範圍外的 R1/R2 結論。

受驗 commit：`0a67bd5d67324ece4b0626fc702ff0173cc382f5`；前輪 `46071f7`；第三架構錯誤基準 `65b0edd`。日期：2026-12-08（Asia/Taipei）。獨立驗收者：Astra。未修產品、未 commit／push。

固定完成條件：快照／輸入／範圍核對；R3-V1～V3 完整判讀；雙語報告與證據；去識別化及完整性核對、R1/R2 不變。本輪不需要決策探針或額外 target。

| Gate | Result | Evidence |
|---|---|---|
| R3-V1 | PASS | `logs/scope-*`: exactly one commit, two files, +4/-1; no product/API/lock/FFI change or added allow/expect |
| R3-V2 | PASS (comparison) | `riscv-comparison.json`; both feature configurations have identical complete diagnostic multisets; four clippy invocations exit 101 |
| R3-V3 | PASS | fmt and all six x86/ARM clippy invocations exit 0; asserted lines exact; simd_parity 6 passed; static ARM order and both architecture test sets unchanged |

## R3-V1

完整 diff 僅兩檔 +4/-1。x86_64 的 sharpness 綁定保留 mut，非 x86_64 且非 aarch64 改為不可變；aarch64 原有 :299 綁定與流程不動。simd_parity_signal 只增加 x86_64/aarch64 cfg。沒有新增 allow/expect。完整 numstat 證明其餘全部追蹤路徑（含 soneflow/public-api.txt、產品碼、lock、FFI include）均不變。

## R3-V2 與停車場

兩個快照、兩組 feature 共四次均 exit **101**，各 14 個錯誤：fp_environment 找不到 fpenv 的 13 個 E0433，以及 lib-test 的 frames 欄位未讀 1 個。另有相同的 E0433 說明 failure-note，故各含 15 筆 compiler-message。Cargo 編譯失敗摘要與 build-failed warning 全留在 stderr，沒有把 exit 101 寫成命令 PASS。

完整診斷多重集合相同，不只比數量。保留 message、level、code、children、主／次 span、原始碼文字、標籤、欄位位置與建議；只規範化快照路徑、行位移及對應 byte 位置，重複的 rendered 另保留原文日誌。沒有濾掉錯誤或警告。兩組 feature 的新增／移除集合都空，兩個新增 unused 問題均消失。

停車場 P-R3-1：riscv fp_environment 既有 13 個缺 fpenv。P-R3-2：riscv lib-test 既有 frames 未讀。兩者均在 65b0edd 實測重現、HEAD 不增加；依使用者明確裁決延後，不修，也不當 B/B2 新阻擋。更正項 0、阻擋項 0。

## R3-V3

fmt 與六組 all-targets clippy -D warnings 均 exit 0：x86／aarch64 Linux／aarch64 Darwin 各 default、internals。x86 hash gate 在 REQUIRE_AVX2=1、HASH_GATE_DUMP_ONLY=0 通過，兩行 asserted 與 brief 逐字相同。internals simd_parity 在 REQUIRE_AVX2=1 下 6 passed / 0 failed。

Linux aarch64 斷言模式仍依序執行 hash_gate.rs:277 scalar、:279–282 scalar tail、:299 經 :193–196 scalar sharpness，才到 :301 -> :207 -> common/mod.rs:157 NEON 守衛。Darwin dump-only 仍經 :269 -> :207 -> common/mod.rs:157，再 return，與 R2 推演一致。這是源碼分析與交叉編譯，並非 ARM 實機測量。static-checks.json 的精確前後替換核對證明兩檔沒有額外隱藏變動。

所有 test 宣告及 cfg 不變；helper 新 cfg 對 x86 與 aarch64 都為真，三個呼叫點 :303、:352、:447 分別限 x86、aarch64、兩者。46071f7 與 HEAD 的 x86 --list 完整 stdout 相同、各六個測試；ARM 六個測試以靜態證明不變，兩個 ARM target 各兩組 feature 均編譯通過。測試名稱與 cfg 另列 static-checks.json；未跑 ARM 二進位。

## 執行及交付邊界

三個快照各用全新獨立 CARGO_TARGET_DIR，避免跨快照快取混淆。首次 riscv 冷建置耗時數分鐘；唯讀程序觀察顯示 libc 到 thiserror build script 持續進展，故未中止／重試／跳過檢查。一次預設權限的程序查詢遭拒，改用已授權 escalation 唯讀查詢；這是工具權限問題，不是產品建置失敗。寫入驗收目錄起初即使用已授權 escalation。增加 --message-format=json 僅為保留完整結構化診斷。

commands.jsonl 記錄各腳本驗證命令 argv／cwd／顯式環境／UTC 開始時間／退出碼，logs 保留完整 stdout/stderr；前置讀取及唯讀程序觀察另在 session tool 紀錄，不是產品測試。source-hashes.json 指原始來源位元；initial/final-preservation 指原始 inputs、前兩輪交付及 receipt／manifest；integrity-manifest 則對應最終去識別化版本，涵蓋本輪 receipt，僅排除自身。主代理可唯讀核對 scope、每檔 size/hash、未列檔與 protected hashes 後收件。

未重跑本輪以外 R1/R2 矩陣；未加第三 target、效能、ARM/riscv 實機、CI、public-api 工具矩陣、突變測試、ISO/data 存取、checker 或 Python parity。all-targets clippy 只編譯測試碼、不執行禁止測試。未讀取、引用或交付官方材料。新交付全是 UTF-8 文字，沒有 binary／ZIP；去識別化與人工檢視見 delivery-audit.md、manual-path-review.json。ISO checker 明確交使用者本人，不宣稱已通過；以下選用命令不計本輪證據：

```powershell
# User only, repository root; not executed by agent:
python private/tools/iso_material_check.py --check
# User only, soneflow; not executed by agent, outside this R3 matrix:
cargo test --test annexb --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, soneflow-py; not executed by agent:
python -m pytest tests/test_parity_mosqito.py
```

交付工具更正：首次補充路徑掃描將 JSON 跳脫字元誤判而停止收尾；候選紀錄保留在 manual-path-review-v1.json、path-scan-v1-correction.json。改用 JSON 解碼及路徑起點邊界後重新檢查；沒有重跑產品測試或更改判準。此為驗收輔助工具修正，不是產品更正項。
