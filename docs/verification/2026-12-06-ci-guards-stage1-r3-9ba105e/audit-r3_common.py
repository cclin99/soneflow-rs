from pathlib import Path
import subprocess,json,hashlib,tarfile,os,difflib,re,sys
W=Path(r'<WORK_DIR>'); R=W/'repo'; O=R/'docs/verification/2026-12-06-ci-guards-stage1-r3-9ba105e'; S=W/'tmp/r3-snapshot'; P=W/'venv/Scripts/python.exe'
records=json.loads((O/'commands.json').read_text(encoding='utf-8'))
def write(n,v):
 (O/n).write_text(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run(n,args,cwd=R):
 p=subprocess.run([str(x) for x in args],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 s=p.stdout.decode('utf-8',errors='replace'); write(n+'.txt',s)
 records.append(dict(name=n,command=[str(x) for x in args],cwd=str(cwd),exit_code=p.returncode,output=n+'.txt')); write('commands.json',records)
 print(n,p.returncode,s[-180:].replace('\n',' | '),flush=True); return p.returncode,s
prior=[R/'docs/verification/2026-12-06-ci-guards-stage1-0608a70',R/'docs/verification/2026-12-06-ci-guards-stage1-r2-127633a']
def oldhash():
 fs=[f for d in prior for f in d.rglob('*') if f.is_file()]+[W/'delivery/ASTRA-DONE.md',W/'delivery/ASTRA-DONE-r2.md']
 return {str(f.relative_to(W)):hashlib.sha256(f.read_bytes()).hexdigest() for f in fs}
