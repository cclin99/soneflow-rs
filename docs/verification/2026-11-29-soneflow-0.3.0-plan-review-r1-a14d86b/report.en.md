# Integrated plan r1 supplemental review

2026-11-29 (Asia/Taipei), GPT-6 Astra.

**Verdict: r1 adds multiple previously omitted tasks. B1, B2 and B3 are all partially closed, with no new independent blocker. No redesign is required; remaining decisions must be finalized before their respective work packages begin.**

This review read the complete revised plan and reused verification against baseline `a14d86b33610be835c9f02cb58fae46e59965672`. No repository/remote re-investigation, product test or probe was performed. New measurements attributed to others in r1 are not fresh verification by this review. Previous reports are preserved; their old plan line numbers do not apply to r1. The full plan and detailed supplement remain private.

| Item | Added in r1 | Still needed before affected implementation |
|---|---|---|
| B1: numerical comparison, partially closed | Low-loudness singleton exception, temporal processing, separate Zero/MosqitoTail comparisons, domain/overflow, weights table, user confirmation of comparison scope | Freeze init/time-grid/skip, singleton/zero domains, abs+rel or exact-zero rules and corpus; require N to equal the specific-loudness integral for the centroid property. |
| B2: streaming and three interfaces, partially closed | C/Python tests, no partial writes on capacity failure, panic, shape/type/error, chunk/reset/fault tests, unchanged frame/quality bits, CI/header/architecture gates | D2 state table: enablement and mixed API calls, quality, tail/repeated flush, fallback/recovery, replay overwrite, failure without consuming input or changing state. |
| B3: acceptance, partially closed | Shared FPCR/FPSR decision, ARM rounding tests, NEON dispatch/force-scalar, interleaved timing, common gates, local Windows hashes, user-run materials, stop conditions | Freeze each WP's baseline/backend/init/corpus/statistic/comparison; explicit probe X-to-A/Y-to-B branches and budget; preserve backend/init dimensions and freeze scalar/NEON separately under D5. |

Evidence remains baseline `soneflow/src/zwtv/processor.rs:48–61,80–96` (initialization and temporal processing), `stream/emitter.rs:492–505` (faults can zero visible N), `stream/mod.rs:556–580` (usage checks before mutation), and `soneflow/tests/hash_gate.rs:9–27` (backend/init dimensions). Tasks already added in r1 are no longer classified as wholly missing.

Fact-correction status: MoSQITo temporal and singleton facts are closed. The current-state table labels the old profile stale, but the risk section still uses roughly 5% to infer cost, so that correction is partial. The blanket claim that all ARM stream calls return UnsupportedEnvironment still needs correction: legacy Rust new/push differ from quality methods (baseline `stream/mod.rs:464–481,546–606`). P2's all-pass wording must exclude skipped tests, and historical console estimates cannot be called medians without checking the corresponding statistic. These are corrections, not new blocker groups.

Next step: preserve user authorization for merging WP0 and the D1 prerequisite. WP1 can begin after its own strategy and acceptance decisions are finalized; it need not wait for every WP3 detail. Close B1 and D2 before WP3, and D5/NEON performance criteria before WP4b. Permission to continue planning is distinct from readiness for implementation or acceptance. No change to the five completion conditions is requested.

Historical evidence is reused from the [previous remote evidence summary](../2026-11-29-soneflow-0.3.0-plan-review-a14d86b/probe-remote-evidence.md). No restricted material was processed. Previous deliverables remain unchanged. New files are UTF-8 plain text; redaction and strict checks report no skips or warnings. Integrity hashes were generated after redaction. No product change, commit, push or CI trigger occurred.
