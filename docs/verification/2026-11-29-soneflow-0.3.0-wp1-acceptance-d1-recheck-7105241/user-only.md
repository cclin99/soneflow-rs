# 待使用者執行 / User-only checks

以下指令本輪完全未執行。請使用者本人在具有合法材料、且自行確認產品來源為 `7105241b030372372a681ddc4b567c888a2b8c16` 的環境執行；本輪的獨立 clone 沒有材料。不要把下列步驟當成本報告已通過的證據，也不要交 AI 處理輸出。

The agent did not execute these commands or process their outputs. The user must run them in a licensed-material environment at the tested source snapshot. They are pending, not failed.

1. 在 `soneflow` crate 目錄 / From the core crate:

```powershell
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
```

2. 在 repo 根目錄、已安裝受驗 wheel 的 Python 環境 / From the repository root, with the tested wheel installed:

```powershell
python -m pytest soneflow-py/tests/test_parity_mosqito.py
```

3. 在有私有工具與材料清單的 repo 根目錄 / From the repository root containing the private checker:

```powershell
python private/tools/iso_material_check.py --check
```

若使用者的私有區另有 `tests-crate` 驗收清單，依其既有命令由本人執行；本輪未開啟該清單，故不猜測其指令。以上不使用 `--ignored` 或 `--include-ignored`。各命令均須由使用者記錄結束碼及實際涵蓋範圍。

The private tests-crate list, if applicable, also remains user-only; it was not inspected and no command is invented here. Record each exit code and actual coverage. This delivery is an independent WP1 acceptance report, not ISO conformity or release authorization.
