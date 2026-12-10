# Reproduction and command records

The numbered logs record argv, working directory, child-only environment, exit status and complete command output. Paths are deidentified; substitute the acceptance workspace for <WORK_DIR>. The verifier-script copies document the algorithms executed from the workspace tmp directory; to rerun them, place copies under tmp (their ROOT is the parent of that directory), and use a fresh evidence directory. They are not intended to mutate inputs or the candidate. Do not rerun mutation/finalization helpers over an existing delivery.

000 verifies the original manifest before reading other inputs. 001–009 establish P3. 010–025 are the local toolchain, lib lists, metrics and six clippy configurations. 030–032 create the archive and independently compile the original/scalar/AVX2 variants. 040–045 verify the macOS list provenance. 050–059 record source/input integrity and analysis. 060–064 record delivery redaction, strict checks, diff and integrity review.

setup-* preserve the verifier's initial evidence-only untracked status; 002 is the successful preflight after those logs were moved to tmp. 040 is the sandbox clone failure; 040b is the approved successful retry. Mutation exit 101 is the required successful negative-test outcome. No mutation was applied to repo.

Logs preserve output content except path/SID deidentification and newline normalization to UTF-8/LF. Original source/input SHA-256 values are separately identified and are not hashes of redacted copies.
