import pathlib,json,re,hashlib,subprocess,csv,collections,shutil
R=pathlib.Path(__file__).resolve().parent.parent; I=R/'inputs'; D=R/'repo/docs/verification/2026-12-10-wp4b-neon-8224c17'; sources={}
def read(p):
 p=pathlib.Path(p); b=p.read_bytes(); sources[str(p.relative_to(R)).replace('\\','/')]=hashlib.sha256(b).hexdigest(); return b.decode('utf-8-sig')
def save(p,x):
 p=D/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
def git(args,repo='repo'):
 p=subprocess.run(['git','-C',str(R/repo),*args],capture_output=True); record={'command':['git','-C',repo,*args],'exit_code':p.returncode,'stdout':p.stdout.decode('utf-8',errors='replace'),'stderr':p.stderr.decode('utf-8',errors='replace')}; commands.append(record);assert p.returncode==0,record;return p.stdout
commands=[]
ci=I/'ci/g-ci-48550249333'; jobs={name:ci/f'job-{num}.log' for num,name in [l.split('\t') for l in read(ci/'jobs.tsv').splitlines()]}; logs={k:read(v) for k,v in jobs.items()}
# Preserve exact test names and source line numbers; no inference from global job colour.
cirows=[]
for name,txt in logs.items():
 for n,l in enumerate(txt.splitlines(),1):
  if re.search(r'test .* \.\.\. (ok|ignored)|test result:|hash gate:|REQUIRE_NEON|REQUIRE_AVX2|HASH_GATE_DUMP_ONLY|public_api.py --check|semver-checks|Checked \[|Summary|doc_pairs|redact_paths|fnmetrics.py|arch_check.py|ci_test_lists.py|cbindgen|git diff|\d+ passed|contracts.*(ok|PASS)|contracts:|clean$|##\[error\]',l):
   cirows.append({'job':name,'source':str(jobs[name].relative_to(R)).replace('\\','/'),'line':n,'text':l})
save('ci-evidence.json',cirows)
save('ci-job-audit.json',[{'job':k,'job_id':jobs[k].stem[4:],'source_sha256':sources[str(jobs[k].relative_to(R)).replace('\\','/')],'error_annotations':[l for l in v.splitlines() if '##[error]' in l],'test_failed_summaries':[l for l in v.splitlines() if 'test result: FAILED.' in l],'cleanup': 'Cleaning up orphan processes' in v,'candidate_seen':'8224c17b44b46a5b9ecbc0cea357babcb7d369ef' in v} for k,v in logs.items()])
# E1.3 probe provenance and every printed error metric.
parent=git(['rev-parse','0c95d94^'],'e13-check').decode().strip();diff=git(['diff','--name-status','8224c17','0c95d94'],'e13-check').decode().strip();wf=git(['show','0c95d94:.github/workflows/e13-nocapture.yml'],'e13-check');wfin=(I/'e13-48558510837/workflow.yml').read_bytes();read(I/'e13-48558510837/workflow.yml')
assert parent=='8224c17b44b46a5b9ecbc0cea357babcb7d369ef';assert diff=='A\t.github/workflows/e13-nocapture.yml';assert wf==wfin
metrics=[]
for plat in ['ubuntu-24.04-arm','macos-15','ubuntu-latest']:
 for kind in ['simd_parity','lib']:
  p=I/f'e13-48558510837/e13-{plat}/e13-{kind}.log';txt=read(p)
  for m in re.finditer(r'(batch|stream) (n(?:_specific)?) (bursts|onset): max abs ([\deE.+-]+), max rel ([\deE.+-]+), worst diff/tol ([\deE.+-]+)',txt):
   metrics.append(dict(platform=plat,mode=m[1],output=m[2],signal=m[3],max_abs=float(m[4]),max_rel=float(m[5]),worst_ratio=float(m[6]),source=str(p.relative_to(R)).replace('\\','/')))
  assert ('2 passed; 0 failed' if kind=='simd_parity' else '1 passed; 0 failed') in txt
assert len(metrics)==24
assert [{k:v for k,v in x.items() if k not in ['platform','source']} for x in metrics if x['platform']=='ubuntu-latest']==[{k:v for k,v in x.items() if k not in ['platform','source']} for x in metrics if x['platform']=='ubuntu-24.04-arm']
save('e13-metrics.json',metrics); save('e13-provenance.json',{'parent':parent,'diff':diff,'workflow_identical':wf==wfin,'workflow_sha256':hashlib.sha256(wf).hexdigest(),'worst_ratio':max(x['worst_ratio'] for x in metrics)})
# Every reported NEON function; compare later with local fnmetrics inventory.
crap=ci/'artifacts/crap-report';entries=json.loads(read(crap/'crap.json'))['entries'];neon=[x for x in entries if x['file'].endswith('/neon.rs')]
assert len({x['file'] for x in neon})==3
save('coverage/gate-failures.json',[x for x in neon if x['coverage'] is None or x['coverage']<=0 or x['crap']>30])
for p in [crap/'lcov.info',crap/'lcov-aarch64/lcov.info',ci/'artifacts/lcov-aarch64/lcov.info']:read(p)
assert (crap/'lcov-aarch64/lcov.info').read_bytes()==(ci/'artifacts/lcov-aarch64/lcov.info').read_bytes()
assert (crap/'lcov-aarch64/lcov.info').stat().st_size>0
save('coverage/functions.json',neon);save('coverage/summary.json',[dict(file=f,count=len(a),highest_cc=max(x['cyclomatic'] for x in a),lowest_coverage=min(x['coverage'] for x in a if x['coverage'] is not None),highest_crap=max(x['crap'] for x in a)) for f in sorted({x['file'] for x in neon}) for a in [[x for x in neon if x['file']==f]]])
# Mutant scope, baseline and prediction joins from raw outcomes.
pred={int(m[1]):{'name':m[2].replace('\\|','|'),'prediction':m[3]} for m in re.finditer(r'^\| (\d+) \| `([^`]+)` \| ([^|]+)\|',read(I/'mutants/g-mutants/prediction.md'),re.M)}
def norm(s):return s.removeprefix('soneflow/src/')
byname={x['name']:n for n,x in pred.items()}; allout={}; base=[]
for tag,path in [('first',I/'mutants/g-mutants-48444368127'),('second',I/'mutants/g3b-48549374876')]:
 rows=[]
 for p in sorted(path.glob('mutants-shard-*/mutants.out/outcomes.json')):
  for o in json.loads(read(p))['outcomes']:
   if o['scenario']=='Baseline':base.append({'batch':tag,'shard':p.parts[-3],'summary':o['summary']});assert o['summary']=='Success';continue
   m=o['scenario']['Mutant'];n=byname[norm(m['name'])];log=read(p.parent/o['log_path']);rows.append({'number':n,'name':m['name'],'actual':o['summary'],'prediction':pred[n]['prediction'],'failed_tests':sorted(set(re.findall(r'^test (\S+) \.\.\. FAILED',log,re.M))),'source':str((p.parent/o['log_path']).relative_to(R)).replace('\\','/')})
 allout[tag]=rows
save('mutants/outcomes-and-predictions.json',allout);save('mutants/baselines.json',base)
missed={norm(x['name']) for x in allout['first'] if x['actual']=='MissedMutant'};scope={norm(l.strip()) for l in read(I/'mutants/G3-missed-26.txt').splitlines() if l.strip()};second={norm(x['name']) for x in allout['second']}
assert second==scope;assert len(second)==26;assert all(x['actual']=='CaughtMutant' for x in allout['second']);assert len(missed-second)==2
first=json.loads(read(R/'tmp/mutants-first-recount.json'));secondrec=json.loads(read(R/'tmp/mutants-second-recount.json'));names=set(first['names'])|set(secondrec['names']);assert len(names)==42
p2=[]
for name in sorted(names):
 row={'test':name}
 for job in ['test (ubuntu-24.04-arm)','coverage-aarch64']:
  hits=[i for i,l in enumerate(logs[job].splitlines(),1) if f'test {name} ... ok' in l];assert hits,(job,name);row[job]=hits
 p2.append(row)
save('mutants/catching-tests-final-ci.json',p2);save('mutants/summary.json',{'counts':{tag:dict(collections.Counter(x['actual'] for x in a)) for tag,a in allout.items()},'equivalent_remaining':sorted(missed-scope),'scope_exact':True,'first_lib_only':len(first['lo']),'second_lib_only':len(secondrec['lo']),'catching_tests':len(names)})
# E2.4 raw file names, round order, CSV agreement and one selected benchmark per arm.
bench=I/'bench/g-e24-48550255698/artifacts/bench-ab-macos-15-48550255698';csvrows=list(csv.DictReader(read(bench/'rounds.csv').splitlines()));checks=[]
for n in range(1,31):
 for side in ['old','new']:
  arm=bench/f'round-{n:02d}'/side;files=list(arm.glob('**/new/estimates.json'));assert len(files)==1
  expected='stream_push_10s_480chunk/'+('scalar' if side=='old' else 'neon');assert files[0].parent.parent.relative_to(arm).as_posix()==expected
  v=json.loads(read(files[0]))['median']['point_estimate'];row=next(x for x in csvrows if int(x['round'])==n and x['side']==side);assert float(row['median_ns'])==v;assert row['order']==('old-new' if n%2 else 'new-old');assert row['criterion_bench']==expected
  txt=read(arm/'criterion.log');selected=re.findall(r'^Benchmarking (.*): Warming up',txt,re.M);assert selected==[expected],selected
  checks.append({'round':n,'side':side,'bench':expected,'median_ns':v,'csv_equal':True,'one_benchmark':True})
save('performance/aarch64/raw-validation.json',checks)
# Requested git evidence (source only, never data).
for label,args in [('api-diff',['diff','943c6f5','8224c17','--','soneflow/public-api.txt']),('workflows',['ls-tree','--name-only','8224c17','.github/workflows/']),('step-a-rename',['show','--stat','142b6cc']),('step-a-api',['show','65b0edd','--','soneflow/src/lib.rs','soneflow/src/simd/mod.rs','soneflow/public-api.txt']),('e22-ancestor',['merge-base','--is-ancestor','623844d','8224c17']),('f-doc-diff',['diff','deedc3d','8224c17','--','README.md','README.zh-TW.md','CHANGELOG.md','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','docs/ROADMAP.md','docs/ROADMAP.zh-TW.md','soneflow/Cargo.toml','soneflow/src/lib.rs','soneflow/src/internals.rs','soneflow/tests/hash_gate.rs','soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py']),('g3b-tests-only',['diff','03e2d6c','8224c17','--','soneflow/src/zwtv/batch_checked/mod.rs']),('ffi-diff',['diff','943c6f5','8224c17','--','soneflow-ffi/src','soneflow-ffi/include','soneflow/src/error.rs'])]:
 b=git(args);(D/'commands'/f'{label}.txt').write_bytes(b)
save('commands/audit-git-commands.json',commands)
# Report source identity inventory, updated by later stages.
save('source-hashes.json',sources)
print('E1.3: 24 metric rows; probe exact. E1.12:',len(neon),'reported functions; coverage/gate-failures.json is authoritative. Mutants:',{k:dict(collections.Counter(x['actual'] for x in a)) for k,a in allout.items()},';42 catching tests confirmed. E2.4 raw validation:60 arms.')


