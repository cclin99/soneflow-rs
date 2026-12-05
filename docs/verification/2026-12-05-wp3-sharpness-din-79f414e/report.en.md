# WP3 independent acceptance — 2026-12-05

**Overall FAIL.** V5 has one blocking documentation finding. V4 is PASS; its six group results are reported unchanged below. All authorized verification work was completed; this is not a product repair. U remains user-only and is not counted as failure.

| Gate | Verdict | Evidence |
|---|---|---|
| V1 | PASS | Rust/C/Python local assertions; four-platform CI; source construction |
| V2 | PASS | Independent wheel T13 + independent direct-call check |
| V3 | PASS (U separate) | Existing hashes, API diff, source and collection preservation |
| V4 | PASS | 30 paired rounds per row, no discarded round |
| V5 | FAIL | Required named-document omissions; other gate outcomes below |
| U | USER PENDING | Licensed-material suites and private material checker not run |


## Blocking finding B1 — V5 named-document content

BRIEF.md:60 explicitly requires README, both BEHAVIOUR-CONTRACTS versions and CHANGELOG Unreleased to explain the model properties and unsupported-target rule. BEHAVIOUR-CONTRACTS.md:71 and BEHAVIOUR-CONTRACTS.zh-TW.md:71 (new section 7; also searched throughout both files) omit onset peaks, the stationary MoSQITo low-loudness difference, and streaming sharpness's UnsupportedEnvironment outside x86_64/aarch64. CHANGELOG.md:9 Unreleased includes the first two properties and floor but omits the sharpness unsupported-target rule. README contains these facts, but does not meet the literal requirement for the other named documents. No document was changed. The English-only CHANGELOG is allowed by BRIEF.md:63 and DOCUMENTATION-LANGUAGE-POLICY.md:36; language is not a blocker.

All six V4 groups passed their registered inequalities; no remeasurement was needed.

## Frozen scope and method

Source `79f414e43084f429e5e583e90081b706feaf6ee3`; baseline `9c0a43b63a7ff17a088010cd8872dea207ec6949`. BRIEF SHA-256 `26aa425d51780b8b5e243befced6ec34def01de1e0e0e9ba924de04a36d837be`; prereg SHA-256 `1002c80751e02262fcbb801fff72e7ec8c3ca91c263841dae5dae5075a45fbfe`. Initial HEAD matched; status and remotes were empty.

43 changed files, 6,754 additions and 68 deletions. The five completion conditions were fixed before work. Work stayed within the acceptance root, with separate short git-archive snapshots and target directories, offline Cargo, and TEMP/TMP inside the root. No product changes, remote operations, CI dispatch, mutant run, ISO-material access or restricted test execution occurred. Seven protected paths have zero diffs. Details, source line inventory, exact old-test preservation method and decision notes: [source review](source-review/review.md).

`soneflow-0.3.0-cp39-abi3-win_amd64.whl` SHA-256 `016935ba637c5085a6adc58e6584d36ce4911915d5985f7bab6278a5163c67aa`, built independently from the frozen source with release maturin, explicit Python and cleared VIRTUAL_ENV.

MoSQITo tar SHA-256 is `50c0ebdc5102c67cfe4362178ce07d7e6b3211d7cb3e6051082e503ff019f16f`; all 21 lock-file package pins matched. Only the independently built wheel was installed into the two supplied environments. Versions: `{"soneflow": "0.3.0", "source": "79f414e43084f429e5e583e90081b706feaf6ee3", "mosqito": "1.2.1", "numpy": "2.4.6", "scipy": "1.17.1", "python": "3.11.9"}`. Local Rust compiler and target details are in commands/rustc and commands/targets. Initial verifier/command-path failures and subsequent environment-only corrections remain in commands and the limitations section.

## V1 and V3: interfaces, old behavior and tests

Windows hash_gate exit 0 explicitly asserted scalar, scalar mosqito_tail, avx2, avx2 mosqito_tail and sharpness scalar/avx2. Frozen Linux Rust values match run 47344417192's pre-freeze dumps; Python Linux values match run 47368528170's Rust dumps. Windows Python's three asserted values also match the locally executed Rust dump. See source-review/frozen-provenance.json and commands/hash, pytest and py-contract-rust.

Both Linux CI test/coverage jobs assert their existing and sharpness frozen values; x86 assertions include AVX2. Linux Python asserts both old N hashes and new S hashes. Windows/macOS CI dump-only hashes are not counted as assertion evidence. All four py jobs report 84 passed. All four FFI jobs run the six T11 tests and both native C smoke outputs. The local MSVC smoke is executed using installed VS BuildTools, not inferred unavailable merely because cl was initially absent from PATH.

Prereg cells: 1–2 local asserted hashes; 3–4 Linux asserted Rust hashes; 5 Windows/macOS CI dump-only (excluded as evidence by design); 6 Linux Python asserted old hashes; 7 T5; 8 T6 including chunkings/flush/reset/fast/checked; 9 T7 fault/recovery preservation; 10 T7b zero/one-per-frame computation counts; 11 six T11 plus native C smoke; 12 Python functional and cross-language checks. macOS cells 7–12 execute 1/6/1/1/6/37 tests respectively (full names in source-review/macos-prereg-cells.json); the Python hash test among those 37 only dumps and is not counted as an assertion. Source delegation to the same Rust routines and the other asserted functional comparisons supply the additional construction evidence.

Local results, per test binary in command order. Zero-test lib/doc invocations and ignored tests are not positive test evidence; the ignored Python Rust anchor is later run explicitly.

| Command evidence | Exit | passed/failed/ignored/filtered by binary, or summary |
|---|---|---|
| hash | 0 | 1/0/0/0 |
| lib | 0 | 186/0/0/0 |
| lib-internals | 0 | 186/0/0/0 |
| doc | 0 | 29/0/0/0 |
| doc-internals | 0 | 29/0/0/0 |
| example | 0 | 6/0/0/0 |
| integration | 0 | 10/0/0/0; 3/0/0/0; 3/0/0/0; 6/0/0/0; 7/0/0/0; 1/0/1/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0; 1/0/0/0 |
| internals | 0 | 20/0/0/0; 1/0/0/0; 6/0/0/0; 1/0/0/0; 2/0/0/0; 10/0/1/0; 1/0/0/0; 3/0/0/0 |
| ffi-test | 0 | 0/0/0/0; 17/0/0/0; 6/0/0/0; 6/0/0/0; 0/0/0/0 |
| pytest | 0 | ============================= 84 passed in 14.60s ============================= |
| t13-unit | 0 | Ran 22 tests in 0.579s; OK |
| unit-tools | 0 | Ran 244 tests in 11.727s; OK |
| c-smoke | 0 | sharpness ok: st=1.393466 tv[499]=0.925118; PASS native C ABI sharpness: stream, batch parity, atomic rejection |


Old-to-new collection comparisons (every removed set is empty; every added name is recorded):

| Suite | Old | New | Removed | Added |
|---|---|---|---|---|
| lib-internals-False | 151 | 186 | 0 | 35 |
| lib-internals-True | 151 | 186 | 0 | 35 |
| integration | 81 | 83 | 0 | 2 |
| pytest | 47 | 84 | 0 | 37 |
| tools | 209 | 244 | 0 | 35 |


API adds 31/removes 0 lines; C header adds 102/removes 0. Existing error enums and frozen loudness constants are unchanged. Complete original source expectations were compared, rather than only counting assertions, so a relaxed expected value would have been detected. Current Linux/Windows CI also contain all baseline x86 lib test names. T7 verifies all old frame fields and quality/diagnostics across faults and recovery; source review traces this and T11/T12 byte comparisons.

## V2: independent comparison

T13 exit 0, verdict **PASS**. Maximum formula relative difference `2.616065224087066e-15`; judged valid-point violations `0`. All categories have valid points. The independent script directly calls MoSQITo and soneflow for pulse_1k_70 (tail, trim 100) and stationary sine_1k_60; counts, maxima and positions equal the tool JSON exactly. Independent product checks require positive-zero bits below the floor, including all 389 below-floor pulse formula points on both sides. Full output, exclusions, maxima positions, both whole/trimmed paths and versions are in t13/result.json.

| Category | Valid | Violations | Formula max relative |
|---|---|---|---|
| sine | 403 | 0 | 2.616043901e-15 |
| white_noise | 1 | 0 | 1.64708717e-16 |
| tone_pulse | 111 | 0 | 1.606999473e-15 |
| step | 400 | 0 | 2.616065224e-15 |
| high_frequency | 401 | 0 | 1.0667822e-15 |


| Signal | Judged path | Points | Valid | Mismatch | Max abs acum | Max relative | Violations |
|---|---|---|---|---|---|---|---|
| sine_1k_60 | ST | 1 | 1 | 0 | 2.707610944e-05 | 2.689127585e-05 | 0 |
| sine_1k_60 | TV tail / trim100 | 400 | 400 | 0 | 7.404334893e-05 | 7.304971118e-05 | 0 |
| sine_250_80 | ST | 1 | 1 | 0 | 2.53471985e-05 | 5.975964865e-05 | 0 |
| sine_4k_60 | ST | 1 | 1 | 0 | 0.0002301090421 | 8.146904926e-05 | 0 |
| white_60 | ST | 1 | 1 | 0 | 9.22237888e-05 | 3.420380868e-05 | 0 |
| pulse_1k_70 | TV tail / trim100 | 400 | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| step_60_80 | TV tail / trim100 | 400 | 400 | 0 | 0.0007434464089 | 0.0002719455311 | 0 |
| sine_8k_60 | ST | 1 | 1 | 0 | 0.0005244657805 | 8.099154702e-05 | 0 |
| sine_8k_60 | TV tail / trim100 | 400 | 400 | 0 | 0.0002659529836 | 4.082406792e-05 | 0 |


Zero initialization is report-only, including any violations, and never changes the judged result:

| Signal | Zero report only | Valid | Mismatch | Max abs acum | Max relative | Violations |
|---|---|---|---|---|---|---|
| sine_1k_60 | whole | 499 | 0 | 0.9421923431 | 0.05684164303 | 4 |
| sine_1k_60 | trimmed | 400 | 0 | 8.069916153e-05 | 7.731716868e-05 | 0 |
| pulse_1k_70 | whole | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| pulse_1k_70 | trimmed | 111 | 0 | 0.005808081624 | 0.0006817898956 | 0 |
| step_60_80 | whole | 499 | 0 | 3.719475498 | 0.2695573365 | 15 |
| step_60_80 | trimmed | 400 | 0 | 0.0007461747287 | 0.0002719457041 | 0 |
| sine_8k_60 | whole | 499 | 0 | 0.2157280074 | 0.005495472907 | 2 |
| sine_8k_60 | trimmed | 400 | 0 | 0.0002749656923 | 4.096405026e-05 | 0 |


T13 tool limitations are explicitly retained: signed zero is accepted by numeric equality rather than a bit test; empty categories use JSON FAIL with a cannot-decide reason; formula points below 0.1 are excluded because the reference differs there. The measured formula-zero-reference count is 0 and every judged classification-mismatch count is 0. No stricter prereg rule was silently replaced. Product T3 and the independent check enforce positive zero; measured category coverage and formula-zero counts are available in the JSON. The 22 boundary tests pass. The authorized 82ac0a7 fixture-only correction preserves assertions and correctly constructs one ULP beyond the tolerance itself. The seven distinct signals cover all nine enumerated paths despite prereg's word “eight”.

## V4: x86 preregistered measurement

Start `2026-12-05T11:22:05.538760+08:00`; end `2026-12-05T12:50:45.559516+08:00`. Two independent archive builds, codegen-units=1, RAYON_NUM_THREADS=1, direct executable calls, independent CRITERION_HOME per round/arm. Thirty rounds each, odd A/B and even B/A, no added warmup round, no discarded round. Regression uses the exact four-group filter; cost arms are separate executable calls, each matching its single two-backend group. Every observed automatic label is AVX2. See performance/x86/method.md, commands and the 360 raw estimates files. The machine was not guaranteed idle: final preflight recorded Chrome PID 22132 at about 101% of one core, plus other browser activity. Two CPU-heavy Vite services (PID 28924/6844) were stopped only after explicit user authorization and exact identity verification; commands and exit-0 results are retained. No other process was stopped. This limitation does not change the preregistered statistical gates; no additional browser CPU threshold was imposed. See method.md and the three preflight records.

Regression paired values are new-old in ns, limit=1% of old mean. Cost paired values are on/off ratios, limit=1.10. Sample SD uses denominator 29 and SE=SD/sqrt(30). Decision priority is exactly preregistered; no threshold or statistical estimator was changed.

| Row | Group | paired mean | paired sd | SE | 1.699 SE | Upper | Limit | Verdict |
|---|---|---|---|---|---|---|---|---|
| regression | stream_push_10s_480chunk/avx2 | 355130.8671 | 1024197.243 | 186991.9778 | 317699.3703 | 672830.2373 | 732816.1109 | PASS |
| regression | stream_push_10s_480chunk/scalar | 370699.662 | 1228927.72 | 224370.478 | 381205.4421 | 751905.1041 | 1723349.388 | PASS |
| regression | zwtv_10s_t1/avx2/480000 | -40626.1078 | 1073793.172 | 196046.9141 | 333083.7071 | 292457.5993 | 907183.2258 | PASS |
| regression | zwtv_10s_t1/scalar/480000 | 259216.8829 | 2953741.806 | 539277.0055 | 916231.6323 | 1175448.515 | 1839586.311 | PASS |
| cost | avx2 | 1.030517597 | 0.00229815975 | 0.0004195846454 | 0.0007128743125 | 1.031230471 | 1.1 | PASS |
| cost | scalar | 1.012948662 | 0.005862807723 | 0.001070397347 | 0.001818605092 | 1.014767267 | 1.1 | PASS |


| Row | Group | Arm | n | Mean ns | SD ns | Median ns | Min ns | Max ns |
|---|---|---|---|---|---|---|---|---|
| regression | stream_push_10s_480chunk/avx2 | old | 30 | 73281611.09 | 413358.769 | 73186581.53 | 72838987.5 | 74518428.12 |
| regression | stream_push_10s_480chunk/avx2 | new | 30 | 73636741.96 | 1032345.216 | 73305117.5 | 72940041.67 | 78546213.75 |
| regression | stream_push_10s_480chunk/scalar | old | 30 | 172334938.8 | 1424997.266 | 171798636.9 | 170839700 | 176138758.3 |
| regression | stream_push_10s_480chunk/scalar | new | 30 | 172705638.5 | 1160506.044 | 172398571.5 | 171152286.7 | 176257253.3 |
| regression | zwtv_10s_t1/avx2/480000 | old | 30 | 90718322.58 | 1764256.923 | 90170331.99 | 88837902.78 | 94541755.21 |
| regression | zwtv_10s_t1/avx2/480000 | new | 30 | 90677696.47 | 1491196.252 | 90338166.67 | 88769137.95 | 94460208.33 |
| regression | zwtv_10s_t1/scalar/480000 | old | 30 | 183958631.1 | 3331608.036 | 183049940.8 | 179894285.7 | 192683910 |
| regression | zwtv_10s_t1/scalar/480000 | new | 30 | 184217848 | 3532690.013 | 183025146.4 | 179502755 | 192305572.2 |
| cost | avx2 | off | 30 | 73096690.93 | 97420.88584 | 73078715.94 | 72962587.5 | 73306058.33 |
| cost | avx2 | on | 30 | 75327337.8 | 156522.9077 | 75273180.56 | 75119212.5 | 75777525.71 |
| cost | scalar | off | 30 | 172693963 | 606145.24 | 172653326.4 | 171523151.7 | 173955233.3 |
| cost | scalar | on | 30 | 174927696.3 | 723891.712 | 174860688.8 | 173639598.3 | 176785070 |


## ARM: independent recomputation, no acceptance judgment

Run 47457599698: macos-15, Apple M1 Virtual, 3 CPUs. Run 47457603297: ubuntu-24.04-arm, Neoverse-N2, 4 CPUs. Both rustc 1.100.1; workflow source 9c0a43b, old/new commits and 30-round scalar filter match the registration. Each has every round 01–30 and 120 old/new-group observations without missing/duplicate entries; ordering was checked. Computation starts from each raw estimates.json median.point_estimate, not supplied summaries. Independently recomputed values match supplied rounds.csv, summary.json and printed summary.md precision. All original estimate paths and hashes are recorded; original input artifacts are not copied here.

| ARM run | Group | Arm (n=30) | Mean ns | SD ns | Median ns | Min ns | Max ns |
|---|---|---|---|---|---|---|---|
| 47457599698 | stream_push_10s_480chunk/scalar | old | 171510891 | 14010667.42 | 167696014.9 | 159720797.9 | 231692849.7 |
| 47457599698 | stream_push_10s_480chunk/scalar | new | 171031652.9 | 12687064.38 | 167136166.8 | 158567676.8 | 217344109.2 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | old | 194568091.2 | 12593852.93 | 190141209.7 | 181145411 | 231750923.7 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | new | 195028416.3 | 12970886.12 | 190290312.6 | 181305471.4 | 240500562.5 |
| 47457603297 | stream_push_10s_480chunk/scalar | old | 205711232.2 | 110896.497 | 205678660.9 | 205568689.3 | 205993755.9 |
| 47457603297 | stream_push_10s_480chunk/scalar | new | 205751559.9 | 67912.22963 | 205740915.9 | 205655775.4 | 206039193.4 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | old | 203620986 | 317628.0992 | 203706438.6 | 202993027.2 | 204025685.2 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | new | 203695038.6 | 267382.9789 | 203731222.8 | 203018757.3 | 204145706.9 |

| ARM run | Group | dbar ns | sd ns | SE ns | Upper ns; report only |
|---|---|---|---|---|---|
| 47457599698 | stream_push_10s_480chunk/scalar | -479238.0721 | 10882837.99 | 1986925.285 | 2896547.987 |
| 47457599698 | zwtv_10s_t1/scalar/480000 | 460325.0527 | 8050649.659 | 1469840.807 | 2957584.584 |
| 47457603297 | stream_push_10s_480chunk/scalar | 40327.723 | 115645.3594 | 21113.85734 | 76200.16662 |
| 47457603297 | zwtv_10s_t1/scalar/480000 | 74052.59384 | 236129.7507 | 43111.19698 | 147298.5175 |


## V5: gates apart from B1

The supplied current jobs list contains **17 successful jobs**, not the brief's 18: twelve matrix instances plus coverage-aarch64, arch, semver, tools and contracts. Four-platform fmt/clippy/doc, semver and native smoke steps are successful in the raw logs. The semver command uses default features, patch release type and the preceding release tag. Arch has seven PASS categories; CRAP consumes concatenated x86_64/aarch64 coverage. Highest recorded CRAP values: product_model 20.0, run_unit 13.0, FrameEmitter::emit 12.2, TolKernel::advance_sample_checked 12.0. Contracts matched 159/159; tools ran 234 tests plus the separate 10 list_tests tests.

Local arch_check --skip-crap, module graph, fnmetrics, weights, fmt, six requested clippy configurations, two rustdoc configurations, public API, doc_pairs and strict docs path scan are individually recorded. aarch64 clippy is a cross-target lint, not native execution. Architecture limits/exemptions are unchanged; only the three new module dependency rules were added. Stream product code_lines remain <=550; emitter.rs has 498 code lines; the exact local gate summaries are in arch.json and commands/arch. Weight facts independently recomputed: exactly 82 above-threshold points, max 1.4643534508538172, sum 55.79105687945899, linear bits match and exp relative difference 0 on this machine.

Highest-CC new product functions:

| Function | File:line | CC | ploc |
|---|---|---|---|
| snf_stream_push_with_sharpness_din_v1 | soneflow-ffi/src/lib.rs:456 | 14.0 | 59.0 |
| sharpness_din_from_loudness | soneflow-py/src/lib.rs:314 | 13.0 | 45.0 |
| <anonymous> | soneflow-ffi/src/lib.rs:470 | 13.0 | 44.0 |


README's Rust sharpness example was checked in a scratch crate and Python examples were executed. Both document pairs agree in the reviewed behavior and pass doc_pairs. The existing measured-results/agreement sections and released CHANGELOG sections remain identical. Eight contract rows were traced to meaningful assertions; section references are updated. The two inference-only overflow outcomes have explicit explanatory comments; T9 is sample evidence for premises, not an exhaustive proof.

## Corrections, parking lot, limitations and user-only work

Corrections: 17 jobs versus stated 18; seven distinct/nine-path signals versus “eight”; tool signed-zero/empty-category wording; the unconditional T7b computation-count statement needs qualification to normal computed frames (tainted frames may bypass specific loudness). These are separate from blocking B1. Existing naming, mutation and further optimization suggestions stay parked; none expanded the acceptance matrix. No additional root-cause experiment or product repair was performed.

Local evidence covers this Windows machine. Other platforms rely on supplied raw CI/artifacts; CI success does not replace this machine's assertions. U has not been executed by the agent. No official program, standard text, Annex signal, workbook or derived Annex golden was opened or processed. Delivery consists of public-code audit results, synthetic-signal results and performance estimates; no wheel/build/input copies are included. Initial command errors and verifier-only adjustments are preserved, including README heading lookup, CI should-panic-name parsing, process-read escalation, preflight script-policy/inline routing and explicit public-API doc directory routing. MSVC emitted C4819 code-page warnings but both smoke executables succeeded. The original failed invocations remain visible. A premeasurement wait based only on Chrome load was corrected to the BRIEF limitation rule before any bench ran. See source-review/command-outcomes.json for every recorded exit.

Only the user runs these in their own licensed-data checkout (not this data-free clone):

```powershell
# User only, from the licensed checkout's soneflow directory
cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden
# User only, from that checkout's root with its Python environment
python -m pytest soneflow-py/tests/test_parity_mosqito.py
python private/tools/iso_material_check.py --check
```


The final redaction record is in `redaction.md`; the modifying pass, --check --strict and subsequent strict checks all exited 0. Skipped files and warnings: 0; non-UTF-8 and binary files: 0. The additional three unrelated-service path prefixes were manually redacted and every changed-file diff was verified. MANIFEST.sha256 covers every delivered file except itself, after all redaction and report writing. Source/archive/wheel/input hashes retain their original-input meaning.
