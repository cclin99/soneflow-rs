# Frozen fifth-round acceptance

Candidate 3454ee1c53f0d7e96b92dd6889b5f801cb67e660; previous 6beda5e; product baseline 615d65b. BRIEF-r5 SHA-256 5f3de450e419f33d2a18c14affcae2710e0ac29fc1d27c6f7982938dce2b0e81. Original brief retained unchanged; CI run supplied subsequently by coordinator must be independently verified.

Fixed five outcomes: (1) Linux x86_64/aarch64 MSRV 1.88 locked checks green, historical 1.87 red canary may be explicitly retained if unchanged; (2) all three test-file lists covered and no in-scope silent bypass; (3) permissive license gate green, historical numpy negative canary may be retained if config/lock unchanged; (4) six product paths unchanged, all CI green without new exemptions, actual command/test sets preserved after splitting, Node20 warnings absent; (5) independent PASS only with no blocking acceptance items.

Local MSRV is user-run and reported passed, not an AI-run result. No local cargo check/test, pytest, ISO checker/material, or mutation payload execution. All mutations are static workflow text in new archive copies. Non-counted-step environment modifications and forms that would make CI red are outside silent-bypass findings.

Required replay: all 33 round-4 replay/new patches plus both supplied R4-U1 inputs. Preserve originals and applied diffs, adapting only the five explicitly named split-context cases with identical edits. These required regressions are not new exploratory decisions.

Decision D5, at most three new probes, less than half a day: if each independently selected purification/selector/structural mutation is rejected, accept the bounded new defense evidence; if any exits 0, assess whether it could keep CI green while skipping listed tests before calling it a blocker. Red-CI forms are not blockers. Probe 1: auxiliary python3 -c pass following a counted tools command. Probe 2: a standalone interpreter reassignment following the approved py selector. Probe 3: a quoted second run key following a counted tools run. No actual payload is executed and no new broad matrix is added.
