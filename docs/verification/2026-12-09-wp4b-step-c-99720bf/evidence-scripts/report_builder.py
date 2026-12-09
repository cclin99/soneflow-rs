import csv, json, re
from verify import OUT, ROOT

def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
def put(name,text):(OUT/name).write_text(text.strip()+'\n',encoding='utf-8')
records=[json.loads(x) for x in (OUT/'commands.jsonl').read_text(encoding='utf-8').splitlines()]
byid={x['id']:x for x in records}
for key in ['fmt','lib-default','lib-internals','doctest-default','doctest-internals','integration-default','integration-internals','example-cli','hash-gate','hash-gate-base','simd-parity','stream-specific','ffi-test','ffi-arm-check','public-api','module-graph','arch-check','fnmetrics','ci-test-lists','tools-unittest','doc-pairs','references']:
    assert byid[key]['exit_code']==0,key
for r in records:
    if r['id'].startswith(('clippy-','msrv-retry-','ffi-msrv-retry-')):assert r['exit_code']==0,r['id']
metrics=read('metrics-comparison.json');lists=read('test-list-comparison.json');num=read('numerical-comparison.json');rv=read('riscv-diagnostic-comparison.json')
def totals(name):
    text=(OUT/'logs'/f'{name}.txt').read_text(encoding='utf-8')
    values=re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored',text)
    return [sum(int(v[i]) for v in values) for i in range(3)]
stats={k:totals(k) for k in ['lib-default','lib-internals','doctest-default','doctest-internals','integration-default','integration-internals','example-cli','ffi-test']}
put('test-outcomes.json',json.dumps(stats,indent=2))
listrows='\n'.join(f'| {k} | {v["baseline_count"]} | {v["head_count"]} | {len(v["removed"])} | {len(v["added"])} |' for k,v in lists.items())
metricrows='\n'.join(f'| `{x["file"].removeprefix("soneflow/src/")}`'+(' †' if x['whole_file_test'] else '')+f' | {x["code_lines_before"]} → {x["code_lines_after"]} | {x["product_functions_before"]} → {x["product_functions_after"]} |' for x in metrics['changed_files'])
criticalrows='\n'.join(f'| `{x["name"]}` | {x["before"]["cc"]:g}/{x["before"]["ploc"]:g} | {x["after"]["cc"]:g}/{x["after"]["ploc"]:g} |' for x in metrics['critical'])
numlines='\n'.join(num['simd-parity']['actual']+num['stream-specific']['actual'])
pc_en='''| PC-1 | Authorized by addendum §3: store4/load4/write4 are the required wrappers; all callers are in bounds. No blocker. |
| PC-2 | Extra AVX2 load/write slice checks are real; output gates pass. Performance is unmeasured and belongs to D. |
| PC-3 | The direct AVX2 due-hook test branch stays scalar on ARM. Coverage gap is disclosed; R10 covers part, R7's NL segment is not reached at C. Defer test expansion. |
| PC-4 | Remaining use_avx2 sites preserve disabled dispatch; coordinate them in D. |
| PC-5 | Remaining old expectations are unchanged; no added waiver. |
| PC-6 | nonlinear_with_backend is ploc 72/80. Monitor D's additional code. |
| PC-7 | ARM runtime unavailable; r3 remains a source-supported prediction. Obtain later workflow evidence before claiming ARM pass. |
| PC-8 | This round uses the mandated 639f7cd baseline; full riscv diagnostic locations match. Earlier 65b0edd offsets are irrelevant here. |
| PC-9 | upper must be positive and finite; current production callers satisfy that same x86/NEON precondition. No new assertion is required by C. |'''
pc_zh='''| PC-1 | 補遺 §3 已授權 store4/load4/write4；呼叫端偏移合法，非阻擋。 |
| PC-2 | AVX2 load/write 的額外 slice 邊界檢查確實存在；輸出閘門通過，效能留 D，未量測。 |
| PC-3 | 直接 AVX2 的 due-hook 測試分支在 ARM 仍 scalar；R10 涵蓋部分，C 的 R7 尚到不了 NL 段。揭露缺口，測試擴充留後續。 |
| PC-4 | 剩餘 use_avx2 呼叫保留關閉分派的狀態；D 開分派時一併處理。 |
| PC-5 | 其餘舊 expect 未變，沒有新增豁免。 |
| PC-6 | nonlinear_with_backend 的 ploc 是 72/80，D 須留意餘裕。 |
| PC-7 | ARM 未實跑；r3 是有讀碼支持的預測，等後續 workflow 逐支比對。 |
| PC-8 | 本輪依交辦用 639f7cd，riscv 全診斷含行欄一致；較早 65b0edd 的行號不是本輪判準。 |
| PC-9 | upper 須為正有限值，現有產品呼叫滿足與 x86 相同前提；C 未要求新增斷言。 |'''
user_en='''These commands are instructions for the user, and **were not executed by Astra**. Run only in the user's authorized material-bearing checkout; this acceptance clone lacks the private checker/materials.

| Working directory | User-only check | One-line command |
|---|---|---|
| checkout/soneflow | Annex B and validator, without skips or listing | `cargo test --test annexb --test annexb_validator` |
| checkout/soneflow | All five excluded golden suites | `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden` |
| checkout | MoSQITo material-dependent parity | `python -m pytest soneflow-py/tests/test_parity_mosqito.py` |
| checkout | E5.3 private material check | `python private/tools/iso_material_check.py --check` |

The user must record exit codes and final output; these results are pending. Material provisioning/regeneration tools (`tools/setup_env.sh`, `tools/gen_golden.py`, `tools/golden_manifest.py`) were also not invoked. They are not checks required for this local C verdict, and no instruction to regenerate frozen materials is implied. No `data/` programs, forbidden binary `--list`, benchmarks, remote CI, commits or pushes were run. ARM runtime, full CRAP/coverage, later D/E/F behavior and performance remain outside this round. The later disposable ARM workflow must compare r3's 23 tests individually and verify all ten E1.13 tests; no historical P1/P3 result substitutes for that run.'''
user_zh='''下列只交使用者本人執行，**Astra 沒有執行**。請在本人合法持有材料的完整 checkout 執行；本驗收 clone 沒有私有 checker／材料。

| 工作目錄 | 使用者項目 | 單行指令 |
|---|---|---|
| checkout/soneflow | Annex B 與 validator，不 skip、不 list | `cargo test --test annexb --test annexb_validator` |
| checkout/soneflow | 全部五支排除的 golden suite | `cargo test --features internals --test golden_core --test golden_dsp --test golden_zwst --test golden_zwtv --test stream_golden` |
| checkout | MoSQITo 材料相依 parity | `python -m pytest soneflow-py/tests/test_parity_mosqito.py` |
| checkout | E5.3 私有材料檢查 | `python private/tools/iso_material_check.py --check` |

請使用者留下結束碼與最後輸出；目前均未取得回報。`tools/setup_env.sh`、`tools/gen_golden.py`、`tools/golden_manifest.py` 也未執行；它們是材料準備／再生工具，非本輪 C 必跑檢查，本報告不要求重建凍結材料。未讀 data/、未對禁止的二進位做 --list、未跑 bench、遠端 CI、commit 或 push。ARM runtime、完整覆蓋率／CRAP、後續 D/E/F 與效能均不在本輪。後續拋棄式 ARM workflow 應逐支對照 r3 的 23 支並核實 E1.13 十支，不能用 P1/P3 歷史通過替代。'''
put('report.md',f'''
# Independent acceptance: WP4b step C

**PASS — 0 blockers, 2 documentation corrections, 9 parking-lot items.** This verdict covers only the local C acceptance authorized by ASTRA-BRIEF-C; it does not assert ARM runtime success or completion of WP4b.

Verifier: Astra (`gpt-6-astra`). Date: 2026-12-09 Asia/Taipei. Candidate: `99720bf1cff91ea4777c676b4a6398aa66ff7060`; baseline: `639f7cd`. Brief SHA-256 starts `44406285`; all 11 required input hashes match (`input-hashes.json`). Candidate tracked source and inputs remain unchanged; no commit/push.

## V1–V8 decision

| Gate | Result | Evidence and boundary |
|---|---|---|
| V1 scope | PASS | Exactly five specified commits; all protected-path diffs empty; dispatch remains off, levels scalar on ARM; frozen NEON values and bench labels unchanged. `logs/commits.txt`, `logs/protected-paths.txt`, static review. |
| V2 x86 | PASS | Required executable tests and tools completed; two lib configurations 191/191 each, doctests 29/29 each, integration 37+48 passed and two existing ignored entries, CLI 6, FFI 29. Hash/parity lines and all four test sets match. |
| V3 targets/MSRV | PASS | 12 x86/ARM Clippy configurations exit 0; all eight MSRV configurations pass after documented environment retries. Riscv lib 0/0; all-targets 101/101 exactly matches baseline's 14 diagnostics per feature. FFI ARM check 0. |
| V4 kernel mapping | PASS (static) | TOL 8 and NL 6 FMA call sites, operands, selections, lane order, alignment, interfaces, integer predicate and safety contracts correspond. P1 differences individually classified. No ARM execution claim. |
| V5 r3 | PASS (prediction review) | All 23 tests, all 26 fast_path sites and ten E1.13 contracts reviewed. Five turn green, 18 stay red, no additional red predicted. No selected-NEON stream versus scalar-batch bitwise test at C. |
| V6 shared/AVX2 diff | PASS | Exact merge_fault move; grouping, tail and zero-length shells preserve behavior; load/write/store helpers authorized by addendum §3; no unclassified arithmetic changes. |
| V7 counters/waivers | PASS | Isolated mutation returns 101, 189 pass and exactly the required two failures. No added allow/expect; two old header expectations removed; safety counts split between new code and old-debt cleanup. |
| V8 metrics | PASS | Product functions {metrics['product_total_before']}→{metrics['product_total_after']}; all CC≤15/ploc≤80. New implementation max CC 8/ploc 35; every changed file is below 550 non-test code lines. |

## Executed results and comparisons

PowerShell launched Python subprocesses with per-command environment overrides. Stable rustc 1.99.1 runs on x86_64-pc-windows-msvc; MSRV explicitly uses +1.88. Candidate/base/mutation have separate target directories. See `commands.jsonl`, `command-exit-codes.csv`, individual `logs/`, and `execution-notes.md` for retries and uncaptured preliminary attempts. Original environment failures are retained, not silently converted to passes.

The two asserted hash lines exactly match a newly executed baseline hash gate:

```text
{chr(10).join(num['hash-gate']['head'])}
```

All eight E1.3 lines are verbatim equal to frozen B2 lines (ordering may reflect parallel test output; each line is compared exactly):

```text
{numlines}
```

| Test list | Baseline | Candidate | Removed | Added |
|---|---|---|---|---|
{listrows}

`test-list-comparison.json` retains complete sets. `numerical-comparison.json` retains expected/actual lines. `riscv-diagnostic-comparison.json` retains both complete diagnostic sets including error code, path, line, column and message: thirteen E0433 errors in fp_environment plus the unchanged unused frames field at stream/env_tests.rs:30:5. Expected failure is comparative evidence, not riscv all-target support.

## Metrics

| Critical function | Before CC/ploc | After CC/ploc |
|---|---|---|
{criticalrows}

| Changed file (soneflow/src) | Non-test lexical code lines | Product functions |
|---|---|---|
{metricrows}

The maximum new implementation function is nonlinear_decay/neon.rs::advance_frame_checked (8/35); third_octave_levels/neon.rs::numeric_reason_mask also has CC 8 (ploc 23). The 627→707 total covers all three crates: soneflow 524→604, FFI 43→43, Python 60→60. Moved and renamed functions are separately identified in `metrics-comparison.json`; function identity comparison alone would count such functions as new. The complete before/after analyzer output is `fnmetrics-base.json` / `fnmetrics-head.json`. † marks whole test modules: lexical code_lines can count their helpers, but they have zero product functions and effective product lines. This retains the implementation report's counting convention while distinguishing actual test-only code.

## C proof-item crosswalk and static evidence

| Plan §6 C requirement | This round |
|---|---|
| Dispatch stays off | PASS, source/diff verified. |
| E3.2 x86 outputs unchanged after shared-helper move | PASS, asserted hash lines plus unchanged constants and exact E1.3 differences; no machine-code equivalence claim. |
| 2a / E1.7 | Implementation and compilation PASS; integer contract and expected transition reviewed. ARM FZ/FPSR execution remains pending by explicit brief scope. |
| E1.13 | Shared bodies preserved; x86 execution and both ARM cross builds PASS. All ten ARM green predictions have individual reasons in static review; actual ARM result pending. |

`static-review.md` is the detailed auditable argument for V1/V4–V7, including all 23 frozen predictions, all 26 call sites, all ten E1.13 names/reasons, P1 region mapping, AVX2 hunk classification and safety accounting. E4.6/E4.9 local checks pass; `arch_check --skip-crap` intentionally omits CRAP/coverage. E5.2 delivery redaction/integrity evidence is in `delivery-audit.md`; E5.3 remains user-only.

## Findings

No blocking source defect found. C1: implementation report §5.2 mixes source FMA sites with dynamic loop executions; correct TOL count is 4+4=8, with three section-body sites and one smoother site per method. C2: the same report's broad AVX2 NaN/no-flag statement should specify quiet NaN; signaling NaN can raise invalid. Neither changes the checked entry predicate or r3 verdict. Supplied reports were not edited.

| Parking item | Independent disposition |
|---|---|
{pc_en}

All parking items are nonblocking for the authorized local C scope; future action remains the user's decision.

## Unperformed work and user-only commands

{user_en}

The existing integration ignored tests, Windows-only hash printing, intentional CRAP skip, mutation warning, environment retries and redaction process are classified in `delivery-audit.md` / `execution-notes.md`. An ignored or excluded item is never counted as a passing ARM or material test.
''')
put('report.zh-TW.md',f'''
# WP4b 步驟 C 獨立驗收

**PASS：阻擋 0、更正 2、停車場 9。** 此判定限 ASTRA-BRIEF-C 授權的本機 C 驗收；不代表 ARM 已實跑通過，也不代表 WP4b 全部完成。

驗收者 Astra（`gpt-6-astra`）；日期 2026-12-09 Asia/Taipei。受驗 `99720bf1cff91ea4777c676b4a6398aa66ff7060`，基準 `639f7cd`。交辦 SHA-256 開頭 44406285，11 個必要檔案雜湊均符合（`input-hashes.json`）。受追蹤來源與 inputs 均未改，沒有 commit／push。

## V1–V8 結果

| 項目 | 判定 | 證據與界線 |
|---|---|---|
| V1 範圍 | PASS | 恰為指定五個 commit；保護路徑 diff 全空；分派關閉、ARM batch levels 仍 scalar，NEON 凍結值及 bench 標籤不變。見 commits/protected-paths 日誌及靜態審查。 |
| V2 x86 | PASS | 必跑測試及工具完成；lib 兩組各 191、doctest 各 29、整合 37＋48 通過與既有 2 ignored、CLI 6、FFI 29。雜湊／差值及四組測試集合完全對上。 |
| V3 targets/MSRV | PASS | x86／兩個 ARM 的 12 組 clippy 均 0；8 組 MSRV 經環境重跑均 0。riscv lib 為 0/0，all-targets 為預期 101/101，每組 14 診斷含行欄與基準相同。FFI ARM check 為 0。 |
| V4 kernel 對照 | PASS（靜態） | TOL 8、NL 6 個 FMA 呼叫點、運算元、選擇／比較、lane 順序、對齊、介面、整數 predicate 與 unsafe 前提相符；P1 差異逐段列明。沒有宣稱 ARM 實測。 |
| V5 r3 | PASS（預測審查） | 23 支逐支、26 個 fast_path 呼叫點、E1.13 十支均核對；5 轉綠、18 仍紅、預測新紅 0；C 沒有明確 NEON stream 與 scalar batch 的逐位元比較。 |
| V6 共用／AVX2 | PASS | merge_fault 原樣搬移；殼層分組、尾帶與空輸入行為相同；load/write/store 依補遺 §3 授權，無未分類算術變動。 |
| V7 計數器／豁免 | PASS | 隔離突變 exit 101，189 pass、恰為指定 2 fail；未新增 allow/expect，刪除兩個舊檔頭 expect；新碼與清舊債分列。 |
| V8 指標 | PASS | 產品函式 {metrics['product_total_before']}→{metrics['product_total_after']}；全數 CC≤15、ploc≤80；新實作最大 8/35，全部改動檔案的非測試行數≤550。 |

## 本輪執行與比較

PowerShell 透過 Python subprocess 設定交辦的環境變數。stable 為 rustc 1.99.1、host 為 x86_64-pc-windows-msvc，MSRV 明確用 +1.88。候選、基準與突變使用獨立 target 目錄。`commands.jsonl`、`command-exit-codes.csv`、`logs/` 保留命令、結束碼、環境、耗時與完整輸出；`execution-notes.md` 說明重跑及沒有捕捉到 Cargo 結束碼的前置嘗試。原始環境失敗沒有刪除或冒充通過。

兩行 hash asserted 與本輪新跑的基準逐字相同：

```text
{chr(10).join(num['hash-gate']['head'])}
```

E1.3 六行與串流比響度兩行均和 B2 凍結文字逐字一致（平行測試可能改變輸出先後，每行內容完整比較）：

```text
{numlines}
```

| 測試清單 | 基準 | 候選 | 消失 | 新增 |
|---|---|---|---|---|
{listrows}

完整集合在 `test-list-comparison.json`，差值在 `numerical-comparison.json`。`riscv-diagnostic-comparison.json` 保留兩邊完整錯誤碼、檔案、行、欄與訊息：fp_environment 的 13 條 E0433，加上 stream/env_tests.rs:30:5 的 frames 未讀。這是「沒有新增診斷」，不是宣稱 riscv all-targets 可用。

## 指標

| 指定函式 | 前 CC/ploc | 後 CC/ploc |
|---|---|---|
{criticalrows}

| 改動檔案（soneflow/src） | 非測試詞法行數 | 產品函式數 |
|---|---|---|
{metricrows}

新實作最大值是 nonlinear_decay/neon.rs::advance_frame_checked，CC 8、ploc 35；third_octave_levels/neon.rs::numeric_reason_mask 也同為 CC 8（ploc 23）。627→707 是三個 crate 總和：soneflow 524→604、FFI 43→43、Python 60→60。單用檔名＋函式名集合會把搬移／改名函式也算新增，`metrics-comparison.json` 另行分類。原始前後資料為 fnmetrics-base/head.json。† 代表整檔屬測試模組：詞法 code_lines 仍可能計入輔助函式，但產品函式／有效產品行數是 0。這保留實作者的計數算法並說清楚 test-only 分類。

## 計畫 C 證明項

| 第 6 節 C 列 | 本輪對應 |
|---|---|
| 不開分派 | PASS，來源與 diff 證明。 |
| E3.2 共用搬移後 x86 輸出不變 | PASS，asserted 雜湊、常數無變及差值逐字相同；不宣稱機器碼不變。 |
| 2a／E1.7 | 實作、交叉編譯及整數契約靜態判讀 PASS；ARM 的 FZ/FPSR 實跑依本輪明文範圍仍待後續。 |
| E1.13 | 共用本體不變、x86 實跑與兩 ARM 交叉編譯 PASS；十支各自預測理由見 static-review，ARM 實際結果待後續。 |

`static-review.md` 詳列 V1、V4–V7，包括 23 紅燈、26 呼叫點、十支 E1.13 名稱／理由、P1 區段對照、AVX2 每類 diff、安全註記分列。E4.6/E4.9 本輪本機檢查通過；arch_check 的 --skip-crap 明確略過覆蓋率／CRAP。E5.2 去識別化及完整性見 delivery-audit；E5.3 仍交使用者。

## 發現與停車場

阻擋 0。更正 C1：實作者 §5.2 混用 FMA 原始碼呼叫點與迴圈執行次數；正確是每方法 section 本體 3 處、smoother 本體 1 處，合計 4＋4＝8。更正 C2：同節 AVX2「NaN 不設旗標」應限定 quiet NaN；signaling NaN 可設 invalid。兩項不影響整數入口檢查或 r3 判定，未修改輸入報告。

| 停車場 | 獨立判讀 |
|---|---|
{pc_zh}

上述均非本輪 C 阻擋，後續是否處理由使用者逐項決定。

## 未做項目與使用者指令

{user_zh}

既有 ignored、Windows 僅印出的跨架構 hash、刻意略過的 CRAP、突變 dead_code、環境重跑及去識別化過程均於 delivery-audit／execution-notes 分類。排除或 ignored 不能當成 ARM 或材料測試通過。
''')
put('parking-lot.zh-TW.md','| 停車場 | 獨立判讀 |\n|---|---|\n'+pc_zh)
(ROOT/'tmp/user-only.zh-TW.txt').write_text(user_zh,encoding='utf-8')
print('bilingual reports generated from recorded evidence')
