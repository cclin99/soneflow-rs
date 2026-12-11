import os,sys,pathlib,subprocess,json,datetime,hashlib
_here=pathlib.Path(__file__).resolve()
ROOT=pathlib.Path(os.environ.get('SONEFLOW_ACCEPTANCE_ROOT',str(_here.parents[1] if _here.parent.name=='tmp' else _here.parents[5])))
REPO=ROOT/'repo'
OUT=REPO/'docs/verification/2026-12-11-soneflow-0.5.0-acceptance-7630d0d'
EV=OUT/'evidence'
EV.mkdir(parents=True,exist_ok=True)
PY=ROOT/'venv-py/Scripts/python.exe'
ENV=os.environ.copy()
ENV.update(TEMP=str(ROOT/'tmp'),TMP=str(ROOT/'tmp'),CARGO_TARGET_DIR=str(ROOT/'tc'),CARGO_NET_OFFLINE='true',PYO3_PYTHON=str(PY),PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8')
ENV['PATH']=str(ROOT/'tools/bin')+os.pathsep+ENV['PATH']
ENV.pop('VIRTUAL_ENV',None)
ENV.pop('HASH_GATE_DUMP_ONLY',None)
def run(label,args,cwd=REPO,env=None,show=True):
    env=env or ENV
    start=datetime.datetime.now(datetime.timezone.utc).isoformat()
    p=subprocess.run([str(x) for x in args],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    raw=p.stdout.decode('utf-8',errors='replace')
    log=EV/(label+'.txt')
    log.write_text(raw,encoding='utf-8')
    entry={'id':label,'cwd':str(cwd),'argv':[str(x) for x in args],'environment':{k:env.get(k,'<unset>') for k in ['TEMP','TMP','CARGO_TARGET_DIR','CARGO_NET_OFFLINE','PYO3_PYTHON','VIRTUAL_ENV','HASH_GATE_DUMP_ONLY']},'started_utc':start,'ended_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exit_code':p.returncode,'output':'evidence/'+log.name,'tail':raw.splitlines()[-12:]}
    with (ROOT/'tmp/command-ledger.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(entry,ensure_ascii=False)+'\n')
    if show: print(label,'exit=',p.returncode,'\n'+'\n'.join(raw.splitlines()[-8:]),flush=True)
    return p.returncode,raw
def git(label,*args):return run(label,['git',*args])
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
