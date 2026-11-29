import subprocess, os, pathlib, json, time
base=pathlib.Path(r'<WORK_DIR>\work-local'); repo=base.parent/'repo'
env=os.environ.copy(); env.update(CARGO_TARGET_DIR=str(base/'target'),TEMP=str(base/'tmp'),TMP=str(base/'tmp'),TMPDIR=str(base/'tmp'),HASH_GATE_DUMP_ONLY='0',REQUIRE_AVX2='1',PYTHONDONTWRITEBYTECODE='1',PIP_CACHE_DIR=str(base/'pip-cache'))
commands=[]
def add(name,cwd,args): commands.append((name,cwd,args))
add('versions',repo,['rustc','-Vv'])
add('cbindgen-version',repo,['cbindgen','--version'])
add('hash-debug',repo/'soneflow',['cargo','test','--test','hash_gate','--','--nocapture'])
add('hash-release',repo/'soneflow',['cargo','test','--release','--test','hash_gate','--','--nocapture'])
for name,args in [('core-lib',['test','--lib']),('core-doc',['test','--doc']),('core-doc-internals',['test','--doc','--features','internals']),('core-example',['test','--example','cli']),('core-fmt',['fmt','--check']),('core-clippy',['clippy','--all-targets','--','-D','warnings']),('core-clippy-internals',['clippy','--all-targets','--features','internals','--','-D','warnings'])]: add(name,repo/'soneflow',['cargo']+args)
for name,features,tests in [('default',[],['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon']),('internals',['--features','internals'],['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps'])]:
 add('tests-'+name,repo/'soneflow',['cargo','test']+features+sum((['--test',t] for t in tests),[]))
add('doc-default',repo/'soneflow',['cargo','doc','--no-deps'])
add('public-api',repo,['python','tools/public_api.py','--doc-dir',str(base/'target/doc/soneflow'),'--check'])
add('doc-internals',repo/'soneflow',['cargo','doc','--no-deps','--features','internals'])
for name,args in [('ffi-test',['test','--features','test-panic']),('ffi-clippy',['clippy','--all-targets','--all-features','--','-D','warnings']),('ffi-release',['build','--release']),('py-test',['test','--lib']),('py-clippy',['clippy','--all-targets','--','-D','warnings'])]:add(name,repo/('soneflow-ffi' if name.startswith('ffi') else 'soneflow-py'),['cargo']+args)
add('header',repo/'soneflow-ffi',['cbindgen','--config','cbindgen.toml','--crate','soneflow-ffi','--output',str(base/'soneflow.h')])
for name,args in [('arch',['tools/arch_check.py','--skip-crap']),('fnmetrics',['tools/fnmetrics.py','--check']),('doc-pairs',['tools/doc_pairs.py','--check']),('contract-tests',['tools/contract_tests.py']),('redact-docs',['tools/redact_paths.py','--check','docs'])]:add(name,repo,['python']+args)
for name,cwd,args in commands:
 start=time.time()
 with (base/'logs'/f'{name}.log').open('w',encoding='utf8') as out:
  out.write(json.dumps({'cwd':str(cwd),'argv':args,'environment':{k:env[k] for k in ['CARGO_TARGET_DIR','TEMP','HASH_GATE_DUMP_ONLY','REQUIRE_AVX2']}},ensure_ascii=False)+'\n');out.flush()
  p=subprocess.run(args,cwd=cwd,env=dict(env,RUSTDOCFLAGS='-D warnings'),stdout=out,stderr=subprocess.STDOUT)
  out.write(f'\nEXIT_CODE={p.returncode}\n')
 result={'name':name,'argv':args,'cwd':str(cwd),'exit_code':p.returncode,'seconds':round(time.time()-start,2)}
 with (base/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(result)+'\n')
 print(json.dumps(result),flush=True)
