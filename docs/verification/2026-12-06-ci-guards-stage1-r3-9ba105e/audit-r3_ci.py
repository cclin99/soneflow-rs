from r3_common import *
ci_input=W/'inputs/ci/run-47662371535-9ba105e.jobs.json'; j=json.loads(ci_input.read_text()); logs=(W/'inputs/ci/run-47662371535-9ba105e.log').read_text(encoding='utf-8').splitlines(); summary={k:j[k] for k in ('conclusion','event','headSha','status')};summary['jobs']=[{k:x[k] for k in ('name','conclusion','status','databaseId','url')} for x in j['jobs']];summary['job_count']=len(j['jobs']);write('ci-summary.json',summary)
ex=[]; unittest=[];msrv=[];action=[]; warnings=[]
for n,line in enumerate(logs,1):
 job=line.split('\t',1)[0]
 if job=='tools' and any(x in line for x in ['tools.test_ci_test_lists.CiTestListGate.test_','Ran ','ci_test_lists: ok','FAILED','OK','skipped']):ex.append(f'{n}: {line}')
 if job.startswith('msrv') and any(x in line for x in ['cargo check','Finished','rustc 1.88','1.88.0']):msrv.append(f'{n}: {line}')
 if job in ('arch','contracts') and ('actions/download-artifact@' in line or 'Node.js 20' in line):action.append(f'{n}: {line}')
 if job in ('tools','arch','contracts') and ('##[warning]' in line or 'skipped' in line.lower()):warnings.append(f'{n}: {line}')
write('ci-tools-excerpts.txt','\n'.join(ex)+'\n');write('ci-msrv-excerpts.txt','\n'.join(msrv)+'\n');write('ci-action-excerpts.txt','\n'.join(action)+'\n');write('ci-warnings-excerpts.txt','\n'.join(warnings)+'\n')
write('ci-annotations.txt',(W/'inputs/ci/run-47662371535-9ba105e.annotations.json').read_text())
# Extract summaries only, do not execute historical commands.
old=json.loads((W/'inputs/ci/run-47649908798-29ac2ec.json').read_text());write('reused-msrv187-summary.json',{k:old.get(k) for k in ('databaseId','headSha','conclusion','event')}|{'msrv_jobs':[{k:x[k] for k in ('name','conclusion','status')} for x in old['jobs'] if x['name'].startswith('msrv')]})
write('input-sha256.json',{str(f.relative_to(W)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [W/'BRIEF-r3.md',ci_input,W/'inputs/ci/run-47662371535-9ba105e.log',W/'inputs/ci/run-47662371535-9ba105e.annotations.json',W/'inputs/ci/run-47649908798-29ac2ec.json']})
print('CI',summary['job_count'],{x['conclusion'] for x in j['jobs']});print('CI GATE TESTS',sum('tools.test_ci_test_lists.CiTestListGate.test_' in x for x in ex));print('\n'.join(x for x in ex if 'Ran ' in x or 'ci_test_lists: ok' in x));print('\n'.join(msrv[-15:]));print('WARNINGS',len(warnings))
# Historical license canary retained as explicitly reused evidence.
write('reused-license-canary.txt',(prior[0]/'canary-license.txt').read_text())
# Avoid cargo pager: ask cargo help subcommand, never cargo test/check.
os.environ['PAGER']='cat';os.environ['TERM']='dumb';run('cargo-test-help-no-pager',['cargo','help','test'],S)
