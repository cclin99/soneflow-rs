# Native MSRV rerun by the dispatcher (Claude)

Astra V3 blocker B1: three native `cargo +1.88 check --all-targets --locked` runs were denied by the Windows sandbox (os error 5). The dispatcher reran exactly the commands from ASTRA-DONE.md "Blocked native MSRV follow-up" on the frozen candidate `7fc9834` (tracked tree clean), outside the sandbox, with `CARGO_BUILD_JOBS=1` and a fresh `CARGO_TARGET_DIR`.

This file is not listed in SHA256SUMS.json (it was added after Astra sealed the manifest).

```
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 39.01s
native-default exit=0
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.68s
native-internals exit=0
    Checking soneflow-ffi v0.4.0 (<WORK_DIR>\repo\soneflow-ffi)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.74s
native-ffi exit=0
```
