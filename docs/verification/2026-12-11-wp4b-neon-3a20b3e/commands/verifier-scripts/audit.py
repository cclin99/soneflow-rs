import subprocess,json,os,hashlib,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'repo'
OUT=ROOT/'tmp/evidence'
OUT.mkdir(parents=True,exist_ok=True)
def write(rel,data):
 p=OUT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def run(name,args,cwd=REPO,env=None,expect=(0,)):
 e=os.environ.copy();e.update(env or {})
 p=subprocess.run(args,cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 s=p.stdout.decode('utf-8',errors='replace')
 write('commands/'+name+'.log',f'COMMAND: {subprocess.list2cmdline(args)}\nCWD: {cwd}\nENV: {json.dumps(env or {})}\nEXIT: {p.returncode}\n\n'+s)
 print(name,'EXIT',p.returncode,flush=True)
 if p.returncode not in expect: print(s[-4000:]);raise RuntimeError(name)
 return s
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jobs(base):
 return {f[1]:(f[0],f[2] if len(f)>2 else None) for line in (base/'jobs.tsv').read_text().splitlines() if (f:=line.split('\t'))}
def clean(s):return re.sub(r'^\d{4}-\d\d-\d\dT\S+Z ?','',s,flags=re.M)
OLD=ROOT/'inputs/ci-round1/g-ci-48550249333';NEW=ROOT/'inputs/ci-fix/g-ci-48582400415'
C='3a20b3e5a20635f5921b255048e21157a7330b49';P='8224c17b44b46a5b9ecbc0cea357babcb7d369ef'
TEST='zwtv::batch_checked::tests::order5_batch_hooks_unhooked_first_block_fault_replays_from_start'
if __name__=='__main__':
 assert run('001-head',['git','rev-parse','HEAD']).strip()==C
 assert run('002-status',['git','status','--short']).strip()==''
 assert run('003-parent',['git','rev-parse',C+'^']).strip()==P
 assert run('004-name-status',['git','diff','--name-status',P,C]).strip()=='M\tsoneflow/src/zwtv/batch_checked/tests.rs'
 assert run('005-numstat',['git','diff','--numstat',P,C]).strip()=='65\t0\tsoneflow/src/zwtv/batch_checked/tests.rs'
 mod=run('006-module',['git','show',C+':soneflow/src/zwtv/batch_checked/mod.rs'])
 assert re.search(r'#\[cfg\(test\)\]\s*mod tests;',mod)
 run('007-test-declarations',['git','grep','-n','-E',r'mod tests|batch_checked',C,'--','soneflow/src/zwtv/batch_checked/mod.rs','soneflow/src/zwtv/mod.rs'])
 refs=run('008-path-includes',['git','grep','-n','-E',r'#\[path|include!\(',C,'--','soneflow','soneflow-ffi','soneflow-py'],expect=(0,1))
 assert not any('batch_checked/tests.rs' in line for line in refs.splitlines())
 diff=run('009-diff',['git','diff',P,C])
 adds='\n'.join(l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++'))
 assert adds.count('#[test]')==1 and len(re.findall(r'^fn ',adds,re.M))==1
 assert not re.search(r'\bpub\b|#\[cfg|#\[ignore|\bunsafe\b|#\[(?:allow|expect)\b',adds)
 oj,nj=jobs(OLD),jobs(NEW);assert set(oj)==set(nj) and len(nj)==19
 rows=[]
 for name,(jid,result) in nj.items():
  ns=clean((NEW/f'job-{jid}.log').read_text(encoding='utf-8-sig'))
  os_=clean((OLD/f'job-{oj[name][0]}.log').read_text(encoding='utf-8-sig'))
  checkout=re.findall(r"\[command\].* log -1 --format=%H\s*\n([0-9a-f]{40})",ns)
  assert checkout==[C],(name,checkout)
  h=lambda s:[l for l in s.splitlines() if re.search(r'0x[0-9a-fA-F]{16}(?![0-9a-fA-F])',l)]
  a=lambda s:[l for l in s.splitlines() if 'hash gate: asserted' in l]
  rows.append({'job':name,'job_id':jid,'result':result,'checkout':checkout,'hash_count':len(h(ns)),'hash_equal':h(ns)==h(os_),'hash_lines':h(ns),'asserted_count':len(a(ns)),'asserted_equal':a(ns)==a(os_),'asserted_lines':a(ns)})
 write('p3-ci-comparison.json',rows)
 assert all(r['hash_equal'] and r['asserted_equal'] and r['result']=='success' for r in rows)
 write('p3-summary.json',{'P3':'PASS','jobs':19,'hash_lines':sum(r['hash_count'] for r in rows),'asserted_lines':sum(r['asserted_count'] for r in rows)})
 write('input-verification.json',json.loads((ROOT/'tmp/input-verification.json').read_text()))
 print('P3 PASS',sum(r['hash_count'] for r in rows),sum(r['asserted_count'] for r in rows))
