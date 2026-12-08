from pathlib import Path
import subprocess, json, os, time, hashlib
ROOT=Path(os.environ['WP4B_ACC_ROOT'])
REPO=ROOT/'repo'
OUT=REPO/'docs/verification/2026-12-08-wp4b-step-b-ba5c85c'
def run(name,args,cwd=REPO,env=None):
    e=os.environ.copy(); e.update({'TMP':str(ROOT/'tmp'),'TEMP':str(ROOT/'tmp'),'CARGO_NET_OFFLINE':'true'}); e.update(env or {})
    completed={json.loads(x)['id'] for x in (OUT/'commands.jsonl').read_text(encoding='utf-8').splitlines() if json.loads(x)['exit_code']==0} if (OUT/'commands.jsonl').exists() else set()
    if name in completed:return 0,(OUT/'logs'/f'{name}.txt').read_text(encoding='utf-8')
    started=time.strftime('%Y-%m-%dT%H:%M:%S%z')
    with (OUT/'logs'/f'{name}.txt').open('wb') as stream:
      p=subprocess.run(args,cwd=cwd,env=e,stdout=stream,stderr=subprocess.STDOUT)
    text=(OUT/'logs'/f'{name}.txt').read_text(encoding='utf-8',errors='replace')
    (OUT/'logs'/f'{name}.txt').write_text(text,encoding='utf-8')
    rec={'id':name,'cwd':str(cwd.relative_to(ROOT)),'argv':args,'env':env or {},'exit_code':p.returncode,'started':started,'log':f'logs/{name}.txt'}
    with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
    print(name,p.returncode, text[-250:].replace('\n',' '),flush=True)
    return p.returncode,text
if __name__=='__main__':
    s=REPO/'soneflow'
    run('head',['git','rev-parse','HEAD']); run('status-initial',['git','status','--porcelain'])
    run('commits',['git','log','--oneline','65b0edd..ba5c85c'])
    run('stat',['git','diff','--stat','65b0edd','ba5c85c'])
    run('source-diff',['git','diff','65b0edd','ba5c85c','--','soneflow/src','soneflow/tests','.github/workflows','tools/ci_test_lists.py','tools/test_ci_test_lists.py','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md'])
    run('protected-diff',['git','diff','65b0edd','ba5c85c','--','soneflow/public-api.txt','Cargo.lock','Cargo.toml','soneflow/Cargo.toml','soneflow-ffi','soneflow-py','soneflow/benches','.github/workflows/bench-ab.yml','README*','CHANGELOG*','soneflow/src/simd','soneflow/src/lib.rs','soneflow/src/internals.rs'])
    run('versions',['rustc','-Vv']);run('targets',['rustup','target','list','--installed'])
    run('fmt',['cargo','fmt','--check'],s)
    for target in [None,'aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
      for feature in [False,True]:
        for scope in ['--all-targets','--lib']:
          label=f'clippy-{target or "host"}-{int(feature)}-{scope[2:]}'
          run(label,['cargo','clippy']+(['--target',target] if target else [])+[scope]+(['--features','internals'] if feature else [])+['--','-D','warnings'],s)
        if target:run(f'check-{target}-{int(feature)}',['cargo','check','--target',target,'--all-targets']+(['--features','internals'] if feature else []),s)
    for feature in [False,True]:
      f=['--features','internals'] if feature else []
      run(f'doc-{int(feature)}',['cargo','doc','--no-deps']+f,s,{'RUSTDOCFLAGS':'-D warnings'})
      for kind in ['lib','doc']:run(f'test-{kind}-{int(feature)}',['cargo','test','--'+kind]+f,s,{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
    plain=['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','sharpness','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon','stream_sharpness']
    internal=['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps']
    for label,tests,f in [('plain',plain,[]),('internals',internal,['--features','internals'])]:
      run('integration-'+label,['cargo','test']+f+sum((['--test',t] for t in tests),[]),s,{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
    run('example-cli',['cargo','test','--example','cli'],s)
    run('hash-gate',['cargo','test','--test','hash_gate','--','--nocapture'],s,{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
    run('public-api',['python','../tools/public_api.py','--check'],s)
    run('ffi-test',['cargo','test','--features','test-panic'],REPO/'soneflow-ffi')
    run('ffi-arm-check',['cargo','check','--target','aarch64-unknown-linux-gnu','--all-targets'],REPO/'soneflow-ffi')
    for name,args in [('module-graph',['tools/module_graph.py','soneflow/src']),('arch',['tools/arch_check.py','--skip-crap']),('fnmetrics',['tools/fnmetrics.py','--check']),('ci-lists',['tools/ci_test_lists.py','--check']),('doc-pairs',['tools/doc_pairs.py','--check']),('unittest',['-m','unittest','-v','tools/test_ci_test_lists.py','tools/test_contract_tests.py'])]:run(name,['python']+args)
