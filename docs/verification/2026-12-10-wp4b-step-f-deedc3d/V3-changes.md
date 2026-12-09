# V3 requested-change acceptance

PASS. Full before/after text is `logs/diff-full.txt`; the five required scope outputs are `logs/scope-{stat,src,tests,manifest,protected}.txt`. `structural-checks.json` independently compares blobs and retained sections.

| Brief section | Final locations | Assessment |
|---|---|---|
| 1.1 README pair | both :31,47,81 | Runtime two-architecture dispatch, fast/checked condition retained, loudness-only signal-limited tolerance, ARM hash policy, x86-only measurements; NEON added to architecture list. Measured results :294-309 byte-equivalent as Git text. |
| 1.2 crate README | :12,86-90,95 | Both stages and both architectures; bench auto labels match code; removes only NEON non-goal. |
| 1.3 ROADMAP pair | both :4,62,65,75,81-83,89-96,101 | Published history retained, present NEON status appended; historical :81-83 prefixes unchanged, annotated only. F64x4 and actual intrinsics correct. Runtime detection explicit. No new main line. x86 table and execution items 1/3/4 retained. PF-2 retained wording is a correction item. |
| 1.4 release checklist pair | both :15 | Both ARM asserted strings match hash_gate push order and formatting at :291-361. :16 unchanged. ARM strings established by code, not locally executed ARM tests. |
| 1.5 description/docs | Cargo.toml:6, lib.rs:6-9, internals.rs:41 | Description only; only doc comment lines in Rust. internals exports NEON variants through re-exported modules with the internals feature. |
| 1.6 test comments | hash_gate.rs:11-13,26-30,62-63,132-133,309-313; test_smoke.py:28-35 | No assertions/constants/cfg/name changes. FMA single-rounding attribution stays AVX2-only. Scalar provenance retained. Baseline order comment :305-308 corresponds to final :309-313: scalar loudness, scalar sharpness, NEON guard, NEON assertions. Test smoke E provenance retained with line displacement only. test_sharpness.py unchanged. |
| 1.7 CHANGELOG | :11-89 | All requested user-visible items under Unreleased; final loudness sentence restricts stream to total loudness and batch includes specific. Rust-only switch, no speed claims, no WP/step/hash/run identifiers. All text from ## 0.4.0 onward unchanged. |

README/ROADMAP/RELEASE-CHECKLIST English and Chinese additions were manually compared; meaning and limits agree. ROADMAP source remains zh; RELEASE source remains en. Both pairs have synced 2026-12-10. `doc_pairs` mechanically confirms pairing and dates. No ISO material was read or tested; the unchanged pre-existing crate-doc mention of validation is not new ISO evidence.
