# soneflow 0.4.0 independent acceptance

**Overall verdict: FAIL; one blocker (B1, incorrectly rounded README sharpness value).**

Tested commit: `03ee16cddbeb6ff00334cb4b11566c5cf069cee6`. Baseline: `v0.3.0` (`ab4b6dfd1163f71d975bab0eb101ad9b64c0083d`). CI run: `47519577160`. Reviewer: Astra, independent of implementation. Date: 2026-12-05, Asia/Taipei.

The five fixed completion conditions are version/documentation/release, unchanged output, compatible interfaces, review of existing performance records only, and CI/acceptance. No thresholds, frozen constants, product code or snapshot were changed. Work stayed within the designated acceptance root and existing Cargo tooling/cache. The original repository, ISO material and previous verification reports were not opened. No push, CI trigger, tag, release or new performance measurement occurred.

Stop authority: BRIEF.md:87 requires correct rounding in both languages; :188 says any unmet condition means FAIL. The incorporated inputs/reports/plan-excerpt.md:142 (§8) explicitly stops on “a non-equivalent surviving canary mutant … or an acceptance blocker.” After B1 was confirmed, the remaining acceptance work stopped; only reporting, evidence and integrity processing continued. This is a documentation acceptance failure, not an observed loudness/sharpness computation regression.

## 1. Version, documentation and release — FAIL

B1: README.md:320 and README.zh-TW.md:320 both report a stationary sharpness relative maximum of `8.2e-5`. Independent T13 and the supplied T13, identical except for versions, contain `8.146904925861459e-5` at `/signals/sine_4k_60/stationary/end_to_end/max_rel_diff`. Direct rounding to two significant digits gives **`8.1e-5`**. First rounding to 8.15 and then to 8.2 would double-round; the README declares no upward rounding convention. Being a conservative upper value does not waive the explicit requirement. Evidence: finding-B1.json, finding-readme-lines.log, t13.json and t13-comparison.json under evidence/.

Other completed checks:

- All three crates, workspace lock entries and CITATION are 0.4.0. External cast remains 0.3.0. Other 0.3.0 references are historical/comparative. The three product src trees have an empty cf4e0a7..03ee16c diff, exit 0.
- The three CHANGELOG Tools entries match cf4e0a7 verbatim. Rust/C/Python additions, the 0.1-sone rule, Bark axis, streaming writes and failure before slopes were checked against source. This round did not finish the MSRV execution; earlier implementation reports do not substitute for it.
- Both roadmaps describe 0.4.0 and NEON as the next main line; both halves of both release-checklist version references agree. Package descriptions, CITATION keywords and crate README mention DIN 45692 sharpness without a conformity claim. Contract test references are unchanged against cf4e0a7, and the new bilingual paragraphs have equivalent meaning. doc_pairs.py --check exited 0, “ok”.
- A 0.4.0 wheel was built from the tested source with maturin 1.16.0 and explicitly selected Python 3.11.9, exit 0. Installation into each specified venv exited 0. Only that wheel was added to the MoSQITo venv. The MoSQITo archive SHA-256 is `50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f`.
- `python tools/compare_sharpness_mosqito.py --out <delivery>/evidence/t13.json --source 03ee16c` exited 0: `PASS formula_max_rel=2.616e-15 violations=0`. JSON equality excluding versions holds. Stationary maximum absolute difference is 0.0005244657804821529 acum; TV tail absolute/relative maxima are 0.005808081624216754 / 0.0006817898956110787; formula maximum is 2.616065224087066e-15. Zero-state whole-sequence maximum is 3.7194754979726774; after trimming 100 frames its maxima equal tail's. The zero-state whole-sequence 21 tolerance violations are descriptive and outside the tool's preregistered verdict set; tail whole and trimmed each have zero. Exclusions (either N < 0.1 or MoSQITo S = 0) match the README. MoSQITo's zero-division RuntimeWarning is retained and is not a T13 FAIL.
- `sharpness_din_from_loudness(10**400, numpy.zeros(240))` produced the documented `TypeError: n must be a number or a C-contiguous 1-D float64 ndarray`; the catching check exited 0.

See commands.md, static-audit.json, release-metadata-diff.log and t13*.json. Tag and GitHub release are outside this round.

## 2. Unchanged output — PASS within the authorized scope

`cargo test --offline --test hash_gate -- --nocapture` and its release variant both exited 0 with HASH_GATE_DUMP_ONLY unset. Each explicitly asserted scalar, scalar mosqito_tail, avx2 and avx2 mosqito_tail loudness snapshots and scalar/avx2 sharpness snapshots. Windows frozen values apply only to this machine.

`python -m pytest tests/test_smoke.py tests/test_sharpness.py tests/test_stream.py tests/test_quality_v1.py -v -rP` exited 0, 84 passed. Zero, mosqito_tail and sharpness printed `asserted on ('win32', 'x86_64')`. simd_parity ran in the internals whitelist, 2 passed, group exit 0.

Inference chain: existing Rust frozen loudness values were neither changed nor removed against v0.3.0; Python test_smoke has zero diff. Added constants/assertions cover sharpness. Local debug/release/Python and Linux x86-64/aarch64 CI actually assert the snapshots; product code is unchanged by the release-documentation commits since cf4e0a7. This supports the specified frozen-output contract, not a proof of mathematical equivalence for every possible input.

Raw CI lines: Linux x86-64 Rust assertions :11389/:11391, aarch64 :10037/:10038; Python :4703–4710 and :2516–2523. On macOS and Windows CI, Rust prints sharpness values before the dump-only early return at hash_gate.rs:214–222, so no sharpness hash gate line is expected. Both Python paths are dump-only too. Neither is an asserted platform gate.

The two supplied synthetic-fixture MSTAT series are identical line by line; compare_mosqito maximum-difference lines also match. The data-dependent statistics program was not run. Evidence: hash-debug.log, hash-release.log, hash-constants-diff.log, python-contract.log, rust-internals-tests.log and static-audit.json.

## 3. Interface compatibility — PARTIAL; local gates stopped

Established: CI semver compares v0.3.0 with v0.4.0 in patch mode, reporting 229 pass/31 skip and no breaking finding. public-api.txt has +31/−0. The header has +103/−1; the only removed line is the authorized first-line em dash → `--`, with all other changes additive. cbindgen 0.29.4, using the LF config from the Git blob, exited 0 and regenerated byte-identical ASCII/LF output, SHA-256 `6e3bcc01672e8afa6ddc188e5f1d194e91fc40e2b0d352d2466ad9b3154349d5`. Its non-pub `_` skip warning does not affect equality.

Python requires-python and abi3-py39 are unchanged from v0.3.0. All four CI py jobs succeeded. Local `pytest tests --ignore=tests/test_parity_mosqito.py -v -rP` exited 0, 84 passed. All crates declare rust-version 1.88.

Incomplete: `cargo +1.88.0 check --offline --workspace --all-targets --locked` was terminated after B1 confirmation and has no natural result, so is neither passed nor a product check failure. The enclosing runner ended with exit 1 and the stop command with exit 0. The 1.88 internals check, 1.87 expected-failure check, local public_api.py --check and local FFI test-panic had not started. Earlier CI/implementer claims do not replace this round's missing results. Evidence: api-diff.log, header-diff.log, cbindgen-comparison.json, python-all-allowed.log and commands.md.

## 4. Existing performance records — PASS

D-P option A was followed: review original records only, no additional release performance gate or new benchmark. Every Criterion value uses median.point_estimate; each t1 backend takes the middle of three runs. Both README speed tables round their source values correctly. Python means were 8.042/7.952/8.378 ms; middle run 1 gives 831.54× and 373.0565/0.4486× real time.

| Row | New ms | v0.3.0 README ms | Change |
|---|---:|---:|---:|
| Batch t1 scalar | 183.599895833 | 181.2 | +1.32445% |
| Batch t1 AVX2 | 91.519178125 | 89.7 | +2.02807% |
| Stream scalar | 172.402194048 | 173.3 | −0.51806% |
| Stream AVX2 | 74.179819097 | 73.6 | +0.78780% |

All are below 3%. Using the supplied unrounded older values also gives +1.328/+2.074/−0.535/+0.837%, below the tripwire. The second t1 AVX2 set gives 92.9522525 ms versus 89.660 ms, +3.672%, consistent with the documented trigger. The first two discarded sets were retained, not hidden.

Independent recalculation of all 30 CSV pairs: old mean 90.947377400 ms, new mean 90.833046961 ms, d̄ −0.114330439 ms, sample s_d 0.428092198 ms, SE 0.078158585 ms, d̄ + 1.699·SE = 0.018460996 ms = +0.020298547%. This is below the predetermined 3%, supporting the historical decision to continue. All 60 rows/30 pairs are present, without duplicate rounds, with odd old-new/even new-old order. The supplied script reads median.point_estimate. No selection/rerun record was found, but individual round estimates/logs are not supplied, so undisclosed executions cannot be excluded beyond the available records. The README contains no aarch64 timings or unmeasured cross-architecture performance values. Evidence: static-audit.json and input-integrity.json.

## 5. CI and acceptance — PARTIAL; overall verdict remains FAIL

CI metadata identifies the tested SHA, workflow_dispatch, and 17/17 successful jobs. arch_rules/workflow have zero diff against cf4e0a7: CRAP limit 30, zwtv size limit 550, all seven arch categories PASS. CRAP unmatched warnings are subsequently classified individually as test-only modules, not new product exemptions. contracts matched 159/159; the CI tools strict redaction check printed clean. This round did not run redaction over historical docs.

Completed locally, all exit 0: fmt; default/internals clippy with -D warnings; lib 186 passed; both doctest sets 29 passed each; CLI 6 passed; default integration 36 passed/1 ignored; internals integration 44 passed/1 ignored; tools unittest 244 OK; doc_pairs ok; gen_tables 601 zero-difference entries; gen_sharpness_weights 240 zero-difference entries. Ignored tests are the manual-freeze dump_py_bitwise_contract_hashes and silence_throughput_within_20pct_of_sine; neither is claimed executed. The required default/internals release rlibs each have 20 pow relocations. An additional default dependency variant from the wheel also has 20; all three llvm-objdump commands exited 0.

Mutation: only the dedicated snapshot, prospective 62-to-60 selection, --list with the whitelist, and unmutated hash baseline completed (exit 0, both hash categories asserted). Two redundant negative constant-return alternatives were omitted, retaining zero/one alternatives and all arithmetic/boundary candidates; no result-based selection occurred. The generator produced no assignment-only sharpness-write mutant; this limitation is recorded. --list does not run tests or print an actual cargo test command, so no real mutation command/caught/missed/unviable/timeout results exist. No mutants.out was created and no empty outcome was invented. Quiet-machine confirmation was still pending when B1 triggered the stop. The mut working tree and diff are clean.

THIRD_PARTY_NOTICES, CITATION, SECURITY, community templates and golden SOP were reviewed as local text; remote settings were not checked. README draft wording search returned 1, meaning no matches. The 211 tracked paths excluding historical verification have no data/private, binary/archive or credential-name candidates. Machine-path search hits belong to the redaction tool and its test strings. This is not an official-material scan or exhaustive credential proof. The final tested repository adds only this delivery; product diff is empty.

## Findings

- **Blocker B1 (one):** the README rounding completion condition is unmet. A conservative upper value does not authorize a PASS. No product or README correction was made.
- **Acceptance environment/script corrections, not product defects:** initial venv-py lacked SciPy (import exit 1). The existing locked 1.17.1 installation inside the acceptance root was copied from venv-mosq, retaining source-file hashes, before the first tools-suite run; the source venv was unchanged. Initial bookkeeping used an incorrect copied-estimate filename, treated a JSON mapping as a list, and assumed exactly two rlibs. These errors are retained; only acceptance bookkeeping was corrected, without rerunning tests or discarding output. All three underlying objdump commands succeeded; the summary assertion's exit 1 is not a product failure.
- **Parking lot:** no new product item; previously registered items remain unchanged.

## User-only checks

Run personally on the tested snapshot in a workspace with lawfully held material. These were not run or processed here and do not count as failures:

1. `cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden`
2. `python -m pytest soneflow-py/tests/test_parity_mosqito.py -v`
3. `python private/tools/iso_material_check.py --check`
4. Build and scan the release DLL/static library/wheel with normal antivirus protection enabled; record product, version, artifact SHA-256 and build command.

## Unverified items and delivery boundaries

The three MSRV commands (first terminated, remaining two not started), local public_api.py --check, local FFI test-panic, and the 60 actual mutations/commands/outcomes are incomplete. This is not a full release acceptance or PASS. A B1 correction requires a separately fixed snapshot and acceptance decision; this round makes no repair or retest.

Linux/aarch64/macOS claims rely solely on supplied raw CI records. Remote settings, tag/release, official materials and antivirus remain unverified. Prior verification content was not opened, so no new claim is made about its binaries or archives. Delivery contains only this round's text/JSON, without wheel/exe/obj/rlib, input copies or ISO material. input-integrity.json and wheel-provenance.json hash original inputs/binaries; MANIFEST.sha256 hashes sanitized delivery files, with distinct meanings.

Finalization runs redact_paths.py followed by --check --strict; actual exit codes/output are in commands.md and delivery-checks.json. Every delivered file is decoded as UTF-8 and reviewed for unsupported binaries/ZIP/non-UTF-8 content; the manifest is produced after clean redaction with no skipped files or warnings.
