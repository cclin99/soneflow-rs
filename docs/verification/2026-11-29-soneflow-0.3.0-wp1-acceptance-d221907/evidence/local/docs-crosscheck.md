# Independent documentation / coverage cross-check

## D1: FAIL (unsupported general performance statement)

| Public wording (both languages where paired) | Evidence / assessment |
|---|---|
| README current boundaries: Linux aarch64 / macOS Apple Silicon batch and stream compute | numeric_guard FPCR RMode path, existing checked computation, ARM tests/FFI/Python CI. Valid functional statement. |
| README: both ARM platforms in CI | ci.yml test/ffi/py matrices explicitly name ubuntu-24.04-arm and macos-15; run/job verification by CI examiner. |
| README: checked scalar, no fast path, no NEON | read_unit_mxcsr None on non-x86; backend cfg and scalar dispatch test. Valid. |
| README line 39: no fast path / NEON, so slower than x86-64 | Not established: lack of an optimization alone cannot order performance across architectures/hardware/workloads. No ARM performance measured in this acceptance; historical different-machine probe numbers do not prove the unqualified sentence. FAIL of D1 evidence requirement, not a numerical/product defect. Do not run extra ARM benchmarks or edit text in this round. |
| README: Linux ARM frozen hashes asserted, macOS only prints | hash_gate and check_n_hash code plus explicit CI stdout; qualifies N snapshots (time-axis checks remain assertions). |
| BEHAVIOUR-CONTRACTS row 39: FZ during stream, FPCR/FPSR restoration | guard implementation; named guard unit and restoration integration test semantically match (details in review.md); F3 disassembly and F5 CI review establish execution. |
| BEHAVIOUR-CONTRACTS row 46: ARM auto dispatch scalar | automatic_dispatch_is_the_scalar_backend compares bit patterns and asserts AVX2 false. |
| BEHAVIOUR-CONTRACTS row 47: frozen values keyed OS+architecture; macOS no frozen values | hash_gate.rs and N_HASHES code; explicit N assertions/dumps in logs. Time-axis hash remains platform-independent; wording should not be read as all assertions in those test files disabled. |
| BEHAVIOUR-CONTRACTS row 48: RN errors / creation / plain calls / runtime main loudness | fp_environment tests cover directed modes, creation false/true, rejected-state atomicity, RN success, plain compute; main_loudness_rounding preserves RZ/RN bitwise checks. |
| RELEASE-CHECKLIST new ARM green and asserted-log check | Correct future release instruction; CI matrix and explicit stdout supply the intended observable evidence. |
| RELEASE-CHECKLIST macOS limitation / Linux Python freeze provenance | check_n_hash only N snapshots dump on macOS; py_contract_dump synthetic signal and the CI examiner's two-run provenance comparison. |
| ROADMAP section 5 four platforms / checked scalar / FPCR / no fast or NEON | Same implementation and CI evidence as README. |
| ROADMAP closed: directed-mode errors, guard restoration | Same semantic test and disassembly evidence as contracts. |
| ROADMAP closed: unit, SIMD parity and clippy clean | ARM CI local job execution evidence; cross-compilation is distinct supplementary evidence. |
| ROADMAP closed: Linux scalar two snapshots and Python dump freeze; macOS prints | Rust/Python source and explicit run outputs / provenance audit. |
| ROADMAP remaining fast path, future NEON CI | Future scope, consistent with checked scalar current implementation. |
| CHANGELOG Unreleased: ARM computes, FPCR errors, plain compute, FZ/restoration, scalar/no fast/NEON | Same contracts/CI/disassembly mapping; x86 unchanged claim requires X3 independent comparison plus local X1/X2. |
| CHANGELOG documentation entry | Describes actual README/roadmap/contracts/checklist edits; N-hash wording caveat as above. |

Parking lot (pre-existing sentence, do not edit): ROADMAP section 5 says simd_parity skips without AVX2. The changed suite instead runs automatic_dispatch_is_the_scalar_backend on non-x86_64; the intended warning that scalar success does not verify NEON remains valid.

## C6: PASS

Reviewed root's independent function comparison and raw coverage excerpts. ARM-only numeric_guard read_fpcr/write_fpcr/read_fpsr/write_fpsr and DenormalGuard new/drop have positive ARM DA records, absent from x86 DA. read_fpcr reaches 1,410,157; write_fpcr 1,378,670; FPSR access/new/drop 689,335. Rounding ARM branch line 180 has 720,822 hits. Thus real ARM execution exists independently of cargo-crap's inferred coverage. x86-only and merged recomputation both yielding 100% demonstrates why percentage alone is insufficient; it does not negate actual ARM DA. Path-prefix and live/back-up hash checks belong to root's provenance evidence.

## D3: PASS

Reviewed all nine public commit messages, changed public documentation and source comments. New prose concerns this project's architecture, control/status register behavior, testing, CI, compiler ordering, and synthetic hash provenance. No findings about official reference material were introduced. Mentioning the project's supported standard in unchanged descriptions is not an official-material finding.
