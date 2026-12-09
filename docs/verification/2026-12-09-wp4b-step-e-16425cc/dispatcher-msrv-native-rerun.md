# Native MSRV rerun by the dispatcher (Claude)

Astra's only blocker in this round was an environment block: three native `cargo +1.88 check --all-targets --locked` runs (soneflow default, soneflow `--features internals`, soneflow-ffi) were denied by the Windows sandbox (os error 5). On 2026-12-10 the dispatcher reran exactly the commands from ASTRA-DONE.md on the frozen candidate `16425cc` (tracked tree clean; only this untracked evidence folder present), outside the sandbox, with `CARGO_TARGET_DIR` set to the separate user MSRV target directory named there. Toolchain: `rustc 1.88.0 (6b00bc388 2025-06-23)`.

This file is not listed in SHA256SUMS.json (it was added after Astra sealed the manifest).

Lines other than `Checking`, `Finished`, the command headers and exit codes (dependency `Compiling` lines) are omitted. No warnings or errors were printed.

```
== (soneflow) cargo +1.88 check --all-targets --locked 
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 13.96s
exit=0
== (soneflow) cargo +1.88 check --all-targets --locked --features internals
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.51s
exit=0
== (soneflow-ffi) cargo +1.88 check --all-targets --locked 
    Checking soneflow v0.4.0 (<WORK_DIR>\repo\soneflow)
    Checking soneflow-ffi v0.4.0 (<WORK_DIR>\repo\soneflow-ffi)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 3.65s
exit=0
```
