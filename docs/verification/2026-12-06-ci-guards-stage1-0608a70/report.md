# CI guards stage 1 independent acceptance

Date: 2026-12-06 (Asia/Taipei). Reviewer: Astra, independent of implementation. **Overall: FAIL; one blocker, B1.** No candidate code was changed, committed, or pushed.

Candidate: `0608a70e1ba3449cf3f2a7c0a2e208717f41f020`. Baseline: `615d65bd66900285a5e3196ae94608ba2532d203`. Candidate CI: `47649905412`. Canary CI: `47649908798`, commit `29ac2ecc8209bef3b18e3a43e1ebbfec92c91919`. Independent Git comparison confirms the canary changes only the MSRV action from 1.88.0 to 1.87.0.

BRIEF SHA-256: `819d906e45e6776aee9b65d73cb73622e3c654578b74729e31cc59f5fef42f2c`. Original input hashes are in `input-sha256.json`. The implementation log was treated as claims; conclusions below use fixed Git objects, supplied original CI metadata/logs, and fresh commands.

## Frozen completion conditions and results

The five conditions remain unchanged: (1) both locked MSRV checks pass on Linux x86_64/aarch64 at 1.88 and the 1.87 CI canary fails; (2) three test-file lists detect omissions; (3) a permissive dependency allowlist passes normally and rejects numpy when BSD-2-Clause is removed; (4) protected product paths are unchanged, existing CI is green without added exemptions, and Node 20 warnings disappear; (5) independent acceptance has no blockers.

| Verification | Result | Evidence boundary |
|---|---|---|
| V1 MSRV | CI condition satisfied; two local checks BLOCKED | Both Linux jobs used 1.88.0 and both commands reached Finished. Both 1.87 CI jobs failed with manifest rust-version rejection; the other 17 jobs passed. Local 1.88 workspace and internals checks failed with Windows access-denied errors, not successful verification. Local 1.87 checks independently confirmed both manifest rejection and E0658 when ignoring rust-version. |
| V2 test-list gate | **FAIL: B1** | Baseline checker passes, 15 unit tests pass, and ordinary omission canaries fail as expected. Echo-only Python command strings are incorrectly counted as execution. |
| V3 dependency licenses | PASS | cargo-deny 0.20.2: all four checks exit 0. Removing BSD-2-Clause exits 4; numpy 0.30.0 is the sole rejected crate. Candidate CI also runs and passes all four checks. |
| V4 unchanged product / CI | PASS | Only six intended files changed; each of the six protected paths has an empty diff and exit 0. All 19 jobs succeed, no new exemptions. Baseline arch/contracts annotations contain the Node 20 warning; candidate annotations are empty. |
| V5 documentation | Correction, no separate blocker | Most statements are verified; the blanket tools local-only option is inaccurate (C1). Test-list claims remain subject to B1. |

The ordinary new-file canaries satisfy the basic omission example, but the brief explicitly classifies silent acceptance of a violation as a blocker. B1 triggers that existing rule, so condition 5 and overall acceptance fail. Environment BLOCKED is not a product failure and is not relabeled local PASS based on CI evidence.

## B1: echo strings are accepted as unittest/pytest execution

`tools/ci_test_lists.py:217–223` searches for `-m <module>` anywhere in a token list without validating the executed command. `parse_ci:293–304` merges those arguments; R6 at 373–377 and R7 at 379–388 consequently accept false execution lists.

Minimal reproduction in a temporary archive of the candidate: add the empty file `tools/test_zz_astra_unexecuted.py` and add only this tools-job step:

```yaml
- run: echo python -m unittest tools/test_zz_astra_unexecuted.py
```

All original real test commands and local-only lists remain unchanged. The new test is not in an actual unittest command or a local-only list. Echo merely prints its arguments. Nevertheless the checker exits **0**, reports `ci_test_lists: ok`, and counts `tools unittest: 13`. This violates R6 and the explicit fail-closed contract. See `canary-r6-minimal-echo.txt` and its adjacent mutation diff.

Two corroborating canaries also exit 0: prefixing both real unittest commands with echo (`canary-echo-unittest.*`), and prefixing the sole pytest command with echo (`canary-echo-pytest.*`). The latter affects R7. These are one root-cause blocker, not three unrelated findings. Candidate code was not repaired.

Decision record: predeclared rule was to classify accepted echo-only pseudo commands as an existing R6/R7 silent-acceptance blocker, otherwise dismiss the concern. Three isolated probes, under ten minutes including analysis; B1 confirmed, no strategy reversal.

## V1: MSRV evidence limits

The workflow matrix at `.github/workflows/ci.yml:256–280` uses ubuntu-latest and ubuntu-24.04-arm, pins 1.88.0, and includes --locked in both required checks. Candidate logs identify x86_64-unknown-linux-gnu and aarch64-unknown-linux-gnu hosts and show Finished for each command. See `ci-47649905412-excerpts.txt` and `ci-summary.json`.

The 1.87 CI canary satisfies the required red outcome, but proves enforcement of the declared rust-version, not a slice_as_chunks compiler failure in CI. Both subsequent internals steps were skipped after the first check failed. The local 1.87 command without --ignore-rust-version independently exits 101 for the same manifest requirement.

The local command with --ignore-rust-version exits 101 with E0658 `slice_as_chunks` at `soneflow/tests/common/mod.rs:78:31`. This establishes that this Windows workspace/all-targets check still fails to compile on 1.87 after bypassing manifest validation. It supplements rather than rewrites the CI failure cause. It does not independently reproduce that compiler diagnostic on both Linux hosts, prove the library alone requires 1.88, or establish a complete lower-bound curve for every older compiler. No test binary was executed.

Local 1.88 workspace check exits 101 because the crossbeam-utils build script cannot execute (Windows os error 5). The internals check exits 101 because its generated executable cannot be linked/copied to build-script-build.exe. Limited diagnostics find the hashed executable present, destination absent, expected toolchain host, and no RUSTC/target overrides. No ACL, protection, or toolchain settings were changed, and no retry replaced these failures. Both prescribed local checks are **BLOCKED by environment**; Linux CI evidence is separately valid. See `msrv188-*.txt`, `local-environment-diagnostic.txt`, and `rustc188.txt`.

## V2: contract-by-contract review

| Rule | Implementation lines | Fresh evidence |
|---|---|---|
| R1 Rust target in CI xor local-only | 334–343 | New unlisted Rust file exits 1 with R1. |
| R2 required-features grouping | 308–311, 345–352 | Unit tests cover internals moved into integration and the converse; rejection assertions pass. |
| R3 execution/collection equality | 354–358 | Remove api_errors from collection only: exit 1, R3. |
| R4 coverage equals test union | 360–365 | Remove api_errors from arch coverage only: exit 1, R4. |
| R5 local-only existence/exclusion | 367–371 | Missing and CI-listed local-only cases are covered by passing rejection tests. |
| R6 tools list coverage | 373–377 | Ordinary new-file omission exits 1; pseudo-command bypass B1 remains. |
| R7 pytest/local-only coverage | 379–388 | Ordinary new-file omission exits 1; pseudo-command bypass B1 remains. |
| Parse errors / duplicates | 226–305, 324–332 | Rename semantic --step hash-gate: exit 2. Duplicate api_errors in a collection list: exit 1. |

Baseline counts: integration 12, internals 8, hash-gate 1, annexb_validator 1, each coverage list 22, Rust local-only 6, tools unittest 12, pytest 4 plus one local-only Python test. Only filenames/workflow text were inspected; those tests were not executed. Candidate tools-job logs show the new 15 tests within the successful 249-test batch and a successful standalone checker.

## V3, V4, and V5

The actual cargo-deny 0.20.2 accepts the v2 licenses.allow syntax. The five allowed licenses are MIT, Apache-2.0, Apache-2.0 WITH LLVM-exception, BSD-2-Clause, and Unicode-3.0; no GPL-family permission or exclude-dev setting was added. The first-line comment matches the actual four-check command. The pre-existing syn duplicate-version warning is retained as P1. `canary-license.txt` contains only numpy 0.30.0 as rejected. Python environment numpy 2.4.6/scipy 1.17.1 are separate packages from the Rust numpy 0.30.0 crate tested by this canary.

`protected-1.txt` through `protected-6.txt` independently cover soneflow/src, soneflow-ffi/src, soneflow-py/src, soneflow/public-api.txt, soneflow-ffi/include, and Cargo.lock. `diff-stat.txt` lists only ci.yml, CHANGELOG, CONTRIBUTING, deny.toml, and the new checker/test files. `diff-ci-docs.txt` shows no new if/continue-on-error or other exemption. Existing platform-specific skipped steps are not new exemptions.

The four Unreleased Tools entries were checked individually: MSRV wiring and successful Linux checks are evidenced; test-list wiring and ordinary omissions are verified but B1 limits the claim; permissive dependency checking is verified; download-artifact v7 and Node24 are verified. CI resolved v7 to `37930b1c2abaa49bbe596cd826c3c89aef350131`; its [official action metadata](https://raw.githubusercontent.com/actions/download-artifact/37930b1c2abaa49bbe596cd826c3c89aef350131/action.yml) declares `using: 'node24'`. The original response hash and CI resolution lines are recorded in `action-runtime.json`, avoiding reliance on a moving tag.

New workflow comments: all three crates declare rust-version 1.88; other Rust jobs use stable; required all-targets/internals checks are present and do not run tests; both Linux architectures are covered; target_os=macos references are in test modules (`platform-cfg.txt`); PyO3 has Python setup. The statement about confirming Windows locally at release time is a process statement, not proof of historical release execution or a local 1.88 pass in this round. The broad test-list comment is limited to the three specified file families and remains subject to B1.

**C1 (correction):** `CONTRIBUTING.md:69–74` offers CI listing or a local-only whitelist for all three file families, but this snapshot has only LOCAL_ONLY_RUST and LOCAL_ONLY_PY. Tools has no whitelist and R6 requires unittest listing. Narrow the wording for tools; the generic CHANGELOG wording should likewise not imply an existing tools exception mechanism. This documentation issue does not bypass correctly listed current tests.

**P1 (parking):** pre-existing duplicate syn versions warn under cargo-deny; this is not a license allowlist failure and no bans policy was changed. **P2 (parking):** R3 explicitly excludes collection for annexb_validator and the CLI example; tests outside the three specified families are outside this round. No scope expansion was made.

**P3 (parking):** the supplied CI cargo-deny logs additionally contain warning[yanked] for pin-project-lite 0.2.17; the local run did not reproduce it. Both CI runs still report all four checks ok, and Cargo.lock is unchanged from baseline. This is retained as an existing dependency observation, not a claim that the crate is currently yanked, and no dependency update was made.

## Execution, exclusions, and delivery

`commands.json` records each primary command, cwd, exit code, and elapsed time. `additional-commands.json` records Git/toolchain follow-ups. Output files also carry command/exit metadata. Canaries were confined to temporary Git archives. Initial and post-gate porcelain outputs are empty; only this new verification directory is added to the repository for delivery.

No official ISO material, data, private area, or pre-existing verification files were opened. No cargo test, pytest, annexb/annexb_validator binary (including --list), golden test, data generator, or iso_material_check was run. The private material checker is explicitly user-only under the brief: in a user's local repository containing that private tool, run `python private/tools/iso_material_check.py --check`. This isolated clone has no private area. No ISO conformity, numerical, or runtime acceptance is claimed.

Delivered files are UTF-8 text (md/json/txt/diff), with no binaries, ZIPs, workbooks, or official source snippets. The compiler's own project test-helper diagnostic is not official ISO source. Redaction and manual format/path checks are recorded in `delivery-audit.json`. `SHA256SUMS.json` hashes the final redacted files and excludes itself to avoid circular hashing. candidate-source-sha256 records fixed-checkout working-file bytes, including local line endings, rather than Git blob object IDs. Input/action metadata hashes keep their original-byte meaning; redacted copies are not claimed byte-identical to the originals.
