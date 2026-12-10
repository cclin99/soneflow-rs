# Verifier procedure corrections

The first audit helper created two delivery log files before checking git status. Status correctly showed only those two new evidence files. The verifier moved that exact evidence directory into tmp, confirmed the tracked candidate was unchanged, and reran P3 with all logs outside repo. The successful preflight status is commands/002-status.log. No candidate file was repaired.

The checkout parser initially assumed the Unix git executable spelling and did not match the quoted Windows git.exe command. It was corrected to recognize the command suffix and then independently validated all 19 checkout SHAs. This was a parser failure, not a mismatched checkout.

The coverage parser initially assumed every entry belonged to soneflow/src; soneflow-ffi entries required stripping the common CI root instead. The displayed coverage unit was corrected to percent before final evidence generation. Both final 86-name alignment and coverage thresholds were checked after correction.

The maclist clone first exited 128 with CreateFileMapping Win32 error 5. The same local clone was approved for sandbox-external execution and exited 0 (040b). Fetch and all provenance checks then succeeded; environment blockers: zero.

No acceptance threshold, source content, inputs or brief was altered for these corrections. Mutation warnings (scalar: signal_slice,row; AVX2: signal_slice,out,n) follow from replacing the replay call with Ok(fresh); the mutation binaries compiled and then failed the required assertion. No cargo-fix suggestion was executed.
