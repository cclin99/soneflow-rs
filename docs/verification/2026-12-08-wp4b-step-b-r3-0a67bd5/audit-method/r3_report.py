from pathlib import Path
import json,hashlib,datetime,subprocess,os,shutil,re
W=Path(r'<WORK_DIR>'); R=W/'repo'; O=R/'docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5'
comparison=json.loads((O/'riscv-comparison.json').read_text()); static=json.loads((O/'static-checks.json').read_text()); asserted=json.loads((O/'asserted-comparison.json').read_text()); sets=json.loads((O/'test-set-comparison.json').read_text()); cmds=[json.loads(l) for l in (O/'commands.jsonl').read_text().splitlines()]
assert all(c['exit_code']==(101 if c['id'].startswith('riscv-') else 0) for c in cmds)
assert all(v['equal_multiset'] for v in comparison['features'].values()); assert static['hash_only_exact_decl_replacement'] and static['simd_only_exact_helper_cfg_insertion'] and asserted['exact_equal'] and sets['equal_stdout']
assert '6 passed; 0 failed' in (O/'logs/simd-parity.stdout.log').read_text()
common='''
| Gate | Result | Evidence |
|---|---|---|
| R3-V1 | PASS | `logs/scope-*`: exactly one commit, two files, +4/-1; no product/API/lock/FFI change or added allow/expect |
| R3-V2 | PASS (comparison) | `riscv-comparison.json`; both feature configurations have identical complete diagnostic multisets; four clippy invocations exit 101 |
| R3-V3 | PASS | fmt and all six x86/ARM clippy invocations exit 0; asserted lines exact; simd_parity 6 passed; static ARM order and both architecture test sets unchanged |

'''
user='''```powershell
# User only, repository root; not executed by agent:
python private/tools/iso_material_check.py --check
# User only, soneflow; not executed by agent, outside this R3 matrix:
cargo test --test annexb --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, soneflow-py; not executed by agent:
python -m pytest tests/test_parity_mosqito.py
```
'''
eng='''# WP4b step B — independent acceptance round 3

Overall **PASS**, zero blocking findings. This accepts only the two unused-item fixes and the specified regression checks under the user's R3 ruling. It does not assert that riscv all-targets compilation is green, or supersede R1/R2 conclusions outside this narrow scope.

Tested commit: `0a67bd5d67324ece4b0626fc702ff0173cc382f5`; previous round: `46071f7`; third-architecture error baseline: `65b0edd`. Date: 2026-12-08 (Asia/Taipei). Independent verifier: Astra. No product changes, commits or pushes.

Fixed completion conditions: snapshot/input/scope verification; all R3-V1–V3 judgments; bilingual reports and evidence; redaction/integrity checks with R1/R2 unchanged. No exploratory probe or additional target was needed.
'''+common+'''## R3-V1

The exact diff is preserved. On x86_64 the sharpness binding stays mutable. On neither x86_64 nor aarch64 it becomes immutable. The preexisting aarch64 binding at :299 and its control flow are untouched. `simd_parity_signal` gains only an x86_64/aarch64 cfg. No exemption was added. Full diff numstat, rather than a hand-picked file list alone, establishes that every other tracked path, including `soneflow/public-api.txt`, is unchanged.

## R3-V2 and parking items

Both default and internals builds at both snapshots returned **101**. Each has 14 errors: thirteen `E0433` references to missing `fpenv` in `fp_environment`, and one `field frames is never read` in the lib-test target. The compiler also emits the same E0433 explanatory failure-note, giving 15 compiler-message records per configuration. Cargo's compile-failed summaries and build-failed warning remain in full stderr logs. They are not reported as successful commands.

Normalized full diagnostic multisets are equal, not merely their counts. Comparison preserves message, level, code, nested children, primary/secondary source spans, source text, labels, columns and suggestions. Only snapshot root paths and line/byte locations are normalized; duplicate rendered diagnostics are preserved separately as text. No error/warning is filtered. New and removed sets are empty in both configurations. Neither new unused_mut nor unused simd_parity_signal remains.

Parking P-R3-1: baseline `fp_environment` has 13 missing-fpenv errors on riscv64. Parking P-R3-2: baseline lib-test `frames` is unused on riscv64. Both were reproduced at `65b0edd`, are unchanged at HEAD, and are explicitly deferred by the user. They are not new B/B2 blockers and were not repaired. Corrections: none. Blocking findings: none.

## R3-V3

All six clippy commands (host x86, aarch64 Linux, aarch64 Darwin; default/internals; all-targets; -D warnings) and fmt return 0. The x86 hash gate passes with REQUIRE_AVX2=1 and HASH_GATE_DUMP_ONLY=0. Its two asserted lines exactly match the brief. The internals simd_parity run under REQUIRE_AVX2=1 reports 6 passed / 0 failed.

On Linux aarch64 in assertion mode the sequence remains scalar at hash_gate.rs:277, scalar tail :279–282, scalar sharpness :299 through :193–196, then the NEON guard :301 -> :207 -> common/mod.rs:157. On Darwin dump-only mode it remains :269 -> :207 -> common/mod.rs:157 before return, as R2 established. This is source analysis plus cross-compilation, not measured ARM execution. The exact pre/post source transformation in static-checks.json proves there are no hidden changes in either file.

All test declarations/attributes are identical. The sole helper cfg is true on x86 and aarch64. Its three calls at :303, :352, :447 are gated by x86, aarch64, and either respectively. Six x86 tests were enumerated at 46071f7 and HEAD; their complete --list stdout is equal. The six ARM tests are unchanged by static proof and both cross-target feature builds compile; no ARM binary was run. Test names and cfg attributes are recorded in static-checks.json.

## Execution and delivery boundaries

Each snapshot used its own fresh CARGO_TARGET_DIR; previous (46071f7), baseline (65b0edd), and HEAD binaries could not substitute for one another. The first cold riscv build took several minutes; process observation showed progress from libc to thiserror build scripts, so it was allowed to complete. There was no killed process, retry or omitted check. A default-permission process-inspection call was denied; the read-only inspection was repeated with authorized escalation. This was an observation-tool permission issue, not a build failure. Verification writes were authorized through escalation from the start. Compiler JSON mode was added only to retain machine-readable diagnostic detail.

`commands.jsonl` records argv, cwd, explicit environment, UTC start and exit for each scripted verification command; `logs/` holds complete stdout/stderr. Preflight source/brief reads and read-only process observations are session tool records, not product checks. `source-hashes.json` means original unredacted source bytes. `initial-preservation.json`/`final-preservation.json` mean original inputs and previous-delivery bytes, including both earlier receipts/manifests. Delivery manifest hashes instead mean the final redacted files; it includes the R3 receipt and excludes only itself. Read-only receipt verification should enumerate the manifest scope, check every size/hash, ensure no unlisted file, and recheck protected-file hashes.

No R1/R2 passed matrix was rerun beyond the R3 brief. No extra architecture, benchmark, ARM/riscv execution, CI, public-api tool matrix, mutation testing, forbidden ISO/data access, checker, or Python parity was performed. All-targets clippy compiles test code; it does not execute those tests. No official material was read, quoted or delivered. All newly delivered files are textual UTF-8; no binaries or archives are included. Path-redaction and manual inspection results are in delivery-audit.md and manual-path-review.json. The ISO checker is explicitly user-only and is not claimed as passed. Optional user commands (not R3 evidence):

'''+user
zh='''# WP4b 步驟 B — 第三輪獨立驗收

總判定 **PASS**，阻擋項 0。本結論只涵蓋兩個未使用項修正及本輪指定回歸，採用使用者 R3 裁決；不宣稱 riscv 的 all-targets 已能成功編譯，也不重判本輪範圍外的 R1/R2 結論。

受驗 commit：`0a67bd5d67324ece4b0626fc702ff0173cc382f5`；前輪 `46071f7`；第三架構錯誤基準 `65b0edd`。日期：2026-12-08（Asia/Taipei）。獨立驗收者：Astra。未修產品、未 commit／push。

固定完成條件：快照／輸入／範圍核對；R3-V1～V3 完整判讀；雙語報告與證據；去識別化及完整性核對、R1/R2 不變。本輪不需要決策探針或額外 target。
'''+common+'''## R3-V1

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

'''+user
(O/'report.md').write_text(eng,encoding='utf-8'); (O/'report.zh-TW.md').write_text(zh,encoding='utf-8')
receipt='''# ASTRA-DONE-r3

READY-FOR-RECEIPT — 第三輪完整交付，總判定 **PASS**。

受驗 0a67bd5d67324ece4b0626fc702ff0173cc382f5；前輪 46071f7；riscv 錯誤基準 65b0edd；2026-12-08 Asia/Taipei。

R3-V1 PASS；R3-V2 PASS（錯誤集合不增）；R3-V3 PASS。四次 riscv all-targets clippy 皆 exit 101，各 13 fpenv E0433 + 1 frames dead_code，與基準完整集合相同；不是編譯成功。六組 x86/ARM clippy、fmt、hash asserted、simd_parity（6 passed）及兩項靜態核對通過。

阻擋 0；更正 0。停車場 P-R3-1：基準 fp_environment 缺 fpenv 13 錯；P-R3-2：基準 lib-test frames 未讀。依使用者裁決保留不修。

交付：repo/docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5/。雙語報告、完整命令/exit/log、riscv 集合比較、原始輸入/來源 hash、去識別化人工檢視與 integrity-manifest 均備妥。Manifest schema 1：path_base 為驗收工作根目錄；files 每筆 path（相對路徑）、size_bytes、sha256；涵蓋本輪目錄全檔及本 receipt，只排除 manifest 自身。主代理只讀核對全部 hash/size、scope 及前兩輪不變後收件。

未做：ISO/data/禁止測試及 iso_material_check、ARM/riscv 實機、效能、CI、commit/push、本輪以外 R1/R2 重跑或額外 target。ARM 執行順序及測試集合是靜態＋交叉編譯結論。ISO checker 必須由使用者本人執行：`python private/tools/iso_material_check.py --check`。其餘使用者專屬命令見雙語報告；無代跑或分析其結果。

R1/R2 交付、兩個舊 receipt、inputs 全部保持原 hash；受驗 tracked files 不變。完整證據界線見 report.zh-TW.md。
'''
(W/'delivery/ASTRA-DONE-r3.md').write_text(receipt,encoding='utf-8')
(O/'environment-note.txt').write_text('No execution was interrupted or retried. Cold builds progressed through dependency build scripts. One read-only process-inspection command was denied under default permission; authorized escalation inspection succeeded. Acceptance commands were executed with authorized escalation. CARGO_TERM_COLOR=never was added to every scripted command; other explicit overrides are in commands.jsonl. No optional architecture was selected.\n',encoding='utf-8')
shutil.copyfile(W/'tmp/r3_report.py',O/'audit-method/r3_report.py')
print('reports prepared')
