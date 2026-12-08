# Delivery-finalization audit

The first `python tmp/redact_delivery.py` exited 0 after detecting 45 broad-regex candidates and intentionally withholding the manifest. Manual inspection classified all 45 as escaped relative JSON paths, escaped source-string newlines after a colon, or regex literals; none was an identifying absolute path. The initial project-redactor output is preserved in logs/redact-initial-evidence.txt (65 files changed). The exact-output comparison completed before the manual-review stop.

The next finalizer invocation exited 1 because its repeat-run comparison included its own regenerated redact-evidence log. This was an evidence-tool self-comparison error, not a product check. The finalizer was corrected to exclude that one regenerated log from comparison; the subsequent invocation exited 0 and generated a verified manifest. No tested source was edited.

Read-only PowerShell/Python inspections of these candidates, the finalizer, and bilingual reports/receipt exited 0. The final invocation below includes this audit in the final manifest. Finalizer scripts are retained in scripts/; all product command exits and replacements remain in commands.jsonl.

A repeat finalizer invocation exited 1 because the broad UNC heuristic also matched its newly generated JSON audit paths and final check command. Those are the same manually reviewed escaped-relative-path class. The classification was extended to those generated JSON records; strict project checks remain enforced.
