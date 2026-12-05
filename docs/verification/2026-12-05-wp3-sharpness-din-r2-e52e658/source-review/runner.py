import os
from pathlib import Path
import subprocess,os,json,datetime,hashlib
ROOT=Path(os.environ['WP3_ACCEPTANCE_ROOT']);REPO=ROOT/'repo';E=ROOT/'tmp/r2/evidence';PY=str(ROOT/'venv-py/Scripts/python.exe')
os.environ.update(TEMP=str(ROOT/'tmp/r2'),TMP=str(ROOT/'tmp/r2'),PYTHONDONTWRITEBYTECODE='1')
def run(name,cmd,cwd=REPO):
 start=datetime.datetime.now().astimezone().isoformat();p=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);out=p.stdout.decode('utf-8',errors='replace');r=dict(name=name,command=cmd,cwd=str(cwd),start=start,end=datetime.datetime.now().astimezone().isoformat(),exit_code=p.returncode,tail=out.splitlines()[-16:]);(E/f'commands/{name}.json').write_text(json.dumps(r,indent=2));(E/f'commands/{name}.log').write_text(out,encoding='utf-8');print(name,'exit',p.returncode,flush=True);return p.returncode,out
def git(name,*args):return run(name,['git',*args])
def main():
 git('identity','rev-parse','HEAD');git('status-initial','status','--short');git('remotes','remote','-v')
 git('commits','log','--format=%H %s','79f414e..e52e658','--','.')
 git('changed-files','diff','--name-status','79f414e','e52e658','--','.')
 git('scope-stat','diff','--stat','79f414e','e52e658','--','.')
 git('documents-diff','diff','79f414e','e52e658','--','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','CHANGELOG.md')
 git('protected-unchanged','diff','--exit-code','79f414e','e52e658','--','soneflow','soneflow-ffi','soneflow-py','tools','.github','Cargo.toml','Cargo.lock','README.md','README.zh-TW.md','docs/ROADMAP.md','docs/ROADMAP.zh-TW.md')
 git('include-readers','grep','-n',r'include_str\|include_bytes','--','soneflow','soneflow-ffi','soneflow-py')
 git('document-readers','grep','-n',r'CHANGELOG\|BEHAVIOUR-CONTRACTS','--','.github','tools','soneflow-py/pyproject.toml','soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml')
 git('section-references','grep','-n',r'§7\|§8\|§9','--','docs',':!docs/verification','README.md','README.zh-TW.md')
 run('doc-pairs',[PY,'tools/doc_pairs.py','--check'])
 run('docs-strict',[PY,'tools/redact_paths.py','--check','--strict','docs'])
 hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'BRIEF-r2.md',ROOT/'inputs/reports/prereg.md',ROOT/'inputs2/ci/run-47482796209-e52e658.log',ROOT/'inputs2/ci/run-47482796209-e52e658.jobs.txt',ROOT/'delivery/2026-12-05-wp3-sharpness-din-79f414e/MANIFEST.sha256']}
 (E/'source-review/identities.json').write_text(json.dumps(hashes,indent=2))
if __name__=='__main__':main()
