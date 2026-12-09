# Delivery audit / 交付檢查

The final delivery is accepted only after the redaction command, strict folder check and strict entire-docs check each return 0. Their captured results are `logs/delivery-redact.txt`, `logs/delivery-redact-check.txt` and `logs/docs-redact-final.txt`; the command ledger preserves the numeric codes. / 交付須以這三份日誌的實際 exit 0 為準。

Before redaction, `docs-redact-before` returned 1 and found 144 identifying paths, **all within this newly created acceptance folder**. These were the verifier's raw command/output paths, not changes to protected historical docs. This is retained as preparation evidence; it is superseded for delivery readiness by the final checks. The final redaction operates only on this new folder. No historical report or tested source was rewritten.

The English/Chinese reports, static review, command table, complete gate logs, input/source hash meanings, numerical/list/diagnostic comparisons, metric data, mutation diff and helper-script evidence were reviewed. All delivery files are UTF-8 text; there are no archives, images, binaries or unsupported formats to conceal unchecked content. `format-path-audit.json` records the supplemental UTF-8, NUL and literal drive-path inspection; final strict redaction must report no skipped files. A literal path-pattern scan supplements the tool's known-prefix rules. No ISO source, workbook sequence or material-derived data is included.

`SHA256SUMS.json` enumerates every file in this folder except itself, using the final redacted bytes. Its own digest is anchored in the external `delivery/ASTRA-DONE.md`. It is verified after creation; any change to this folder requires refreshing the manifest. `input-hashes.json`, `source-hashes.json` and `preservation-check.json` retain the meaning of the original supplied/tested files, not hashes of redacted copies. The external completion note is outside this folder manifest's scope. No git blob/commit equality is claimed because no commit is authorized.

## Warning, skipped and ignored classification / 警告及略過分類

| Item | Actual observation and disposition |
|---|---|
| Integration ignored 1 | `py_contract_dump::dump_py_bitwise_contract_hashes`: existing manual constant-freezing helper. Listed but not executed. No new frozen value generated. |
| Integration ignored 2 | `stream_contract::silence_throughput_within_20pct_of_sine`: existing ignored throughput check. Not executed; no performance claim. |
| Windows filter-bank hashes | `simd_parity` prints six hashes and their differences from Linux values, followed by `not Linux: hashes printed only, not asserted`. This is the unchanged platform rule; it is not Linux cross-architecture equality evidence. Loudness/sharpness `hash_gate` assertions did execute and match the fresh baseline. |
| Architecture gate | `crap: SKIPPED (--skip-crap)` is explicitly requested by V2. Cycles, layers, unruled, unsupported, size and forbid checks pass. Coverage/CRAP is not claimed. |
| Mutation warning | Exactly one unused `record_simd_fast_block` function warning plus Cargo's generated-warning summary; deliberately disconnecting the only writer causes it, and the brief explicitly allows it. The unmutated candidate's x86/ARM Clippy checks have no source warning. |
| Riscv warning | Cargo prints `build failed, waiting for other jobs to finish...` after the preregistered errors. This is a build-coordination notice, not an added source diagnostic. All 14 actual diagnostics match the baseline per feature. |
| MSRV | Seven normal-sandbox attempts returned 101 because rustc could not start (`os error 5`): five soneflow and two FFI. All eight required configurations have separate successful approved-elevation evidence. See execution-notes for chronology. |
| Tool unittest | 334 tests, `OK`, exit 0. Printed temporary list paths and fixture outputs are expected test output, then redacted. |
| CI list inventory | The checker reports 12 default/8 internals test targets, six local-only Rust, 12 tool test modules, four Python CI/one local-only Python files, and the separate annexb_validator CI entry. This validates inventory only; it does not run those listed programs. The forbidden validator was neither executed nor listed as a test binary. |
| Source diff word “skipped” | One match is a pre-existing comment about per-frame checks in `source-diff.txt`; it is not a tool skip. |
| Long-running doctests | Default doctests emitted over-60-second notices; both configurations eventually returned 0 with 29 passing tests each. No timeout was treated as a pass. |
| ISO/material checks | Excluded by the brief and assigned to the user with exact commands in both reports and ASTRA-DONE. No ISO checker or data-reading program was invoked. |

`warning-skip-index.json` provides the exact relevant log lines. Some fixtures/summary lines are matched because the extraction is deliberately broad; the table above states their actual meaning. / 上表逐項區分真正略過、既有 ignored、平台規則、突變警告、環境失敗與工具測試輸出；都沒有冒充通過的驗證。
