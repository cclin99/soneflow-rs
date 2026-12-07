# R4-V5 sentence-by-sentence review at 6beda5e

Scope: complete gate docstring, the stage's changed CONTRIBUTING paragraph, and Unreleased / Tools. Other product/ISO prose is not revalidated. Source excerpts include exact candidate line numbers. “Supported” is the checked behavior, not a universal proof against every possible syntax. The preliminary R4-B1 assertion is withdrawn; execution-guarantee claims are UNRESOLVED under R4-U1, not disproved by the collected mutation. See retraction.md.

| Sentence / claim | Verdict and evidence |
|---|---|
| Docstring 2, 4-7: check handwritten lists; required features require explicit lists; absent files/list disagreement fail | Supported by parser/check, baseline and 30 replay cases. |
| Docstring 9-10: --check exits 1 on violation / 2 on unsupported input; no flag prints lists | Supported by main(), observed exits 0/1/2; command examples are not extra executed commands. |
| R1 14-15: Rust top-level files in CI or local-only, not both | Supported, filename-only check and missing-file replay. |
| R2 16-19: internals required-feature partition | Supported by manifest logic and replay. |
| R3 20-22: test run/collect equality; validator/example excluded from comparison | Supported by COLLECTED_STEPS and parse_test_job/check. This is a set comparison, not execution proof. |
| R4 23-25: both coverage sets match the four test lists | Supported by parse_coverage/check, baseline and replay. |
| R5 26: local-only names exist and are not in CI | Supported, existence checks only; restricted files not opened. |
| R6 27-28: every tools test is in merged unittest commands | Supported as filename coverage; the third probe does not establish its CI execution effect (R4-U1). |
| R7 29-30: Python binding test list or local-only | Supported by filename rules and missing-file replay. |
| 32: duplicate file names fail | Supported by duplicates() and duplicate replays. |
| 34-36: every other form fails, and a test cannot count as run without running | UNRESOLVED: mixed Cargo form exits 0, but the repository-root demonstration does not establish package-root CI behavior (R4-U1). |
| 36-38: counted command forms and program at start | Supported for identified commands; first-token-only acceptance of other Cargo commands is observed; an in-scope silent omission is not established (R4-U1). |
| 41-44: top and counted-step key allowlists | Supported for reviewed canonical forms. No broad new YAML campaign. |
| 45-51: each job key fixed form; needs checked jobs; env/defaults/strategy blocks | R3-B1 root addressed by fullmatch plus depth rules; old flow/defaults/env cases and new duplicate malicious defaults rejected. It does not assert duplicate-key uniqueness; invalid Actions YAML is not a demonstrated silent bypass. |
| 52-55: every counted-step line Cargo/Python or known interpreter assignment | Supported lexically; “Cargo” includes uncounted commands with unchecked arguments, hence not a safety guarantee. |
| 55-59: operators/substitutions/inline comments forbidden; literal whole-line comments skipped | Supported by shell_problem and literal parsing. C1 fixed. |
| 59-61: folded block paragraph/indentation and noncontinuing plain value | Supported by step_commands and regression cases; folded # text is not silently discarded. |
| 62-67: counted cargo argument/harness allowlists | Supported for counted cargo test/llvm-cov calls; old --no-run rejected. Uncounted Cargo in a counted step never reaches this whitelist; its practical consequence remains unresolved (R4-U1). |
| 68-69: unittest / pytest option sets | Supported by MODULE_RULES, existing tests and pytest --co replay. |
| 71-75: uncounted steps may change environment; no defense against deliberately changed environment | Accurate stated exclusion for separate uncounted steps. Whether its execution guarantee holds for the mixed-command case remains unresolved; no confirmed counterexample is established. |
| 77-78: stdlib text parsing and tools job no YAML parser | Supported by imports and workflow; local yaml availability also fails, but is a separate environment. |
| CONTRIBUTING 68-71: new Rust/tools/binding tests must be added to ci.yml and checked | Supported as contributor instruction and filename gate; baseline and missing-file mutations. |
| CONTRIBUTING 71-75: tools always CI; Rust/binding local-only with reason | Supported by the two local-only dictionaries and absence of tools whitelist. |
| CONTRIBUTING 75-80: only executing commands count; plain syntax/known args/job forms; anything else fails | UNRESOLVED as universal execution guarantee (R4-U1); job-form and directly counted cargo-argument fixes work for their covered entry points. |
| CHANGELOG Tools 19-21: MSRV 1.88 both Linux architectures/all targets/internals | Supported by run 47666744080 and four Finished lines. |
| CHANGELOG Tools 22-24 sentence 1: new files in commands that run them, lists agree | List agreement supported; execution guarantee remains unresolved under R4-U1. |
| CHANGELOG Tools 24-26 sentence 2: Rust/binding local-only reason, tools no local-only | Supported by gate source. |
| CHANGELOG Tools 27-28: permissive license allowlist via cargo deny | Supported by unchanged deny.toml, current deny success and reused BSD-2-Clause canary. |
| CHANGELOG Tools 29-30: download-artifact v7 Node.js 24 | Supported by current resolved action SHA and explicitly reused immutable action metadata. |

C1: RESOLVED, distinction between literal whole-line comments and folded/inline comments is now explicit. C2: RESOLVED, inline env with PYTHONOPTIMIZE now exits 2 in replay. C3: RECORD CORRECTED: prior brief's mutation count typo; authoritative round-3 inventory is 24 replay cases plus 6 new = 30, all replayed this round. No product fix needed for C3.
