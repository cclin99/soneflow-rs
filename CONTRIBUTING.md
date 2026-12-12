# Contributing to soneflow

Thank you for helping improve soneflow. Contributions are especially useful when
they include a reproducible fixture, the calibration and field assumptions, and
the exact command used to obtain a result.

By participating, you agree to follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
Security-sensitive reports should follow [SECURITY.md](SECURITY.md), not a
public issue.

## Scope and contracts

- The engine accepts calibrated acoustic pressure in pascals at exactly 48 kHz.
- Keep MoSQITo parity evidence separate from ISO Annex B acceptance evidence.
- Treat golden hashes and scalar/SIMD/thread-count parity as compatibility
  contracts. Do not update fixtures or loosen tolerances merely to make a test
  pass.
- Keep the existing Rust, C ABI v1, and Python layouts stable unless the change
  explicitly proposes a versioned contract change.
- Do not commit ISO publications, local source archives, generated `data/`,
  credentials, or machine-specific paths.
- ISO licenses the electronic insert of ISO 532-1 (the Annex A program and the
  Annex B test material) for use, not for republication. Do not commit its
  source, excerpts of it, patches that carry its lines, the Annex B test signals
  or reference series, and do not upload them to CI as cache or artifact.
  Results computed with them (differences, maxima, verdicts) may be published.

## Development setup

Install Rust 1.88 or newer (the `rust-version` declared by every crate) and
Python 3.9 or newer. Python 3.11 is the documented local golden-generation
environment. From the repository root:

```powershell
cargo build --workspace
cargo test
cargo fmt --check
cargo clippy --all-targets -- -D warnings
```

The Python extension and tests require a local virtual environment:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install maturin numpy pytest
.venv\Scripts\maturin.exe develop --release -m soneflow-py\Cargo.toml
$env:SNF_REQUIRE_PARITY='1'
.venv\Scripts\python.exe -m pytest soneflow-py\tests -q
Remove-Item Env:SNF_REQUIRE_PARITY
```

See [docs/GOLDEN-REGEN-SOP.md](docs/GOLDEN-REGEN-SOP.md) before running or
regenerating reference fixtures. Verify an existing local fixture set with:

```powershell
.venv\Scripts\python.exe tools\golden_manifest.py --verify
```

## Change workflow

1. Open an issue for contract changes, numerical changes, or significant API
   additions before implementation.
2. Add a failing test that demonstrates the intended behavior or defect.
3. Make the smallest implementation change that satisfies it.
4. Run the focused test, then the full correctness gates above.
5. Document user-visible changes under `Unreleased` in
   [CHANGELOG.md](CHANGELOG.md).

A new test file must be listed in CI (`.github/workflows/ci.yml`), or CI
fails (`tools/ci_test_lists.py`). A `tools/test_*.py` file goes into a
`python -m unittest` command of the `tools` job; it has no local-only
option. A `soneflow/tests/*.rs` or `soneflow-py/tests/test_*.py` file that
cannot run in CI (for example because it reads `data/`) goes into the
script's local-only list instead, with its reason. A test counts as listed
only in a plain command that runs it: the script reads only the plain forms
`ci.yml` uses (in a step that runs tests: only counted test commands — plus
the `py` job's single venv interpreter-choice line — with unique plain keys,
no shell operators, comments after a command, conditions, extra keys or
arguments it does not know; at top level and in checked jobs: unique plain
keys in one fixed form each) and fails on anything else; its docstring lists
the rules and the known limit for non-counted steps.

When numerical behavior could change, also run the bitwise hash dump and compare
all four recorded lines exactly:

```powershell
cargo test -p soneflow --features internals --test golden_zwtv dump_zwtv_output_hashes -- --ignored --nocapture
```

## Benchmarks

Only report benchmark results after correctness gates pass. Record CPU, OS,
toolchain, Rayon thread count, commit, command, median, and comparison baseline.
Run Criterion benchmarks individually and do not mix one-thread and multi-thread
history without clearly labeling it.

## Known limitations of the repository tools and tests

- `cargo crap` (the CRAP step of CI's `arch` job) also reports test functions
  that live in product files (`#[cfg(test)]` items and modules). A per-scope
  CC limit in `tools/arch_rules.toml` can therefore sit above 15 to admit such
  a test helper; `zwtv` has 17 for that reason. The product-code limits (CC at
  most 15 and at most 80 lines of code per function) are checked by
  `tools/fnmetrics.py --check`, which leaves test code out and also runs in the
  `arch` job.
- `tools/public_api.py` reads the HTML that rustdoc writes, which is not a
  stable format. Most changes to it make the check fail rather than pass
  quietly: an unknown section in `all.html` stops the tool, and a listed item
  it can no longer find counts as a difference. That is likely, not
  guaranteed. When the check fails after a toolchain upgrade, find out whether
  the API or the HTML changed before rewriting the list with `--write`.
- Only x86_64 and aarch64 are built and tested; CI runs no other
  architecture. The product code has fallbacks for other architectures (for
  example `use_simd()` in `soneflow/src/simd/mod.rs` returns `false` there, and
  `soneflow/src/zwtv/stream/denormal.rs` has a guard that does nothing), but
  on a third architecture (for example riscv64) the test code does not build:
  `soneflow/tests/fp_environment.rs` defines `mod fpenv` only for x86_64 and
  aarch64 and its tests call it unconditionally. In addition, the `frames`
  field of `StreamRun` in `soneflow/src/zwtv/stream/env_tests.rs` is read only
  by tests gated to aarch64 or to x86_64 or macOS, so there it is never read,
  which `-D warnings` turns into an error. Both were already so in 0.4.0,
  before the NEON backend.
- The cross-architecture hash check in `soneflow/tests/simd_parity.rs`
  (`filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64`: the SIMD
  filter bank's output hashes, AVX2 on x86_64 and NEON on aarch64) asserts
  only under `target_os = "linux"`, because its values were measured on Linux
  with glibc. On macOS and Windows it prints the hashes and asserts nothing.

## Pull requests

Keep pull requests focused. Describe the behavior change, test evidence,
numerical-contract impact, and any verification that could not be run. Generated
C headers must be regenerated from the Rust ABI source rather than edited by
hand. In a Windows working tree with `core.autocrlf` on, the working copies of
`soneflow-ffi/cbindgen.toml` and of the header are CRLF: regenerate from an LF
copy of the configuration, write the header through a Git Bash redirect, and
check that the result contains no `\r`; otherwise it will differ from the
header CI regenerates on Linux.
