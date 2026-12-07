# Retraction and exact execution boundary

The initial assertion “confirmed in-scope silent bypass R4-B1” is **withdrawn**. The mutation checker returned 0, and direct Python execution at the archived repository root produced a zero-test unittest result. But Cargo's documented unit/integration test working directory is the package root. The relative target path in the collected mutation is therefore not justified by that repository-root demonstration; a path failure would make CI red, which is expressly outside the threat scope. No mutated Cargo command or workflow was executed.

The proposed GITHUB_WORKSPACE revision was **not written and not executed**. Read-only inspection of tmp/r4_new.py, the exact mutation diff, mixed-cargo-runner-command.json and commands.json confirms only the original relative-path attempt exists. There are three collected new mutations, not four. No successful corrected payload is claimed or delivered.

The coordinator reported a tool/model cybersecurity-risk flag interrupting the intended refinement and explicitly prohibited further payload development or execution. Subsequent work is limited to read-only evidence review, correcting this round's documentation, redaction and integrity. This is an execution limitation, not evidence that the candidate has a demonstrated vulnerability. No auto-review permission request or bypass was attempted.

Final classification: **FAIL — independent acceptance not established**, with R4-V2 and the affected R4-V5 execution claims PARTIAL. There are **zero confirmed in-scope silent bypasses** and one unresolved acceptance item R4-U1 (the mixed-command probe's runtime feasibility/effect). The checker accepting the form is observed; benignness or a successful silent omission in CI is not established. This is not a confirmed product defect or a threat-model narrowing decision.

The original R3-B1/R3-B2 mutations are rejected, all 30 prior cases reject, and baseline/unit/regression results remain valid. No product repair or new probe follows this correction.
