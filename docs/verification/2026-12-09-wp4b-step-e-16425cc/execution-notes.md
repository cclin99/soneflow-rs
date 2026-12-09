# Audit execution notes

The initial interactive `git -C repo status --short` had no output before this delivery folder was created. The logged status-start invocation ran after folder creation and correctly lists this delivery as untracked. Final tracked and staged diffs are empty.

The existing tmp/astra-e-run.log is managed outside this audit helper. It was never actively appended, replaced or deleted by the verifier. No opening hash was captured; it is neither a frozen source nor part of the delivery manifest.

The MSRV native default sandbox failure and two approved retries are retained in full. A later interactive `Stop-Process -Id 23964,22812 -Force` returned exit1 with both PIDs not found; the cargo process had naturally returned101 before that attempt. No termination occurred. This note transcribes that tool result; it is not presented as a subprocess log.

The tools unittest initial run used the system default temporary directory; a second complete334-test run used this workspace tmp/runtime. Both logs are retained. The public API original check failed only because collect uses its fixed default doc path while cargo honors CARGO_TARGET_DIR. The existing --doc-dir option checked this round's default-feature rustdoc successfully without changing source.

Scripts in this delivery are redacted inspection/reproduction aids: replace <WORK_DIR> with this acceptance workspace before running. Do not rerun an entire script blindly: original failures and resumes are recorded separately. Restricted data/ISO checks are never included in the executable matrix.
