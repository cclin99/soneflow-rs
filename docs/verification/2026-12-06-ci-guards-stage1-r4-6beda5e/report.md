# CI guards stage 1: fourth independent acceptance

**Overall: FAIL — independent acceptance not established.** Frozen commit `6beda5efd34b3598522e49c3ec9c40a31a058349`; requested date 2026-12-06 (Asia/Taipei); verifier GPT-6 Astra. **Zero confirmed in-scope silent bypasses. One unresolved acceptance item R4-U1.** This is an incomplete acceptance result, not a demonstrated product defect.

The earlier “confirmed R4-B1” conclusion is withdrawn. Cargo's package-root test working directory invalidates the inference from the collected repository-root Python demonstration. The proposed GITHUB_WORKSPACE correction was never written or executed. A coordinator-reported tool/model cybersecurity-risk flag ended that refinement; no further payload development or execution occurred. See retraction.md. No repair, commit, push or mutated CI dispatch.

| Gate | Result | Evidence boundary |
|---|---|---|
| R4-V1 MSRV | PASS regression | Supplied run 47666744080: both Linux Rust 1.88 jobs, all four checks Finished. First-round 1.87 failure reused; local MSRV user-reported passed, not rerun. |
| R4-V2 test lists | PARTIAL | Baseline exit 0; 62/62 local cases; all 30 prior mutations rejected. Three new mutations: exits 2, 2, 0. Third case's checker acceptance is observed; its CI non-execution effect is not established. |
| R4-V3 dependencies | PASS regression | New cargo-deny 0.20.2 run: advisories/bans/licenses/sources ok, exit 0. BSD-2-Clause removal/numpy failure reused, not rerun. |
| R4-V4 product/CI | PASS regression | Six protected paths equal 615d65b; only three specified changed files in one commit since 9ba105e. All 19 jobs success, same 21 conditional skipped steps, no new exemptions. arch/contracts annotations empty, no Node.js 20 warning. |
| R4-V5 documents | PARTIAL | C1/C2 resolved; C3 count typo recorded. Per-sentence review delivered. Mixed-command execution guarantees remain unresolved, not disproved. |
| Completion condition 5 | NOT ESTABLISHED | PASS cannot be issued while R4-U1 is unresolved. Overall binary result is FAIL on this acceptance boundary. |

## R4-U1: mixed-command runtime effect unresolved

`require_plain_step` accepts a command beginning with cargo (`tools/ci_test_lists.py:423-424`); directly counted test/coverage commands receive argument allowlisting (`:509`, `:553`), while the tools unittest parser uses the generic step validator (`:569-574`). This static entrance is observed. The exact collected mutation is retained in `new-mixed-cargo-runner-mutation.diff`; it places an uncounted Cargo command in the same step as a counted unittest command. The gate exits 0.

The isolated runner Python demonstration was executed in the archived **repository root**. It changed only the archived test module, whose unittest invocation then reported **Ran 0 tests / OK**, exit 0; the gate again exited 0. The file was restored. This demonstration is valid only for that recorded cwd. Cargo's documented unit/integration test working directory is the **package root**, so the mutation's relative path is not validated for actual CI. A path error would make CI red and be outside the specified silent-pass threat scope. No Cargo test or altered workflow was run. The baseline tools host/Python and library job evidence cannot fill this gap.

Consequently the old R4-B1 defect claim and its document-disproof claims are withdrawn. No corrected variant exists. R4-U1 is an acceptance limitation, not a confirmed silent bypass. The user-defined stop-on-found-bypass condition is not claimed as satisfied; no threat-model decision was taken on the user's behalf. Further work stopped after the risk flag and coordinator instruction.

## Completed checks

All 30 prior mutations were replayed on `git archive 6beda5e`; all rejected with exit 1 or 2. Five textual empty-file cases were manually created by their exact names in scratch; 25 patches applied successfully. Each origin hash/diff/command/exit is delivered. The three new cases are duplicate malicious defaults (2), option-like --test value (2), and the unresolved mixed Cargo case (0). No fourth or corrected mutation ran.

The old R3-B1 inline defaults/env and R3-B2 --no-run cases now reject. Job values follow fixed forms/depth rules and directly counted Cargo arguments follow the allowlist. This evidence supports those repairs within the tested forms, without claiming all execution semantics are closed.

CI tools ran 296 main unittest cases including 62 for this gate, then a separate 10; both OK, and ci_test_lists: ok. Both MSRV jobs have both checks Finished. Current CI evidence is supplied exports with original input hashes, not a live refresh or new dispatch. .github, deny.toml and Cargo.lock match 0608a70; historical 1.87/license canaries and immutable action-runtime metadata are explicitly reused.

## Corrections, parking lot and limits

C1 resolved: literal full-line comments distinguished from inline/folded comments. C2 resolved: inline job env rejected. C3 recorded: historical count typo, 30 = 24 + 6. C4 (verifier correction): retract premature confirmed-bypass conclusion because the semantic demonstration used the wrong working-directory assumption.

P1 remains unchanged: Buffer DEP0005 warnings are not Node.js 20 runtime deprecations; duplicate syn warning accompanies successful cargo-deny. Twenty-one platform/feature skipped steps match the prior set. No parking-lot expansion.

No ISO material/data-reading program, iso_material_check, local cargo check/test, pytest, product repair, commit, push or CI dispatch was executed. User-only private check if needed: `python private/tools/iso_material_check.py --check`. PyYAML unavailable (exit 1), no install; supplied annotation fragments initially failed standalone JSON parsing, then were correctly read as two empty labeled arrays. Redaction's first two checks exposed evidence-writer path reintroduction; corrected only this round's evidence writer and preserved failed logs.

The risk flag and unexecuted correction are recorded as limitations, not proof of a vulnerability. Prior reports/DONE and tracked files remain unchanged. Bilingual reports, sentence review, all collected evidence, command exits and final redaction/integrity results are included. SHA256SUMS.json covers all files in this round recursively except itself; source/input hashes keep their original meaning. Superseded drafts are clearly labeled historical; current reports and retraction.md govern.
