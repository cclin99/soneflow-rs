# User-only and deferred checks / 交使用者執行與待後續驗證

None of the commands below was executed by the AI. Run licensed-material checks only from the user's licensed working copy; this acceptance clone intentionally lacks the private checker and licensed data. Results remain pending and are not treated as passes.

以下指令本輪一律未由 AI 執行；請由使用者本人在持有授權材料的工作副本執行。本驗收 clone 沒有 private checker 或授權 data。不得把未執行寫為 PASS。

From soneflow/ / 在 soneflow/：

```powershell
cargo test --test annexb
cargo test --test annexb_validator
cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
```

The ci.yml annexb_validator command was excluded completely, including its --skip csv_ and --list variants. Both ordinary integration lists (12 and 8 binaries) were run unchanged; none of their members needed removal.

ci.yml 的 annexb_validator 整支排除，連 --skip csv_ 與 --list 都沒有執行。兩串普通整合清單（12 與 8 個 binary）原樣執行，沒有從這兩串移除任何項目。

From repository root / 在 repo 根目錄：

```powershell
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

The following licensed-data preparation tools were neither required nor run; only the user may invoke them if preparation is necessary. / 下列資料準備工具不是本輪必要步驟，也未執行；若需要準備授權資料，僅由使用者本人執行：

```powershell
python tools/gen_golden.py
python tools/golden_manifest.py
bash tools/setup_env.sh
```

BRIEF-B.md, "交付前要跑的", second additional bullet requires `python tools/redact_paths.py --check --strict docs`. This existing requirement is deferred, not a new user obligation. Repository-wide historical-doc redaction was not rerun: to avoid processing previous ISO-related evidence, this round checked the two changed behaviour-contract documents and the complete new evidence directory only. For the full historical docs sweep, user command: / 這對應 BRIEF-B.md「交付前要跑的」額外清單第二項，屬原要求延期，非新增使用者義務。本輪避免處理歷史 ISO 相關證據，路徑檢查僅處理兩份變更契約與本輪新證據目錄；歷史 docs 全域檢查交使用者：

```powershell
python tools/redact_paths.py --check --strict docs
```

ARM runtime, ARM test collection and predicted red-list reconciliation require the two real runners after the owner-authorized push. Cross-compilation is not runtime evidence. The full contracts CI gate needs the actual multi-runner inventories; the local check proves 164 bilingual references and source-name existence only. / ARM 執行、測試收集與紅燈逐支對照等待擁有者授權推送後的兩個實際 runner；交叉編譯不等於執行。完整 contracts CI 需要實際多 runner 收集紀錄，本輪只證明 164 個雙語引用一致及名稱存在。

No push, commit, tag, CI dispatch, ARM execution or performance measurement was performed. B-local FAIL does not claim failure of numerical kernels, and any later B repair or C/D implementation requires its own user decision. / 本輪沒有 push、commit、tag、CI 觸發、ARM 執行或效能量測。B 本機驗收 FAIL 不代表已觀察數值核心錯誤；後續修正或 C/D 實作另由使用者決定。
