# Source review / 來源審查

Frozen git blobs were read with `git show`, not CRLF worktree bytes. The bounded `git diff --stat 6d80036 08aba63 -- <seven expected files>` gives 7 files / 22 insertions / 11 deletions. Separate path-limited diff across protected paths is empty. For four product files, compare line counts, inspect each unequal pair for a leading `//`, and compare the remaining non-comment lines exactly. `checks.json` retains every changed pair and line number. env_tests is compared using SequenceMatcher opcodes: insertion only, 3 documentation lines and 8 assertion lines. Extract and compare T3 unchanged. Compare all README lines except39 and the complete frozen Rust/Python hash files.

R1 manually traces the signal, backend, environment and counters through run_stream_in, T4, FpEnv constants and fast::push_block; the report distinguishes fast-controller entry from successful swaps/no replay. No numerical reference is obtained from prohibited data. CI excerpts retain original input filename/line numbers and selected relevant lines, never data-dependent test outputs.

Stat/review outcome: R1 and R2 established. See both reports for detailed boundaries and parking.
