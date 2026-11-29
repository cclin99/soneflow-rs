# 交付品質檢查 / Delivery QA

- Frozen source: d2219079c5167a3c8801c814280e2ce121446cd6. Final `git status --porcelain` and `git diff --exit-code` are empty; both exit 0. Clone has no remotes.
- Repository tool `redact_paths.py <delivery>` followed by `redact_paths.py --check --strict <delivery>` completed. Strict check: clean; no skipped files, no warnings. Final verification is repeated after manifest creation.
- Every delivery file was additionally decoded as UTF-8 and inspected for binary NUL bytes. No binary, wheel, ZIP, tar or other archive is included. All JSON/JSONL evidence parses after redaction.
- Additional manual-rule inspection covered CI runner workspace/home/toolcache paths and Windows SID strings that the repository tool does not recognize. These were replaced with <CI_REPO>, <CI_HOME>, <CI_TOOLCACHE>, <CI_TEMP>, <USER_SID> as applicable. System compiler installation paths do not identify a user and were reviewed separately.
- Relative evidence links in both reports resolve. Delivery review includes reports, user-only commands, execution logs, failed fallbacks, analysis tables and original-input digest labels. Source diff excerpts are this project's code only; no ISO material or data-derived result is included.
- Original-input/rlib/baseline hashes retain their original provenance meaning. SHA256SUMS.txt is generated only after final text redaction and describes delivered bytes; it excludes itself. No claim is made that a redacted log is byte-identical to the downloaded original.
- Command logs use redacted path placeholders. They document executed commands, not an authorization or instruction to run excluded material checks. Scripts retained as evidence may require replacing placeholders before reproduction.
- No commit, push, CI trigger, merge, tag, local mutation execution, material-checker execution, or ARM performance benchmark occurred. The original repository was read only at the explicitly authorized design/brief paths.

All checks apply to this delivery; they do not substitute for the user-only ISO material checker. That check remains pending.
