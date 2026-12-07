from pathlib import Path
import json,re,hashlib,subprocess,os,tomllib,shlex
W=Path('<WORK_DIR>');R=W/'repo';P=W/'venv/Scripts/python.exe';E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e';O=R/'docs/verification/2026-12-06-ci-guards-stage1-r3-9ba105e'
def write(n,d): (E/n).write_text(d if isinstance(d,str) else json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
a=json.loads((W/'inputs/ci/run-47666744080-6beda5e.jobs.json').read_text());prev=json.loads((W/'inputs/ci/run-47662371535-9ba105e.jobs.json').read_text())
skipped=lambda a:[{'job':j['name'],'step':s['name'],'conclusion':s['conclusion']} for j in a['jobs'] for s in j['steps'] if s['conclusion']!='success']
summary={k:a[k] for k in ['conclusion','event','headSha','status']};summary['jobs']=[{k:j[k] for k in ['name','conclusion','status','url']} for j in a['jobs']];summary['job_count']=len(a['jobs']);summary['non_success_steps']=skipped(a);summary['non_success_steps_identical_to_r3']=skipped(a)==skipped(prev);summary['msrv_steps']=[{'job':j['name'],'steps':[s for s in j['steps'] if 'cargo check ' in s['name'] or 'rust-toolchain' in s['name']]} for j in a['jobs'] if j['name'].startswith('msrv')]
write('ci-summary.json',summary)
patterns={'ci-msrv-excerpts.txt':lambda j,s,t:j.startswith('msrv') and ('cargo check ' in t or 'Finished' in t or 'rustc 1.88' in t or '1.88.0' in t and 'installed' in t), 'ci-tools-excerpts.txt':lambda j,s,t:j=='tools' and ('tools.test_ci_test_lists.' in t or re.search(r'Ran \d+ tests|ci_test_lists: ok|\bOK\s*$',t)), 'ci-action-excerpts.txt':lambda j,s,t:j in ('arch','contracts') and ('actions/download-artifact@v7' in t and ('SHA:' in t or '##[group]' in t)), 'ci-warning-excerpts.txt':lambda j,s,t:j in ('arch','contracts','tools') and any(x in t for x in ('##[warning]','DeprecationWarning','Node.js 20','warning[','skipped','Skipped'))}
out={k:[] for k in patterns}
for n,line in enumerate((W/'inputs/ci/run-47666744080-6beda5e.log').open(encoding='utf-8'),1):
 p=line.split('\t',2)
 if len(p)!=3:continue
 j,s,t=p
 for key,match in patterns.items():
  if match(j,s,t):out[key].append(f'{n}: {line}')
for key,lines in out.items():write(key,''.join(lines))
raw=(W/'inputs/ci/run-47666744080-6beda5e.annotations.json').read_text(); write('ci-annotations.txt',raw); write('ci-annotations.json',[{'job_id':int(j),'annotations':json.loads(v)} for j,v in re.findall(r'job (\d+):\s*(\[.*?\])',raw,re.S)])
for name in ['reused-msrv187-summary.json','reused-license-canary.txt','reused-action-runtime.json']:
 write(name,(O/name).read_text(encoding='utf-8'))
write('reused-evidence.json',{'source_round':'2026-12-06-ci-guards-stage1-r3-9ba105e','files':{n:hashlib.sha256((O/n).read_bytes()).hexdigest() for n in ['reused-msrv187-summary.json','reused-license-canary.txt','reused-action-runtime.json']},'meaning':'Historical MSRV 1.87 failure and BSD-2-Clause removal canary reused; not rerun. Current .github, deny.toml, Cargo.lock match first-round 0608a70. Action metadata reused only after current CI resolved same immutable SHA.'})
source=(R/'tools/ci_test_lists.py').read_text(encoding='utf-8').splitlines();write('source-docstring.txt','\n'.join(f'{i+1}: {s}' for i,s in enumerate(source[:81]))+'\n');write('source-review-excerpts.txt','\n'.join(f'{i+1}: {source[i]}' for a,b in [(117,159),(393,427),(428,504),(505,542),(550,592)] for i in range(a-1,b))+'\n')
for name,a,b in [('CONTRIBUTING.md',66,81),('CHANGELOG.md',17,30)]:
 lines=(R/name).read_text(encoding='utf-8').splitlines();write('source-'+name+'.txt','\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,b))+'\n')
config=json.loads((E/'mixed-cargo-runner-command.json').read_text())
args=shlex.split(config['shell_command_in_mutation']);parsed=tomllib.loads(args[args.index('--config')+1]);write('mixed-config-parse.json',{'tomllib_parse_exit':0,'parsed':parsed,'shell_words':args,'notes':'No YAML package installed (availability exit 1); mutation uses existing literal-block form, no YAML-specific extension. No package installed.'})
print(json.dumps({'jobs':summary['job_count'],'conclusion':summary['conclusion'],'unchanged_skips':summary['non_success_steps_identical_to_r3'],'skipped_count':len(summary['non_success_steps']),'excerpts':{k:len(v) for k,v in out.items()}},indent=2))

