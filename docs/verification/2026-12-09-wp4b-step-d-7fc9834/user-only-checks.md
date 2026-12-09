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
