# Delivery audit / 交付稽核

完成日期2026-12-03 Asia/Taipei。交付結果 FAIL，V1/V2 FAIL，V3/V4 PASS，U pending。來源產品快照在最後 git status 檢查為 clean；未提交或推送。

Required redaction pass: `python repo/tools/redact_paths.py delivery/2026-12-03-wp4a-aarch64-fast-path-6d80036`, exit0,112 files changed. Required check: same command with `--check --strict`, exit0,`clean`. Skipped files: none; warnings: none. Exact records/tails are commands/delivery-redact*.json/.log. Final strict check is recorded separately after this audit was added.

人工覆核／manual review: every delivered file decodes as UTF-8 (BOM accepted); no NUL or undecodable/binary file. Formats include .json/.log/.py/.md/.diff/.txt/.csv and suffixless .gitattributes, all covered by the directory-based redactor. All JSON parses after redaction. No skipped format needs an exception. No ZIP or binary was delivered. A supplementary scan found no workstation username, drive-root acceptance path or non-runner home profile. Remaining C:/Windows/System32/tar.exe references are generic OS tool paths; public GitHub URLs and hosted runner paths are not private workstation identifiers. Regex matches inside JSON escaped newlines were manually decoded and proved false positives.

Reviewed changes: representative audit script ROOT became<WORK_DIR>; command argv/cwd/build paths became placeholders; source-review paths and command index were inspected. Reports, commands, logs and tables have no remaining private path. There is no staged repository diff because delivery is outside the clone; bounded source diffs and before/after redaction inspection serve this delivery review. Archived scripts require ROOT/OUT substitution before reuse. No actual source or numerical data was changed by the redactor.

All240 delivered x86 estimates are byte-identical to their original Criterion new/estimates.json files, checked after redaction. Both reports contain byte-identical common numeric/evidence appendices, and their narrative conclusions/limits were reviewed in parallel. Original input/tar/rlib/executable hashes describe originals; they do not claim redacted text copies have original bytes. MANIFEST.sha256 covers every delivered file except itself and is generated after redaction; .gitattributes is exactly `* -text` to prevent line-ending changes on import. Final verification compares the complete file set and all SHA-256 values, not only manifest existence.

No ISO material checker was run. U commands are instructions for the user only. This audit is a path/format/integrity check, not a claim of ISO conformity.
