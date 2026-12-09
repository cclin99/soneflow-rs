# V8 parking review

None of PF-1–PF-7 blocks E4.8 or makes a newly written F claim false. User disposition remains pending; no fixes made.

| Item | Independent check | Classification / reason |
|---|---|---|
| PF-1 | core/sharpness.rs:15-16 names scalar/AVX2 only | Internal comment explicitly outside the two allowed doc-comment sites; missing NEON in an example enumeration, not an ARM scalar-only claim. Parking. |
| PF-2 | ROADMAP pair:65 retained AVX2 call-site clause; third_octave_levels/mod.rs:54-59 and batch_checked/levels.rs:315-330 use architecture-neutral dispatch | Correction C-1: old wording is imprecise. BRIEF requires preserving the AVX2 sentence; new NEON compilation/detection sentence is accurate. Not an E4.8 blocker. |
| PF-3 | BEHAVIOUR-CONTRACTS pair:46 says same result, linked simd_parity uses assert_close | Existing broad wording is interpreted with the explicitly linked tolerance tests, not bitwise equality. F new prose expressly limits tolerances to loudness/test signals. Scope-excluded contract wording remains parking. |
| PF-4 | git show --stat 43080a1 and 623844d confirms unrelated lockfile and bench workflow commits | Missing unrelated changelog notes do not make requested NEON Unreleased notes false. Parking, no expanded acceptance. |
| PF-5 | batch_checked/nl_unit.rs:2,14,83,124,171; shared.rs:11; stream/denormal.rs:3,46 | Architecture-specific old internal comments are expressly parked by BRIEF §2. No executable change or new misleading public NEON claim. :171 is another same-category internal comment found this round, not a new workstream. |
| PF-6 | README pair:296 unchanged, explicitly x86 measurements | No formal NEON measurement in F; future E2.4 may require update. Parking. |
| PF-7 | git ls-files --eol: i/lf w/crlf for hash_gate.rs; git diff --check passes | Prior implementer working-copy mixed endings are not reproduced in this fresh clone. Committed LF and current CRLF checkout are normal; no blocker. This is a historical implementation-workspace observation, not a claim about this fresh checkout. |
