from pathlib import Path
import json,hashlib,re,subprocess,os,shutil
W=Path('<WORK_DIR>');R=W/'repo';P=W/'venv/Scripts/python.exe';E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e'
def write(n,d):(E/n).write_text(d if isinstance(d,str) else json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for name in ('report.md','report.zh-TW.md'):
 p=E/name;p.write_text(p.read_text(encoding='utf-8').replace(':420-422',':423-424'),encoding='utf-8')
a=json.loads((W/'inputs/ci/run-47666744080-6beda5e.jobs.json').read_text());write('mixed-baseline-library-job.json',[{'job':j['name'],'step':s['name'],'conclusion':s['conclusion']} for j in a['jobs'] if j['name']=='test (ubuntu-latest)' for s in j['steps'] if s['name']=='Run cargo test --lib'])
write('outer-command-log.md','''# Outer tool/PowerShell invocation ledger

All subprocess command/argv/exit details are in commands.json. Python script internal reads/writes are operations in that script, not unrecorded subprocesses. These outer invocations supplement that ledger (compound commands were read-only inspections except writes explicitly named below):

| Invocation | Exit |
|---|---:|
| Full BRIEF read | 0 |
| efficient-file-reading skill read | 0 |
| Nested AGENTS checks; directory names/input inventory; initial status/HEAD | 0 |
| Candidate diff/log and round 3 file inventory | 0 |
| Parser + round 3 report + CHANGELOG locations + redactor read | 0 |
| Parser targeted lines, CHANGELOG, empty-file diff, supplied jobs JSON and old replay helper read | 0 |
| apply_patch audit harness creation | 0 |
| Python tmp/r4_audit.py (subprocesses separately recorded) | 0 |
| CI command-location and reused evidence reads | 0 |
| Unit/deny tails, unit-test file header, tools workflow slice | 0 |
| Write/run tmp/r4_new.py | 0 |
| New diff, Ran 0 output, unavailable YAML traceback read | 0 |
| Write/run tmp/r4_ci.py first attempt; attempted missing annotation output read | 1 |
| Raw annotations, manifest metadata, selected tools host/Python log reads | 0 |
| Correct annotation fragment parser and rerun tmp/r4_ci.py; metadata grep | 0 |
| Write/run tmp/r4_ci_finish.py | 0 |
| Write/run tmp/r4_reports.py | 0 |
| Source reference checks, CONTRIBUTING, prerequisite/action/deny excerpts | 0 |
| CI job metadata for baseline cargo test --lib; log search with no matches | 0 |
| This finalization script invocation | See finalization-console.txt and delivery-audit.json |

The first annotation parser failed before producing its annotation output (exit 1, JSONDecodeError): source is labeled JSON fragments, not one JSON document. Recovery was inspection-script-only; no candidate source repair. The YAML availability subprocess failed (exit 1, ModuleNotFoundError), separately in commands.json. No setup/install performed.

Official Cargo configuration webpage calls (open/find) succeeded as web retrievals; process exit codes do not apply. Findings cited in semantic-sources.md. Exploratory alias documentation was read but no alias mutation/command was executed. No hidden extra probe matrix.
''')
for src in ('r4_audit.py','r4_new.py','r4_ci.py','r4_ci_finish.py','r4_reports.py'):
 write('audit-'+src,(W/'tmp'/src).read_text(encoding='utf-8-sig'))
records=json.loads((E/'commands.json').read_text(encoding='utf-8'))
def safe(s):return str(s).replace(str(P),'<WORK_DIR>/venv/Scripts/python.exe').replace(str(W),'<WORK_DIR>').replace(W.as_posix(),'<WORK_DIR>')
def run(n,args,cwd=R):
 args=list(map(str,args));p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'});write(n+'.txt',safe(p.stdout));records.append(dict(name=n,argv=[safe(x) for x in args],cwd=safe(cwd),exit_code=p.returncode));write('commands.json',[{**r,'argv':[safe(x) for x in r['argv']],'cwd':safe(r['cwd'])} for r in records]);print(n,p.returncode,flush=True);return p.returncode,p.stdout
run('status-final',['git','status','--porcelain'])
assert run('tracked-diff-final',['git','diff','--exit-code'])[0]==0
assert run('tracked-index-final',['git','diff','--cached','--exit-code'])[0]==0
start=json.loads((E/'prior-integrity-start.json').read_text(encoding='utf-8'));end={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in start};write('prior-integrity-end.json',end);assert start==end
write('prior-rounds-unchanged.json',{'checked_files':len(start),'unchanged':start==end,'scope':'All files in three prior delivery folders plus prior ASTRA-DONE*.md; content SHA-256 verified before and after. New r4 DONE excluded.'})
mut=json.loads((E/'replay-results.json').read_text());new=json.loads((E/'new-mutations.json').read_text());write('mutation-inventory.md','# Mutation inventory\n\nThirty prior mutations replayed from round 3: '+str(sum(bool(x['added_empty_files']) for x in mut))+' explicit empty-file cases; '+str(sum(x['apply_exit']==0 for x in mut))+' successfully applied patches. All 30 gate exits are 1 or 2. Three new cases below. Exact command records and diffs are retained.\n\n| Case | Exit | Interpretation |\n|---|---:|---|\n'+''.join(f"| {x['name']} | {x['exit_code']} | {'Rejected' if x['exit_code'] in (1,2) else 'R4-B1 silent pass'} |\n" for x in mut+new))
# Record final helper itself before redaction (reproduction source, not intended to run in place).
write('audit-r4_finalize.py',(W/'tmp/r4_finalize.py').read_text(encoding='utf-8-sig'))
# Final commands use placeholders from here; prior raw command paths are scrubbed by first pass.
assert run('redaction-pass',[P,'tools/redact_paths.py',E])[0]==0
assert run('redaction-check',[P,'tools/redact_paths.py','--check','--strict',E])[0]==0
# Check content encodings and known identifying absolute paths beyond the tool's summary.
invalid=[];paths=[]
for p in E.iterdir():
 if not p.is_file():continue
 try:t=p.read_text(encoding='utf-8')
 except UnicodeError:invalid.append(p.name);continue
 if re.search(r'(?i)[A-Z]:[\\/]soneflow-ci1-acc|[A-Z]:[\\/]Users[\\/]',t):paths.append(p.name)
assert not invalid and not paths,(invalid,paths)
run('delivery-diff-review',['git','diff','--no-index','--stat','--','NUL',E/'report.md'])
# git --no-index returns 1 for differences by definition; report creation is expected.
done='''# ASTRA-DONE-r4

總判定：**FAIL，1 阻擋項 R4-B1**。固定受驗 commit `6beda5efd34b3598522e49c3ec9c40a31a058349`，獨立驗收者 GPT-6 Astra。

- R4-V1／V3／V4：PASS 回歸。19 CI jobs 成功；兩架構 MSRV 四條 check Finished；cargo-deny 四項 ok；六受保護路徑零差異；arch/contracts 無 Node.js 20 警告。
- R4-V2：FAIL。62/62 unittest、baseline exit 0、舊 mutation 30/30 拒絕；新 3 案中 1 案靜默通過。
- R4-V5：FAIL。C1、C2 已處理；C3 為歷史 mutation 計數筆誤，已記錄；全面執行保證仍被 B1 反證。
- 阻擋 R4-B1：含計入 unittest 的同一步驟內，未計入 Cargo 命令的 --config runner 不經參數白名單，可清空列入的測試模組。gate exit 0；archive scratch runner 示範後 Ran 0 / OK，gate 仍 exit 0。變異 CI 未執行，其 CI 效果是官方 Cargo 語意與 baseline metadata 支持的推論。
- 更正：C1–C3 狀態如上，無額外獨立更正項。停車場：既存 Buffer DEP0005（非 Node20）及 duplicate syn warning，未擴查。

交付：`repo/docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e/`，含中英報告、逐句核對、命令／mutation／CI 證據。兩次 redaction exit 0，--check --strict 無殘留、無 skipped；SHA256SUMS.json 涵蓋該資料夾所有檔案，僅排除其自身；DONE 為外部檔，SHA 記在 delivery-audit.json。前三輪交付與舊 DONE hash 全部未變，repo tracked/index diff 均空。

未做：ISO 材料處理、讀 data/ 的工具／測試、iso_material_check、本機 cargo check/test、pytest、代修、commit、push、變異 CI dispatch。未跑整組變異 unittest／CI；1.87 與 BSD-2-Clause 金絲雀及 action runtime metadata 明確沿用；本機 MSRV 是使用者回報。需要私人材料檢查時交使用者在完整私人 repo 執行：`python private/tools/iso_material_check.py --check`。

已遵守發現範圍內繞過即不再修正的停止條件；威脅模型後續決策交使用者。
'''
(W/'delivery/ASTRA-DONE-r4.md').write_text(done,encoding='utf-8')
write('delivery-audit.json',{'overall':'FAIL','blockers':['R4-B1'],'local_unittest_count':62,'old_mutations':30,'old_rejected':30,'new_mutations':3,'new_rejected':2,'new_silent_passes':1,'ci_jobs_success':19,'prior_files_unchanged':len(start),'tracked_diff_exit':0,'tracked_index_diff_exit':0,'redaction_pass_exit':0,'redaction_check_strict_exit':0,'encoding_failures':invalid,'manual_identifying_path_hits':paths,'skipped':0,'manifest_rule':'All files under this r4 delivery folder recursively, except SHA256SUMS.json itself. Generated after redaction. External DONE excluded from manifest and hashed separately below.','done_file':'delivery/ASTRA-DONE-r4.md','done_sha256':hashlib.sha256((W/'delivery/ASTRA-DONE-r4.md').read_bytes()).hexdigest(),'finalization_exit':0})
# All late text contains only relative paths/placeholders. Check again before hashing.
assert run('redaction-final',[P,'tools/redact_paths.py','--check','--strict',E])[0]==0
write('SHA256SUMS.json',{'algorithm':'SHA-256','excludes':['SHA256SUMS.json'],'files':{p.relative_to(E).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(E.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}})
m=json.loads((E/'SHA256SUMS.json').read_text());assert all(hashlib.sha256((E/n).read_bytes()).hexdigest()==h for n,h in m['files'].items())
print('FINAL',len(m['files']),'files hashed; prior',len(start),'unchanged; overall FAIL R4-B1',flush=True)
