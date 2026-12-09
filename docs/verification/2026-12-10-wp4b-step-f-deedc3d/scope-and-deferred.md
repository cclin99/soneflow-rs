# Scope, execution boundaries and user-only checks

This round is local acceptance of F/E4.8, not completion of the entire WP4b plan. Windows PowerShell launched argument-array Python subprocesses; per-command environment overrides used no POSIX inline assignments and did not persist to the shell. Base/c1/c2/c3/final have separate CARGO_TARGET_DIR directories. No commit, push, release, remote CI trigger, code repair, or mutation was performed. No ISO material or data/ file was opened, read, executed or used for comparison. Cross-target clippy is compilation evidence only.

`inputs/ASTRA-BRIEF-F.md` and the four supplied inputs had their SHA-256 prefixes independently checked before worktree/build work. Exact originals are in input-hashes.json. The first recorded status followed creation of this evidence folder and therefore shows this untracked folder only; tracked content was clean. The parent agent separately reported a pre-folder empty git status. No other acceptance workspace was accessed. Ancestor AGENTS.md files and repo/AGENTS.md were absent; the brief's attached rules controlled the work.

Not run by instruction, not environmental blockers:

| Item | User-only command / location |
|---|---|
| ISO/data integration tests, if separately required by owner | From this workspace's repo/soneflow: `cargo test --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden` |
| Python material parity, if required | From repo: `python -m pytest soneflow-py/tests/test_parity_mosqito.py` in the user's provisioned environment. No environment was created here. |
| Private ISO material audit before committing evidence | In the user's original authorized repository containing the private tool: `python private/tools/iso_material_check.py --check`. This acceptance clone does not contain the tool. |
| MSRV | Await the F CI msrv job, or owner runs from repo: `cargo +1.88.0 check --workspace --all-targets --locked`, then from repo/soneflow: `cargo +1.88.0 check --all-targets --locked --features internals`. Not a local F gate. |
| Final remote CI | Owner handles push/trigger. After a run exists: `gh run view <F_RUN_ID> --log`; verify all 19 jobs, both hash asserted lines, unchanged py_contract_dump, and contracts 164/164. No run was triggered or fetched here. |
| NEON performance, bench, maturin, pytest, venv | Explicitly outside F. No benchmark, wheel or Python runtime acceptance claimed. E2.4 remains a later package; no new benchmark matrix or command is prescribed here. |
| gen_golden.py, golden_manifest.py, setup_env.sh and any data-reading program | Prohibited for this agent and unnecessary to F. Not run; no derived output inspected. |

The user-only list does not imply these tests were executed, passed, failed or blocked in this round. Their exclusion does not change the local F verdict.
