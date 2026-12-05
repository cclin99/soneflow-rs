import os, subprocess, sys, json, time, pathlib
ROOT=pathlib.Path(r'<WORK_DIR>'); REPO=ROOT/'repo'; PRIOR=REPO/'docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c'; OUT=REPO/'docs/verification/2026-12-05-soneflow-0.4.0-acceptance-r2-3601ef7'; E=OUT/'evidence'; E.mkdir(parents=True,exist_ok=True)
os.environ['TEMP']=str(ROOT/'tmp-r2'); os.environ['TMP']=str(ROOT/'tmp-r2'); os.environ['CARGO_TARGET_DIR']=str(ROOT/'target-r2');os.environ['CARGO_NET_OFFLINE']='true';os.environ.pop('HASH_GATE_DUMP_ONLY',None);os.environ.pop('VIRTUAL_ENV',None)
PY=str(ROOT/'venv-py/Scripts/python.exe');os.environ['PYO3_PYTHON']=PY
LEDGER=ROOT/'tmp-r2/commands.jsonl'
def run(name,args,cwd=REPO,env=None,encoding="utf-8"):
 print('START '+name,flush=True);start=time.time()
 with (E/(name+'.log')).open('wb') as f:p=subprocess.run(args,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env=env)
 p.stdout=(E/(name+'.log')).read_bytes()
 decoded=p.stdout.decode(encoding,errors='replace')
 if encoding!='utf-8':
  (ROOT/'tmp-r2'/(name+'.raw')).write_bytes(p.stdout);(E/(name+'.log')).write_text(decoded,encoding='utf-8')
 rec={'name':name,'cwd':str(cwd),'argv':args,'exit':p.returncode,'seconds':round(time.time()-start,2),'source_encoding':encoding,'tail':decoded.splitlines()[-15:]}
 with LEDGER.open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
 print(json.dumps(rec,ensure_ascii=False),flush=True);return p
if __name__=='__main__':exec((ROOT/'tmp-r2'/sys.argv[1]).read_text(encoding='utf-8-sig'))
