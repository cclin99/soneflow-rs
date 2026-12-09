# User actions / 交使用者執行

## Environment blockers / 環境阻擋

Run outside the sandbox, preserving candidate16425cc. Commands below use a separate user MSRV target. Capture full output and exit code. / 請在沙箱外、維持受驗快照執行，記錄完整輸出與退出碼。

- `msrv-native-default`:
```powershell
Set-Location '<WORK_DIR>/repo/soneflow'; $env:CARGO_TARGET_DIR='<WORK_DIR>/tmp/target-candidate-msrv-user'; cargo +1.88 check --all-targets --locked
```
- `msrv-native-internals`:
```powershell
Set-Location '<WORK_DIR>/repo/soneflow'; $env:CARGO_TARGET_DIR='<WORK_DIR>/tmp/target-candidate-msrv-user'; cargo +1.88 check --all-targets --locked --features internals
```
- `ffi-msrv-native`:
```powershell
Set-Location '<WORK_DIR>/repo/soneflow-ffi'; $env:CARGO_TARGET_DIR='<WORK_DIR>/tmp/target-candidate-msrv-user'; cargo +1.88 check --all-targets --locked
```

## Excluded user-only checks / 非本輪阻擋的使用者專屬項目

Use your licensed working copy at the candidate snapshot; this acceptance clone does not contain the private checker/materials. These commands were NOT executed. / 在持有合法材料且固定受驗快照的使用者原工作區執行；本clone沒有私有checker/材料。以下均未執行。

```powershell
cargo test --test annexb_validator -- --skip csv_
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
```

Working directory: that licensed working copy / soneflow. The first line is the specifically excluded CI command; even its --list was not run by the auditor.

```powershell
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```

Working directory: licensed repository root. The checker is absent in this clone. Generators/setup_env were not run and are not prescribed as acceptance prerequisites here.

Post-push: user/dispatcher must run candidate ci.yml through the authorized CI flow, obtain ARM test/coverage/py/contracts output and all runner results. Actual aarch64 bench labels belong to later E2.4; no benchmark is requested in this local round. No remote action was taken.
