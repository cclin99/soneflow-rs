# Delivery audit

- Input seven prefixes and fixed HEAD matched before execution. Original input/source hashes retain their original meaning; delivery manifest hashes apply only to final redacted artifacts.
- Preserved all R1 files and ASTRA-DONE.md; full initial/final comparison in initial-hashes.json and final-preservation.json. Tracked repo unchanged; only the R1 and R2 evidence directories are untracked.
- HEAD, baseline, counter mutation and scalar-backend mutation use distinct target-r2-* directories. Each mutation ran exactly once. HEAD clippy and hash jobs shared only the same HEAD target: Cargo lock waits appeared and were retained as metadata evidence, with no cross-snapshot reuse.
- Hash normalization v1 retained the lock-wait mismatch. v2 additionally omits only the exact Cargo build-directory lock-wait line. All program output and values remain compared literally. Both v1 and v2 are retained.
- Every delivered file was decoded as UTF-8; no binary, ZIP, UTF-16 or unsupported formats. No ISO/data-derived evidence was generated. Source excerpts are limited to the test/implementation code authorized by the brief.
- Ran redact_paths.py against this round's folder and external receipt, then --check --strict. Inspect redaction logs for exact replacement/skip counts; no skipped files or warnings permitted. Final manual pattern scan checks drive-root/profile/UNC candidates in all delivery files; reviewed artifact diffs and command/source paths.
- Only integrity-manifest.json is excluded from its own manifest. Every other file in the new delivery directory plus external ASTRA-DONE-r2.md is included with size_bytes and sha256. Paths are relative to the audit workspace root. The manifest is generated after redaction and the receipt, and is not its own integrity witness.
- Completion status: READY-FOR-RECEIPT. Acceptance status: FAIL (B2-1). No waiver, product repair or scope expansion.
