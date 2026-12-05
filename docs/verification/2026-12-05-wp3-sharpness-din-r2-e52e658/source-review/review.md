# Independent source review, round 2

Scope: e52e65872d7ee93dcbfa50942d52ad2bd3291ed1 against 79f414e43084f429e5e583e90081b706feaf6ee3. All source line numbers use Git blob LF content, not CRLF worktree byte comparisons. BRIEF-r2 and the unchanged preregistration define the five fixed outcomes. The implementer's claude-check-r2 narrative was read only as a claim to verify, never as evidence.

## R1: B1 closure and model properties

property-matrix.md gives five properties across all five documents; property-matrix.json contains each exact sentence and fixed line number. Both contracts add model prose after the section 7 table (88-91), and the platform statement under section 8 (98), without pretending these are named-test rows. The existing compatibility statement at 97 combined with the DIN section heading at 71 is a compatibility claim, not a validated-conformity claim. CHANGELOG is English-only under docs/DOCUMENTATION-LANGUAGE-POLICY.md:36.

The product core soneflow/src/core/sharpness.rs:26-35 returns Some(0.0) before arithmetic when n<0.1. The installed public MoSQITo 1.2.1 source sharpness_din_st.py:115-121 calls loudness_zwst followed by sharpness_din_from_loudness. In the latter, 110-117 records the low-N indices, 140 divides the weighted numerator by N, and 142-146 skips low-N zeroing when S.size==1. Thus a valid positive low-loudness stationary result follows the formula; valid stationary zero loudness has zero numerator and yields NaN from zero divided by zero. This is source reasoning only, not a new numeric run. Package source hashes are retained separately. Array-output low-N zeroing must not be confused with this scalar stationary path.

The onset wording in contracts:91 agrees with README:240 and stream/mod.rs:265-273. In emitter.rs:447-452 and 510-532, specific loudness is generated at the slopes step and total loudness subsequently receives temporal weighting. frame_sharpness:430-443 uses the visible weighted total and the specific-loudness scratch values. No newly measured magnitude is claimed.

Platform chain: numeric_guard.rs:303-316 returns None outside x86_64/aarch64; read_rounding_environment:126-131 converts None to Unknown. stream/mod.rs:384-399 maps Unknown to UnsupportedEnvironment. push_with_quality calls the check at 251; sharpness push at 362; sharpness flush at 556. Their ordered argument checks still precede the environment check, so invalid usage can return an earlier documented error. The platform statement is the environment outcome for an otherwise valid call, consistent with the existing method docs at 299-304 and 501-510. No unsupported-target runtime was executed or claimed.

## R2: document-only scope and carry-forward

The range has exactly two commits, three modified files and +16/-2 lines. The first commit changes the two contract documents and CHANGELOG; the second changes only the two contract documents. Scoped diff --exit-code returns 0 for all product crates, tests, tools, workflow files, Cargo manifests/lock, both README files and both ROADMAP files. README LF blob hashes remain identical. The documented source, API, test and benchmark inputs from round 1 are unchanged.

The prescribed include_str/include_bytes search finds only the unrelated owned zup_eps fixture. No changed document is embedded by a crate. The document-name search finds only the PR checklist and contract_tests.py's default contract path. Cargo manifests and pyproject.toml show no changed-document input to numeric code, tests or the wheel configuration. Documentation consumers are expected: the contract-reference checker reads the contracts, doc_pairs checks document pairs, and redact_paths checks documentation text. Their outcomes are covered under R4. This is enough to carry forward V1-V4; no new wheel binary identity or fresh numerical validation is claimed.

The previous delivery manifest and all 878 delivered files were read-only hash checked, with exact file-set coverage. The previous folder was not modified. The prior evidence is referenced, never copied into this delivery. V1-V4: carried forward from round 1 (R2 established), with all original limitations, including user/browser activity during the old performance run. No numbers are rejudged.

## R3: C4 and fault distinctions

At emitter.rs:400-401, wants_spec is true only for a sharpness call on an output-decimation tick. slopes:408-421 invokes calc_slopes_into once when requested and otherwise only calc_slopes_n_only. calculate_d0:447-452 and calculate:510-532 each have a single slopes call.

For already tainted held/next inputs, emit_d0:467-473 and emit:547-562 bypass calculation and set n=0. frame_sharpness(n_visible) at 505/601 then uses the core's positive-zero floor. The new wording's tainted-values clause describes this input-taint branch.

FAULT_FALLBACK is a separate visibility decision at 492-505 and 585-601. An earlier hidden-tick fault may make the output quality carry fallback even when this output tick is clean and has computed specific loudness once. n_visible is then forced to zero and S is zero. The new wording says once for a computed-loudness frame; it does not equate every fallback output with the bypass branch. A checked calculation that fails before slopes can have zero specific calculations; one that fails after slopes can have one. Both obey the at-most-once bound. The final tainted flag after an error is not evidence that calculation was bypassed at entry.

The existing T7b at sharpness_tests.rs:861-885 uses tone(), ordinary/default and checked environments, zero spec counts for legacy/quality, and spec_calcs==written frames for sharpness. It remains compatible with the corrected prose. No test was added or rerun in round 2. The source review distinguishes successful calculation, input taint, and output fallback rather than inferring work from n==0. R3 has no new blocker.

## R4: reference structure, CI and local gates

The authorized import calls only contract_tests.references(text). Four sets (old/new x English/Chinese) each contain exactly 159 references and are identical. No referenced test or ISO-material suite is loaded or executed.

ci-results.json independently enumerates 17 successful jobs and binds every job's raw log to the candidate SHA. ci-evidence.json gives original source line numbers for contracts 159/159, tools 234+10, seven arch categories, semver 229 pass/31 skip and no semver update required, the x86 and ARM asserted hash lists, and 84 passed on each of four Python jobs. Skipped semver checks are not presented as passes. Raw inputs are cited by filename and hash; no full input copy is delivered.

Local doc_pairs --check exits 0 (ok); docs --check --strict exits 0 (clean). The prescribed section grep finds only the correct opening section 8/9 references in the two contracts. Scoped git diff --check exits 0. CI data are supplied historical records, not a new verifier-triggered run.

## R5, corrections, parking and decisions

All added sentences and the changed T7b row were read in both languages. Their meanings, thresholds, architecture names and exception names agree. The added numbers are model thresholds/platform identifiers, not timings or new measurement results. No new DIN validated-conformity statement appears. No new blocker was found. Non-blocking clarification C1: computed loudness means slopes was reached and produced total loudness, not merely entering calculate. Early failures at 518-522 do not produce that result; post-slopes failures have already computed specific loudness once. The document does not spell out this failure-stage distinction. This is a readability ambiguity for user disposition, not a waived numerical requirement.

Prior parking remains: the old 18-vs-17 job count, seven distinct signals/nine paths vs the word eight, and the T13 signed-zero/empty-category wording. They are not repaired or added to this round's matrix.

Decisions: fixed document-only verification; no decision probe or implementation was needed. R2 carry-forward was chosen after unchanged-source and reader checks; no reversal. Public MoSQITo source was read instead of numerical reruns because the contract prohibits T13. Input taint and FAULT_FALLBACK were separately traced to avoid equating zero output with zero computation. No new tool installation or environment mutation was needed. Only the existing venv-py Python interpreter was used; the existing MoSQITo environment supplied two read-only source files. No old build, bench or wheel was used.
