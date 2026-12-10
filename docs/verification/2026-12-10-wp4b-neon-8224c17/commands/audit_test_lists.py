import pathlib,json,re,hashlib
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'repo/docs/verification/2026-12-10-wp4b-neon-8224c17';ci=R/'inputs/ci/g-ci-48550249333';base=ci/'baseline-47720896812';maps=json.loads((D/'tests-lists/renamed-test-bodies.json').read_text());rename={x['old']:x['new'] for x in maps};results=[];hashes={}
def read(p):
 b=p.read_bytes();hashes[str(p.relative_to(R)).replace('\\','/')]=hashlib.sha256(b).hexdigest();return b.decode('utf-8-sig')
def jsonlist(p):
 a=[json.loads(l) for l in read(p).splitlines() if l];assert not any(x['ignored'] for x in a);return {x['test'] for x in a}
def compare(label,a,b,renames=True):
 missing=sorted(a-b);unexplained=sorted({rename.get(x,x) if renames else x for x in a}-b);results.append(dict(label=label,old_count=len(a),new_count=len(b),raw_missing=missing,unexplained_missing=unexplained,added=sorted(b-{rename.get(x,x) for x in a}),pass_gate=not unexplained));assert not unexplained,(label,unexplained)
for platform in ['ubuntu-latest','windows-latest','ubuntu-24.04-arm','macos-15']:
 a=jsonlist(base/f'artifacts/test-list-test-{platform}/lib.jsonl');b=jsonlist(ci/f'artifacts/test-list-test-{platform}/lib.jsonl');compare(platform+' CI default',a,b,platform in ['ubuntu-latest','windows-latest'])
mac=R/'inputs/mutants/g3b-48549374876/lib-lists-macos-15';files=sorted(mac.iterdir());parsed={}
for p in files:
 if p.suffix!='.txt':continue
 txt=read(p);names=[]
 for l in txt.splitlines():
  if not l:continue
  assert l.endswith(': test'),(p.name,l);names.append(l[:-6])
 if '-ignored' in p.name:assert not names,p
 parsed[p.name]=set(names)
for feat in ['default','internals']:
 oldkey='943c6f5fc21cf756eb212692c26515f090a1fcee-'+feat+'.txt';newkey='8224c17b44b46a5b9ecbc0cea357babcb7d369ef-'+feat+'.txt'
 compare('macos-15 raw '+feat,parsed[oldkey],parsed[newkey],False)
assert len(parsed)==8
assert parsed['943c6f5fc21cf756eb212692c26515f090a1fcee-default.txt']==jsonlist(base/'artifacts/test-list-test-macos-15/lib.jsonl')
assert parsed['8224c17b44b46a5b9ecbc0cea357babcb7d369ef-default.txt']==jsonlist(ci/'artifacts/test-list-test-macos-15/lib.jsonl')
# Isolate lib binary; retain all integration ignored names separately.
def logparse(p):
 txt=read(p);bins=[];cur=None
 for i,l in enumerate(txt.splitlines(),1):
  if re.search(r'Running (?:unittests src/lib.rs|`[^`]*out/soneflow-[0-9a-f]+`)',l):cur={'kind':'lib','tests':[],'ignored':[],'summaries':[],'line':i};bins.append(cur)
  elif re.search(r'Running (?:tests/|tests\\|`[^`]*out/)',l):cur={'kind':'integration','tests':[],'ignored':[],'summaries':[],'line':i,'running':l};bins.append(cur)
  m=re.search(r'\btest (\S+)(?: - should panic)? \.\.\. (ok|ignored)',l)
  if m and cur:
   cur['tests'].append(m[1]);
   if m[2]=='ignored':cur['ignored'].append(m[1])
  if 'test result:' in l and cur:cur['summaries'].append(l)
 libs=[x for x in bins if x['kind']=='lib'];assert libs,p;assert all(not x['ignored'] for x in libs)
 return set(x for b in libs for x in b['tests']),bins
jobpairs=[('ubuntu-24.04-arm',base/'job-146308070627-coverage-aarch64.log',ci/'job-149165033489.log'),('ubuntu-latest',base/'job-146308638911-arch.log',ci/'job-149166449068.log')];ignored=[]
for label,op,np in jobpairs:
 a,ab=logparse(op);b,bb=logparse(np);compare(label+' CI internals lib',a,b,label=='ubuntu-latest')
 ia=sorted(set(n for x in ab for n in x['ignored']));ib=sorted(set(n for x in bb for n in x['ignored']));ignored.append({'platform':label,'baseline':ia,'candidate':ib,'same':ia==ib,'lib_ignored':0,'baseline_lib_summaries':[x['summaries'] for x in ab if x['kind']=='lib'],'candidate_lib_summaries':[x['summaries'] for x in bb if x['kind']=='lib']})
local=[]
for feat,oldid,newid in [('default','013-lib-old-default','011-lib-new-default'),('internals','014-lib-old-internals','012-lib-new-internals')]:
 op=R/f'tmp/astra-commands/{oldid}.log';np=R/f'tmp/astra-commands/{newid}.log'
 if not op.exists() or not np.exists() or not (R/f'tmp/astra-commands/{oldid}.json').exists() or not (R/f'tmp/astra-commands/{newid}.json').exists():local.append('pending '+feat);continue
 a={l[:-6] for l in read(op).splitlines() if l.endswith(': test')};b={l[:-6] for l in read(np).splitlines() if l.endswith(': test')};compare('Windows local '+feat,a,b);assert a==jsonlist(base/'artifacts/test-list-test-windows-latest/lib.jsonl');assert b==jsonlist(ci/'artifacts/test-list-test-windows-latest/lib.jsonl');local.append('complete '+feat)
for name,obj in [('set-comparisons.json',results),('ignored-comparison.json',ignored),('list-source-hashes.json',hashes)]: (D/'tests-lists'/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
print([(x['label'],x['old_count'],x['new_count'],x['pass_gate']) for x in results]);print('local',local);print('ignored',ignored)

