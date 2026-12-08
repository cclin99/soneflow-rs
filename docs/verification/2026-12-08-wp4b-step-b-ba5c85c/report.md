# WP4b Step B independent acceptance

**Verdict: FAIL — one blocker (B1), one correction (C1).**

Tested snapshot: `ba5c85c31dbf341070acbde64316fae86f2734d4`; baseline: `65b0edd`. Date: 2026-12-08, Asia/Taipei. Verifier: Astra, independent of the implementer. This is the local Step B acceptance required by ASTRA-BRIEF.md; it is not final WP4b/NEON acceptance or an ARM runtime result.

B1 is a missing required test dimension, not an observed numerical regression. The stream E1.3 test checks total loudness only, whereas the frozen plan requires total and specific loudness. The requested local runtime, compile and mutation checks were still completed. No source repair or weakened assertion was made.

## Identity and scope

The four frozen input hash prefixes match: BRIEF-B 85aba0d5, plan-excerpt-B 25a19852, prereg e10452cf, IMPLEMENTATION-REPORT-B e99199ad. Full original-input hashes (including ASTRA-BRIEF) are in `input-sha256.json`; these hash the original inputs, not redacted copies. Final input and source integrity are independently rechecked.

The original worktree was clean before evidence creation; subsequent untracked changes are this new evidence directory only. Exactly five commits occur between baseline and HEAD (2318b3c, 9e84f2a, b877997, fa0c316, ba5c85c), affecting 34 authorized files. Public API inventory, Cargo.lock/manifests, C ABI/headers, Python, benches, bench workflow, README/CHANGELOG, dispatch module and lib/internals entry files are unchanged. The three AVX2 kernels retain product arithmetic/control flow. Product changes are only the permitted cfg(test) records/helpers and aarch64 compile-only scalar-forwarding shells. No NEON dispatch is enabled. See `logs/commits.txt`, `logs/stat.txt`, `logs/protected-diff.txt`, `logs/source-diff.txt`.

## V1–V7

| Check | Result | Evidence and limit |
|---|---|---|
| V1 scope/protected paths | PASS | Frozen identity, five commits, permitted changes only; protected diff empty and tracked sources unchanged. |
| V2 x86 local gates | PASS within authorized scope | All prescribed safe runtime/build/tool gates passed. ISO tests excluded; full historical docs scan deferred. See commands and user-only.md. |
| V3 ARM compilation | PASS | Linux GNU and Apple Darwin, both feature sets, all-targets/lib clippy -D warnings; all-targets check; FFI GNU ARM all-targets check. No ARM execution. |
| V4 test completeness and red/pass inventory | FAIL (B1); red/pass prediction subcheck PASS | Ten guards, three 2a, nine 2b match source; 24→26 call sites all assigned; no extra predicted failure. B1 is missing stream-specific evidence, not an incorrect red-list entry. |
| V5 movement/counters | PASS | All 10 assertion sets retained and run on x86 before/after; four counter tests pass; two one-point mutations each cause the intended positive-counter test to fail. |
| V6 safety | PASS | Six added unsafe fn and 28 blocks documented; only the explicitly permitted tests/common dead_code attribute is new. |
| V7 docs/CI | PASS | 164 bilingual references equal and source names exist; allowed REQUIRE_NEON placement and tool accept/reject tests pass. Real ARM collection and contracts CI remain deferred. |

## Findings

**B1 — blocking: E1.3 stream-specific-loudness comparison is absent.** `inputs/plan-excerpt-B.md`, E1.3 requires stream and batch scalar/SIMD comparisons of total and specific loudness, with separate maximum absolute/relative errors and worst difference/tolerance ratios. `soneflow/tests/simd_parity.rs:390-405` collects only `frame.n`; it neither observes nor asserts a specific-loudness vector. `:409-425` covers n_specific only in the batch test. `StreamFrame` (`src/zwtv/stream/frame.rs:42-48`) does not expose that vector, and plain stream calls deliberately do not compute it. The absence cannot be replaced by batch evidence or stream total-loudness agreement without prior user approval (plan §0.4). No such exception is in the frozen inputs. B must deliver the agreed tests, so overall PASS is unavailable even though all executed non-mutant gates pass.

**C1 — correction, nonblocking: workflow universal wording is inaccurate.** `.github/workflows/wp4b-neon-red.yml:1-4` and the brief say every step continues and every cargo test carries --no-fail-fast. All five execution steps satisfy both; the five --list steps lack --no-fail-fast, and the three setup actions lack continue-on-error. Listing does not execute failing assertions, and its targets compile, so this does not prevent collecting the predicted red inventory. Clarify the wording or bring the options into literal alignment; no repair was made.

No new out-of-scope parking item was opened. The implementer's P1–P4 were not revalidated as separate work or silently promoted into requirements; their earlier user decisions remain intact.

## B-stage proof mapping

| Proof | Step B assessment |
|---|---|
| E1.1 | PASS: ARM scalar-parity test and six-signal cross-architecture hash test exist with exact requested thresholds/constants; Windows hash test prints only; Linux constants need CI. |
| E1.2 | PASS: ARM nonlinear test retains Zero/MosqitoTail and 1e-12/1e-14 tolerance. |
| E1.3 | FAIL (B1): bursts/onset and 1e-10/1e-12 are present; batch total/specific and stream total pass locally; stream specific is absent. |
| E1.4 | PASS for B test delivery: disabled ARM dispatch is correctly predicted red; x86/forced scalar assertions pass. |
| E1.5 | PASS: automatic batch/stream positive counters and explicit false zero counters pass; mutation sensitivity demonstrated. |
| E1.6 | PASS for B setup: hardware-vs-dispatch guards, ARM-only env, tool acceptance/rejection and workflow collection commands exist; actual ARM collection pending. |
| E1.7 | PASS for B test delivery: ARM predicate shell true and negative assertions produce expected R1/R2; TwState prestate test is ARM reachable. |
| E1.8 | PASS for B test delivery: TOL/NL lane tests retain sibling-bit assertions and demand SIMD execution; expected R7. |
| E1.9 | PASS for B test delivery: all 26 helper call sites, FZ/DN/cold replay, FP environment and architecture-specific alignment assessed. |
| E1.10 | PASS for B test delivery: sharpness scalar/NEON branches preserve bit assertions; expected G8/G10. |
| E1.13 | PASS: 10 moved tests retain assertion strength and pass before/after; intentionally x86-only in B. |
| E4.4 | PASS for B scaffolding only: NEON unfrozen constants and selective print-only handling exist; existing scalar constants/dump_only expression unchanged. E freezes NEON; B guard prevents ARM scalar assertions, as already recorded by implementer P1. |
| E4.5 | PASS for local document change/reference equality; actual contracts CI deferred until D per brief. |
| E4.6/E4.9 | PASS for local architecture/metrics/safety gates; CRAP explicitly skipped as B requires. |

The other E-items belong to A, C–F or final WP4b verification by the reverse index; they are not waived, replaced or claimed complete here. In particular no ARM runtime, performance, NEON mutation/coverage, release semver, package or complete CI acceptance is claimed.

## Reproduction, deviations and delivery integrity

`commands.jsonl` records argv, working directory, explicit overrides, start time, exit code and output-log link for the verification runs. The run environment used CARGO_NET_OFFLINE=true, TMP/TEMP inside the authorized tmp directory, and REQUIRE_AVX2=1 / HASH_GATE_DUMP_ONLY=0 for the corresponding host tests. `scripts/` retains the local orchestration/audit sources; set WP4B_ACC_ROOT to a fresh authorized workspace before adapting them. A shared-target secondary run was rejected after the HEAD inventory revealed baseline binaries. All affected evidence and the failed inventory analysis are retained under rejected-shared-cache IDs; cache-evidence-rejection.json maps them to replacements. Final admitted baseline, HEAD-list/metrics, batch-mutation and stream-mutation runs use four distinct target directories. The primary V2/V3 matrix was completed before baseline builds and is unaffected.

One initial cold-build attempt was interrupted (4294967295) and the orchestration restarted with streaming logs and an explicit offline/temp environment; successful later gates supersede the interruption. Doctests printed >60 seconds notices while their child processes continued to finish; these notices are not compiler warnings or performance measurements. `arch_check --skip-crap` intentionally reports CRAP SKIPPED. Tool unittest logs contain deliberate negative-fixture errors/skips; the complete suite itself passed. `py_contract_dump` retains its intentionally ignored dump-only test in the ordinary CI list; `stream_contract::silence_throughput_within_20pct_of_sine` is also ignored as in CI and was not run because performance is outside B. The two integration groups have 37 and 48 passed tests, respectively, each with one ignored test; ignored tests are not counted as passed.

No ISO material/data-reading command, annexb_validator (even --list/--skip), parity_mosqito, golden generator/setup or private checker was executed. The full historical-doc path scan was deferred to avoid processing prior ISO evidence: the two changed contract files and every file in this new delivery were checked. `user-only.md` lists all excluded/deferred commands and limits.

Redaction runs, strict check results, supported-format/manual path review and changed-file audit are in `redaction-audit.json` and the corresponding logs. All delivered artifacts are UTF-8 text; no binary or ZIP is included. `integrity.json` hashes the final redacted evidence files and separately the redacted external delivery/ASTRA-DONE.md receipt. It excludes itself to avoid a recursive hash. Original-input/source hashes retain their original meaning. The user-only ISO material checker remains pending.

## Measured local evidence / 本輪本機實測

| Gate / 閘門 | Result / 結果 |
|---|---|
| lib, default / internals | 190 / 190 passed each |
| doctest, default / internals | 29 / 29 passed each |
| integration default / internals | 37 / 48 passed; one ignored in each |
| FFI test-panic | 29 passed |
| tools unittest discover | 334 passed |
| relocated kernels on baseline | 10 passed |
| host hash gate | Both exact asserted lines match baseline; exit 0 |
| two counter mutations | Each exit 101 at the intended > 0 assertion; source restored |

| Test inventory / 測試集合 | Baseline | HEAD | Missing after declared renames / 改名後缺漏 |
|---|---:|---:|---:|
| lib-0 | 186 | 190 | 0 |
| lib-1 | 186 | 190 | 0 |
| plain | 37 | 38 | 0 |
| internals | 45 | 49 | 0 |
| hash | 1 | 1 | 0 |

E1.3 host metrics / 本機差值（only emitted observables; no stream-specific row exists / 僅既有觀察量，串流比響度沒有結果）：

```text
batch n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n_specific bursts: max abs 3.512e-13, max rel 7.742e-11, worst diff/tol 7.208e-2
stream n bursts: max abs 3.082e-13, max rel 5.251e-14, worst diff/tol 5.240e-4
batch n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
batch n_specific onset: max abs 5.063e-14, max rel 8.494e-13, worst diff/tol 6.012e-3
stream n onset: max abs 2.061e-13, max rel 8.975e-15, worst diff/tol 8.971e-5
```

The stream mutation leaves its now-unused test-only recorder and can emit a dead_code warning; this belongs only to the deliberate mutation copy, not to candidate clippy. / 串流突變移除讀者後可出現測試記錄函式 dead_code 警告，僅屬突變副本，不是受驗候選的 clippy 警告。
