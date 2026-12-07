# Finalization recovery
Initial finalization exited 1: the first redaction write pass succeeded, but its own newly written log and the in-memory command ledger reintroduced absolute paths, so the first --check --strict correctly returned 1 (156 paths: 147 in commands.json and 9 in redaction-pass.txt). No skipped/binary files were involved. Both failed-pass logs are retained as attempt1 files.

The evidence writer was corrected to normalize paths when persisting redaction output and command records, then the full prescribed write/check passes were rerun. This changes only the new evidence tooling/delivery, not candidate code or previous deliveries. Final passes and SHA manifest reflect the recovered final bytes. All commands, including the failed check, remain in commands.json. No verification failure is silently erased.

Second finalization also exited 1: string replacement after JSON serialization did not normalize doubled backslashes in the old argv records. Corrected normalization to operate on each argv/cwd string before serialization. Attempt2 logs retained.
