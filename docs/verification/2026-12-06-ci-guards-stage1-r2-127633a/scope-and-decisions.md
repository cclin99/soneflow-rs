# Fixed acceptance scope, round 2

Candidate 127633a56e2144be3fbd30d4eaee931e2f181613. BRIEF-r2 SHA-256 b4372899159359c80e521df2945c17cd007d807802ea64297b8bc6768041e4fd. No candidate changes or criteria relaxation.

1. MSRV: both locked 1.88 checks succeed on Linux x86_64/aarch64 and the 1.87 CI canary is red; rerun the previously blocked local checks under the new brief.
2. Lists: execute the gate in CI, pass the current workflow, reject new unlisted Rust/tools/binding tests and silent bypasses under the agreed command/guard contract.
3. Licenses: permissive allowlist passes; BSD-2-Clause removal rejects numpy (round-1 canary retained; round-2 four-check regression).
4. Product: six protected paths unchanged, all jobs green, no added exemptions, no Node 20 warnings in arch/contracts.
5. Acceptance: PASS only with zero blockers.

Decision D1: if shell sequencing after a valid Python prefix counts a test appearing only in echo, classify the remaining command-recognition issue as an in-scope blocker; if rejected, dismiss. At most three probes: semicolon trailing echo, && trailing echo, false && before Python control.
Decision D2: if a valid first-level YAML quoted/spaced guard is ignored and a counted test can be skipped/allowed to fail, classify a guard-recognition blocker; if rejected, dismiss. At most three probes: quoted step if, quoted job continue-on-error, spaced job if. Nested mappings/block scalar bodies are reviewed statically for first-level handling. No scope expansion.
Required replay: three old echo mutations, plus ordinary omission/equality/duplicate/parse regression samples. All mutations only in new tmp archives; no tests that read data and no test binaries executed.
