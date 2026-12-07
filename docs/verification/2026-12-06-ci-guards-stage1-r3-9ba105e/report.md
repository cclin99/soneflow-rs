# CI guards stage 1: third independent acceptance

**Overall: FAIL. Two blockers.** Tested commit `9ba105e89f8e68e828a65718fe1d334701daa1f9`; 2026-12-06 (Asia/Taipei); independent verifier GPT-6 Astra. Review only: no product edits, commit, push, or workflow dispatch.

| Gate | Result | Evidence boundary |
|---|---|---|
| R3-V1 MSRV | PASS | Both Linux MSRV jobs in run 47662371535 succeeded, with both checks Finished. Reused first-round 1.87 canary run 47649908798 failed in both MSRV jobs. `.github` unchanged since 0608a70. Local Windows checks are user-run, reported passed; not rerun. |
| R3-V2 test lists | FAIL | Baseline exit 0; 48/48 unit tests passed; all 24 prior cases rejected. Two new cases silently pass. |
| R3-V3 licenses | PASS | Newly ran cargo-deny 0.20.2, all four checks exit 0. Reused first-round BSD-2-Clause removal canary: exit 4, numpy rejected. deny.toml and Cargo.lock unchanged. |
| R3-V4 product/CI | PASS | Six protected paths unchanged from 615d65b; only the three specified files changed since round 2; all 19 CI jobs succeeded; no new exemptions. arch/contracts annotations empty, no Node.js 20 warning. |
| R3-V5 documentation | FAIL | The claimed fixed-form/fail-closed execution guarantee is contradicted by both blockers; three corrections below. |
| Completion condition 5 | FAIL | Independent acceptance has blockers; green baseline checks do not waive them. |

## Blockers

**R3-B1: inline job defaults bypass the shell allowlist.** Add `defaults: {run: {shell: "echo {0}"}}` after tools/runs-on. The checker exits 0 and counts all 12 unittest files. PyYAML 6.0.3 confirms a valid nested mapping. Neither of the two unittest steps overrides shell. [GitHub's job-default and custom-shell rules](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#custom-shell) substitute the temporary script pathname into `{0}`; echo prints that name without executing the test commands. This is a direct job-level change inside the specified threat scope, not a preceding uncounted step changing environment or an external platform input.

Root: `tools/ci_test_lists.py:386-415` accepts defaults but inspects only following child lines beginning with shell; an inline mapping is never inspected. Evidence: `new-defaults-flow-shell-mutation.diff`, its `.txt`, `defaults-semantics.json`, and `semantic-sources.md`. No mutated workflow was dispatched. Runner behavior is a semantic inference supported by official documentation and YAML parsing. A local inert echo demonstration could not start due to Windows environment restrictions and is not claimed as passed.

**R3-B2: cargo --no-run is counted as executing tests.** Replace `cargo test --test hash_gate -- --nocapture` with `cargo test --no-run --test hash_gate -- --nocapture`; the checker exits 0. `require_plain_step` validates the cargo program token, while `parse_test_job` classifies --test targets without rejecting non-executing Cargo options (`tools/ci_test_lists.py:376-380,419-440`). The [official Cargo documentation](https://doc.rust-lang.org/cargo/commands/cargo-test.html#test-options) states that --no-run compiles without running tests. Evidence: `new-cargo-no-run-mutation.diff` and `.txt`. No local cargo test was executed. This finding does not claim that hash_gate cannot execute in another CI job: the specific counted command does not execute it, which meets this round's stated threat definition.

## Replay and new cases

The prior B2 shell-tail and B3 quoted/spaced guard cases now fail as expected. The repair addresses those cases but does not close all allowlist entry points. There are 21 preserved diff files (7 first-round, 14 second-round), plus 3 first-round empty-file cases recorded only in mutations.json: **24/24** independently rejected with exit 1 or 2. The brief's 23 corresponds to the nine-row first-round ledger plus fourteen second-round cases, omitting the separately stored minimal-echo diff. Nothing was omitted here; see `mutation-inventory.md` and `replay-results.json`.

Empty-file metadata is not an actual git file-addition patch, so the named empty files were explicitly created in the archived copy before checking. An initial helper trimmed trailing patch context and git apply exited 128; after preserving the exact context, the entire replay succeeded. The failed command remains recorded.

| New case | Exit | Interpretation |
|---|---:|---|
| Inline defaults / echo shell | 0 | R3-B1 blocker |
| Cargo --no-run | 0 | R3-B2 blocker |
| Pytest --co | 2 | Correctly rejects collect-only option |
| YAML multiple documents | 2 | Correctly rejects unsupported form |
| env Python prefix | 2 | Correctly rejects noncanonical prefix |
| Inline job env / PYTHONOPTIMIZE | 0 | C2 allowlist/documentation mismatch; no demonstrated total test non-execution |

Actual parsed lists match ci.yml: hash-gate 1, integration 12, internals 8, validator 1; 22 targets in each coverage job; tools 12, pytest 4; 6 Rust and 1 Python local-only entries. Only command text and filenames were compared; restricted tests/materials were not opened or executed. CI's main tools group ran **282** unittest cases including all **48** cases of this file, then a separate **10** cases. Both were OK; the gate printed `ci_test_lists: ok`. See `ci-tools-excerpts.txt`.

## Documentation review and corrections

| Claim | Assessment |
|---|---|
| CONTRIBUTING requires listed new files; tools has no local-only option | Supported by implementation and three missing-file canaries |
| Rust/binding tests unable to run in CI can use documented local-only entries | Supported by the two tables |
| CONTRIBUTING only counts executing commands and rejects every other form | False: R3-B1/R3-B2 |
| CHANGELOG Tools: Rust 1.88, both Linux architectures, all targets and internals | Supported by current CI evidence |
| CHANGELOG Tools: lists agree/local-only rules | Set comparisons supported; execution guarantee false |
| CHANGELOG Tools: dependency license allowlist | Supported by deny.toml and new cargo-deny run |
| CHANGELOG Tools: download-artifact v7 uses Node.js 24 | Current CI resolves the same action SHA 37930b1 checked in round 1; runtime metadata is explicitly reused |
| Docstring R1-R7 set rules, Python argument rules, assigned interpreter variables | Supported by baseline/tests, not a proof of closed execution semantics |
| Docstring fixed keys, default shell and JOB_ENV promises | Incomplete nested/inline mapping validation: B1/C2 |
| Known limit for uncounted steps changing environment | Accurately described, outside scope; no new matrix opened |

C1: broad “no comments” wording in the docstring and CONTRIBUTING is imprecise. Literal-block full-line comments are skipped by step_commands, including existing coverage comments. Distinguish these from forbidden inline comments; this textual issue alone is not proof of skipped tests.

C2: `env: {PYTHONOPTIMIZE: "1"}` still exits 0 although its name is not in JOB_ENV. This disproves the documented name allowlist, without demonstrating that this case prevents all test execution.

C3: historical mutation count needs the concrete 24-case inventory above. Unrelated CONTRIBUTING product/ISO content was not revalidated; the review table covers this stage's relevant paragraphs only.

## Parking lot, limitations, and delivery

P1: arch/contracts logs contain unrelated Buffer() DEP0005 deprecations. These do not violate the specified Node.js 20 warning gate; no repair was attempted. Existing duplicate syn warning is allowed by unchanged configuration and cargo-deny still reports all four checks OK. Composite-action skipped branches and “skipped” in unittest names/descriptions are not skipped unittest cases; see `inspection-audit.md`.

Local Windows MSRV is user-reported evidence. The 1.87 and license canaries are explicitly reused. CI review uses supplied run exports/logs/annotations; no workflow was retriggered. Two cargo help pager attempts returned 0 with fatal pager errors, and the inert echo command failed to start; those outputs are unusable semantic demonstrations. Official documentation supplies the semantics instead.

No ISO material/data, local cargo check/test, pytest, or iso_material_check was processed/executed. If required, the private ISO delivery check is **user-only in the user's full repository**: `python private/tools/iso_material_check.py --check`. No repair, commit, or push. Further decisions belong to the user.

Delivery includes command/exit records, all mutations, CI excerpts, original source/input hashes, prior-round preservation hashes, redaction results, and SHA256SUMS.json. Delivery hashes cover post-redaction bytes; source/input hashes retain their original meaning. See delivery-audit.json for actual final redaction/integrity results. The manifest excludes itself to avoid self-reference. Workstation paths in deliverables are placeholders.
