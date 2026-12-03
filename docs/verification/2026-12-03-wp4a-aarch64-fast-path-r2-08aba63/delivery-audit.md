# Delivery audit / 交付審查

Finalization applies `python repo/tools/redact_paths.py <delivery>` followed by `python repo/tools/redact_paths.py --check --strict <delivery>`; both exit0, final strict output `clean`. Skipped list: empty (0); warnings: none. Exact command records/tails are in commands/delivery-redact.json and delivery-redact-strict.json. A final check including MANIFEST also exits0; see commands/final-integrity.json.

所有交付檔逐一以UTF-8解碼檢查，無非UTF-8檔、二進位、ZIP、排除目錄或NUL內容；因此無skipped檔需要另行判讀。除了工具檢查，也檢查未知磁碟/使用者/UNC路徑格式。去識別化前後逐檔diff驗證只含redact_text的路徑替換，沒有變更數值、命令參數或判定；結果清單見 commands/redaction-diff.json。All files were individually checked as UTF-8 text, with no binary, ZIP, excluded directory or NUL content. No skipped format remains. Every changed file was checked against the redactor's exact transformation; only path substitutions are accepted. Unknown drive/profile/UNC forms were additionally scanned.

Content review covers reports, source-review, codegen, performance and command records. Delivery contains independently derived evidence and permitted brief CI excerpts; no input artifacts, official materials, complete disassemblies, binaries or archives are included. The user-only ISO material check was not run and remains pending; this audit does not replace it.

MANIFEST.sha256 is generated after redaction, covers every delivered file except itself, and is then re-read to verify exact filename coverage and every SHA-256. The check result records the count and exclusions. The external delivery/SUMMARY.md is verified separately for the verdict, SHA, four upper bounds, T and folder name; its hash is recorded in final-integrity.json. Original raw-input/rlib/exe hashes identify the original sources, while masked-section hashes and post-redaction delivery hashes retain their distinct meanings.

Product repo git status is empty. The previous delivery and inputs were read only. .gitattributes contains exactly `* -text` (one line). No product fixes, CI, mutations or performance reruns occurred.

Additional path scan initially flagged the canonical Windows System32 tar executable in extract-base/new/prev.json. These three are public OS tool locations, contain no username or workstation identifier, and were individually approved as safe; no unknown identifying path remains. The initial finalization exit1 is retained in commands/finalization-initial.json.
