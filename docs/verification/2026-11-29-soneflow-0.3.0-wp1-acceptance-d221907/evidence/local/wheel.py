import subprocess,os,pathlib,json,time
b=pathlib.Path(r'<WORK_DIR>\work-local');r=b.parent/'repo';p=b/'venv/Scripts/python.exe'
env=os.environ.copy();env.update(CARGO_TARGET_DIR=str(b/'target'),TEMP=str(b/'tmp'),TMP=str(b/'tmp'),PIP_CACHE_DIR=str(b/'pip-cache'),HASH_GATE_DUMP_ONLY='0',REQUIRE_AVX2='1',PYTHONDONTWRITEBYTECODE='1')
# Wait for the existing sequential cargo runner to finish using this target.
while not (b/'logs/redact-docs.log').exists():time.sleep(5)
commands=[('wheel-build',[str(p),'-m','maturin','build','--release','--out',str(b/'wheel')],r/'soneflow-py')]
for name,args,cwd in commands:
 with (b/'logs'/f'{name}.log').open('w',encoding='utf8') as out:
  out.write(json.dumps({'argv':args,'cwd':str(cwd)})+'\n');out.flush();q=subprocess.run(args,cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT);out.write(f'\nEXIT_CODE={q.returncode}\n')
 print(name,q.returncode,flush=True)
wheels=list((b/'wheel').glob('*.whl'))
if len(wheels)!=1:raise RuntimeError('expected exactly one tested wheel')
for name,args,cwd in [('wheel-install',[str(p),'-m','pip','install',str(wheels[0])],b),('pytest',[str(p),'-m','pytest','-p','no:cacheprovider','tests/test_smoke.py','tests/test_stream.py','tests/test_quality_v1.py','-v','-rP'],r/'soneflow-py')]:
 with (b/'logs'/f'{name}.log').open('w',encoding='utf8') as out:
  out.write(json.dumps({'argv':args,'cwd':str(cwd),'HASH_GATE_DUMP_ONLY':'0','REQUIRE_AVX2':'1'})+'\n');out.flush();q=subprocess.run(args,cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT);out.write(f'\nEXIT_CODE={q.returncode}\n')
 print(name,q.returncode,flush=True)
