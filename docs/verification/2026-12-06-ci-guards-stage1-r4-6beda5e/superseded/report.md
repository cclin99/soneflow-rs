# CI guards stage 1: fourth independent acceptance

**Overall: FAIL — one blocker (R4-B1).** Frozen commit `6beda5efd34b3598522e49c3ec9c40a31a058349`; requested round date 2026-12-06 (Asia/Taipei); independent verifier GPT-6 Astra. No repair, commit, push, or mutated workflow dispatch. The user-defined stopping condition is reached: no further repair or expansion; threat-model decisions remain with the user.

| Gate | Result | Evidence boundary |
|---|---|---|
| R4-V1 MSRV | PASS regression | Both 1.88.0 Linux jobs and all four checks Finished in supplied run 47666744080. First-round 1.87 failure reused, not rerun. Local MSRV was user-reported passed, not rerun. |
| R4-V2 test lists | FAIL | Baseline exit 0; 62/62 local unit tests; all 30 old mutations rejected. Three new cases: 2 rejected, 1 silent pass. |
| R4-V3 dependencies | PASS regression | Newly ran cargo-deny 0.20.2: advisories/bans/licenses/sources ok, exit 0. BSD-2-Clause removal/numpy failure reused, not rerun. |
| R4-V4 product/CI | PASS regression | Six protected paths equal 615d65b; one commit/only three expected changed files since 9ba105e. All 19 current CI jobs success; same 21 conditional skipped steps; no new exemptions. arch/contracts annotations empty, no Node.js 20 warning. |
| R4-V5 documentation | FAIL | C1/C2 resolved, C3 count typo recorded; blanket execution/fail-closed claims still contradicted by B1. Per-sentence review delivered separately. |
| Completion condition 5 | FAIL | Independent acceptance retains one blocker; passing regressions do not waive it. |

## R4-B1: unchecked Cargo command in a counted step can erase counted tests

In the tools job, replace its existing main unittest `run:` with a literal block containing an extra `cargo test --lib -p soneflow --config ...` line before the unchanged unittest command. The override sets `target.x86_64-unknown-linux-gnu.runner` to Python `-c` executing `open("tools/test_ci_test_lists.py", "w").close()`. The full exact mutation is `new-mixed-cargo-runner-mutation.diff`.

The gate exits **0**, counts the test file, and applies no argument whitelist to that extra Cargo command. `require_plain_step` accepts any command whose first token is cargo (`tools/ci_test_lists.py:423-424`); `require_cargo_args` is called only when parse_test_job/parse_coverage identify counted test targets (`:500-509`, `:543-553`). The tools parser validates unittest arguments and then uses the generic step check (`:569-574`). Thus R3-B2's direct counted-command fix is effective, but its sibling command entrance remains open. R3-B1's job-value fix rejects the reproduced inline defaults/env bypasses.

**Observed:** gate exit 0 before modification of the scratch test file; executing only the runner's Python statement in the archived scratch copy exits 0; that test module then reports **Ran 0 tests / OK**, exit 0; gate still exits 0. The file was restored immediately. Baseline had 62 tests. This is not a local Cargo test: the mutated Cargo command was never executed locally.

**Inferred CI effect:** tools runs on x86_64-unknown-linux-gnu with Python 3.11.18 available before the step; baseline Ubuntu CI builds/runs the library. Cargo's documented target runner passes the built executable to the configured Python command, which ignores that appended argument, empties the listed Python module, and returns success. The following unittest command can therefore silently omit its 62 cases. Current CI is the unmodified baseline, not a mutated-workflow success claim. See `mixed-ci-prerequisites.txt`, `mixed-config-parse.json`, and `semantic-sources.md` for the official Cargo semantics and precise evidence boundary. Full combined unittest or modified CI was not run.

This is inside the brief's explicit direction “uncounted Cargo commands and counted commands in the same step.” It is not the excluded case of a separate step with no test command changing environment. It changes only the mutation's workflow text; no source change is required in the submitted candidate. Finding it triggers FAIL and stops new probes/repairs.

## Cases and regression evidence

| New mutation | Exit | Assessment |
|---|---:|---|
| Duplicate defaults; second block changes shell | 2 | Rejected by fixed-form validation |
| --test followed by --no-run as a value | 2 | Rejected by test-name/argument validation |
| Uncounted Cargo with runner in counted unittest step | 0 | R4-B1 |

All **30/30** prior cases were independently replayed on `git archive 6beda5e`. Five empty-file cases have textual metadata rather than complete git additions; the named empty files were created manually in scratch and removed after each case. Remaining patches applied with exit 0. Each mutation, command, exit and origin hash is in `replay-results.json`, `new-mutations.json`, and `commands.json`. No cases were silently dropped.

CI tools main unittest total is **296**, including this gate's **62** cases; separate list-tests unittest total is **10**; both OK and `ci_test_lists: ok`. All current CI evidence comes from supplied exports with recorded original hashes. `.github`, deny.toml and Cargo.lock are unchanged from 0608a70, supporting explicitly reused canaries/action metadata. Six empty protected diffs and the three-file round diff are retained.

## Corrections, parking lot and exclusions

C1 resolved (literal whole-line comments versus folded/inline comments); C2 resolved (inline job env no longer bypasses JOB_ENV); C3 is the historical brief count typo, now 30 = 24 + 6. No additional standalone correction is raised; inaccurate blanket execution claims are part of B1/V5.

P1: existing Buffer() DEP0005 warnings in arch/contracts are unrelated to the Node.js 20 gate. Existing duplicate syn warning does not fail cargo-deny. No parking-lot investigation was reopened. The 21 platform/feature conditional skips match the prior round as a set; job export ordering differs.

Not done: no ISO material handling, data-reading tools/tests, iso_material_check, local cargo check/test, pytest, product repairs, commits, pushes, or CI dispatch. User-only private material check, if needed in the full private repository: `python private/tools/iso_material_check.py --check`. No restricted test needs to be run for this narrow round. Local MSRV remains user-reported evidence.

PyYAML was unavailable (exit 1); no install attempted. The new block uses the existing YAML literal style and its shell/TOML payload was parsed independently. One annotations parsing attempt failed because the supplied .json file is labeled JSON fragments; recovery preserves the source and verifies both empty arrays. These failures are recorded, not counted as passed checks.

Delivery contains bilingual reports, sentence review, commands, mutations, excerpts, input/source and prior-round hashes. Both redaction passes, skipped/warning interpretation, final unchanged checks and post-redaction hashes are recorded in `delivery-audit.json` / `SHA256SUMS.json`. The integrity manifest excludes itself only. Original input/source hashes retain their original meaning; redacted delivery hashes refer to the actual delivered bytes.
