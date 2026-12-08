# Bootstrap and read-only inspection record

Before the structured runner existed, these commands were executed through the shell tool:

| Command / group | Exit | Observation |
|---|---:|---|
| Get-Content -LiteralPath <WORK_DIR>/inputs/ASTRA-BRIEF.md -Raw | 0 | Entire current acceptance brief read. |
| Get-FileHash -Algorithm SHA256 for BRIEF-B.md, plan-excerpt-B.md, prereg.md, IMPLEMENTATION-REPORT-B.md | 0 | Four required prefixes matched before main work. |
| Get-Content of the three B input documents, in bounded follow-up ranges where combined output was truncated | 0 | Frozen design, evidence methods and implementer predictions read; prereg was hash-checked only because performance is excluded. |
| Get-Content of iso532-rust-verification/SKILL.md | 0 | Current skill prohibition list applied; ASTRA-BRIEF has precedence. |
| Initial mkdir / git rev-parse HEAD / git status --porcelain / git log --oneline 65b0edd..ba5c85c / git diff --stat 65b0edd ba5c85c | 0 (outer PowerShell) | mkdir emitted nonterminating access-denied under workspace sandbox. The git commands succeeded: exact HEAD, empty status, five commits, 34 files. Retried directory creation with explicitly authorized escalation. The outer 0 did not mean mkdir succeeded. |
| Read-only Get-CimInstance process inspection | 1 on first denied attempt; 0 after escalation | Confirmed only the current verifier's cargo/rustdoc child tree; no unrelated process was stopped. |
| Stop-Process of the current cold-build cargo leaf | 0 | Cargo returned 4294967295; see decisions.md. No source changed. |
| Stop/restart of current verification orchestrator child tree | 0 | Added direct-to-file logging, explicit offline mode and tmp-local TEMP/TMP. Completed successful commands were retained; current interrupted work was rerun. |

Read-only code inspections used git diff 65b0edd ba5c85c on explicitly named changed Rust/CI/contract/tool paths, git grep restricted to soneflow/src or tools/test_*.py, and bounded Get-Content of the same files. Their substantive diff is preserved in logs/source-diff.txt and source locations/hashes in source-assessment.md, source-sha256.json and reviewed-source-sha256.json. No read/search descended into data or previous verification directories. One attempted Get-Content of the nonexistent stream/tol_kernel.rs emitted a path error; the actual enum is in stream/tol_stage.rs, subsequently inspected. This was a lookup error, not a gate failure.

The structured verification command record starts in commands.jsonl. The initial interrupted clippy stdout was superseded by the successful rerun of the same command; the interruption's exit status is retained, but its full original stdout is not claimed as separately preserved. A transcript excerpt is not substituted for a complete successful gate log.

The initial orchestration session was later reaped with outer exit 1. Its last completed command, clippy-host-0-lib, had exit 0 and is separately retained; the orchestration exit is an intentional interruption, not a candidate gate failure.
