# soneflow sharpness / aarch64 plan review

Date: 2026-11-29 (Asia/Taipei). Reviewer: GPT-6 Astra.

**Verdict: direction is feasible, but the draft is not yet an executable implementation/acceptance plan.** Three related gaps require decisions before their affected work begins: numerical comparison semantics, cross-language streaming contracts, and frozen acceptance gates. This is a static plan review, not product acceptance. No product builds, tests, benchmarks, or restricted-material checks were run.

The source baseline was `a14d86b33610be835c9f02cb58fae46e59965672`. Working HEAD was `b1f2106a9580efcdd36dee84120cd0c26eb1430a`; its differences are documentation-only. The user's uncommitted `.gitignore` change was preserved. Repository references below use baseline line numbers, not working-tree line numbers. The full private review and plan remain private; this file records conclusions and public repository evidence only.

## Findings affecting the existing completion conditions

1. **Numerical oracle and initialization must be fixed.** Stream processing always starts from zero state; the compatibility initialization uses a tail seed and is not causal (`soneflow/src/zwtv/nonlinear_decay/params.rs:9–24`, `soneflow/src/zwtv/processor.rs:48–61`). Consequently, comparing default streaming against a compatibility oracle from frame zero requires an explicit policy. Freeze init, time grid/skip, low-loudness and zero-value behavior, scalar/singleton/vector behavior, input domain, and absolute/relative error rules. Separate formula parity from end-to-end pipeline differences. A low-Bark centroid identity requires total loudness to equal the integral of the supplied specific loudness; it is not generally true for arbitrary temporally weighted totals (`processor.rs:80–96`). This affects correct outputs and parity, not merely documentation style.
2. **The new metric needs a full streaming contract across Rust, C, and Python.** A visible frame may be forced to zero because of a fault earlier in its decimation interval (`soneflow/src/zwtv/stream/emitter.rs:492–505`). Define metric output under fallback/recovery, quality coexistence, replay, enablement, flush/reset, and insufficient capacity. Preserve error atomicity and legacy output bits. Add C header/ABI/error/panic tests and Python shape/dtype/exception/output tests; existing promises are in `docs/BEHAVIOUR-CONTRACTS.md:59–67`. Adding functions does not itself require breaking ABI v1; preserve existing layouts and define version/size negotiation for any new record.
3. **Acceptance must be explicit and falsifiable.** Freeze baseline, platform, backend, initialization, corpus, comparison formula, performance ceiling, repetition/noise policy, and stop condition before product implementation. Keep backend/init dimensions when adding architecture-specific hash keys (`soneflow/tests/hash_gate.rs:9–27,30–62`; `soneflow-py/tests/test_smoke.py:27–42`). Existing AVX2 parity checks cover two kernel families with specific tolerances (`soneflow/tests/simd_parity.rs:12–60`); NEON integration also needs actual-dispatch coverage, checked-path/fault/replay and full regression evidence. New test/module registrations must satisfy explicit CI lists, architecture rules, public API and bilingual contract gates (`tools/arch_rules.toml:5–9`; `.github/workflows/ci.yml:49,138–145`).

## Answers to the eight review questions

| Question | Judgment | Reason |
|---|---|---|
| Are all current-state facts correct? | Not established as written; corrections required | Most API/layout facts match. Legacy Rust stream construction/push do not universally return UnsupportedEnvironment; quality methods reject unknown environments. Probe green results have explicit exclusions. |
| Does every completion condition have work and acceptance? | Not complete | All have work packages and a review role; numerical and performance thresholds and final regression boundaries remain to be frozen. |
| Are blocking tasks missing? | Yes | Initialization/oracle policy, streaming fault/API contracts, cross-language tests and final gate registration need explicit coverage. |
| Are dependencies and the two-stage ARM approach sound? | Yes, conditionally | Scalar environment support and stream restructuring precede ARM fast-path work; measuring that fast path before choosing NEON priority is reasonable. Required design decisions must precede affected implementation. |
| Are irreversible decisions fully enumerated? | No | Expand existing API/numerical/hash decisions to cover the preceding findings; no additional product scope is needed. |
| Are risks complete? | No | Threshold discontinuities, oracle initialization, singleton semantics, fault propagation, dispatch-sensitive hashes and shared-runner uncertainty need treatment. |
| Can the proposed data-free tests prove all new interfaces, parity and regression? | No | Synthetic tests can prove the defined new scope, but need cross-language, edge-case and fault coverage. Restricted legacy tests remain a separate user-run gate. |
| Is the draft ready under the implementation rules? | No | Decision probes require explicit X-to-A/Y-to-B branches, budgets and stop conditions; thresholds cannot simply be chosen after implementation to fit observed results. Existing draft/deferred decisions are not themselves evidence of a past execution violation. |

## Corrections, not additional blockers

- `ZwtvStream::new` returns `Self` and legacy `push` enters processing without `check_environment` (`soneflow/src/zwtv/stream/mod.rs:464–481,546–553`); checked quality methods reject unknown environments (`579,595–606`). Batch rejection is confirmed at `soneflow/src/batch_guard.rs:24–35`. Platform support still needs the planned work; the blanket error description is inaccurate.
- `StreamFrame` is frozen at 32 bytes and contains no specific loudness (`soneflow/src/zwtv/stream/frame.rs:42–59`). The size rule of 740 refers to product-code counting, not physical file lines (`tools/arch_rules.toml:141–145`).
- The historical profile percentage is not a current ARM cost measurement. Full specific-loudness output plus weighting needs a bounded decision probe, not extrapolation from an older total-only profile.
- Baseline `git ls-tree -r --name-only a14d86b soneflow-py` contains no `.pyi` file. Adding stubs is a delivery choice, not a missing update to an existing stub.
- P2 has ARM SIMD tests compiled out, an ignored stream-contract test and no clippy step. Its selected successful tests do not validate NEON or all FPCR/FPSR states. See `probe-remote-evidence.md`.
- Console Criterion central estimates were checked; calling them medians without the corresponding statistic is not supported by that evidence. Average multi-track CPU estimates do not establish callback deadlines or physical-device plugin acceptance.
- Agreement with an open-source reference is not independent standards-conformity certification. Do not broaden the product claim without the required evidence.

## Minimal route to implementation

Keep the proposed work-package order. Finalize the ARM environment decision and its tests to start scalar-platform work. Before sharpness work, close the numerical and streaming API decisions above. Convert the threshold section into a fixed acceptance matrix and keep final restricted-material tasks assigned to the user with pending status until executed. No new unrelated optimization, plugin work, publishing, or broad redesign is requested by this review.

## Evidence and delivery boundary

Remote run inspection was read-only and supplied by the coordinating agent; `probe-remote-evidence.md` records source links and selected original log line numbers. Historical results are not fresh test passes. No `data/`, ISO text, official program, Annex B, derived golden, SQAT source or restricted checker was accessed. No tracked file was edited, and no commit, push, branch or CI run was created. Deliverables are plain-text review evidence; final redaction and integrity status are in `delivery-checks.md` and `SHA256SUMS.txt`.
