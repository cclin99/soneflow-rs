# Reproduction commands and provenance

All temporary paths and CARGO_TARGET_DIR were under the task root. `TEMP` and `TMP` used `work-arm/temp`. No tests or mutations were executed by this reviewer.

1. In tested `soneflow`: `cargo clippy --target aarch64-unknown-linux-gnu --all-targets -- -D warnings`; same with `--features internals`; `cargo build --release --lib --target aarch64-unknown-linux-gnu`.
2. In tested `soneflow-ffi`: `cargo check --offline --target aarch64-unknown-linux-gnu --all-targets`.
3. `llvm-objdump -d -r --demangle work-arm/target-arm/aarch64-unknown-linux-gnu/release/libsoneflow.rlib > work-arm/arm-disassembly.txt`. LLVM tool from active rustc sysroot's llvm-tools component. This is the release rlib produced in step 1.
4. `git archive --format=tar --output=work-arm/base.tar 1d0cd5b soneflow soneflow-ffi soneflow-py`; separate archive of `Cargo.toml Cargo.lock`; extracted with Windows System32 tar into work-arm/base. Baseline source was never modified. Extra standalone lockfiles produced by earlier unsuccessful workspace-less attempts are not effective workspace lockfiles; final runs resolve the archived root lockfile.
5. In each of the three crate directories of each snapshot: `cargo expand --offline --lib --release --ugly` redirected stdout into `<snapshot>-<crate>.expanded.rs`. Tested first run omitted `--offline`; successful final baseline runs included it. Same active toolchain, default features, no test configuration. Compare complete output bytes, not normalized tokens.
6. Additionally in each snapshot's soneflow directory: `cargo expand --offline --features internals --lib --release --ugly`, both exit 0. `python work-arm/extract_evidence.py` produces the disassembly excerpts and four byte comparisons; exit 0. Source is included with evidence.
7. `git diff 1d0cd5b d221907 -- soneflow/src soneflow-ffi/src soneflow-py/src`; `git diff 1d0cd5b d221907 -- Cargo.toml Cargo.lock soneflow/Cargo.toml soneflow-ffi/Cargo.toml soneflow-py/Cargo.toml tools/arch_rules.toml`.
8. Live CI log originally downloaded by the CI verifier with `gh run view 46254458749 --repo cclin99/soneflow-rs --log` (exit 0). Search only named WP1 tests; `f5-ci-lines.txt` carries original line numbers. No restricted test output is included.

See `exit-codes.txt` for initial host failures and accepted successful reruns. F1/F2 primary build logs, toolchain version, original rlib hash and comparison result are retained. Expanded full source/rlib/full disassembly stay in working storage; delivery contains reviewed disassembly excerpts and reproducible identity evidence.
