# Delivery QA / 交付檢查

- Completed 2026-11-29 (Asia/Taipei). New independent evidence is limited to the four requested checks. Every acceptance command has argv, stdout, stderr and exit code in commands.json/evidence. Exploratory reads and report-writing helpers are not acceptance gates.
- Source worktree before/after: empty git porcelain output, exit 0. Previous delivery is only read as inherited evidence and was not overwritten.
- Required redact_paths mutation pass: exit 0, 0 files changed; subsequent --check: exit 0, clean. No warnings or skipped files. A final strict check also covers this QA file and its logs.
- Separate format/path inspection: every delivered file decodes as UTF-8; zero NUL/binary/ZIP signatures, no binary/archive or non-UTF-8 files, no raw workstation drive paths, user-profile paths or runner-home prefixes. Only Markdown, JSON and plain text are delivered. Public GitHub URLs/handles remain deliberately intact.
- Reviewed complete two-line source diff and the generated bilingual reports, commands, logs, metadata summary and input-identity list. Reports retain all 19 inherited C/X/F/D2/D3 rows, explicitly marked inherited; D1 is fresh. D2 reference semantics are inherited while its tools were rerun.
- No ISO-material checker was run; it remains user-only. No material, derived official-material result, executable, wheel, ZIP or artifact was included. The statutory/material-check scope is not represented as covered by path redaction.
- SHA256SUMS.txt is generated after redaction and final text creation and covers every delivery file except itself. Input identity hashes refer to original inputs, not redacted copies. Final manifest verification is performed after writing; subsequent changes require rehashing.
