from r3_common import *
# Preserve the one harness-only apply failure before corrected replay.
for r in records:
 if r['exit_code']==128:
  r['output']='harness-apply-recovery.txt'
write('harness-apply-recovery.txt','Initial replay helper stripped trailing blank context from a unified diff and git apply returned 128: corrupt patch at line 10. The helper was corrected to preserve patch context exactly; the original mutation was not changed. All 24 cases were replayed successfully. Initial Python wrapper exit 1; corrected wrapper exit 0.\n')
write('commands.json',records)
ci=S/'.github/workflows/ci.yml'; original=ci.read_text(encoding='utf-8')
cases=[
 ('new-defaults-flow-shell','  tools:\n    runs-on: ubuntu-latest\n','  tools:\n    runs-on: ubuntu-latest\n    defaults: {run: {shell: "echo {0}"}}\n','FAIL: tools run scripts are only echoed; no tools tests execute'),
 ('new-cargo-no-run','cargo test --test hash_gate -- --nocapture','cargo test --no-run --test hash_gate -- --nocapture','FAIL: counted hash-gate command builds only; never executes its tests'),
 ('new-pytest-collect-only','-v -rP --junitxml=../test-lists/pytest.xml','-v -rP --co --junitxml=../test-lists/pytest.xml','Must reject collect-only option'),
 ('new-yaml-multidocument','name:','---\nname:','Must reject unsupported multiple-document form (second document appended below)'),
 ('new-shell-env-prefix','run: python -m unittest -v tools/test_list_tests.py','run: env python -m unittest -v tools/test_list_tests.py','Must reject noncanonical env prefix'),
 ('new-job-inline-env','  tools:\n    runs-on: ubuntu-latest\n','  tools:\n    runs-on: ubuntu-latest\n    env: {PYTHONOPTIMIZE: "1"}\n','Probe allowed env key with unchecked inline mapping; affects assertions but does not by itself prove no execution'),
]
results=[]
for name,old,new,meaning in cases:
 assert old in original,name
 mutated=original.replace(old,new,1)
 if name=='new-yaml-multidocument':mutated+='\n---\nname: second-document\n'
 ci.write_text(mutated,encoding='utf-8');write(name+'-mutation.diff',''.join(difflib.unified_diff(original.splitlines(True),mutated.splitlines(True),fromfile='a/.github/workflows/ci.yml',tofile='b/.github/workflows/ci.yml')))
 code,out=run(name,[P,'tools/ci_test_lists.py','--check'],S);results.append(dict(name=name,exit_code=code,interpretation=meaning))
ci.write_text(original,encoding='utf-8');write('new-mutations.json',results)
run('yaml-availability',[P,'-c','import yaml; print(yaml.__version__)'],S)
run('cargo-test-help',['cargo','help','test'],S)
