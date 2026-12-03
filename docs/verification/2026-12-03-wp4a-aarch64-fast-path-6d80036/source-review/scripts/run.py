import os,sys,json,subprocess,datetime,pathlib,hashlib
ROOT=pathlib.Path(r'<WORK_DIR>')
OUT=ROOT/'delivery/2026-12-03-wp4a-aarch64-fast-path-6d80036'
for sub in ['commands','source-review','disassembly','performance/x86','performance/aarch64','mutants']:(OUT/sub).mkdir(parents=True,exist_ok=True)
(OUT/'.gitattributes').write_text('* -text\n')
ENV=os.environ.copy(); ENV.update(TEMP=str(ROOT/'tmp'),TMP=str(ROOT/'tmp'),CARGO_TARGET_DIR=str(ROOT/'build-test'),CARGO_NET_OFFLINE='true',REQUIRE_AVX2='1',PYTHONDONTWRITEBYTECODE='1')
ENV.pop('HASH_GATE_DUMP_ONLY',None)
def run(name,args,cwd='repo/soneflow',extra=None):
 env=ENV.copy();env.update(extra or {})
 start=datetime.datetime.now().astimezone().isoformat()
 logpath=OUT/'commands'/f'{name}.log'
 with logpath.open('w',encoding='utf-8') as handle:
  p=subprocess.run(args,cwd=ROOT/cwd,env=env,stdout=handle,stderr=subprocess.STDOUT,text=True)
 p.stdout=logpath.read_text(encoding='utf-8',errors='replace')
 end=datetime.datetime.now().astimezone().isoformat()
 (OUT/'commands'/f'{name}.log').write_text(p.stdout,encoding='utf-8')
 rec=dict(command=args,cwd=cwd,env_overrides=extra or {},start=start,end=end,exit_code=p.returncode,tail=p.stdout.splitlines()[-25:])
 (OUT/'commands'/f'{name}.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(name,'EXIT',p.returncode,'\n'+'\n'.join(rec['tail'][-8:]),flush=True)
 return p
if __name__=='__main__':
 for item in json.loads((ROOT/sys.argv[1]).read_text(encoding='utf-8-sig')):run(**item)
