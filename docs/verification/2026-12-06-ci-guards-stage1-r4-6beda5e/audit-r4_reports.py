from pathlib import Path
import json
W=Path('<WORK_DIR>');R=W/'repo';E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e'
def write(n,t):(E/n).write_text(t,encoding='utf-8')
write('semantic-sources.md','''# Semantic evidence and boundary

Official source consulted in this round: [Cargo configuration](https://doc.rust-lang.org/cargo/reference/config.html#command-line-overrides), and [target runner](https://doc.rust-lang.org/cargo/reference/config.html#targettriplerunner) (the current section heading uses `target.<tuple>.runner`). `--config` accepts a TOML override; a target runner receives the built test executable as an appended argument. The Python `-c` program ignores that appended filename. These documented semantics support the inference; no Cargo test or mutated CI workflow was run locally/remotely.

The supplied CI log identifies tools' host as x86_64-unknown-linux-gnu, Rust 1.100.1, and Python 3.11.18 installed before the affected unittest step. The unchanged workflow already runs `cargo test --lib` successfully in its Ubuntu test job; the canary narrows package selection to soneflow, the workspace's library package. The tested baseline compiles this library; the override then executes Python instead of its compiled lib-test executable, clears one listed Python test module, returns success, and continues to the same step's unittest command. The runtime portion is an inference from baseline CI and official Cargo behavior, not an observed mutated run.

Observed independently: checker before runner exit 0; the isolated runner Python statement on the archived copy exit 0; that listed module's unittest invocation reports Ran 0 tests / OK / exit 0; the checker after clearing it still exits 0. The file was restored immediately. Full combined 296-test unittest or mutated CI was not executed.

The additional command and the counted unittest command occupy one `run: |` step. Thus the brief's exclusion for a *step containing no test command* does not apply. The specified review direction explicitly includes uncounted Cargo commands together with counted commands in the same step. This does not require changing an external environment or adding a separate preparatory step. No new probe matrix followed the finding.
''')
write('document-sentence-review.md','''# R4-V5 sentence-by-sentence review at 6beda5e

Scope: complete gate docstring, the stage's changed CONTRIBUTING paragraph, and Unreleased / Tools. Other product/ISO prose is not revalidated. Source excerpts include exact candidate line numbers. “Supported” is the checked behavior, not a universal proof against every possible syntax.

| Sentence / claim | Verdict and evidence |
|---|---|
| Docstring 2, 4-7: check handwritten lists; required features require explicit lists; absent files/list disagreement fail | Supported by parser/check, baseline and 30 replay cases. |
| Docstring 9-10: --check exits 1 on violation / 2 on unsupported input; no flag prints lists | Supported by main(), observed exits 0/1/2; command examples are not extra executed commands. |
| R1 14-15: Rust top-level files in CI or local-only, not both | Supported, filename-only check and missing-file replay. |
| R2 16-19: internals required-feature partition | Supported by manifest logic and replay. |
| R3 20-22: test run/collect equality; validator/example excluded from comparison | Supported by COLLECTED_STEPS and parse_test_job/check. This is a set comparison, not execution proof. |
| R4 23-25: both coverage sets match the four test lists | Supported by parse_coverage/check, baseline and replay. |
| R5 26: local-only names exist and are not in CI | Supported, existence checks only; restricted files not opened. |
| R6 27-28: every tools test is in merged unittest commands | Supported as filename coverage; R4-B1 shows listing does not ensure its cases execute. |
| R7 29-30: Python binding test list or local-only | Supported by filename rules and missing-file replay. |
| 32: duplicate file names fail | Supported by duplicates() and duplicate replays. |
| 34-36: every other form fails, and a test cannot count as run without running | FALSE in full threat scope: mixed Cargo runner mutation exit 0 erases a counted module (R4-B1). |
| 36-38: counted command forms and program at start | Supported for identified commands; first-token-only acceptance of other Cargo commands in the same step is the B1 gap. |
| 41-44: top and counted-step key allowlists | Supported for reviewed canonical forms. No broad new YAML campaign. |
| 45-51: each job key fixed form; needs checked jobs; env/defaults/strategy blocks | R3-B1 root addressed by fullmatch plus depth rules; old flow/defaults/env cases and new duplicate malicious defaults rejected. It does not assert duplicate-key uniqueness; invalid Actions YAML is not a demonstrated silent bypass. |
| 52-55: every counted-step line Cargo/Python or known interpreter assignment | Supported lexically; “Cargo” includes uncounted commands with unchecked arguments, hence not a safety guarantee. |
| 55-59: operators/substitutions/inline comments forbidden; literal whole-line comments skipped | Supported by shell_problem and literal parsing. C1 fixed. |
| 59-61: folded block paragraph/indentation and noncontinuing plain value | Supported by step_commands and regression cases; folded # text is not silently discarded. |
| 62-67: counted cargo argument/harness allowlists | Supported for counted cargo test/llvm-cov calls; old --no-run rejected. Uncounted Cargo in a counted step never reaches this whitelist (B1). |
| 68-69: unittest / pytest option sets | Supported by MODULE_RULES, existing tests and pytest --co replay. |
| 71-75: uncounted steps may change environment; no defense against deliberately changed environment | Accurate stated exclusion for separate uncounted steps. Its claim to catch commands causing listed tests not to run is too broad under B1, which occurs inside a counted step. |
| 77-78: stdlib text parsing and tools job no YAML parser | Supported by imports and workflow; local yaml availability also fails, but is a separate environment. |
| CONTRIBUTING 68-71: new Rust/tools/binding tests must be added to ci.yml and checked | Supported as contributor instruction and filename gate; baseline and missing-file mutations. |
| CONTRIBUTING 71-75: tools always CI; Rust/binding local-only with reason | Supported by the two local-only dictionaries and absence of tools whitelist. |
| CONTRIBUTING 75-80: only executing commands count; plain syntax/known args/job forms; anything else fails | FALSE as universal execution guarantee due to B1; job-form and directly counted cargo-argument fixes work for their covered entry points. |
| CHANGELOG Tools 19-21: MSRV 1.88 both Linux architectures/all targets/internals | Supported by run 47666744080 and four Finished lines. |
| CHANGELOG Tools 22-24 sentence 1: new files in commands that run them, lists agree | List agreement supported; execution guarantee contradicted by B1. |
| CHANGELOG Tools 24-26 sentence 2: Rust/binding local-only reason, tools no local-only | Supported by gate source. |
| CHANGELOG Tools 27-28: permissive license allowlist via cargo deny | Supported by unchanged deny.toml, current deny success and reused BSD-2-Clause canary. |
| CHANGELOG Tools 29-30: download-artifact v7 Node.js 24 | Supported by current resolved action SHA and explicitly reused immutable action metadata. |

C1: RESOLVED, distinction between literal whole-line comments and folded/inline comments is now explicit. C2: RESOLVED, inline env with PYTHONOPTIMIZE now exits 2 in replay. C3: RECORD CORRECTED: prior brief's mutation count typo; authoritative round-3 inventory is 24 replay cases plus 6 new = 30, all replayed this round. No product fix needed for C3.
''')
write('report.md','''# CI guards stage 1: fourth independent acceptance

**Overall: FAIL — one blocker (R4-B1).** Frozen commit `6beda5efd34b3598522e49c3ec9c40a31a058349`; requested round date 2026-12-06 (Asia/Taipei); independent verifier GPT-6 Astra. No repair, commit, push, or mutated workflow dispatch. The user-defined stopping condition is reached: no further repair or expansion; threat-model decisions remain with the user.

| Gate | Result | Evidence boundary |
|---|---|---|
| R4-V1 MSRV | PASS regression | Both 1.88.0 Linux jobs and all four checks Finished in supplied run 47666744080. First-round 1.87 failure reused, not rerun. Local MSRV was user-reported passed, not rerun. |
| R4-V2 test lists | FAIL | Baseline exit 0; 62/62 local unit tests; all 30 old mutations rejected. Three new cases: 2 rejected, 1 silent pass. |
| R4-V3 dependencies | PASS regression | Newly ran cargo-deny 0.20.2: advisories/bans/licenses/sources ok, exit 0. BSD-2-Clause removal/numpy failure reused, not rerun. |
| R4-V4 product/CI | PASS regression | Six protected paths equal 615d65b; one commit/only three expected changed files since 9ba105e. All 19 current CI jobs success; same 21 conditional skipped steps; no new exemptions. arch/contracts annotations empty, no Node.js 20 warning. |
| R4-V5 documentation | FAIL | C1/C2 resolved, C3 count typo recorded; blanket execution/fail-closed claims still contradicted by B1. Per-sentence review delivered separately. |
| Completion condition 5 | FAIL | Independent acceptance retains one blocker; passing regressions do not waive it. |

## R4-B1: unchecked Cargo command in a counted step can erase counted tests

In the tools job, replace its existing main unittest `run:` with a literal block containing an extra `cargo test --lib -p soneflow --config ...` line before the unchanged unittest command. The override sets `target.x86_64-unknown-linux-gnu.runner` to Python `-c` executing `open("tools/test_ci_test_lists.py", "w").close()`. The full exact mutation is `new-mixed-cargo-runner-mutation.diff`.

The gate exits **0**, counts the test file, and applies no argument whitelist to that extra Cargo command. `require_plain_step` accepts any command whose first token is cargo (`tools/ci_test_lists.py:420-422`); `require_cargo_args` is called only when parse_test_job/parse_coverage identify counted test targets (`:500-509`, `:543-553`). The tools parser validates unittest arguments and then uses the generic step check (`:569-574`). Thus R3-B2's direct counted-command fix is effective, but its sibling command entrance remains open. R3-B1's job-value fix rejects the reproduced inline defaults/env bypasses.

**Observed:** gate exit 0 before modification of the scratch test file; executing only the runner's Python statement in the archived scratch copy exits 0; that test module then reports **Ran 0 tests / OK**, exit 0; gate still exits 0. The file was restored immediately. Baseline had 62 tests. This is not a local Cargo test: the mutated Cargo command was never executed locally.

**Inferred CI effect:** tools runs on x86_64-unknown-linux-gnu with Python 3.11.18 available before the step; baseline Ubuntu CI builds/runs the library. Cargo's documented target runner passes the built executable to the configured Python command, which ignores that appended argument, empties the listed Python module, and returns success. The following unittest command can therefore silently omit its 62 cases. Current CI is the unmodified baseline, not a mutated-workflow success claim. See `mixed-ci-prerequisites.txt`, `mixed-config-parse.json`, and `semantic-sources.md` for the official Cargo semantics and precise evidence boundary. Full combined unittest or modified CI was not run.

This is inside the brief's explicit direction “uncounted Cargo commands and counted commands in the same step.” It is not the excluded case of a separate step with no test command changing environment. It changes only the mutation's workflow text; no source change is required in the submitted candidate. Finding it triggers FAIL and stops new probes/repairs.

## Cases and regression evidence

| New mutation | Exit | Assessment |
|---|---:|---|
| Duplicate defaults; second block changes shell | 2 | Rejected by fixed-form validation |
| --test followed by --no-run as a value | 2 | Rejected by test-name/argument validation |
| Uncounted Cargo with runner in counted unittest step | 0 | R4-B1 |

All **30/30** prior cases were independently replayed on `git archive 6beda5e`. Five empty-file cases have textual metadata rather than complete git additions; the named empty files were created manually in scratch and removed after each case. Remaining patches applied with exit 0. Each mutation, command, exit and origin hash is in `replay-results.json`, `new-mutations.json`, and `commands.json`. No cases were silently dropped.

CI tools main unittest total is **296**, including this gate's **62** cases; separate list-tests unittest total is **10**; both OK and `ci_test_lists: ok`. All current CI evidence comes from supplied exports with recorded original hashes. `.github`, deny.toml and Cargo.lock are unchanged from 0608a70, supporting explicitly reused canaries/action metadata. Six empty protected diffs and the three-file round diff are retained.

## Corrections, parking lot and exclusions

C1 resolved (literal whole-line comments versus folded/inline comments); C2 resolved (inline job env no longer bypasses JOB_ENV); C3 is the historical brief count typo, now 30 = 24 + 6. No additional standalone correction is raised; inaccurate blanket execution claims are part of B1/V5.

P1: existing Buffer() DEP0005 warnings in arch/contracts are unrelated to the Node.js 20 gate. Existing duplicate syn warning does not fail cargo-deny. No parking-lot investigation was reopened. The 21 platform/feature conditional skips match the prior round as a set; job export ordering differs.

Not done: no ISO material handling, data-reading tools/tests, iso_material_check, local cargo check/test, pytest, product repairs, commits, pushes, or CI dispatch. User-only private material check, if needed in the full private repository: `python private/tools/iso_material_check.py --check`. No restricted test needs to be run for this narrow round. Local MSRV remains user-reported evidence.

PyYAML was unavailable (exit 1); no install attempted. The new block uses the existing YAML literal style and its shell/TOML payload was parsed independently. One annotations parsing attempt failed because the supplied .json file is labeled JSON fragments; recovery preserves the source and verifies both empty arrays. These failures are recorded, not counted as passed checks.

Delivery contains bilingual reports, sentence review, commands, mutations, excerpts, input/source and prior-round hashes. Both redaction passes, skipped/warning interpretation, final unchanged checks and post-redaction hashes are recorded in `delivery-audit.json` / `SHA256SUMS.json`. The integrity manifest excludes itself only. Original input/source hashes retain their original meaning; redacted delivery hashes refer to the actual delivered bytes.
''')
write('report.zh-TW.md','''# CI 防漏網階段一：第四輪獨立驗收

**總判定：FAIL，1 個阻擋項 R4-B1。** 受驗固定 commit `6beda5efd34b3598522e49c3ec9c40a31a058349`；交辦輪次日期 2026-12-06（Asia/Taipei）；獨立驗收者 GPT-6 Astra。未代修、commit、推送或 dispatch 變異 CI。已觸發使用者預定停止條件：不再修正或擴展探針，威脅模型收窄由使用者處理。

| 項目 | 結果 | 證據邊界 |
|---|---|---|
| R4-V1 MSRV | PASS 回歸 | run 47666744080 兩個 Linux 1.88.0 job，四條 check 均 Finished。1.87 金絲雀沿用第一輪，不重跑；本機 MSRV 為使用者回報通過。 |
| R4-V2 測試清單 | FAIL | baseline exit 0；本機 62/62；舊 mutation 30/30 拒絕；3 個新案例中 2 個拒絕、1 個靜默通過。 |
| R4-V3 依賴 | PASS 回歸 | 本輪 cargo-deny 0.20.2 四項 ok、exit 0；移除 BSD-2-Clause 導致 numpy 失敗的金絲雀沿用，不重跑。 |
| R4-V4 產品／CI | PASS 回歸 | 六受保護路徑對 615d65b 零差異；對 9ba105e 僅一 commit、三指定檔案。19 jobs 成功；21 個條件式 skipped step 與前輪相同，無新增豁免。arch/contracts annotations 為空、無 Node.js 20 警告。 |
| R4-V5 文件 | FAIL | C1/C2 已處理，C3 計數筆誤已記錄；全面保證「會執行／否則拒絕」仍被 B1 反證，另附逐句核對表。 |
| 完成條件 5 | FAIL | 尚有 1 阻擋項；回歸全綠不能豁免。 |

## R4-B1：計入步驟內未計入的 Cargo 命令可清空計入測試

將 tools 的主要 unittest 步驟改成 `run: |`，在原 unittest 命令前加入 `cargo test --lib -p soneflow --config ...`。override 把 `target.x86_64-unknown-linux-gnu.runner` 設成 Python `-c` 執行 `open("tools/test_ci_test_lists.py", "w").close()`。完整可核對寫法在 `new-mixed-cargo-runner-mutation.diff`。

檢查器 **exit 0**、仍把測試檔算成有列，但額外 Cargo 命令未經參數白名單。`require_plain_step` 只看首 token 是 cargo 即接受（`tools/ci_test_lists.py:420-422`）；`require_cargo_args` 只由辨識到計入目標的 parse_test_job／parse_coverage 呼叫（`:500-509`、`:543-553`）；tools 的 parser 對 unittest 驗參數後只呼叫一般 step 檢查（`:569-574`）。因此 R3-B2 的直接計入命令修正有效，同步驟的其他 Cargo 入口仍未封住。R3-B1 的 job 值修正則已擋住舊 inline defaults/env 案例。

**本輪實測：** 清空前 gate exit 0；只在 archive 暫存副本直接執行 runner 的 Python 敘述，exit 0；該測試模組隨後回報 **Ran 0 tests / OK**、exit 0；再次 gate 仍 exit 0。測試檔立即還原。原 baseline 為 62 tests。沒有在本機執行變異中的 Cargo test。

**CI 行為推論：** tools host 是 x86_64-unknown-linux-gnu，該步驟前已有 Python 3.11.18；現有 Ubuntu CI 能編譯／執行 library。Cargo 官方語意是讓 target runner 收到編譯好的可執行檔作為附加參數；Python `-c` 忽略該附加檔名，清空指定模組後正常返回，後面的 unittest 即可能靜默漏掉其 62 個案例。這是文件與既有 CI 支持的推論，**沒有宣稱變異 CI 已實跑全綠**，也沒跑整組 296 tests。見 `mixed-ci-prerequisites.txt`、`mixed-config-parse.json` 與 `semantic-sources.md`。

這正是交辦指定的「沒計入的 Cargo 命令和計入命令在同一步驟」，不是排除項「不跑測試命令的步驟改環境」。變異提交只需改 workflow 文字，不必另外改提交中的產品／測試原始檔。發現後停止新增探針，不代修。

## Mutation 與回歸

| 新案例 | 結束碼 | 判讀 |
|---|---:|---|
| 重複 defaults，第二區塊改 shell | 2 | 固定寫法檢查拒絕 |
| --test 的值接 --no-run | 2 | 名稱／參數驗證拒絕 |
| 計入 unittest 同步驟的未計入 Cargo runner | 0 | R4-B1 |

前三輪 **30/30** 已於 `git archive 6beda5e` 副本獨立重放。5 個空檔案例只有文字 metadata，已在 scratch 依同名手動建空檔，每案後移除；其他 patch 的 git apply 均 exit 0。每案 diff、命令、結束碼與原始 hash 均保留，沒有漏案。

CI tools 主組 **296** tests，包含本檔 **62**；另組 list-tests **10**，皆 OK，並出現 `ci_test_lists: ok`。CI 證據是交付的 run exports，原始 hash 已記錄，沒有當作本輪重新 dispatch。`.github`、deny.toml、Cargo.lock 對 0608a70 不變，因此沿用的金絲雀與 immutable action metadata 均明確標示；六個空白 protected diff、三檔 round diff 均交付。

## 更正、停車場與未執行事項

C1 已修正 literal 整行註解與 folded／inline 註解的差別；C2 inline env 不再繞過 JOB_ENV；C3 是前輪 brief 的計數筆誤，本輪完整 30 = 24 + 6。未另增獨立更正項；不成立的全面執行保證列入 B1／V5。

P1：arch/contracts 仍有既存 Buffer() DEP0005，並非 Node.js 20 警告；cargo-deny 有既存 duplicate syn 警告但四項 ok。未重啟停車場調查。21 個依平台／功能分支的 skipped step 與前輪集合一致，僅 job 匯出順序不同。

未做：不處理 ISO 材料、不執行讀 data/ 的工具／測試、iso_material_check、本機 cargo check/test、pytest、代修、commit、推送或 CI dispatch。本機 MSRV 僅沿用使用者回報。若完整私人 repo 需要材料交付檢查，**交使用者執行**：`python private/tools/iso_material_check.py --check`；本窄範圍無須跑受限制測試。

PyYAML 不存在（exit 1），沒有安裝；變異採現有 YAML literal 寫法，其 shell/TOML payload 已獨立解析。annotations 檔名雖為 .json，實為帶 job 標籤的兩段 JSON，首次解析 exit 1；恢復後保留原文並核對兩空陣列。這些失敗均留存，不冒稱通過。

交付包括中英報告、逐句核對、命令／mutation 清單、CI 摘錄、原始 input/source hash 與前輪完整性。兩次去識別化、skipped／警告判讀、最終未變更檢查與處理後 hash 見 `delivery-audit.json`／`SHA256SUMS.json`。manifest 僅排除自身；原始來源 hash 與去識別化交付 hash 各保留其含義。
''')
print('reports written')
