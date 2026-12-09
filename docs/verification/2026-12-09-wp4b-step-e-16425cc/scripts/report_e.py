import collections,datetime,hashlib,json,pathlib,re,shlex,shutil,subprocess
R=pathlib.Path('<WORK_DIR>');P=R/'repo';O=P/'docs/verification/2026-12-09-wp4b-step-e-16425cc';L=O/'logs'
rows=[json.loads(l) for l in (O/'commands.jsonl').read_text(encoding='utf-8').splitlines()]
by={x['id']:x for x in rows}
def result(n):return by[n]['exit_code']
def log(n):return (L/(n+'.log')).read_text(encoding='utf-8')
def totals(n):
    vals=[tuple(map(int,m)) for m in re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored',log(n))]
    return tuple(map(sum,zip(*vals)))
msrv=['msrv-native-default','msrv-native-internals','msrv-linux-arm-default','msrv-linux-arm-internals','msrv-mac-arm-default','msrv-mac-arm-internals','ffi-msrv-native','ffi-msrv-linux-arm']
assert all(n in by for n in msrv)
blocked=[n for n in msrv if result(n)!=0]
verdict='FAIL' if blocked else 'PASS'
stats={n:totals(n) for n in ['lib-default','lib-internals','doc-default','doc-internals','cli','integration','internals','ffi-tests','py-normal','py-dump']}
assert all(result(n)==0 for n in stats)
contracts=json.loads((O/'contract-reference-classification.json').read_text(encoding='utf-8'))
comparison=json.loads((O/'test-list-comparison.json').read_text(encoding='utf-8'))
diags=json.loads((O/'riscv-comparison.json').read_text(encoding='utf-8'))
assert all(d['complete_diagnostics_equal'] for d in diags)
py_dump=[l for l in log('py-dump').splitlines() if l.startswith('py-contract [')]
assert len(py_dump)==6
impl=(R/'inputs/IMPLEMENTATION-REPORT-E.md').read_text(encoding='utf-8')
assert all(l in impl for l in py_dump)
(O/'windows-py-dump.md').write_text('# Windows x86_64 Python-contract Rust dump\n\n```text\n'+'\n'.join(py_dump)+'\n```\n\nAll six lines match the implementation report. Auto N/S match the unchanged win32/x86_64 Python dictionaries. Scalar values are observations only: the repository has no Windows scalar Python-contract frozen dictionary. Both time hashes are 0xf076bcb342595537 and frames are 500. Python itself was not run.\n',encoding='utf-8')
msrv_table='\n'.join('| '+n+' | '+str(result(n))+' | '+('PASS' if result(n)==0 else 'ENVIRONMENT BLOCKED (os error 5)')+' | [log](logs/'+n+'.log) |' for n in msrv)
test_table='\n'.join('| '+n+' | '+str(v[0])+' | '+str(v[1])+' | '+str(v[2])+' |' for n,v in stats.items())
v7='FAIL' if blocked else 'PASS'
zh=f'''# WP4b 步驟 E 獨立驗收

總判定：**{verdict}**。受驗快照 `16425cc266e31c6804b55827d0357fda22ca85d7`，基準 `b71c7cc`。本輪未發現產品或交辦範圍阻擋；MSRV 有 **{len(blocked)} 個環境阻擋 cell**，不能以其他閘門 PASS 沖抵。依 ASTRA-BRIEF-E §3，環境阻擋也使總判定 FAIL。這不是 WP4b 全包、ARM 實機、效能、ISO 符合性或發版認證。

交辦日期 2026-12-09（Asia/Taipei）；實際執行時間見每個命令紀錄。五份 inputs SHA-256 前綴全部相符，完整值在 [input-hashes.json](input-hashes.json)。本機 Windows x86_64、stable rustc 1.99.1，MSRV 1.88；沒有推送、觸發 CI 或 commit。來源與輸入 hash 是原檔意義，交付清單是去識別化後位元。

## V1–V9

| 項目 | 判定 | 本輪證據與邊界 |
|---|---|---|
| V1 範圍與逐 commit | PASS | 恰為 `98f03e7`、`76b3952`、`16425cc` 三個 commit、六個允許檔案。產品、.github、既有 docs/tools/API/Cargo.lock 的 commit diff 為空。c1/c2 各三平台兩 feature 的 all-targets clippy 6/6 PASS；c1 hash、c2 normal/dump/py_compile PASS。見 logs/commits.log、scope.log、forbidden-paths.log 與 c1-/c2- 紀錄。 |
| V2 凍結值 | PASS | [凍結值比較](frozen-values.md)及 JSON：Rust 三組、Python N/S 與提供的 CI 摘錄逐位元一致；新舊 Python 常數均留在 Rust。所有其他 Rust 常數與 Python 鍵不變、NEON 是獨立字面值。 |
| V3 hash_gate 流程 | PASS（靜態） | Linux ARM scalar 先斷言，再由 require_neon_or_skip 守衛進入 NEON 響度與尖銳度斷言；macOS 提早 dump-only。unfrozen 不改合理：Linux scalar sharpness 已凍結，NEON 自有判斷；其他 ARM OS 在 dump_only 提早返回。REQUIRE_NEON=1 且不可用仍 panic，沒有新增跳過。 |
| V4 py_contract_dump | PASS（本機與靜態） | Mutex 為兩支切換測試的第一個可執行動作並持有到結束；常數宣告不執行。ForceScalar Drop 在正常離開與 unwind 都還原 false。新測試只在 Linux aarch64 編譯，非 ignored，鎖後守衛、dump-only return、兩後端 use_neon/time/time_tail/500 frames/N/S 全有斷言。本機 normal 1 passed/1 ignored，dump 1 passed/1 filtered out；[六行數值](windows-py-dump.md)。未在 ARM 執行新測試。 |
| V5 Python | PASS（語法與 diff） | py_compile exit 0；[完整 Python diff](logs/python-diff.log)僅兩個 Linux ARM tuple 與允許註解（含 test_sharpness.py:22）。沒有改測試邏輯、斷言或 dump-only 行為。未執行 pytest。 |
| V6 bench 標籤 | PASS（靜態與編譯） | 兩檔均 avx2_available → avx2，否則 neon_available → neon，否則 auto_scalar_fallback；x86 名稱/標籤不變。三平台 all-targets clippy 涵蓋；未跑 bench。aarch64 實際列表待 E2.4。 |
| V7 本機與交叉閘門 | {v7} | stable clippy 12/12、fmt、rustdoc、允許的測試與工具均 PASS；MSRV 環境阻擋見下表。riscv64 all-targets 預期 exit101，完整診斷與基準一致；lib 兩組 exit0。[測試集合](test-list-comparison.md)、[診斷比較](riscv-comparison.md)、[x86 hash](x86-hash-comparison.json)。 |
| V8 推送後預測 | PASS（程式碼預測） | 真實本機 308 inventory，130/164 matched；34 missing=28 Python+6 ARM-only，exit1 符合本輪預期，0 ambiguous/ignored。每條均已分類與定位；[逐條表](contract-reference-classification.md)。尚未有受驗快照 CI 結果。 |
| V9 停車場 | PASS（阻擋性判讀） | P-1–P-5 非 E 阻擋；P-6 的三組 hash 已由提供的同輪 debug/release+llvm-cov 摘錄消除該項未證前提，仍不是受驗快照的新 ARM 執行證據。 |

## 六個證明項的本輪與完整完成邊界

下表的 PASS 只指本輪指定的本機／靜態子範圍，**六項皆未取得其完整平台證明**；不是把 CI 待證項當成完成，也沒有將未完成項改成不適用。

| 證明項 | 本輪子範圍判定與已證到哪裡 | 尚待證明 |
|---|---|---|
| E2.3 | PASS：兩 bench 的分派標籤程式碼與交叉編譯；x86 名稱不變 | aarch64 真實 bench 列表／neon filter 待 E2.4 正式量測。 |
| E3.3 | PASS：Linux ARM scalar 常數、產品碼與控制流程不變 | 推送後 ARM hash_gate 強制 scalar 斷言實際通過。 |
| E3.4 | PASS：新舊常數、cfg、鎖、drop guard、完整斷言靜態成立；Windows 同次 auto/scalar dump 通過 | 同一輪 Linux ARM 的 auto/scalar dump 與新測試實際斷言；coverage-aarch64 的 release/instrumented 執行。 |
| E4.4 | PASS：凍結字面值與來源、Linux/macOS cfg、asserted 路徑及 x86 迴歸 | Linux ARM Rust/Python 真正斷言通過；macOS dump-only 實機 CI。 |
| E4.5 | PASS：中英 164 參照一致，本機 130 條機械核對＋34 條靜態補足，無 ambiguous/ignored | 推送後 contracts 真實下載全部 runner 清單並 exit0；本機 exit1 不能稱為 contracts job PASS。 |
| E1.14 Python | PASS：Rust auto 新常數與 Python Linux ARM 新字面值及舊 CI 摘錄一致；Python diff/語法檢查 | 新快照 ARM Python wheel 執行與 Rust 同輪對照，其他 py runner 的回歸；本機沒有 Python runtime 證據。 |

## V7 實測摘要與環境阻擋

| 測試群 | passed | failed | ignored |
|---|---:|---:|---:|
{test_table}

兩組 rustdoc `-D warnings` 通過；public_api 299 行不變；工具 unittest 334 通過。arch_check 的 CRAP 明確為 `SKIPPED (--skip-crap)`，本輪沒有重新量測覆蓋率或 CRAP，待 CI。py dump 與 stream_contract throughput 的 ignored 是既有設計，非契約參照。doc 測試的「running over 60 seconds」是進度訊息，最後通過。riscv 每組 14 筆既有診斷：fp_environment 13 個 E0433、lib-test env_tests 一個 frames dead_code；完整物件含行號/子診斷相同，不只是錯誤數量相同。

| MSRV cell | exit | 判讀 | 證據 |
|---|---:|---|---|
{msrv_table}

native default 初次在沙箱內無法啟動 rustc -vV（os error 5）；獲准升權後可啟動 rustc，但 crossbeam-utils build-script 執行被拒。再以 Git Bash 正斜線路徑升權重試同一 cargo 指令，link/copy 至 build-script-build.exe 仍被拒，exit101。[升權紀錄](logs/msrv-native-default-escalated.log)、[Git Bash 紀錄](logs/msrv-native-default-bash.log)。沒有自動審核拒絕；沒有將此判為產品編譯缺陷。原升權程序在嘗試 Stop-Process 前已自然退出101，兩個 PID 均不存在，沒有實際終止。剩餘 cells 按原命令各自執行，未修改產品或放寬閘門。

## V8 預測核對

| job / runner | 程式碼預測 | 尚未執行的部分 |
|---|---|---|
| test / ubuntu-24.04-arm、coverage-aarch64 | 綠；響度 asserted `[scalar, scalar mosqito_tail, neon, neon mosqito_tail]`，尖銳度 `[scalar, neon]`；新 py_contract 斷言測試執行 | 真實 ARM debug/release+llvm-cov 結果 |
| test / ubuntu-latest | 綠；AVX2 asserted 不變；auto Python-contract dump 是 Linux x86_64 凍結值，scalar 只印出（無 repo 凍結可推得） | Linux runtime |
| test / windows-latest、macos-15 | 綠；hash dump-only；新 Linux ARM 測試不編譯 | CI 實機 |
| py / ubuntu-24.04-arm | 三個原失敗測試改用摘錄中實際 NEON 值，預測轉綠 | wheel/pytest 實際執行 |
| py / 其他三 runner | x86 Linux 字面值不變，Windows/macOS dump-only，預測維持綠 | 各 runner py job |
| contracts / ubuntu-latest | needs test/ffi/py 全綠後執行，預測 matched164/164、exit0 | 真實 inventories 與 job |
| msrv / 兩 Linux runner | ARM check 編譯新測試但不執行；無靜態新錯誤，預測綠 | 本機 MSRV 阻擋不代表 CI 紅，但使本輪驗收 FAIL |
| ffi / 四 runner；arch、semver、tools / ubuntu-latest | 產品/API/workflow/tool inputs 未變，未發現 E 導入新紅燈機制，預測維持綠 | CI、semver、C smoke/header、覆蓋率、依賴稽核沒有在本輪重做 |

實作者第5節的實質預測與程式碼一致，預測新紅燈 0；這是有限範圍預測，不是現成 CI 綠燈。新測試只在 Linux aarch64；六個既有缺失 Rust 參照則是 aarch64（含 macOS），不能混為一談。ignore 搜尋包含 cfg_attr 形式，仍只有四個既有命中；兩個重名參照由互斥 cfg 保證同平台/步驟最多一個實例。

## 更正、停車場與程序

- C-1：實作回報 §3.1 的舊 scalar 尖銳度來歷行號 `104–112` 應為受驗檔 `107–114`；內容保留，非阻擋。
- C-2：P-6「未直接證實」已由 inputs CI 摘錄 §4 的三行補足；只證明舊 D-final 來源 debug 與 release+llvm-cov 相同，新的 E 測試仍待 CI。
- C-3（驗收程序）：工具 unittest 首輪使用系統預設 Temp 建立暫時 fixture，334 PASS；之後將 TEMP/TMP 固定本輪 tmp/runtime，保留首輪 log 並重跑334 PASS。沒有操作其他驗收區或 ISO 材料。已啟動的早期 Cargo 批次繼承原環境；後續新批次均固定本輪 TEMP/TMP。tmp/astra-e-run.log 未主動寫入或覆蓋；它不是凍結來源，沒有開工 hash，不宣稱期間位元未變。
- P-1、P-2：舊 scalar-only 註解留給 F（E4.8）；P-3：重凍文件可明示取 auto；P-4：現有組態不可達的 per-backend 未凍結分支；P-5：ignored 理由只提 smoke。皆非 E 阻擋，留使用者裁決；沒有修正受驗碼。
- 命令由 PowerShell 啟動 Python subprocess；REQUIRE_AVX2、HASH_GATE_DUMP_ONLY、RUSTDOCFLAGS 在各 child env 中設定，下一個指令重新建 env 並先移除，沒有跨指令洩漏。Git Bash只用於上述單次MSRV重試。各快照 CARGO_TARGET_DIR 分離；只有同一快照共用 build cache，未借用舊輪 binary。初始繼承 CARGO_NET_OFFLINE=true、MSYSTEM=MINGW64。

## 交使用者執行及未做事項

環境阻擋的逐 cell 精確命令見 [user-actions.md](user-actions.md)；在沙箱外取得成功輸出前，本輪仍 FAIL。ISO/data、annexb_validator（含 skip/list）、golden、MoSQITo parity、私有 ISO checker 一律沒有執行；bench/maturin/pytest/venv、推送/CI/commit 也沒有執行。這些依範圍排除的項目不是本輪環境阻擋。

交付包含 [commands.jsonl](commands.jsonl)、[命令與退出碼](commands.md)、完整 logs、比較表、原始 inventory 與逐條分類、驗收分析腳本。`SHA256SUMS.json` 不列自己，對應最終去識別化版本。交付 finalization 記錄兩次 redaction、strict check、全 docs strict check、UTF-8/格式與完整性檢查；沒有 commit，沒有以 git blob hash 冒稱交付副本 hash。最後 inputs 五份 hash 與受追蹤內容不變，僅本輪交付目錄 untracked。
'''
en=f'''# WP4b step E independent acceptance

Overall verdict: **{verdict}** for candidate `16425cc266e31c6804b55827d0357fda22ca85d7`, baseline `b71c7cc`. No product or scope blocker was found. **{len(blocked)} required MSRV cells remain environment-blocked**; passing other gates cannot waive them. ASTRA-BRIEF-E section 3 explicitly makes unresolved environment blockers an overall FAIL. This is not acceptance of the complete WP4b package, ARM runtime, performance, ISO conformity or a release.

Brief date: 2026-12-09 Asia/Taipei; actual command timestamps are recorded individually. All five input SHA-256 prefixes matched; full hashes are in [input-hashes.json](input-hashes.json). Host: Windows x86_64, stable rustc 1.99.1, MSRV 1.88. No push, CI trigger or commit occurred. Source/input hashes describe originals; delivery integrity hashes describe redacted bytes.

## V1–V9

| Gate | Result | Evidence and limits |
|---|---|---|
| V1 scope and individual commits | PASS | Exactly three commits and six allowed files. Product, workflow, existing docs/tools/API and lockfile diff is empty. Each c1/c2 passes six all-targets clippy cells; c1 hash and c2 normal/dump/py_compile pass. See commits/scope/forbidden-paths and c1-/c2- logs. |
| V2 frozen values | PASS | [Comparison](frozen-values.md): three Rust NEON tuples and Python N/S exactly match supplied CI excerpts. Old/new Python tuples remain in the Rust assertion test. Other Rust constants/Python keys are unchanged. Independent NEON literals, correct field order and disjoint cfg partitions. |
| V3 hash_gate flow | PASS, static | Linux ARM asserts scalar first, then guarded NEON loudness/sharpness. macOS exits dump-only. Keeping unfrozen unchanged is correct: Linux scalar sharpness is frozen, NEON has its own branch; other ARM OSes return early. REQUIRE_NEON still panics when unavailable. |
| V4 py_contract_dump | PASS, local/static | Mutex is the first executable statement in both switching tests and stays held until exit; preceding const declarations do not execute. Drop restores false on normal/unwind paths. New nonignored test is Linux-aarch64-only, guard follows lock, dump-only returns, both backend states/time/time_tail/500 frames/N/S are asserted. Windows normal:1 passed/1 ignored; dump:1 passed/1 filtered. [Actual six lines](windows-py-dump.md). ARM assertion was not executed here. |
| V5 Python | PASS, syntax/diff | py_compile exits0. [Full diff](logs/python-diff.log) changes only the two Linux ARM tuples and allowed comments including the dump-prefix exception. Logic/assertions/dump-only behavior unchanged; pytest not executed. |
| V6 bench labels | PASS, static/compile | Both functions select avx2, else neon, else auto_scalar_fallback. x86 names/labels unchanged. All-targets cross-clippy covers compilation; actual ARM list remains E2.4 work. No bench ran. |
| V7 local/cross gates | {v7} | Stable clippy12/12, fmt, rustdoc, permitted tests and tools pass. MSRV environment cells below remain unresolved. riscv all-targets expected101 diagnostics equal baseline; both lib configurations pass. [Lists](test-list-comparison.md), [diagnostics](riscv-comparison.md), [hash](x86-hash-comparison.json). |
| V8 post-push predictions | PASS, code prediction | 308 actual inventory rows,130/164 references matched,34 missing=28 Python+6 ARM-only; expected exit1,zero ambiguous/ignored references. [Every missing reference](contract-reference-classification.md). No candidate CI run is claimed. |
| V9 parking assessment | PASS, blocker assessment | P1–P5 are not E blockers. Supplied debug/release+llvm-cov excerpt resolves the specific P6 source-value uncertainty, not execution of the new candidate assertions. |

## Six proof items: current evidence versus completion

PASS below means only the designated local/static part. **None of the six complete platform proof items is claimed complete.** No pending requirement is relabeled not applicable.

| Item | Local/static result | Still required |
|---|---|---|
| E2.3 | PASS: labels, x86 invariance, cross-compilation | Actual aarch64 bench list/neon filter during E2.4. |
| E3.3 | PASS: unchanged Linux ARM scalar literals, product code and assertion flow | Post-push ARM forced-scalar hash_gate execution. |
| E3.4 | PASS: literals, cfg, locking/drop guard, assertions; same-run Windows dual dump | Same-CI-run Linux ARM old/new dual dump and new assertions; release/instrumented coverage execution. |
| E4.4 | PASS: frozen source values, cfg/flow, local x86 regression | Actual Linux ARM Rust/Python assertions and macOS dump-only CI. |
| E4.5 | PASS:164 bilingual references,130 mechanical local matches plus34 static classifications, no ambiguous/ignored | Real contracts job must download all inventories and exit0; local expected exit1 is not a passing contracts job. |
| E1.14 Python | PASS: Rust auto constants equal Python new ARM literals and old supplied CI output; syntax/diff | Candidate ARM wheel/pytest and same-run Rust comparison; other py runners. No local Python runtime evidence. |

## Local results and environment blockers

| Test group | Passed | Failed | Ignored |
|---|---:|---:|---:|
{test_table}

Both rustdoc warning-denial runs pass. public_api remains299 lines; tools unittest334 pass. arch_check explicitly skips CRAP under --skip-crap; coverage/CRAP remain CI evidence. Existing ignored manual dump/throughput helpers are not contract references. Doctest over-60-seconds messages were progress notices; all completed successfully. Each riscv configuration contains the same14 full diagnostics:13 E0433 fp_environment errors and one lib-test env_tests frames dead_code. Comparison includes child messages, spans, source text, line numbers and rendered diagnostics after only snapshot-root normalization.

| MSRV cell | Exit | Assessment | Evidence |
|---|---:|---|---|
{msrv_table}

Native default first failed before rustc -vV could execute (os error5). Approved escalation reached dependency compilation but could not execute the crossbeam-utils build script. One approved Git Bash retry of the same cargo command still failed to link/copy the build executable, exit101. See [escalated log](logs/msrv-native-default-escalated.log) and [Bash log](logs/msrv-native-default-bash.log). Automatic approval review did not reject an action. These are environment failures, not diagnosed product errors. The earlier cargo processes had already exited101 before a Stop-Process attempt; both PIDs were absent, so no process was actually terminated. Remaining cells were attempted with their required commands; no code or gate was weakened.

## Post-push predictions

- test/ubuntu-24.04-arm and coverage-aarch64: green predicted; loudness asserted labels scalar,scalar mosqito_tail,neon,neon mosqito_tail and sharpness scalar,neon. New Linux ARM assertion runs in both; real debug/release+llvm-cov output remains pending.
- test/ubuntu-latest: unchanged AVX2 asserted lines; auto Python-contract dump equals Linux x86 frozen N/S. Scalar is printed only because no Linux x86 scalar Python-contract freeze exists. time hashes remain0xf076bcb342595537,frames500. Linux runtime pending.
- test/windows-latest and macos-15: green predicted, hash dump-only, new Linux ARM test excluded. CI runtime pending.
- py/ubuntu-24.04-arm: the three prior failures use the NEON values observed in the supplied excerpt, so green predicted. Other py runners retain their frozen/dump-only behavior. Actual wheel/pytest jobs pending.
- contracts/ubuntu-latest: after test/ffi/py succeed,164/164 matches and exit0 predicted. Real downloaded inventories pending.
- msrv/two Linux runners: ARM check compiles the new test without executing it; no static new failure identified. Local MSRV blocking does not establish a CI failure, but does fail this acceptance round.
- ffi/four runners and arch/semver/tools/ubuntu-latest: unchanged product/API/workflow/tool inputs support unchanged green predictions. C smoke/header regeneration, semver, coverage, dependency checks and remote execution were not rerun here.

The implementation report's substantive predictions agree with code:0 new red jobs predicted, not0 empirically observed candidate CI failures. The six existing missing Rust references require aarch64 (including macOS); the new assertion requires Linux aarch64. Expanded ignore/cfg_attr search returns four existing helpers, none referenced. Two duplicate-name references are separated by mutually exclusive architecture cfgs, at most one identity per platform/step.

## Corrections, parking and procedure

- C1: implementation section3.1 locates the preserved scalar-sharpness provenance at104–112; actual candidate lines are107–114. Text is unchanged; nonblocking.
- C2: P6's lack of direct source evidence is resolved by supplied CI excerpt section4. This proves old D-final debug and release+llvm-cov hashes agree, not that new E tests have run.
- C3, audit procedure: first tools unittest used default system Temp for temporary fixtures and passed334 tests. TEMP/TMP was then set to this round's tmp/runtime and the full334 rerun passed; first log retained. No other acceptance workspace or ISO materials were operated on. Early already-running Cargo batches inherited their original environment; subsequent batches use the fixed local temp. tmp/astra-e-run.log was not actively written/overwritten; no opening hash exists and byte invariance is not claimed.
- P1/P2 stale scalar-only comments belong to F/E4.8; P3 may clarify auto selection when refreezing; P4 currently unreachable unfrozen-per-backend branches and P5 old ignore wording are harmless observations. User decides future action; no source edits.
- PowerShell launched Python subprocesses. REQUIRE_AVX2,HASH_GATE_DUMP_ONLY,RUSTDOCFLAGS were scoped to each child environment and removed before constructing the next command environment. Git Bash was used for the one MSRV retry. All four snapshots have distinct CARGO_TARGET_DIRs; only same-snapshot caches are shared, never prior-round binaries. Initial inherited CARGO_NET_OFFLINE=true and MSYSTEM=MINGW64 are recorded.

## User actions and exclusions

[user-actions.md](user-actions.md) lists exact commands for blocked cells and user-only checks. This round remains FAIL until the environment-blocked requirements succeed outside the sandbox. No ISO/data, annexb_validator (including skip/list), golden, MoSQITo parity or private ISO checker was executed. No bench,maturin,pytest,venv,push,CI trigger or commit. These explicitly excluded tasks are not local environment blockers.

Delivery contains [commands.jsonl](commands.jsonl), [commands and exit codes](commands.md), complete logs, comparisons, actual inventories, per-reference classification and audit scripts. SHA256SUMS.json excludes itself and describes final redacted bytes. Finalization records redaction plus strict checks, whole-docs strict check, format/UTF-8 and integrity checks. Inputs and tracked content remain unchanged; only this delivery folder is untracked. No commit/blob-equivalence claim is made.
'''
zh=zh.replace('- C-3（驗收程序）', '- C-4（執行設定）：public_api.py 原命令 exit1，因 build_docs 遵循獨立 CARGO_TARGET_DIR、collect 卻預設 repo/target/doc；以工具既有 --doc-dir 指向本輪剛重建的 default-feature rustdoc 後 exit0、299行不變。原失敗保留於 logs/public-api.log，修正結果見 logs/public-api-doc-dir.log；沒有改工具或產品。\n- C-3（驗收程序）')
en=en.replace('- C3, audit procedure:', '- C4, execution configuration: the original public_api.py command exited1 because build_docs honored the isolated CARGO_TARGET_DIR but collect assumed repo/target/doc. Its existing --doc-dir option pointed the check to this round\'s newly rebuilt default-feature rustdoc: exit0,299 unchanged lines. Original and corrected logs are public-api.log and public-api-doc-dir.log. No tool or product source was changed.\n- C3, audit procedure:')
(O/'report.zh-TW.md').write_text(zh,encoding='utf-8');(O/'report.md').write_text(en,encoding='utf-8')
actions=['# User actions / 交使用者執行','','## Environment blockers / 環境阻擋','', 'Run outside the sandbox, preserving candidate16425cc. Commands below use a separate user MSRV target. Capture full output and exit code. / 請在沙箱外、維持受驗快照執行，記錄完整輸出與退出碼。','']
for n in blocked:
    x=by[n];args=' '.join(x['argv']);cwd=x['cwd'].replace('\\','/')
    actions += [f'- `{n}`:', '```powershell',f"Set-Location '{cwd}'; $env:CARGO_TARGET_DIR='<WORK_DIR>/tmp/target-candidate-msrv-user'; {args}",'```']
actions+=['','## Excluded user-only checks / 非本輪阻擋的使用者專屬項目','','Use your licensed working copy at the candidate snapshot; this acceptance clone does not contain the private checker/materials. These commands were NOT executed. / 在持有合法材料且固定受驗快照的使用者原工作區執行；本clone沒有私有checker/材料。以下均未執行。','','```powershell','cargo test --test annexb_validator -- --skip csv_','cargo test --features internals --test annexb --test annexb_validator --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden','```','','Working directory: that licensed working copy / soneflow. The first line is the specifically excluded CI command; even its --list was not run by the auditor.','','```powershell','python -m pytest soneflow-py/tests/test_parity_mosqito.py','python private/tools/iso_material_check.py --check','```','','Working directory: licensed repository root. The checker is absent in this clone. Generators/setup_env were not run and are not prescribed as acceptance prerequisites here.','','Post-push: user/dispatcher must run candidate ci.yml through the authorized CI flow, obtain ARM test/coverage/py/contracts output and all runner results. Actual aarch64 bench labels belong to later E2.4; no benchmark is requested in this local round. No remote action was taken.']
(O/'user-actions.md').write_text('\n'.join(actions)+'\n',encoding='utf-8')
cmd=['# Commands and exit codes','','Complete argv, cwd, per-command environment, start/end times and log pointers are retained in commands.jsonl. Each log has an EXIT_CODE trailer. Original failed attempts are retained; no earlier round evidence is counted as a new run.','','| ID | Exit | Expected | Command | Log |','|---|---:|---:|---|---|']
for x in rows:cmd.append('| '+x['id']+' | '+str(x['exit_code'])+' | '+str(x['expected_exit'])+' | `'+subprocess.list2cmdline(x['argv']).replace('|','\\|')+'` | [log]('+x['log']+') |')
(O/'commands.md').write_text('\n'.join(cmd)+'\n',encoding='utf-8')
(O/'exit-codes.json').write_text(json.dumps([{k:x[k] for k in ['id','exit_code','expected_exit','log']} for x in rows],indent=2),encoding='utf-8')
for n in ['verify_e.py','static_e.py','compare_e.py','contracts_e.py','report_e.py']:
    (O/'scripts').mkdir(exist_ok=True);shutil.copyfile(R/'tmp'/n,O/'scripts'/n)
done=f'''# ASTRA-DONE — WP4b E

總判定：**{verdict}**（受驗16425cc；基準b71c7cc）。產品/範圍阻擋0；環境阻擋{len(blocked)}個MSRV cell。未commit、未push、未改受驗追蹤檔或inputs。

V1 PASS；V2 PASS；V3 PASS（靜態）；V4 PASS（本機/靜態，ARM待CI）；V5 PASS（語法/diff）；V6 PASS（靜態/編譯，實際標籤待E2.4）；V7 {v7}（MSRV環境阻擋）；V8 PASS（預測，非CI實證）；V9 PASS（阻擋性判讀）。

交付：`<WORK_DIR>/repo/docs/verification/2026-12-09-wp4b-step-e-16425cc/`；中英報告report.zh-TW.md/report.md。SHA256SUMS.json為最終去識別化副本完整性清單、不列自己。

環境阻擋：{', '.join(blocked)}。初次rustc啟動及升權後build-script link/copy遇os error5；Git Bash單次升權重試仍101。沒有自動審核拒絕；不是產品缺陷，但依brief總判定FAIL。完整原始命令/退出碼與失敗log已保留。

本機contracts exit1符合預期：130/164 matched，34 missing（28 Python未執行、6 aarch64-only），0 ambiguous/ignored。六項E2.3/E3.3/E3.4/E4.4/E4.5/E1.14 Python都只證到報告明示的本機/靜態子範圍，完整證明仍待CI或E2.4。

更正C1：實作回報scalar provenance行號107–114；C2：提供CI摘錄已消除P6指定來源不確定性；C3：首輪工具unittest用系統Temp，後固定tmp/runtime重跑334 PASS，前一log保留。已啟動的早期Cargo批次沿原env，後續新批次均固定TEMP/TMP。本輪沒有主動寫入既有tmp/astra-e-run.log，不宣稱其hash未變。

停車場P1/P2舊註解屬F；P3重凍取auto文件可明示；P4不可達分支、P5ignore字串非阻擋；P6對照舊CI摘錄已解除指定風險，仍不等於新CI通過。全部留使用者裁決。

未做：ISO/data/Annex/golden、annexb_validator任何執行或list、MoSQITo parity、私有ISO checker、bench/maturin/pytest/venv、推送/CI/commit。以下使用者命令只列示，代理未執行。

'''+ '\n'.join(actions[4:])+'\n'
done=done.replace('停車場P1/P2', '更正C4：public API預設doc路徑不跟隨CARGO_TARGET_DIR，使用現有--doc-dir指向本輪default rustdoc後PASS299行；原失敗保留、未改工具。\n\n停車場P1/P2')
(R/'delivery').mkdir(exist_ok=True);(R/'delivery/ASTRA-DONE.md').write_text(done,encoding='utf-8')
print(verdict,'MSRV blocked',len(blocked),'command records',len(rows));print(json.dumps(stats,indent=2))
