Accessed 2026-12-06 through web open/find (success; browser API has no process exit code).

- https://doc.rust-lang.org/cargo/commands/cargo-test.html#test-options : `--no-run` compiles tests without executing them. This supports R3-B2; no local cargo test was run.
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_iddefaultsrun : job defaults apply to its run steps unless overridden.
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#custom-shell : a custom shell template selects the first command word and substitutes the temporary script pathname at `{0}`. Thus `echo {0}` prints that name instead of running the script. This is semantic inference from documented runner behavior plus the successful YAML parse, not a newly dispatched CI run.

A local inert echo demonstration could not start: Git for Windows echo returned 256 with CreateFileMapping/Win32 error 5. Two `cargo help test` attempts returned 0 but their pager crashed with the same environment error; these are unusable help evidence and not accepted as successful documentation retrieval. No cargo test/check command was invoked.
