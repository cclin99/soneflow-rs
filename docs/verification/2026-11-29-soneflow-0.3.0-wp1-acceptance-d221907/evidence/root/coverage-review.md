# C6: actual aarch64 coverage

Verdict: PASS. Source: directly downloaded `crap-report` artifact for run `46254458749`, local cargo-crap 0.4.3 recomputation, and source review. Artifact download returned 0. All three files match the provided backup byte for byte; conclusions use the fresh download. The input digests describe original artifact bytes, not redacted excerpts.

Both original LCOV files have the same repository path prefix. For local recomputation only, SF paths were remapped to the audit clone; line numbers/counts were unchanged. The two remapped records were concatenated in x86 then ARM order, exactly as the workflow does. Both recomputations returned 0.

| Function | Source line | ARM entry executions | x86 entry record | CI / recomputed combined coverage |
|---|---:|---:|---|---|
| numeric_guard::read_fpcr | 191 | 1,410,157 | absent | 100% / 100% |
| numeric_guard::write_fpcr | 205 | 1,378,670 | absent | 100% / 100% |
| numeric_guard::read_fpsr | 216 | 689,335 | absent | 100% / 100% |
| numeric_guard::write_fpsr | 230 | 689,335 | absent | 100% / 100% |
| aarch64 DenormalGuard::new | 59 | 689,335 | absent | 100% / 100% |
| aarch64 DenormalGuard::drop | 70 | 689,335 | absent | 100% / 100% |

The ARM branch of `rounding_bits` at line 180 has 720,822 hits. The x86 LCOV has no line-180 entry. The x86-only recomputation nevertheless reports 100% for all six ARM-only functions: this reproduces the missing-line blind spot rather than supplying runtime evidence. In the combined input, those function bodies have actual positive ARM DA records, so the 100% score is now supported by execution. No claim is made that a CRAP score alone proves this.

`coverage-function-comparison.json` preserves the exact DA maps and matching original/recomputed CRAP entries; `coverage-excerpts.txt` preserves the two relevant source-file records with run/artifact provenance. `coverage-path-prefixes.json` records the prefix comparison. No tests were executed for this recomputation, and no data files were read.

Known limitation: the non-x86/non-aarch64 no-op guard at line 81 remains outside both compiled targets and can still receive assumed 100%; that is the brief's existing parking-lot item, not evidence about ARM.
