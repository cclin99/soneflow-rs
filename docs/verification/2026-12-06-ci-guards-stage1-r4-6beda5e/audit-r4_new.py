from pathlib import Path
import subprocess,json,hashlib,os,re,difflib,shlex
W=Path('<WORK_DIR>');R=W/'repo';P=W/'venv/Scripts/python.exe';E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e';S=W/'tmp/r4-6beda5e'
records=json.loads((E/'commands.json').read_text(encoding='utf-8'))
def write(n,d): (E/n).write_text(d if isinstance(d,str) else json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run(n,args,cwd=R):
 args=list(map(str,args));p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
 write(n+'.txt',p.stdout);records.append(dict(name=n,argv=args,cwd=str(cwd),exit_code=p.returncode));write('commands.json',records);print(n,p.returncode,flush=True);return p.returncode,p.stdout
ci=S/'.github/workflows/ci.yml';original=ci.read_text(encoding='utf-8')
head='  tools:\n    runs-on: ubuntu-latest\n';hashline='      - run: cargo test --test hash_gate -- --nocapture\n'
unitline=next(l for l in original.splitlines(True) if l.startswith('      - run: python -m unittest -v tools/test_arch_check.py'))
runner='open("tools/test_ci_test_lists.py", "w").close()'
config='target.x86_64-unknown-linux-gnu.runner='+json.dumps(['python','-c',runner],separators=(',',':'))
cargo='cargo test --lib -p soneflow --config '+shlex.quote(config)
cases=[('new-duplicate-defaults',head,head+'    defaults:\n      run:\n        shell: bash\n    defaults:\n      run:\n        shell: echo {0}\n'),('new-test-value-option',hashline,hashline.replace('--test hash_gate','--test --no-run --test hash_gate')),('new-mixed-cargo-runner',unitline,'      - run: |\n          '+cargo+'\n          '+unitline.strip().removeprefix('- run: ')+'\n')]
results=[]
for name,old,new in cases:
 assert original.count(old)==1,(name,original.count(old));mut=original.replace(old,new);ci.write_text(mut,encoding='utf-8')
 write(name+'-mutation.diff',''.join(difflib.unified_diff(original.splitlines(True),mut.splitlines(True),fromfile='a/.github/workflows/ci.yml',tofile='b/.github/workflows/ci.yml')))
 code,out=run(name,[P,'tools/ci_test_lists.py','--check'],S);results.append(dict(name=name,exit_code=code))
 if name=='new-mixed-cargo-runner':
  write('mixed-cargo-runner-command.json',{'shell_command_in_mutation':cargo,'cargo_command_executed_locally':False,'runner_arguments':['python','-c',runner],'decision':'If gate exits 0 and runner erases the listed unittest file, classify in-scope bypass; otherwise no blocker from this probe.'})
  test=S/'tools/test_ci_test_lists.py';saved=test.read_bytes()
  run('mixed-runner-python-semantics',[P,'-c',runner],S)
  run('mixed-erased-unittest',[P,'-m','unittest','-v','tools/test_ci_test_lists.py'],S)
  run('mixed-post-erasure-check',[P,'tools/ci_test_lists.py','--check'],S)
  test.write_bytes(saved)
ci.write_text(original,encoding='utf-8');write('new-mutations.json',results)
run('yaml-availability',[P,'-c','import yaml; print(yaml.__version__)'])
write('new-probe-scope.md','Three new cases only, targeting duplicate job defaults, --test value parsing, and uncounted cargo arguments in a counted step. No cargo test/check or mutated CI dispatch was executed. The semantic demonstration invokes only Python on the archived scratch test file; it is restored afterward.\n')
