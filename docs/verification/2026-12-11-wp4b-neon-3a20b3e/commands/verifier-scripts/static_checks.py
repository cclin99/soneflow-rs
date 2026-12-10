from audit import *
R1=ROOT/'inputs/round1/2026-12-10-wp4b-neon-8224c17'
crap=NEW/'artifacts/crap-report/crap.json'
entries=json.loads(crap.read_text())['entries']
for e in entries:e['file']=e['file'].split('/soneflow-rs/soneflow-rs/')[-1]
neon=[e for e in entries if e['file'].endswith('/neon.rs')]
oldrows={}
for l in (R1/'coverage/functions.md').read_text().splitlines():
 if l.startswith('|soneflow/'):
  f,n,line,cc,cov,cr=l.strip('|').split('|');oldrows[(f,n,int(line))]=(float(cc),float(cov),float(cr))
assert len(neon)==len(oldrows)==86
assert {(e['file'],e['function'],e['line']) for e in neon}==set(oldrows)
assert all(e['coverage'] is not None and e['coverage']>0 and e['crap']<=30 for e in neon)
summ=[]
for f in sorted({e['file'] for e in neon}):
 rows=[e for e in neon if e['file']==f]
 summ.append({'file':f,'functions':len(rows),'max_CC':max(e['cyclomatic'] for e in rows),'min_coverage':min(e['coverage'] for e in rows),'max_CRAP':max(e['crap'] for e in rows)})
write('coverage/summary.json',summ)
md='# Per-function alignment / 逐函式對齊\n\n86/86 names and start lines match the first-round inventory. Coverage is a percentage in both JSON and this table.\n\n|File|Function|Line|CC|Old coverage %|New coverage %|CRAP|Alignment|\n|---|---|---:|---:|---:|---:|---:|---|\n'
for e in sorted(neon,key=lambda e:(e['file'],e['line'])):
 key=(e['file'],e['function'],e['line']);md+=f"|{e['file']}|{e['function']}|{e['line']}|{e['cyclomatic']}|{oldrows[key][1]}|{e['coverage']:.9f}|{e['crap']:.9f}|MATCH|\n"
write('coverage/functions.md',md)
rec=[e for e in entries if e['function'] in ('levels_cold_replay_reconstruct','levels_scalar_cold_replay_reconstruct')]
assert len(rec)==3 and all(e['coverage']>0 for e in rec)
write('coverage/reconstruct.json',rec)
arm=NEW/'artifacts/crap-report/lcov-aarch64/lcov.info';stand=NEW/'artifacts/lcov-aarch64/lcov.info'
assert arm.stat().st_size>0 and sh(arm)==sh(stand)
section=next(s for s in arm.read_text().split('end_of_record') if 'SF:' in s and '/batch_checked/neon.rs\n' in s)
fn=[l for l in section.splitlines() if ('levels_cold_replay_reconstruct' in l and l.startswith(('FN:','FNDA:'))) or l.startswith('DA:223,')]
assert any(l.startswith('FNDA:') and int(l.split(',')[0][5:])>0 for l in fn)
write('coverage/arm-lcov-evidence.txt','\n'.join(fn)+'\n')
write('coverage/source-hashes.json',{str(p.relative_to(ROOT)).replace('\\','/'):sh(p) for p in [crap,NEW/'artifacts/crap-report/lcov.info',arm,stand]})
six=['test (ubuntu-24.04-arm)','test (macos-15)','test (ubuntu-latest)','test (windows-latest)','coverage-aarch64','arch']
evidence={}
for name,(jid,result) in jobs(NEW).items():
 p=NEW/f'job-{jid}.log';lines=p.read_text(encoding='utf-8-sig').splitlines();snips=[]
 for i,l in enumerate(lines,1):
  if TEST+' ... ok' in l or re.search(r'fnmetrics.py --check|arch_check.py --crap|ci_test_lists.py --check|cargo clippy|\b(?:violations|PASSED|PASS|All checks|all checks|0 errors)\b',l):snips.append({'line':i,'text':clean(l)})
 if name in six:assert sum(TEST+' ... ok' in x['text'] for x in snips)==1,name
 assert not any('##[error]' in l for l in lines),name
 evidence[name]={'job':jid,'conclusion':result,'log_sha256':sh(p),'excerpts':snips,'tail':[clean(l) for l in lines[-5:]]}
write('ci-evidence.json',evidence)
mac=ROOT/'maclist-check';source=ROOT/'inputs/maclist-48585680811'
if not (mac/'.git').exists():run('040-mac-clone',['git','clone','--no-checkout','repo','maclist-check'],cwd=ROOT)
run('041-mac-fetch',['git','fetch','../inputs/maclist-48585680811/probe-b42a5ef.bundle','refs/heads/probe/wp4b-maclist2'],cwd=mac)
B='b42a5ef68e22df188d36f0512d039f887ae63418'
assert run('042-mac-parent',['git','rev-parse',B+'^'],cwd=mac).strip()==C
assert run('043-mac-diff',['git','diff','--name-status',C,B],cwd=mac).splitlines()==['A\t.github/lib-list-commits.txt','A\t.github/workflows/maclist-wp4b.yml']
run('044-mac-workflow',['git','show',B+':.github/workflows/maclist-wp4b.yml'],cwd=mac)
raw=subprocess.run(['git','show',B+':.github/workflows/maclist-wp4b.yml'],cwd=mac,capture_output=True,check=True).stdout
assert raw==(source/'workflow.yml').read_bytes()
assert run('045-mac-commits',['git','show',B+':.github/lib-list-commits.txt'],cwd=mac).splitlines()==[P,C]
ml=clean((source/'job-149291311132.log').read_text(encoding='utf-8-sig'))
assert len(jobs(source))==1 and all(v[1]=='success' for v in jobs(source).values())
assert re.search(r'^arm64$',ml,re.M) and re.search(r'^rustc \d',ml,re.M)
assert P in ml and C in ml and B in ml
write('tests-lists/mac-provenance.json',{'probe':B,'parent':C,'workflow_byte_identical':True,'workflow_sha256':sh(source/'workflow.yml'),'job':'149291311132','conclusion':'success','excerpts':[l for l in ml.splitlines() if re.search(r'arm64|rustc [0-9]|host:|commit-hash:|^8224c17 |^3a20b3e |log -1 --format|^b42a5ef',l)]})
print('STATIC PASS',json.dumps(summ),flush=True)
