from pathlib import Path
import subprocess,json,os,time
ROOT=Path(r'<WORK_DIR>'); REPO=ROOT/'repo'; OUT=REPO/'docs/verification/2026-12-08-wp4b-step-b-r2-46071f7'; TMP=ROOT/'tmp'
def run(name,args,cwd=REPO,env=None):
    log=OUT/'logs'/f'{name}.txt'
    if log.exists():raise RuntimeError('Refuse overwrite '+name)
    e=os.environ.copy(); e.update({'TMP':str(TMP),'TEMP':str(TMP),'CARGO_NET_OFFLINE':'true','CARGO_TARGET_DIR':str(TMP/'target-r2-head'),'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'});e.update(env or {})
    start=time.strftime('%Y-%m-%dT%H:%M:%S%z')
    with log.open('wb') as f:p=subprocess.run(args,cwd=cwd,env=e,stdout=f,stderr=subprocess.STDOUT)
    txt=log.read_text(encoding='utf-8',errors='strict')
    rec={'id':name,'cwd':str(cwd.relative_to(ROOT)),'argv':args,'env':{k:e[k] for k in ['CARGO_NET_OFFLINE','CARGO_TARGET_DIR','REQUIRE_AVX2','HASH_GATE_DUMP_ONLY']},'exit_code':p.returncode,'started':start,'log':str(log.relative_to(OUT))}
    with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec)+'\n')
    print(name,p.returncode,txt[-180:].replace('\n',' '),flush=True)
    return p.returncode,txt
if __name__=='__main__':
    s=REPO/'soneflow'
    run('head',['git','rev-parse','HEAD']);run('status-initial',['git','status','--porcelain']);run('commits',['git','log','--format=%H %s','ba5c85c..46071f7']);run('diff',['git','diff','ba5c85c','46071f7']);run('stat',['git','diff','--stat','ba5c85c','46071f7']);run('protected',['git','diff','ba5c85c','46071f7','--','soneflow/public-api.txt','Cargo.lock','soneflow-ffi/include'])
    run('rustc',['rustc','-Vv']);run('targets',['rustup','target','list','--installed']);run('fmt',['cargo','fmt','--check'],s)
    for target in [None,'aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
      for feature in [False,True]:
        for scope in ['--all-targets','--lib']:
          run(f'clippy-{target or "host"}-{int(feature)}-{scope[2:]}',['cargo','clippy']+(['--target',target] if target else [])+[scope]+(['--features','internals'] if feature else [])+['--','-D','warnings'],s)
    name='zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end'
    for feature in [False,True]:
      f=['--features','internals'] if feature else []
      run(f'new-test-{int(feature)}',['cargo','test','--lib']+f+[name,'--','--exact','--nocapture'],s)
      run(f'lib-{int(feature)}',['cargo','test','--lib']+f,s)
    plain=['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','sharpness','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon','stream_sharpness']
    internal=['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps']
    for label,tests,f in [('plain',plain,[]),('internals',internal,['--features','internals'])]:run('integration-'+label,['cargo','test']+f+sum((['--test',t] for t in tests),[])+['--','--nocapture'],s)
    run('public-api',['python','../tools/public_api.py','--check'],s)
    for name,args in [('module-graph',['tools/module_graph.py','soneflow/src']),('arch',['tools/arch_check.py','--skip-crap']),('fnmetrics',['tools/fnmetrics.py','--check']),('ci-lists',['tools/ci_test_lists.py','--check'])]:run(name,['python']+args)
