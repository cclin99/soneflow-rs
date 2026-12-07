# Bootstrap commands
All outer PowerShell/tool invocations before this harness exited 0.
1. Get-Content BRIEF-r4.md -Raw: full brief read.
2. Get-Content efficient-file-reading/SKILL.md -Raw: skill read.
3. Test nested AGENTS.md paths tools, docs, docs/verification: none present; list verification directory names only and inputs/ci names; git status --porcelain; git rev-parse HEAD.
4. git diff 9ba105e 6beda5e -- tools CONTRIBUTING.md; git log -1 --format=fuller; list only round 3 files.
5. Read ci_test_lists.py, round 3 report, CHANGELOG Tools locations and redact_paths.py first 100 lines (tool output truncated; relevant parser sections reread in next command).
6. Read ci_test_lists.py lines 394-603, CHANGELOG first 46 lines, round 3 empty-file metadata and replay harness; supplied jobs JSON was one physical line and output truncated, therefore parsed structurally later.
7. apply_patch created this audit harness outside repo tracked content.
Parent preflight: BRIEF read; memory search with no relevant reliance; AGENTS at D:/, workspace and repo absent. Parent reported exits 0.
