# Outer tool/PowerShell invocation ledger

All subprocess command/argv/exit details are in commands.json. Python script internal reads/writes are operations in that script, not unrecorded subprocesses. These outer invocations supplement that ledger (compound commands were read-only inspections except writes explicitly named below):

| Invocation | Exit |
|---|---:|
| Full BRIEF read | 0 |
| efficient-file-reading skill read | 0 |
| Nested AGENTS checks; directory names/input inventory; initial status/HEAD | 0 |
| Candidate diff/log and round 3 file inventory | 0 |
| Parser + round 3 report + CHANGELOG locations + redactor read | 0 |
| Parser targeted lines, CHANGELOG, empty-file diff, supplied jobs JSON and old replay helper read | 0 |
| apply_patch audit harness creation | 0 |
| Python tmp/r4_audit.py (subprocesses separately recorded) | 0 |
| CI command-location and reused evidence reads | 0 |
| Unit/deny tails, unit-test file header, tools workflow slice | 0 |
| Write/run tmp/r4_new.py | 0 |
| New diff, Ran 0 output, unavailable YAML traceback read | 0 |
| Write/run tmp/r4_ci.py first attempt; attempted missing annotation output read | 1 |
| Raw annotations, manifest metadata, selected tools host/Python log reads | 0 |
| Correct annotation fragment parser and rerun tmp/r4_ci.py; metadata grep | 0 |
| Write/run tmp/r4_ci_finish.py | 0 |
| Write/run tmp/r4_reports.py | 0 |
| Source reference checks, CONTRIBUTING, prerequisite/action/deny excerpts | 0 |
| CI job metadata for baseline cargo test --lib; log search with no matches | 0 |
| This finalization script invocation | See finalization-console.txt and delivery-audit.json |

The first annotation parser failed before producing its annotation output (exit 1, JSONDecodeError): source is labeled JSON fragments, not one JSON document. Recovery was inspection-script-only; no candidate source repair. The YAML availability subprocess failed (exit 1, ModuleNotFoundError), separately in commands.json. No setup/install performed.

Official Cargo configuration webpage calls (open/find) succeeded as web retrievals; process exit codes do not apply. Findings cited in semantic-sources.md. Exploratory alias documentation was read but no alias mutation/command was executed. No hidden extra probe matrix.

Finalization additions: initial finalization exited 1; first recovery exited 1; second recovery exited 0. Details in finalization-recovery.md and attempt logs. Read-only probe provenance and official Cargo working-directory review completed (shell exit 0; web retrieval success). Documentation correction script exited 0. No revised mutation was written/executed. This documentation-only closeout invocation exit is reported in delivery-audit.json and tool output.
