import shutil,re,hashlib
api_target=ROOT/'tapi';api_target.mkdir(exist_ok=True)
if not (REPO/'target').exists():run('api-target-junction',['cmd','/c','mklink','/J',str(REPO/'target'),str(api_target)],ROOT)
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(api_target)
run('public-api',[PY,'tools/public_api.py','--check'],REPO,env)
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/'tffi')
run('ffi-test-panic',['cargo','test','--offline','--features','test-panic'],REPO/'soneflow-ffi',env)
run('ffi-release-build',['cargo','build','--offline','--release'],REPO/'soneflow-ffi',env)
compiler=json.loads((ROOT/'tmp-r2/msvc-env.json').read_text());env.update(compiler)
smoke=ROOT/'tmp-r2/c-smoke';smoke.mkdir(exist_ok=True)
dll=ROOT/'tffi/release/soneflow_ffi.dll'
if dll.is_file():shutil.copy2(dll,smoke/dll.name)
results=[]
for name in ['smoke','quality_v1_smoke']:
 cl=shutil.which('cl.exe',path=env['PATH']);p=run('c-compile-'+name,[cl,'/nologo','/W3','/Iinclude','tests\\'+name+'.c','/Fo'+str(smoke/(name+'.obj')),'/Fe'+str(smoke/(name+'.exe')),'/link','/LIBPATH:'+str(ROOT/'tffi/release'),'soneflow_ffi.dll.lib'],REPO/'soneflow-ffi',env,encoding='cp950')
 warnings=[l for l in p.stdout.decode('cp950',errors='replace').splitlines() if 'C4819' in l];item={'name':name,'compile_exit':p.returncode,'C4819':warnings,'source_stdout_sha256':hashlib.sha256(p.stdout).hexdigest()}
 if p.returncode==0:item['run_exit']=run('c-run-'+name,[str(smoke/(name+'.exe'))],REPO/'soneflow-ffi',env,encoding='cp950').returncode
 results.append(item)
(E/'c-smoke-summary.json').write_text(json.dumps({'codepage':950,'compiler':cl,'results':results},indent=2,ensure_ascii=False),encoding='utf-8')
