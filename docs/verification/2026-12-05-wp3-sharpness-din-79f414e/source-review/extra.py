import os
from runner import *
import re,json,ast,collections
S=OUT/'source-review';S.mkdir(exist_ok=True)
# Collect tests from each snapshot's own CI list; no prohibited suite is loaded.
collections={}
for label,base in [('old',ROOT/'perf-old'),('new',REPO)]:
    ci=(base/'.github/workflows/ci.yml').read_text(encoding='utf-8-sig')
    files=next(re.findall(r'"\$VP" -m pytest (.*?) -v',ci).__iter__()).split()
    run(f'pytest-collect-{label}',[PY,'-m','pytest',*files,'--collect-only','-q'],base/'soneflow-py')
    unit=re.search(r'python -m unittest -v (tools/test_arch_check.*?)\n',ci).group(1).split()
    if 'tools/test_list_tests.py' in ci:unit.append('tools/test_list_tests.py')
    code='import unittest,json; names='+repr([f[:-3].replace('/','.') for f in unit])+'; loader=unittest.TestLoader(); suites=[loader.loadTestsFromName(n) for n in names]; walk=lambda s: sum([walk(t) if isinstance(t,unittest.TestSuite) else [t.id()] for t in s],[]); print(json.dumps(sum([walk(s) for s in suites],[]),indent=2)); assert not loader.errors,loader.errors'
    _,out=run(f'unit-collect-{label}',[MQ,'-c',code],base);collections[label]=json.loads(out)
    # Explicit integration filenames in both lists (exclude the separately prohibited validator).
    names=sorted(set(re.findall(r'--test ([\w_]+)',ci)) - {'annexb_validator'})
    (S/f'integration-files-{label}.json').write_text(json.dumps(names,indent=2))
    _,out=run(f'integration-list-{label}',['cargo','test','--locked','--offline','--features','internals',*sum((['--test',n] for n in names),[]),'--','--list'],base/'soneflow',{'CARGO_TARGET_DIR':str(ROOT/f'target-list-{label}')})
(S/'unit-collection-comparison.json').write_text(json.dumps(dict(old_count=len(collections['old']),new_count=len(collections['new']),removed=sorted(set(collections['old'])-set(collections['new'])),added=sorted(set(collections['new'])-set(collections['old']))),indent=2))
run('unit-tools',[MQ,'-m','unittest','-v','tools/test_arch_check.py','tools/test_redact_paths.py','tools/test_env_guards.py','tools/test_public_api.py','tools/test_contract_tests.py','tools/test_fnmetrics.py','tools/test_module_graph.py','tools/test_gen_tables.py','tools/test_gen_sharpness_weights.py','tools/test_compare_sharpness_mosqito.py','tools/test_list_tests.py'])
run('t13-independent',[MQ,str(ROOT/'tmp/t13_independent.py')])
run('fnmetrics-json',[MQ,'tools/fnmetrics.py','--check','--out',str(OUT/'fnmetrics.json')])
# README examples: use exact fenced source. Rust target lies in this acceptance root.
readme=(REPO/'README.md').read_text(encoding='utf-8-sig');rustblocks=re.findall(r'```rust\n(.*?)```',readme,re.S);pyblocks=re.findall(r'```python\n(.*?)```',readme,re.S)
rust=next(b for b in rustblocks if 'sharpness_din_st' in b)
scratch=ROOT/'tmp/readme-example';(scratch/'src').mkdir(parents=True,exist_ok=True)
(scratch/'Cargo.toml').write_text('[package]\nname="wp3-readme-example"\nversion="0.0.0"\nedition="2021"\n[dependencies]\nsoneflow={path="../../repo/soneflow"}\n')
# From tmp/readme-example, repo is ../../repo.
(scratch/'src/main.rs').write_text(rust)
run('readme-rust',['cargo','check','--offline'],scratch)
py='\n'.join(b for b in pyblocks if 'import soneflow' in b or 'sharpness_din_st' in b)
(ROOT/'tmp/readme-example.py').write_text(py)
run('readme-python',[PY,str(ROOT/'tmp/readme-example.py')])
# Use the installed MSVC environment. No source mutations; object/exe output goes to tmp.
vs=r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\VsDevCmd.bat'
lines=['@echo off',f'call "{vs}" -arch=x64 -host_arch=x64','if errorlevel 1 exit /b %errorlevel%',f'set "PATH={ROOT / "target-check/release"};%PATH%"']
for name in ['smoke','quality_v1_smoke']:
    lines += [f'cl /nologo /W3 /I"{REPO / "soneflow-ffi/include"}" "{REPO / f"soneflow-ffi/tests/{name}.c"}" /Fo"{ROOT / f"tmp/{name}.obj"}" /Fe"{ROOT / f"tmp/{name}.exe"}" /link /LIBPATH:"{ROOT / "target-check/release"}" soneflow_ffi.dll.lib','if errorlevel 1 exit /b %errorlevel%',f'"{ROOT / f"tmp/{name}.exe"}"','if errorlevel 1 exit /b %errorlevel%']
(ROOT/'tmp/c-smoke.cmd').write_text('\n'.join(lines)+'\n')
run('c-smoke',['cmd.exe','/d','/c',str(ROOT/'tmp/c-smoke.cmd')],ROOT/'tmp')
run('py-contract-rust',['cargo','test','--offline','--locked','--test','py_contract_dump','--','--ignored','--nocapture'],REPO/'soneflow')
run('public-api-explicit-docdir',[PY,'../tools/public_api.py','--check','--doc-dir',str(ROOT/'target-check/doc/soneflow')],REPO/'soneflow')
run('final-repo-status',['git','status','--short'])
print('EXTRA COMPLETE')
