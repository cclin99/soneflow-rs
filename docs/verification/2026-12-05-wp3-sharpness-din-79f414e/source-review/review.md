# Independent source review of WP3 sharpness

Scope: frozen `79f414e43084f429e5e583e90081b706feaf6ee3` against `9c0a43b63a7ff17a088010cd8872dea207ec6949`. Git blob text was used for identity comparisons, avoiding working-tree CRLF conversion. This review does not inspect or execute ISO materials.

## V1: construction and boundaries

- `soneflow/src/core/sharpness.rs:27` is the single numeric implementation: `n < 0.1` returns positive zero; otherwise the 240 table products are added in iterator order from zero, then divided once by n. The quotient is checked finite. Batch result methods validate every input before computing, including shape overflow via checked multiplication. Validation order is frame, total n, then Bark values; nonfinite precedes negative for each value. A later invalid value precedes an earlier overflowing quotient.
- `sharpness/mod.rs` uses this core through `frame_sharpness`; the signal functions call loudness followed by its result method. Python time-varying calls `process_with` for the selected initialization, then the same result method. Stream `FrameEmitter::frame_sharpness` calls the same core using the visible, temporally weighted n and the same frame's specific loudness. Equality is built into the call structure, not inferred only from a few hashes.
- `wants_spec` only enables specific loudness on an output-decimation tick of a sharpness call. Ordinary calls pass `None` and retain `calc_slopes_n_only`. `emit_d0` and checked `emit` both write sharpness after the frame/quality record, using visible n; fault fallback makes visible n zero, so stale scratch data cannot affect S. `sink.rs::rest` advances all three buffers by the same written count. Cold replay receives this sink and the checked controller; it cannot rewrite a previously committed prefix. T6 additionally checks the prefix across an actual cold replay.
- The two Rust sharpness stream methods check all usage errors before state/output changes. Push: after-flush, timeline, frame capacity, quality capacity, sharpness capacity, then creation/call environment. Flush: timeline, capacities, environment, then repeated-flush zero output. Non-x86_64/non-aarch64 uses the inherited environment rejection. Mixing methods shares the same state and emitter.
- All four new C entry points use one `guarded` panic boundary. Batch: null signal/output, field enum, Rust validation/computation, then output write; TV also checks output count before copying. Stream: null out_written first; otherwise set only out_written to zero, then other null pointers, version/size, then Rust's ordered checks. Error codes come from existing Rust `.code()`. The documented pointer alignment, validity and nonoverlap are caller obligations. Ten new unsafe blocks implement these boundary reads/writes; four unsafe extern declarations expose the caller contract. Each is listed with its source line in `added-unsafe-allow.json`. No newly added allow/expect attribute was found in the product diff (the emitter's too_many_arguments annotations already existed).
- Python `sharpness_din_from_loudness` checks specific-array dtype/order and n's type/dtype/order before shapes, then delegates value checks. Thus the promised TypeError-before-ValueError applies to this entry's type/shape checks. Signal entry functions first receive the typed NumPy argument, then parse field/init and require contiguity, matching their established binding pattern. Stream methods share `flushed` with existing methods and set it on successful flush; reset clears it. Python necessarily allocates arrays; the allocation-free promise concerns Rust/C stream calls.

## V3: preservation

The protected path checks all exit 0: third_octave_levels, nonlinear_decay, zwst, temporal_weighting.rs, Cargo.lock, bench-ab.yml and old docs/verification. No existing verification file was opened. The public API diff is +31/-0 and the C header +102/-0; existing error enums are unchanged, and SharpnessInputError is a separate non-exhaustive type.

Every baseline tracked test file in the allowed scope was checked at Git-blob level. Unchanged files retain their complete expected values and helper code. For the changed integration/hash tests, the old non-import lines are an exact ordered subsequence and their additions were manually read: hash calculation/assertion appends a separate sharpness section; py_contract_dump appends three values; allocation and Rayon tests append sharpness exercises; test hooks append an independent recorder. None removes or weakens old assertions. Modified product modules have unchanged original unit-test blocks; new tests are new modules. This is stronger than assertion-count matching: it detects changed thresholds/expected values even if assertion counts stay constant. Its remaining limitation is semantic interaction from newly inserted code; manual diff review found no altered original fixture or assertion path. Collection-set comparisons are separate evidence, not a substitute.

T7 compares `push_with_sharpness_din` with `push_with_quality` using encoded frame tuples, quality records and diagnostics under identical hooks. Scenarios inject NaN/infinity/negative/huge values into held core, NL and TW, plus filter and flush faults; tests require both fallback and recovery frames and unchanged pre-fault prefixes. T11 compares full frame/quality byte representations and each S, including a huge input fault, and separately compares stream against batch. T12 compares byte strings for all five existing outputs and S against batch, includes reset and mixed APIs; the reset comparison excludes only the documented changing session_id. FFI fault-through-recovery assertions are strongest in Rust T7; Python has separate fallback-zero tests rather than injection access.

## V2: T13 rule review

The tool generates seven distinct synthetic signals and nine stationary/TV paths, all 1 s at 48 kHz. Reference calls are MoSQITo 1.2.1 product functions with DIN weighting, free field and TV skip=0. Test calls are soneflow product binding functions; the script does not substitute its own sharpness formula. Frame lengths must match; alignment uses index with no shift/interpolation. TV judgment trims exactly 100 output frames and uses mosqito_tail; zero initialization is reported separately. Effective points require both N >= 0.1 and nonzero reference S. Classification mismatches, both-below and zero-reference exclusions are explicitly counted and not labeled passing points. The registered pointwise mixed tolerance is used with <=; nonfinite differences fail. Five category totals must each be nonempty. Formula comparisons feed the same soneflow loudness to both product formula functions, checking relative error <= 1e-12 on N >= 0.1.

Differences from prereg wording:
1. The rule says zero-reference results must have zero bits; the tool accepts either signed zero by equality. Product T3 explicitly requires positive-zero bits; the independent check separately verifies positive zero. Actual formula-zero counts and this limitation are reported, so a generic tool PASS is not used to waive the stricter rule.
2. Empty-category output is JSON FAIL with a cannot-decide reason, whereas prereg calls this undetermined. No empty category in the measured case would mean this does not change this round's verdict.
3. Formula comparisons exclude N < 0.1, reflecting the explicitly documented stationary disagreement and the reference's NaN at zero. Below-floor product positive-zero behavior is checked by T3 and the independent script, rather than treating NaN reference formulas as agreements.
4. Prereg says eight signals but enumerates nine paths from seven distinct signals. All enumerated paths are implemented.

The 22 unit tests exercise the exact end-to-end boundary and one representable ULP beyond on both signs, classifications, zero references, offsets/max locations, nonfinite results, empty categories, and imports without MoSQITo/soneflow. Formula relative threshold tests use 1e-13 and 2e-12 offsets, not an exact-ULP test at 1e-12; this is a coverage observation, not a changed threshold. The c73f023..82ac0a7 diff changes only boundary-pair construction and how the beyond value is obtained. Assertions are unchanged. Requiring the constructed difference to equal nextafter(bound,+inf) correctly fixes floating-point cancellation and supports the recorded authorization rationale.

## V5: rule and document review

Architecture rule additions are exactly three new modules: tables_sharpness permits nothing; core::sharpness permits tables_sharpness; sharpness permits core/error/types/zwst/zwtv. No existing upper limit or exemption changes. No new product allow/expect. Ten unsafe blocks are limited to the C boundary above; none adds unsafe numerical code.

Both README versions describe onset peaks, the 0.1 floor, the stationary MoSQITo difference, no skip, the APIs, fallback zero and unsupported targets. ROADMAP versions move sharpness to completed/unreleased, planned 0.4.0. Language-policy line 36 explicitly permits English-only CHANGELOG, so that is not a defect. Existing README measured-result/agreement sections and all released CHANGELOG sections remain unchanged; new text contains model facts and thresholds, not measured performance claims. The outward wording claims agreement with MoSQITo 1.2.1, not validated DIN conformity.

Blocking documentation omission under BRIEF V5's literal named-document requirement: BEHAVIOUR-CONTRACTS.md and its zh-TW pair, new section 7 (lines 71-86) and full documents, do not state onset peaks or the stationary MoSQITo low-level difference; neither states streaming sharpness's non-x86_64/non-aarch64 UnsupportedEnvironment rule. CHANGELOG Unreleased (lines 9-59) includes peaks/floor/stationary difference but omits that sharpness platform rule. README coverage does not supply the required text in these named documents. Record this as one V5 blocking finding, not a product repair request executed by the verifier.

At least five new contract promises were traced to assertions:
- weights: T1 checks bit patterns through 15.8, runtime-exp relative bound above it and exact count/index 82/158/239;
- formula: T2 compares single-point bits at boundary-relevant indices and TV columns to stationary bits;
- floor: T3 compares to_bits()==0 at 0, -0 and next_down(0.1), with exact formula bits at/above 0.1;
- validation: T4 checks exact error variants/coordinates, including later nonfinite before earlier overflow;
- stream equality: T6 compares every frame through flush and reset across chunkings and fast/checked paths;
- fault preservation: T7 compares complete existing outputs and requires actual fallback and recovery;
- no hidden cost: T7b asserts specific-loudness call count zero for legacy/quality and equal to frame count for sharpness on the clean test signal;
- rejection atomicity: T6/T11 use sentinels and compare state/diagnostics after rejected calls.

Section references were searched with the exact scoped command from the brief: only the updated opening references to sections 8/9 remain; old verification deliveries were excluded. The two inference-only nonfinite outcomes are explicitly documented in sharpness/mod.rs::numeric_fault and stream/emitter.rs::frame_sharpness. T9 samples the lower bound and extreme-value premises; it is not a proof over all floating-point values, and this is the accepted frozen test boundary.

## Corrections and parking lot

- CI jobs file contains 17 successful jobs, not 18: twelve matrix instances plus five single jobs.
- The T13 tool's signed-zero and empty-category verdict semantics above deserve a later correction, without altering this round's preregistration.
- Original known parking-lot items remain out of scope; no performance root-cause investigation, product patch, refreeze, threshold change, push or CI dispatch was performed.

## Decisions

- Frozen verification rather than implementation: no decision probe was needed; all required checks were already prescribed. Completion criteria V1-V5 remained fixed.
- Fresh short archive/build roots were selected as required. Exact Git blobs were used for preservation comparisons to avoid autocrlf artifacts.
- MSVC not in PATH triggered one installed-tool availability check: present -> use VsDevCmd and execute smoke; absent -> use the explicitly allowed CI fallback. It was present.
- The verifier-only README heading locator initially assumed level 2; source inspection showed the agreement heading is level 3, so the locator was corrected once without changing any assertion or product file. First failure remains recorded.

Correction C4: the contract row saying every written sharpness frame computes specific loudness once is unqualified. T7b uses a clean signal; tainted/failed emissions may bypass the computation and still correctly write S=0. Qualify that count statement for normal computed frames. This does not alter the frozen output or performance criteria.

- CI name parser initially omitted the `- should panic` annotation; one verifier-only correction restored the existing wrong_slice test in both x86 CI sets. The failed summarizer invocation remains recorded. No product test was rerun.
- Performance readiness: two identity-verified Vite services were stopped under explicit user authorization, not by blanket Node termination. An initial wait for Chrome idleness was corrected before measurement: BRIEF 3.4.5 requires recording user-activity uncertainty, not a new CPU cutoff. The final observed browser load is retained as a limitation.
- All 30 regression and 30 cost rounds completed once; all six inequalities PASS. No remeasurement or cause investigation was needed.
