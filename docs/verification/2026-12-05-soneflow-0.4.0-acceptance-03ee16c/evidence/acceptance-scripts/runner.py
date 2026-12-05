import os, subprocess, sys, json, time, pathlib
ROOT=pathlib.Path(r'<WORK_DIR>'); REPO=ROOT/'repo'; OUT=REPO/'docs/verification/2026-12-05-soneflow-0.4.0-acceptance-03ee16c'; E=OUT/'evidence'; E.mkdir(parents=True,exist_ok=True)
os.environ['TEMP']=str(ROOT/'tmp'); os.environ['TMP']=str(ROOT/'tmp'); os.environ['CARGO_TARGET_DIR']=str(ROOT/'target'); os.environ.pop('HASH_GATE_DUMP_ONLY',None); os.environ.pop('VIRTUAL_ENV',None); os.environ['CARGO_NET_OFFLINE']='true'
PY=str(ROOT/'venv-py/Scripts/python.exe'); MOSQ=str(ROOT/'venv-mosq/Scripts/python.exe')
def run(name,args,cwd=REPO,env=None):
    print('START '+name,flush=True); start=time.time()
    with (E/(name+'.log')).open('wb') as log:
        p=subprocess.run(args,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,env=env)
    b=(E/(name+'.log')).read_bytes(); p.stdout=b
    rec={'name':name,'cwd':str(cwd),'argv':args,'exit':p.returncode,'seconds':round(time.time()-start,2),'tail':b.decode('utf-8',errors='replace').splitlines()[-12:]}
    with (ROOT/'tmp/commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
    print(json.dumps(rec,ensure_ascii=False),flush=True); return p
if __name__=='__main__':
    exec((ROOT/'tmp'/sys.argv[1]).read_text(encoding='utf-8-sig'))

