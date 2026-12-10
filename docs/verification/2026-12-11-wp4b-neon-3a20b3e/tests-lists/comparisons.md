# Test-set comparisons / 測試集合比較

All rows: old subset of new; exactly one addition; no removal. Addition: `zwtv::batch_checked::tests::order5_batch_hooks_unhooked_first_block_fault_replays_from_start`.

|Source|Old|New|Result|
|---|---:|---:|---|
|local x86_64 default|200|201|PASS|
|local x86_64 internals|200|201|PASS|
|ubuntu-latest default CI|200|201|PASS|
|windows-latest default CI|200|201|PASS|
|ubuntu-24.04-arm default CI|201|202|PASS|
|macos-15 default CI|201|202|PASS|
|x86_64 internals CI|200|201|PASS|
|ubuntu-24.04-arm internals CI|201|202|PASS|
|macos-15 default real lib lists|201|202|PASS|
|macos-15 internals real lib lists|201|202|PASS|
