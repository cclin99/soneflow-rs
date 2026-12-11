# soneflow 0.5.0 independent pre-tag acceptance

**Overall: PASS. Zero blockers; one documentation-method correction, resolved by the stated precedence; no new parking-lot items.**

Tested C2: `7630d0d701446c6da8072a751f61ab2b94890299`; baseline `v0.4.0` (`5ea009e`); CI run `48700122204`. Measured C1: `bb35b66db9eccc9fa0050e19451f0a0da9b8f5fc`, CI `48696230966`. Independent verifier: GPT-6 Astra; date: 2026-12-11 (Asia/Taipei).

All 30 in-round proof items hold. Only E1.9, E2.8, E5.4 and E5.5 are out of round. No environmental items remain. This verdict does not replace user checks or subsequent tag/release gates. Tested content, the brief and inputs were not modified; no commit or push was made.

| Item | Verdict | Basis | Evidence |
|---|---|---|---|
| E1.1 | PASS | Three crates, lock and CFF are 0.5.0; only three lock version lines change; every remaining 0.4.0 occurrence is history or comparison. | static-results.json; documentation-audit.md; diff-release-all.txt |
| E1.2 | PASS | All 54 sentences have evidence; Unreleased is empty; serde_json is a transitive dev dependency through criterion. | changelog-sentence-audit.md; cargo-tree-serde.txt |
| E1.3 | PASS | 62 direct raw-value rounding checks match both languages; platform, Q4, reproduction and historical citations are correct. | readme-number-audit.md; metrics-results.json |
| E1.4 | PASS | Both ROADMAP versions update release status; line 15 is unchanged; doc_pairs succeeds. | documentation-audit.md; doc_pairs.txt |
| E1.5 | PASS | Both checklists name 0.5.0 and [auto] refreezing; synchronization dates are updated. | documentation-audit.md; doc_pairs.txt |
| E1.6 | PASS | All eight group-B items, including seven PF-5 locations, are present and checked with before/after grep. | documentation-audit.md; location-grep-0.txt through location-grep-41.txt |
| E1.7 | PASS | P9/P4 are disclosed; all three PC-9 locations in two files are complete; narrowed claims match product callers. | documentation-audit.md; location-grep-42.txt through location-grep-47.txt |
| E1.8 | PASS | CRLF/Git Bash guidance is added; configuration and header are unchanged. | documentation-audit.md; diff-cbindgen-unchanged.txt; cbindgen-compare.txt |
| E1.9 | Out of round | Tag and GitHub release follow acceptance. | ACCEPTANCE-BRIEF.md section 0; inputs/plan-excerpt.md E1.9 |
| E1.10 | PASS | All five static checklist items are checked; the SOP is read only, without material tests. | documentation-audit.md; extra-results.json; changed-files-redaction.txt |
| E2.1 | PASS | Both Linux x86 Rust hash gates assert; frozen constants are unchanged. | ci-results.json (job 149697311964:823-824); diff-v040-hashes.txt |
| E2.2 | PASS | ARM test and coverage assert scalar/NEON including tails; constants are unchanged. | ci-results.json (149697312015:824-826; 149697311903:931-932); diff-wp4b-hashes.txt |
| E2.3 | PASS | Both Linux Python gates assert; ARM forced-scalar old-value assertions pass. | ci-results.json (149697312112:605-612; 149697312053:606-613; 149697312015:921); diff-v040-hashes.txt |
| E2.4 | PASS | Local debug/release Rust and the C2 wheel Python frozen hashes all assert. | hash-debug.txt; hash-release.txt; python-hashes.txt; wheel-build.txt; wheel-loaded.txt; hash-env-confirmation.txt |
| E2.5 | PASS | The ten synthetic-fixture MSTAT rows are identical in order and content across versions. | metrics-results.json (MSTAT); metrics-input-references.json |
| E2.6 | PASS | macOS dumps only as expected; REQUIRE_NEON=1 and NEON parity plus other CI tests pass. | ci-results.json (149697311927:870,888,1112-1116; 149697312000:665-672) |
| E2.7 | PASS | After comment stripping, eight changed Rust files have only three permitted test strings; product/build/tools and doctest collections are unchanged. | static-results.json; post-results.json; e27-supplied.txt; diff-wp4b-link.txt |
| E2.8 | Out of round | The user runs material and parity checks on the final evidence commit. | ACCEPTANCE-BRIEF.md sections 0,5 |
| E3.1 | PASS | CI and local semver compare against v0.4.0; 229 checks pass with no breakage. | semver-local.txt; tool-semver.txt; ci-results.json (149697312002:372-391) |
| E3.2 | PASS | Public API is exactly +2/-0; checking a clean default-only documentation target succeeds. | diff-v040-api.txt; public-api-doc.txt; public-api-check.txt; unused-targets-before-build.txt |
| E3.3 | PASS | Header equals v0.4.0; local cbindgen 0.29.4 regeneration is byte-identical, also verified in CI. | diff-v040-api.txt; tool-cbindgen.txt; cbindgen-compare.txt; ci-results.json (149697311931:456-467) |
| E3.4 | PASS | Python interface is unchanged with only the Cargo version bump; four py runners and 164/164 contracts pass. | diff-v040-api.txt; static-results.json; ci-results.json (149698906141:251-252) |
| E3.5 | PASS | Two CI MSRV jobs and both local 1.88.0 checks succeed; initial permission errors are resolved by authorized retries. | msrv-workspace.txt; msrv-internals.txt; msrv-workspace-escalated.txt; msrv-internals-escalated.txt; ci-results.json |
| E4.1 | PASS | All four historical upper bounds are <= 1% of old means; the v0.4.0-to-WP4b-to-C2 product-code chain holds. | metrics-results.json (wp4b); diff-v040-link.txt; diff-wp4b-link.txt; extra-results.json |
| E4.2 | PASS | Four changes are -2.53%, -4.55%, +1.27%, +0.92%, below the 3% tripwire; accuracy is unchanged and preregistration predates measurements. | readme-number-audit.md; metrics-results.json; source-references.md |
| E4.3 | PASS | A1-A4 each have 30 pairs and upper < 0; 36 sampled values across six runs equal original medians. | metrics-results.json; metrics_checks.py; metrics-input-references.json |
| E4.4 | PASS | A5 has N=4 and A6 N=3; no speed threshold applies; macOS noise above 5% is disclosed. | metrics-results.json; readme-number-audit.md |
| E4.5 | PASS | All three commands in M1/M2 exit 0, using the C1 wheel and correct sdist; Q4 is applied per runner. | metrics-results.json; workflow-c1-source.txt; readme-number-audit.md |
| E5.1 | PASS | All 19 C2 jobs succeed; policy/allow counts do not increase; all local supplementary checks succeed. | ci-results.json; static-results.json; post-results.json; commands.md |
| E5.2 | PASS | All five final reviews pass; prior FAIL rounds remain referenced and all nine before/after hash records are consistent. | ci-results.json (reviews); inputs/claude-execution-log.md; source-references.md |
| E5.3 | PASS | All 34 rows are complete: 30 PASS and four out of round; bilingual reports and zero blockers. | report.md; report.en.md; MANIFEST.sha256; delivery/ASTRA-DONE.md |
| E5.4 | Out of round | Claude handles committing evidence and verifying committed blobs. | ACCEPTANCE-BRIEF.md section 0; inputs/plan-excerpt.md E5.4 |
| E5.5 | Out of round | The user performs release checks, antivirus scanning and review of formats not covered by tools. | ACCEPTANCE-BRIEF.md sections 0,5; inputs/plan-excerpt.md E5.5 |
| E5.6 | PASS | Every rlib from clean default/internals release builds has 20 pow relocations in the target function. | post-results.json; pow-excerpt-default.txt; pow-excerpt-internals.txt; tool-rustc.txt |

Evidence filenames are under `evidence/` unless they name `commands.md` or `source-references.md` in this folder. Input paths are workspace-relative references, not delivered copies. CI line numbers refer to original logs; original SHA-256 values are in source-references. commands.md records executed commands, working directories, exit codes and output tails.

## Integrity, environment and scope

Before work, the manifest SHA-256 was verified as `421fd9dadf159211c7b5b899ac7cbc6da20e38833443140b4893badb79b52b7c`, then all 3830 files matched with no unlisted files. Final revalidation matches. The brief SHA-256 is `39b58d2191699ee6a21ffd7cdf76a918a13cc632d878f818b84170ff2991247b`, unchanged. HEAD, tracked index and tracked working tree are unchanged; see post-results.json.

Local Windows x86_64 uses rustc 1.99.1 (58cf8f9c3, LLVM 23.1.1), Python 3.11.9, maturin 1.14.1, numpy 2.4.6 and scipy 1.17.1; the latter two match the lock. Builds are offline, with TEMP/TMP/targets inside the workspace; VIRTUAL_ENV and HASH_GATE_DUMP_ONLY are unset. Targets: tc for ordinary checks, tb for baseline, tdoc for default docs, tpow-default/tpow-internals for code generation; these dedicated directories were absent beforehand. The release wheel was built from C2 and installed into the specified venv-py.

Under D-P/D-M, no performance measurements or mutation tests were rerun. Linux/ARM/macOS conclusions audit supplied original CI records and are not local executions. No official ISO material or data was opened and no prohibited program was executed. The README Annex B subsection was checked only for absence of changes, not substantively reviewed. Only the two named prior acceptance rounds were read.

## Condition 1: Versions and documentation

Git blobs avoid CRLF comparison artifacts. static-results.json verifies three crate versions 0.5.0/rust-version 1.88, unchanged workspace Cargo and only three lock versions. documentation-audit.md lists every remaining 0.4.0 occurrence (grouping historical CHANGELOG), 21 locations for the eight group-B items including bilingual locations, three PC-9 locations, P9/P4, CRLF guidance and five static checklist items. All 48 before/after git grep calls exit 0. ROADMAP line 15 is unchanged in both languages; three document pairs have synced=2026-12-11; doc_pairs exits 0.

changelog-sentence-audit.md maps 54 sentences: four introductory facts, empty Unreleased, preserved original promises and consolidated tools entries. cargo tree -i serde_json --offline exits 0 and confirms criterion/tinytemplate dev paths. All 62 README numerical checks match in readme-number-audit.md; methodology, fixture counts, CPU, Python 3.11.18/3.11.9, shared runners, dates and Q4 are also checked. English “1 thread” corresponds to Chinese “單執行緒”, not a numeric discrepancy.

Three disclosed differences do not block: the 89.2/89.2 ms statement explicitly cites historical WP4b evidence dated 2026-12-10; the extra macOS-wide 9%-17% noise warning changes no threshold; third-architecture limitations avoid an unverified build-success claim, and lanes_valid accurately scopes callers to product bounds CORE_MAX=1e306 or f64::MAX. The provisional 2026-12-12 release date matches CFF and may be updated at tagging under the plan.

## Condition 2: Output and unchanged product code

C2 Linux x86 job 149697311964:823-824 asserts both gates; ARM test 149697312015:824-826 and coverage 149697311903:931-932 include scalar, tails and NEON. Python Linux x86 149697312112:605-612 and ARM 149697312053:606-613 assert. ARM py_contract_dump forced-scalar old-value tests pass at test:921 and coverage:827. Hash diffs against 7db3717 are empty; existing v0.4.0 x86/scalar constants are unchanged. macOS has REQUIRE_NEON=1, expected dump-only hashes and passing named parity tests; no frozen-hash claim is made.

Local hash-debug/hash-release exit 0 and assert scalar/scalar-tail/AVX2/AVX2-tail plus scalar/AVX2 sharpness. C2 wheel pytest has 84 passes and exit 0: zero-init N=0x14ea93cd3db8ee1e, tail=0x6b9dfe6cb1b8dc0a; sharpness stationary=0x53172cb2126f1a2a, time-varying=0xd0585e0a285103ce, tail=0x33e0cf164b92acb9. Ten synthetic MSTAT rows match exactly; their private producer was not executed.

e27_check.py was read and rerun, but its PASS was not the sole evidence. All added/deleted/modified Rust paths were independently inventoried (eight, all modified), stripped with the specified strip_comments, then blank lines/trailing whitespace removed: no product difference, only the permitted ignore reason and two assertion messages. Independent TOML comparison, build.rs/.cargo filename inventory and baseline/C2 doctest collections supplement its workspace/lock/doc-fence checks: 29 identical tests for each feature set. tools is unchanged; parsed ci.yml is identical; py_contract_dump remains in the independent test job. The sole Rust difference from 8224c17 to 7db3717 is 65 lines of tests in a cfg(test) module. E2.7 holds.

Script review (E2.7): e27_check.py (a) checks only the specified product-path numstat shape, with one +65/-0 file; it does not itself prove that the added contents are tests. (b) inventories all .rs statuses, rejects additions/deletions/renames, normalizes using strip_comments from the baseline Git blob, and restricts the three old-line allowlisted changes to a single string interior with unchanged surrounding code. (c) fenced() recognizes only triple-backtick blocks in /// and //! comments, additionally rejecting triple backticks on added lines and added line-doc comments matching its five-or-more-space pattern. (d) compares parsed Cargo/lock data, checks build.rs/.cargo, unchanged tools and equal ci.yml YAML. This is not a complete Rust/Markdown syntax or semantic proof: block doc comments, tilde fences, tabs or other indentation restructuring are not fully covered by (c), and line normalization is not a general proof of arbitrary literal semantics. This round does not treat those heuristics as sufficient: diff-wp4b-link.txt and test-only-linkage.txt establish that the +65 lines belong to the cfg(test)-linked test module; all eight Rust-file diffs in diff-release-all.txt were reviewed, and static-results.json records every added/removed line-doc comment plus eight block_doc_present=false results. The actual changes contain only the listed prose and three simple test strings, with none of the uncovered forms. post-results.json additionally confirms identical baseline/C2 doctest collections of 29 tests for both feature sets. TOML, lock, build files and CI also have independent checks. These tool limitations therefore leave no unresolved gap in the tested changes.

## Condition 3: Interfaces and MSRV

Local and CI semver 0.51.0 use v0.4.0 and release-type patch: 229 checks pass, 31 are skipped, with no breakage. The skipped entries are tool-classified inapplicable checks, not a skipped baseline. API additions are exactly neon_available/use_neon. cargo doc --no-deps --offline uses fresh default-only tdoc, followed by public_api --doc-dir ... --check; both exit 0. C/Python diffs meet their limits; four py runners succeed and the contracts aggregate matches 164/164.

cbindgen 0.29.4 uses original configuration bytes from git cat-file. Python subprocess writes raw bytes, equivalent to the brief’s raw shell redirection while avoiding PowerShell transcoding. Regenerated and original header SHA-256 values match exactly, exit 0; CI ffi Linux also completes the step.

Both initial MSRV commands exit 101 because rustc 1.88.0 -vV cannot launch (os error 5). Following the brief, execution was authorized outside that restriction and the original commands with the same environment were retried: workspace all-targets and internals all-targets both exit 0. No environmental item remains. Both CI MSRV jobs also succeed. Initial failures and retry outputs are retained.

## Condition 4: Audit of recorded measurements

The four WP4b E3.6 comparisons follow (milliseconds; upper=dbar+1.699×SE):

| Case | old mean (ms) | new mean (ms) | dbar (ms) | SE (ms) | upper (ms) | 1% old (ms) | Result |
|---|---|---|---|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 181.885347370 | 181.550600659 | -0.334746712 | 0.403553634 | 0.350890913 | 1.818853474 | PASS |
| zwtv_10s_t1/avx2/480000 | 89.241376070 | 89.241373948 | -0.000002122 | 0.152707126 | 0.259447285 | 0.892413761 | PASS |
| stream_push_10s_480chunk/scalar | 173.658433583 | 173.432205524 | -0.226228059 | 0.260691345 | 0.216686536 | 1.736584336 | PASS |
| stream_push_10s_480chunk/avx2 | 73.691571796 | 73.789829521 | 0.098257726 | 0.135066714 | 0.327736073 | 0.736915718 | PASS |

All four satisfy upper <= 1% of the old mean. Sources: report.zh-TW.md:55,68-77 and performance/x86/batch-1/analysis/summary.json in the 2026-12-10-wp4b-neon-8224c17 round. That first round had an overall FAIL for another item; it is not represented as an overall PASS. E3.6 passed then, and the second 3a20b3e report:3 has overall PASS. The specified product paths have an empty v0.4.0-to-943c6f5 diff; 943c6f5-to-8224c17 is the verified comparison above; 8224c17-to-7db3717 adds tests only; E2.7 proves unchanged product code from 7db3717 to C2. This supports the historical 89.2/89.2 ms citation and the decision not to remeasure performance.

| Case | selected raw (ms) | v0.4.0 display (ms) | change (%) |
|---|---|---|---|
| zwtv_10s_t1/scalar/480000 | 178.957052500 | 183.6 | -2.528838508 |
| zwtv_10s_t1/avx2/480000 | 87.335261111 | 91.5 | -4.551627201 |
| stream_push_10s_480chunk/scalar | 174.581010556 | 172.4 | 1.265087329 |
| stream_push_10s_480chunk/avx2 | 74.879370000 | 74.2 | 0.915592992 |

The single-thread scalar median selects run 3 and AVX2 run 1; Python means 7.612/7.763/7.836 ms select run 2. No tripwire exceeds +3%, so no repeat/probe is required. Accuracy rows match 0.4.0; sharpness JSON is identical except versions and all ten MSTAT rows match. Preregistration SHA-256=`2691574603348ad21378e34e8343cf8a2bdd910183bcb4df61f837c3198b8ed6` matches the log; its timestamp 2026-12-11T10:12:16+08:00 precedes all eight ARM runs and all 15 x86 started records.

| Run | scalar mean (ms) | NEON mean (ms) | dbar (ms) | SE (ms) | upper (ms) | ratio | old/new CV (%) |
|---|---|---|---|---|---|---|---|
| a1-48696841796 | 203.575937291 | 116.003835267 | -87.572102023 | 0.074220339 | -87.446001668 | 1.754907 | 0.176/0.323 |
| a2-48696859428 | 205.539152394 | 94.792272374 | -110.746880020 | 0.013223781 | -110.724412817 | 2.168311 | 0.036/0.037 |
| a3-48696877466 | 235.313567391 | 87.112130387 | -148.201437004 | 2.070027450 | -144.684460367 | 2.701272 | 9.471/16.810 |
| a4-48696896196 | 206.533127945 | 72.512996747 | -134.020131198 | 4.861902402 | -125.759759016 | 2.848222 | 14.029/14.310 |
| a5-48696915450 | 69.437808554 | 49.205060949 | -20.232747604 | 0.077531119 | -20.101022233 | 1.411192 | 0.859/1.161 |
| a6-48696934029 | 101.950937812 | 50.423847419 | -51.527090394 | 2.970465644 | -46.480269264 | 2.021879 | 13.560/15.838 |

A1-A4 all meet the formal upper<0 threshold; A5/A6 are report-only with no speed threshold. Every run has 60 rows/30 complete pairs with alternating old-new/new-old order. All 36 sampled estimates.json median.point_estimate values (both sides of rounds 1,2,30 in six runs) equal CSV values. Means/sample SDs, paired dbar/sample SD/SE/upper and order-group dbar all match summary. A1/A2/A5 use Linux N2 with four cores; A3/A4/A6 use macOS M1 Virtual with three. threads=1 or all/unset, filters and old=new=C1 match registration and logs/environment. All eight attempts are 1/success; supplied execution records show no discarded formal runs. This offline audit is not represented as a site-wide run search.

Documentation-method correction C1: plan-excerpt:101 says to use summary.json directly without a separate recalculation script, while brief E4.3/E4.4 require independent recalculation (also permitted by preregistration). Following brief section 0, formal decisions use the plan’s summary fields and unchanged thresholds. Additional recalculation only verifies them; it does not replace statistics or relax gates. All values agree, so no proof item is affected.

All three M1/M2 commands exit 0; iterations=30/tail=5, wheel built from exported C1, installed soneflow 0.5.0, and sdist SHA-256=`50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f` matches the lock. Linux: soneflow 10.819±0.833 ms, MoSQITo 3.601842±0.011070 s, 332.92x; macOS: 30.070±23.573 ms, 4.151652±0.471187 s, 138.07x. Q4: all four Linux rows agree; macOS loudness and first two sharpness rows agree, while formula 2.834071…e-15 rounds to 2.8e-15 and is separately stated. The workflow has no --check-tables or data-reading step. No cross-machine speed inference is made.

## Condition 5: CI, supplementary checks and delivery

| Job | Job ID | Result |
|---|---|---|
| msrv (ubuntu-24.04-arm) | 149697311547 | success |
| coverage-aarch64 | 149697311903 | success |
| test (macos-15) | 149697311927 | success |
| ffi (ubuntu-latest) | 149697311931 | success |
| ffi (windows-latest) | 149697311932 | success |
| test (ubuntu-latest) | 149697311964 | success |
| py (macos-15) | 149697312000 | success |
| semver | 149697312002 | success |
| tools | 149697312010 | success |
| test (ubuntu-24.04-arm) | 149697312015 | success |
| ffi (ubuntu-24.04-arm) | 149697312025 | success |
| test (windows-latest) | 149697312038 | success |
| py (ubuntu-24.04-arm) | 149697312053 | success |
| msrv (ubuntu-latest) | 149697312054 | success |
| py (windows-latest) | 149697312058 | success |
| py (ubuntu-latest) | 149697312112 | success |
| ffi (macos-15) | 149697312146 | success |
| arch | 149698283644 | success |
| contracts | 149698906141 | success |

C1 and C2 both have 19/19 successful jobs, matching ci.yml matrix expansion (contracts is one aggregation job using four-platform inputs). arch_rules.toml and deny.toml have empty diffs against 7db3717; allow/expect counts match per file. The following are actual local results, all exit 0:

| Command output | Observed result |
|---|---|
| hash-debug.txt | test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.93s |
| hash-release.txt | test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s |
| python-hashes.txt | ============================= 84 passed in 14.26s ============================= |
| lib-default.txt | test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.37s |
| lib-internals.txt | test result: ok. 201 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 34.41s |
| doc-default.txt | test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 230.12s |
| doc-internals.txt | test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 241.68s |
| example-cli.txt | test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s |
| integration-default.txt | test result: ok. 10 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.47s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.11s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.16s; test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 24.93s; test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.47s; test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.39s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.46s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.37s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.77s |
| integration-internals.txt | test result: ok. 20 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.72s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.49s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.55s; test result: ok. 10 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 3.05s; test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.38s; test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s |
| ffi-test.txt | test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s; test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.42s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s; test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.13s; test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s |
| tools-unittest.txt | Ran 324 tests in 10.617s; OK |
| list-tests-unittest.txt | Ran 10 tests in 0.054s; OK |

Additionally fmt, default/internals clippy -D warnings, doc_pairs, ci_test_lists, gen_tables, gen_sharpness_weights and public_api all exit 0. Integrations use only the brief’s 12+8 permitted named targets; the FFI test-panic bare cargo test is explicitly authorized by the brief. The two pre-existing ignored tests are the manual refreeze dump_py_bitwise_contract_hashes and silence_throughput_within_20pct_of_sine; this round neither refreezes nor measures performance, so they were not forced. Full contracts/arch are audited from C2 CI records; modes requiring CI-only inputs were not locally improvised.

| Review input | Final nonempty line | Verdict |
|---|---|---|
| inputs/reviews/2026-12-11-soneflow-0.5.0-acceptance-brief-review-gemini-4-neon.md | 177 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-acceptance-brief-review-r2-gemini-4-neon.md | 77 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-brief2-review-gemini-4-neon.md | 249 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-brief2-review-r2-gemini-4-neon.md | 151 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-plan-review-gemini-4-neon.md | 173 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-plan-review-r2-gemini-4-neon.md | 120 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1a-review-gemini-4-neon.md | 71 | VERDICT: PASS |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1b-review-gemini-4-neon.md | 114 | VERDICT: FAIL |
| inputs/reviews/2026-12-11-soneflow-0.5.0-step1b-review-r2-gemini-4-neon.md | 81 | VERDICT: PASS |

All five documents have a final PASS; four earlier FAIL rounds remain listed. claude-execution-log.md records equal before/after hashes for all nine rounds and post-review incorporated corrections. This is a consistency audit, not a claim to have rehashed unavailable reviewed versions or assessed review quality. The current brief includes disclosed later corrections and the manifest hash, so it is not expected to be byte-identical to the reviewed version.

For E5.6, rustc 1.99.1 builds release in two fresh targets (exit 0); every libsoneflow-*.rlib is passed to llvm-objdump -d -r (exit 0). Each init_mp1_table_rn has 20 IMAGE_REL_AMD64_REL32 pow relocations. Full disassembly and function excerpts with original line numbers are retained; post-results.json identifies every rlib count.

E5.3 passes because all other in-round items hold and this bilingual delivery is complete; it does not substitute for unfinished items. Delivery contains only self-generated UTF-8 text/scripts, no binaries or input copies; .gitattributes is `* -text`. Two redaction passes precede manifest generation; final strict results go to workspace delivery/ASTRA-DONE.md to preserve the manifest. The tool does not exclude files by extension; MANIFEST.sha256 and .gitattributes are included in the strict scan. Every delivered file is also UTF-8 decoded and its format checked; there are no non-UTF-8 files, skips or warnings.

## Findings

| Class | Count | Description |
|---|---|---|
| Blockers | 0 | None. |
| Corrections | 1 | C1: differing plan/brief statistical-method wording, resolved by precedence. Future briefs should explicitly say “decide from summary, independently verify it.” Tested documents were not edited. |
| New parking-lot items | 0 | None. Accepted D-P/D-M decisions, no frozen macOS hashes and provisional dates are not new gaps. |

Initial MSRV environmental errors are resolved. Early auxiliary audit-script syntax/quoting mistakes were corrected and rerun successfully, with command records retained; these are not product failures.

## Out of round

- E1.9: annotated tag, GitHub release/Latest/no attachments, final-commit CI and allowed-difference audit.
- E2.8: user material/parity tests on the final commit containing evidence.
- E5.4: Claude commits evidence and verifies every Git blob against the manifest.
- E5.5: user release/antivirus/uncovered-format checks; Claude supplies paths/sizes/hashes of final changed artifacts.

## User-only work

Commands below are listed only, not executed. Run them in the user’s original repository with lawfully held materials, on the final commit containing this evidence. AI does not open material-test logs.

```text
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
python -m pytest soneflow-py/tests/test_parity_mosqito.py -v
python private/tools/iso_material_check.py --check
```

Antivirus: build with antivirus normally enabled, scan release DLL/static library/wheel, and record product/version, artifact SHA-256, build/scan commands and results. Also review tool-uncovered formats and Claude’s final path/size/hash inventory.

## Unable to determine

- Environmental unknowns: 0.
- Non-environmental unknowns: 0.
- No in-round proof item is unfinished, substituted by another item or waived without authorization.
