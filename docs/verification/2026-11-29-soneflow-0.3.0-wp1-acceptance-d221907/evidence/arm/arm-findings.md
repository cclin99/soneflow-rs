# Independent ARM product review / ARM 產品獨立檢查

Snapshot: `d2219079c5167a3c8801c814280e2ce121446cd6`; baseline `1d0cd5b`.

F1 PASS (local cross compilation): both default and internals `cargo clippy --target aarch64-unknown-linux-gnu --all-targets -- -D warnings`, and FFI `cargo check --target aarch64-unknown-linux-gnu --all-targets`, exit 0. See the three f1 logs. The product diff adds architecture cfg gates and narrows pre-existing `expect(clippy::undocumented_unsafe_blocks)` to x86; it does not add dead-code suppression to hide ARM build errors. A pre-existing `allow(dead_code)` on integration-test common helpers is not an ARM product workaround.

F2 PASS (actual release rlib disassembly, not emit=asm): `process_with +0x8c` reads FPCR and `+0x90` tests `0xc00000`; public `loudness_zwtv +0x40` calls this function. `loudness_zwst +0x84/+0x88` performs the same read/test. `push_with_quality +0xb4/+0xc8` and `flush_with_quality +0x38/+0x4c` read/test FPCR. The mask is exactly bits 22–23, equivalent to source `((read_fpcr() >> 22) & 3)`. These are runtime instructions, not constants. Invalid-input/usage checks may return before the environment read, as the source contract requires.

F3 PASS (release rlib control-flow inspection): no floating-point arithmetic is scheduled after restoring FPCR/FPSR in any guard-bearing function. The guarded wrappers call outlined computation; `flush_impl` has integer validation, integer vector bit operations, stores, and calls to `FrameEmitter::fault/finish`; all such calls precede restore. Vector registers used for integer OR and zero stores are not FP arithmetic and are not evidence of a handwritten NEON kernel. See complete relevant functions in `f3-disassembly-excerpts.txt` and the route table below.

| Actual compiled function | Save / set FZ | Normal completion | Early completion / cleanup |
|---|---|---|---|
| `push_impl<NoPushHooks>` | FPCR `0x10` to x20; FPSR `0x18` to x19; OR `0x1000000` at `0x14`, write `0x1c` | checked computation call `0x54`; restores `0x5c/0x60`; ret `0x70` | empty chunk: restores `0x74/0x7c`, ret `0x8c`; unwind: restores `0x90/0x94`, `_Unwind_Resume 0x98` |
| public `push` (guard inlined) | `0x7c/0x84`, OR `0x80`, write `0x88` | call checked computation `0xb4`; restores `0xbc/0xc0`; ret `0xd0` | empty: restores `0xd4/0xdc`, ret `0xec`; unwind `0x14c/0x150`, resume `0x154`; after-flush/timeline/capacity panics occur before `0x7c`, without FPCR/FPSR writes |
| `flush_impl` | FPCR `0x20` to x27; FPSR `0x28` to x9 (saved to stack `0x6c`); OR `0x24`, write `0x2c` | finish call `0x1b4`; reset/no-reset branches join `0x3c8`; restores `0x3c8/0x3d0`; ret `0x3f0` | already flushed: restores `0x38/0x40`, jumps to `0x3d4` epilogue; unwind restores `0x3fc/0x404`, resume `0x408` |
| `push_with_quality` | calls guarded push_impl at `0x118` after checks | result and integer stores after guarded call only | early returns at `0x14,0x7c,0x90,0xac,0xe8,0x104` have no FP control writes; include after-flush, timeline, output/quality capacity and environment rejection |
| `flush_with_quality` | calls guarded flush_impl at `0xc0` after checks | result and integer stores only | early returns `0x28,0x6c,0x7c,0x90,0xac` have no FP control writes |
| public `flush` | tail-jumps to guarded flush_impl at `0x34` | uses flush_impl completion | capacity/timeline panic calls `0x4c/0x78` before any FP control writes |

The unchanged-environment argument for rejected calls is that no environment mutation occurred; there is no requirement to write registers back on such a path. Unwinding cleanup after a guard was created also restores both registers. The conclusion is for this compiled snapshot/toolchain (local rustc 1.99.1, LLVM 23.1.1; CI uses a newer compiler); it is not a claim that future compiler versions must retain this ordering. No ARM executable was run locally.

F4 static scope PASS: `numeric_guard.rs:130` still returns None on every non-x86 target; ARM push disassembly directly calls `push_checked_range_on_kernel`. Batch qualification also uses that unchanged None-returning helper. No new NEON source/intrinsics. Workspace manifests, lockfile, all three crate manifests and `tools/arch_rules.toml` have empty diff. README changes are confined to the architecture limitation paragraph; measured-number sections are unchanged. Architecture/fnmetrics command results are supplied by the local-regression verifier.

F5 PASS (source-to-test mapping plus live CI run 46254458749): every WP1 clause has a matching test executed successfully on both ARM runners. `f5-ci-lines.txt` preserves live log line numbers, job names, step and timestamp. This is execution evidence from CI, not a local ARM run and not the author's supplied summary.

| WP1 clause | Test and source | Linux ARM / macOS live log lines |
|---|---|---|
| Batch rejection for RMode 1,2,3; RN success | `fp_environment.rs:138 batch_calls_reject_every_directed_rounding_mode` loops all 3 and tests ZWTV, ZWST, processor | 5155 / 2698 |
| Quality push/flush rejection, creation=false/true, sticky creation and restored RN call success | `fp_environment.rs:175 quality_stream_calls_name_the_wrong_environment` | 5154 / 2697 |
| Ordinary push and flush still compute | `fp_environment.rs:227 plain_push_and_flush_compute_in_every_rounding_mode` loops modes 0–3 and both creation cases; asserts frame count, finite and positive outputs | 5157 / 2700 |
| FPCR/FPSR restoration, FZ 0/1 × status 0/0x9f | `fp_environment.rs:262 push_and_flush_restore_fpcr_and_fpsr`, asserts entry was set and both exits exactly equal it | 5156 / 2696 |
| FZ=1 while guard lives | `stream/denormal.rs:124 guard_sets_fz_and_restores_fpcr_and_fpsr`, reads FZ and checks subnormal result inside guard | 4964 / 2507 |
| main_loudness rounding order | `main_loudness_rounding.rs:164 toward_zero_first_then_round_to_nearest_match_run_time_values`, RZ first then RN, runtime reference, requires outputs differ | 5292 / 2834 |
| Environment set in executing thread | All mapped tests write registers synchronously inside their own test function before calling product code; none relies on spawned-thread inheritance | same executed tests |
| C ABI corresponding rejection/payload/sticky creation contract | `quality_v1::environment_aarch64::environment_errors_preserve_payloads_and_creation_is_sticky` | 9404 / 3773 |

The four-combination restoration integration test calls ordinary push/flush. Quality variants share the same guarded compiled functions, independently inspected in F3. The FZ-inside-call clause has only unit-test protection, as already accepted by the user. WP4a qualification, traps/DN/AH/FIZ/NEP and per-worker environment qualification are excluded, not silently passed.

X3 PASS: both snapshots were expanded for x86_64 Windows, release library, using the same compiler/dependency lockfile and cargo-expand. All three crate expansions are byte-for-byte identical, without deleting comments, doc attributes, cfg attributes, lint attributes, whitespace or any tokens. `x3-comparison.json` records byte lengths and SHA-256; `expand-base-final-*` and `expand-tested-*` logs record successful compilation. The baseline is an isolated `git archive 1d0cd5b` export (three crates plus root Cargo.toml/Cargo.lock); local clone failed on Git sh CreateFileMapping and the archive fallback avoided that host issue. Early failed/no-workspace attempts are retained but not used as acceptance evidence.

An additional soneflow `--features internals` release expansion also matches byte for byte (both exit 0); see the fourth row of `x3-comparison.json`. The relocated `impl PushHooks for HookCursor` was explicitly `#[cfg(test)]` in the baseline and is inside the `#[cfg(test)]` stream_hooks module in the tested version. It cannot enter either library product expansion.

X4 PASS by the explicit X3 exemption: **產品碼相同，未量測 / Product code is identical; performance was not measured.** This is not a new benchmark result or a claim about ARM performance.

中文摘要：F1 交叉編譯通過；F2 確認執行期讀取 FPCR 第22–23位；F3 所有已進入防護的正常、空輸入、重複 flush 與 unwind 路徑都還原 FPCR/FPSR，使用錯誤在防護前返回而未變更環境，未見還原後的浮點算術；F4 靜態範圍符合；F5 每項WP1契約均有兩ARM原始成功紀錄。X3 三crate展開結果完全相同；X4依約免量。
