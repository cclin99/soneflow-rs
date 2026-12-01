# User decision: blocker B1

- Date: 2026-12-01
- Commit under test: `2f7ca81` (`release/0.3.0`)
- `report.md` / `report.en.md`, `commands.md`, `evidence/` and `MANIFEST.sha256` in this folder are the verifier's original delivery, unchanged; the verdict remains FAIL (1 blocker). This file and `.gitattributes` were added when the folder was committed and are not listed in `MANIFEST.sha256`.

## Decision

The user explicitly accepts B1. 0.3.0 is released from the commit under test, with no code change and no re-run of the acceptance.

## Reasons

- B1 is the canary mutant `soneflow/src/core/main_loudness/core_band.rs:19:12` (Diffuse field `le += DDF_C[band]` changed to `-=`). The 7 integration tests named in the brief missed it because `hash_gate` freezes only the Free field.
- CI runs `cargo test --lib` on every platform, and the verifier's supplementary run confirmed that it catches this mutant (`diffuse_and_free_field_differ_only_by_ddf` and `order4_downstream_restart_flush_and_due_ab` fail; see `evidence/a4_mut_lib_check.log`). What A4 is meant to show, that CI fails when the output path is changed, holds in substance.
- The gap lies in the brief's mutation whitelist, which listed only integration tests and left out `--lib`, which CI already runs and which reads nothing from `data/`. It is not a gap in CI. 0.3.0 does not change the Diffuse-field code.

## Follow-ups (parking lot, decided item by item by the user after 0.3.0)

- Add a frozen `FieldType::Diffuse` hash to `hash_gate`, or list `diffuse_and_free_field_differ_only_by_ddf` in `BEHAVIOUR-CONTRACTS.md` (verifier's P2).
- Include `--lib` in future canary mutation whitelists (verifier's P2).
- The CRAP description in `CONTRIBUTING.md` lines 85–91 is out of date (verifier's P1).
- The cargo-mutants command in `commands.md` elides its middle with `...`; the actual arguments can be recovered from the `outcomes.json` files under `evidence/` (correction).
