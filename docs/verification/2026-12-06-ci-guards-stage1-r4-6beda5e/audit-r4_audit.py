from pathlib import Path
import subprocess, json, hashlib, os, tarfile, re, difflib, sys
W=Path('<WORK_DIR>'); R=W/'repo'; P=W/'venv/Scripts/python.exe'
E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e'
E.mkdir(exist_ok=False)
OLD=[R/'docs/verification'/x for x in ['2026-12-06-ci-guards-stage1-0608a70','2026-12-06-ci-guards-stage1-r2-127633a','2026-12-06-ci-guards-stage1-r3-9ba105e']]
records=[]
def write(name,data):
    (E/name).write_text(data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run(name,args,cwd=R):
    args=list(map(str,args))
    p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},text=True,encoding='utf-8',errors='replace')
    write(name+'.txt',p.stdout); records.append(dict(name=name,argv=args,cwd=str(cwd),exit_code=p.returncode));write('commands.json',records)
    print(name,p.returncode,flush=True);return p.returncode,p.stdout
def prior_hashes():
    files=[f for d in OLD for f in d.rglob('*') if f.is_file()]
    files += list((W/'delivery').glob('ASTRA-DONE*.md'))
    return {str(f.relative_to(W)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files) if f.name!='ASTRA-DONE-r4.md'}
write('prior-integrity-start.json',prior_hashes())
write('bootstrap-commands.md','''# Bootstrap commands\nAll outer PowerShell/tool invocations before this harness exited 0.\n1. Get-Content BRIEF-r4.md -Raw: full brief read.\n2. Get-Content efficient-file-reading/SKILL.md -Raw: skill read.\n3. Test nested AGENTS.md paths tools, docs, docs/verification: none present; list verification directory names only and inputs/ci names; git status --porcelain; git rev-parse HEAD.\n4. git diff 9ba105e 6beda5e -- tools CONTRIBUTING.md; git log -1 --format=fuller; list only round 3 files.\n5. Read ci_test_lists.py, round 3 report, CHANGELOG Tools locations and redact_paths.py first 100 lines (tool output truncated; relevant parser sections reread in next command).\n6. Read ci_test_lists.py lines 394-603, CHANGELOG first 46 lines, round 3 empty-file metadata and replay harness; supplied jobs JSON was one physical line and output truncated, therefore parsed structurally later.\n7. apply_patch created this audit harness outside repo tracked content.\nParent preflight: BRIEF read; memory search with no relevant reliance; AGENTS at D:/, workspace and repo absent. Parent reported exits 0.\n''')
for name,args in [('head',['git','rev-parse','HEAD']),('status-start',['git','status','--porcelain']),('index-start',['git','diff','--cached','--exit-code']),('tracked-start',['git','diff','--exit-code']),('remotes',['git','remote','-v']),('commits',['git','log','--format=fuller','9ba105e..6beda5e']),('diff-r4',['git','diff','9ba105e','6beda5e','--','tools','CONTRIBUTING.md']),('diff-stat',['git','diff','9ba105e','6beda5e','--stat']),('workflow-regression',['git','diff','0608a70','6beda5e','--','.github','deny.toml','Cargo.lock'])]: run(name,args)
for i,path in enumerate(['soneflow/src','soneflow-ffi/src','soneflow-py/src','soneflow/public-api.txt','soneflow-ffi/include/','Cargo.lock'],1):run('protected-'+str(i),['git','diff','615d65b','6beda5e','--',path])
write('input-sha256.json',{str(f.relative_to(W)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [W/'BRIEF-r4.md',*sorted((W/'inputs/ci').glob('*47666744080*'))]})
write('candidate-source-sha256.json',{str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [R/'tools/ci_test_lists.py',R/'tools/test_ci_test_lists.py',R/'CONTRIBUTING.md',R/'CHANGELOG.md',R/'.github/workflows/ci.yml',R/'deny.toml',R/'Cargo.lock']})
run('unittest',[P,'-m','unittest','-v','tools/test_ci_test_lists.py'])
run('check',[P,'tools/ci_test_lists.py','--check'])
arc=W/'tmp/r4-6beda5e.tar'; S=W/'tmp/r4-6beda5e';S.mkdir(exist_ok=False)
run('archive',['git','archive','6beda5e','-o',arc])
with tarfile.open(arc) as tf:
    members=tf.getmembers(); bad=[m.name for m in members if m.name.split('/')[0] in ('data','private') or m.name.startswith('/') or '..' in Path(m.name).parts or m.issym() or m.islnk()]
    write('archive-policy.json',{'members':len(members),'blocked_members':bad,'policy':'Metadata checked before extraction; no data/private paths, links or escaping paths permitted.'})
    assert not bad
    tf.extractall(S,filter='data')
write('archive-extraction.txt','Python tarfile extraction completed, exit 0; archive metadata policy passed.\n')
ci=S/'.github/workflows/ci.yml'; original=ci.read_text(encoding='utf-8'); results=[]
for diff in sorted(OLD[2].glob('*-mutation.diff')):
    name='replay-'+diff.stem.removesuffix('-mutation'); body=diff.read_text(encoding='utf-8'); added=re.findall(r'Added empty file: ([^\r\n]+)',body); patch=body.split('Added empty file:')[0]
    write(name+'-mutation.diff',body);ci.write_text(original,encoding='utf-8'); applied=None
    if patch.strip():
        pf=W/'tmp/r4-current.patch';pf.write_text(patch,encoding='utf-8');applied,_=run(name+'-apply',['git','apply',pf],S);assert applied==0,name
    for f in added:
        p=S/f; assert not p.exists();p.write_bytes(b'')
    code,out=run(name,[P,'tools/ci_test_lists.py','--check'],S)
    results.append(dict(name=name,origin=str(diff.relative_to(R)),source_sha256=hashlib.sha256(diff.read_bytes()).hexdigest(),apply_exit=applied,added_empty_files=added,method='git apply plus explicit named empty file creation where metadata requires it',exit_code=code,passed=code in (1,2)))
    for f in added:(S/f).unlink()
ci.write_text(original,encoding='utf-8');write('replay-results.json',results)
print('REPLAY',len(results),sum(x['passed'] for x in results),flush=True)
run('deny-version',['cargo','deny','--version'])
run('deny',['cargo','deny','check','advisories','bans','licenses','sources'])
write('audit-phase1-complete.json',{'replay_total':len(results),'replay_rejected':sum(x['passed'] for x in results)})
