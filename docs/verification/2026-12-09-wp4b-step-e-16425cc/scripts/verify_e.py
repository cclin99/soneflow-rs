import os, sys, subprocess, json, hashlib, datetime, pathlib, shlex
ROOT=pathlib.Path('<WORK_DIR>')
OUT=ROOT/'repo/docs/verification/2026-12-09-wp4b-step-e-16425cc'
LOG=OUT/'logs'
LOG.mkdir(parents=True,exist_ok=True)
INDEX=OUT/'commands.jsonl'
def run(name,args,where='repo',env=None,expect=0):
    if '--resume' in sys.argv and INDEX.exists():
        previous=[json.loads(l) for l in INDEX.read_text(encoding='utf-8').splitlines() if l]
        if any(x['id'] in (name,name+'-escalated',name+'-retry') and x['exit_code']==expect for x in previous):
            print('REUSE_THIS_RUN',name,flush=True);return
        if any(x['id']==name for x in previous):name+='-retry'
    cwd=ROOT/where
    e=os.environ.copy()
    for k in ('REQUIRE_AVX2','REQUIRE_NEON','HASH_GATE_DUMP_ONLY','RUSTDOCFLAGS','RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS'):
        e.pop(k,None)
    snap='candidate' if where.startswith('repo') else where.split('/')[1]
    e['CARGO_TARGET_DIR']=str(ROOT/'tmp'/('target-'+snap))
    e['PYTHONIOENCODING']='utf-8'
    runtime=ROOT/'tmp/runtime'
    runtime.mkdir(exist_ok=True)
    e['TEMP']=str(runtime);e['TMP']=str(runtime)
    if env: e.update(env)
    meta={'id':name,'cwd':str(cwd),'argv':args,'env':{k:e[k] for k in ('CARGO_TARGET_DIR','TEMP','TMP','REQUIRE_AVX2','REQUIRE_NEON','HASH_GATE_DUMP_ONLY','RUSTDOCFLAGS') if k in e},'started':datetime.datetime.now().isoformat(),'expected_exit':expect}
    print('START',name,flush=True)
    with (LOG/(name+'.log')).open('w',encoding='utf-8') as f:
        f.write(json.dumps(meta,ensure_ascii=False)+'\n'); f.flush()
        p=subprocess.run(args,cwd=cwd,env=e,stdout=f,stderr=subprocess.STDOUT)
        f.write('\nEXIT_CODE='+str(p.returncode)+'\n')
    meta.update(exit_code=p.returncode,finished=datetime.datetime.now().isoformat(),log='logs/'+name+'.log')
    with INDEX.open('a',encoding='utf-8') as f: f.write(json.dumps(meta,ensure_ascii=False)+'\n')
    print('END',name,p.returncode,flush=True)
    if p.returncode!=expect:
        if '--environment-matrix' in sys.argv and 'os error 5' in (LOG/(name+'.log')).read_text(encoding='utf-8'):
            print('ENVIRONMENT_BLOCKED',name,flush=True)
        else:raise SystemExit('UNEXPECTED '+name+' '+str(p.returncode))
def cargo(name,cmd,where='repo/soneflow',env=None,expect=0): run(name,['cargo']+cmd,where,env,expect)
INTEGRATION='api_errors fp_environment l4_batch_fault nl_zero_init output_grid py_contract_dump sharpness simd_dispatch stream_alloc stream_fault_rt stream_no_rayon stream_sharpness'.split()
INTERNALS='core_characterization determinism low_freq_correction main_loudness_rounding simd_parity stream_contract stream_scalar zup_eps'.split()
def tests(names):return [s for n in names for s in ('--test',n)]
TARGETS=[('native',[]),('linux-arm',['--target','aarch64-unknown-linux-gnu']),('mac-arm',['--target','aarch64-apple-darwin'])]
FEATURES=[('default',[]),('internals',['--features','internals'])]
phase=sys.argv[1]
if phase=='post-contract':run('contract-classification',['python',str(ROOT/'tmp/contracts_e.py')])
if phase=='report':run('report-generation',['python',str(ROOT/'tmp/report_e.py')])
if phase=='post-compare':run('comparison-analysis',['python',str(ROOT/'tmp/compare_e.py')])
if phase=='stable-final':
    run('public-api-doc-dir',['python','../tools/public_api.py','--check','--doc-dir',str(ROOT/'tmp/target-candidate/doc/soneflow')],'repo/soneflow')
    cargo('ffi-tests',['test','--features','test-panic'],'repo/soneflow-ffi')
if phase=='retry-msrv':cargo('msrv-native-default-escalated',['+1.88','check','--all-targets','--locked'])
if phase=='retry-msrv-bash':run('msrv-native-default-bash',['C:/Program Files/Git/bin/bash.exe','-lc','cargo +1.88 check --all-targets --locked'],'repo/soneflow')
if phase=='msrv-rest':
    for tn,ta in TARGETS:
        for fn,fa in FEATURES:
            if tn=='native' and fn=='default':continue
            cargo('msrv-'+tn+'-'+fn,['+1.88','check','--all-targets','--locked']+ta+fa)
    for tn,ta in TARGETS[:2]:cargo('ffi-msrv-'+tn,['+1.88','check','--all-targets','--locked']+ta,'repo/soneflow-ffi')
if phase=='tools-temp':run('tools-unittest-local-temp',['python','-m','unittest','discover','-s','tools','-p','test_*.py'])
elif phase=='static':
    run('static-audit',['python',str(ROOT/'tmp/static_e.py')])
    run('arm-cfg-audit',['git','grep','-n','-B','4','-A','3','-E','fn rounding_rejection_is_atomic_and_follows_domain_checks_aarch64|fn fpcr_rounding_modes_are_read_only|fn guard_sets_fz_and_restores_fpcr_and_fpsr|fn push_and_flush_restore_fpcr_and_fpsr|fn filter_bank_neon_matches_scalar|fn nl_loudness_neon_matches_scalar|mod environment|mod environment_aarch64|fn toward_zero_first_then_round_to_nearest_match_run_time_values','--','soneflow/src','soneflow/tests','soneflow-ffi/tests/quality_v1.rs'])
    run('python-diff',['git','diff','b71c7cc','16425cc','--','soneflow-py/tests'])
if phase=='setup':
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'inputs').iterdir() if p.is_file()}
    expected={'ASTRA-BRIEF-E.md':'22e40ebb','BRIEF-E.md':'0e4775b8','plan-excerpt-E.md':'5628f9bc','IMPLEMENTATION-REPORT-E.md':'c391edf5','ci-excerpts-48286704905.md':'e2aa8765'}
    assert all(hashes[k].startswith(v) for k,v in expected.items())
    (OUT/'input-hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    for n,a in [('head',['rev-parse','HEAD']),('status-start',['status','--porcelain=v1']),('remote',['remote','-v']),('commits',['log','--format=fuller','b71c7cc..16425cc']),('scope',['diff','--stat','b71c7cc','16425cc']),('full-diff',['diff','b71c7cc','16425cc']),('forbidden-paths',['diff','b71c7cc','16425cc','--','soneflow/src','soneflow-ffi','soneflow-py/src','.github','docs','tools','soneflow/public-api.txt','Cargo.lock'])]:run(n,['git']+a)
    for name,commit in [('base','b71c7cc'),('c1','98f03e7'),('c2','76b3952')]:run('worktree-'+name,['git','worktree','add','../tmp/'+name,commit])
    run('toolchain',['rustc','-vV']); run('cargo-version',['cargo','-V']);run('targets',['rustup','target','list','--installed']);run('msrv-version',['rustc','+1.88','-vV']);run('python-version',['python','--version'])
elif phase=='commits':
    for snap in ('c1','c2'):
        where='tmp/'+snap+'/soneflow'
        for tn,ta in TARGETS:
            for fn,fa in FEATURES:cargo(snap+'-clippy-'+tn+'-'+fn,['clippy','--all-targets']+ta+fa+['--','-D','warnings'],where)
        if snap=='c1':cargo('c1-hash',['test','--test','hash_gate','--','--nocapture'],where,{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
        else:
            cargo('c2-py-normal',['test','--test','py_contract_dump'],where)
            cargo('c2-py-dump',['test','--test','py_contract_dump','--','--ignored','--nocapture'],where)
            run('c2-py-compile',['python','-m','py_compile','soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py'],'tmp/c2')
elif phase=='candidate':
    cargo('fmt',['fmt','--check'])
    for tn,ta in TARGETS:
        for fn,fa in FEATURES:
            for mode in ('all-targets','lib'):cargo('clippy-'+tn+'-'+fn+'-'+mode,['clippy','--'+mode]+ta+fa+['--','-D','warnings'])
    for tn,ta in TARGETS:
        for fn,fa in FEATURES:
            if '--skip-msrv' not in sys.argv:cargo('msrv-'+tn+'-'+fn,['+1.88','check','--all-targets','--locked']+ta+fa)
    for fn,fa in FEATURES:
        cargo('rustdoc-'+fn,['doc','--no-deps']+fa,env={'RUSTDOCFLAGS':'-D warnings'})
        cargo('lib-'+fn,['test','--lib']+fa,env={'REQUIRE_AVX2':'1'})
        cargo('doc-'+fn,['test','--doc']+fa)
    cargo('cli',['test','--example','cli'])
    cargo('integration',['test']+tests(INTEGRATION),env={'REQUIRE_AVX2':'1'})
    cargo('internals',['test','--features','internals']+tests(INTERNALS),env={'REQUIRE_AVX2':'1'})
    cargo('hash',['test','--test','hash_gate','--','--nocapture'],env={'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
    cargo('py-normal',['test','--test','py_contract_dump'])
    cargo('py-dump',['test','--test','py_contract_dump','--','--ignored','--nocapture'])
    run('py-compile',['python','-m','py_compile','soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py'])
    run('public-api',['python','../tools/public_api.py','--check'],'repo/soneflow')
    cargo('ffi-tests',['test','--features','test-panic'],'repo/soneflow-ffi')
    for tn,ta in TARGETS[:2]:
        if '--skip-msrv' not in sys.argv:cargo('ffi-msrv-'+tn,['+1.88','check','--all-targets','--locked']+ta,'repo/soneflow-ffi')
elif phase=='comparison':
    for snap,where in [('base','tmp/base/soneflow'),('candidate','repo/soneflow')]:
        for fn,fa in FEATURES:
            cargo(snap+'-riscv-'+fn,['clippy','--target','riscv64gc-unknown-linux-gnu','--all-targets','--keep-going','--message-format=json']+fa+['--','-D','warnings'],where,expect=101)
            cargo(snap+'-riscv-lib-'+fn,['clippy','--target','riscv64gc-unknown-linux-gnu','--lib']+fa+['--','-D','warnings'],where)
        groups=[('lib',['--lib']),('lib-internals',['--lib','--features','internals']),('hash',['--test','hash_gate']),('integration',tests(INTEGRATION)),('internals',['--features','internals']+tests(INTERNALS)),('py',['--test','py_contract_dump']),('py-ignored',['--test','py_contract_dump'])]
        for n,a in groups:cargo(snap+'-list-'+n,['test']+a+['--','--list']+(['--ignored'] if n=='py-ignored' else []),where)
        if snap=='base':cargo('base-hash',['test','--test','hash_gate','--','--nocapture'],where,{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
elif phase=='tools':
    jobs=[('module-graph',['tools/module_graph.py','soneflow/src']),('arch',['tools/arch_check.py','--skip-crap']),('fnmetrics',['tools/fnmetrics.py','--check']),('ci-test-lists',['tools/ci_test_lists.py','--check']),('tools-unittest',['-m','unittest','discover','-s','tools','-p','test_*.py']),('doc-pairs',['tools/doc_pairs.py','--check']),('redact-docs-initial',['tools/redact_paths.py','--check','--strict','docs']),('references',['-c',"import sys; sys.path.insert(0, 'tools'); import contract_tests as c; from pathlib import Path; en = c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh = c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en == zh and en, (en ^ zh); print('refs ok:', len(en))"])]
    for n,a in jobs:
        if n!='redact-docs-initial':run(n,['python']+a)
elif phase=='contracts':
    groups=[('lib',['--lib']),('hash-gate',['--test','hash_gate','--','--nocapture']),('integration',tests(INTEGRATION)),('internals',['--features','internals']+tests(INTERNALS)),('ffi',['--features','test-panic'])]
    for n,a in groups:run('collect-'+n,['python','../tools/list_tests.py','rust','--out',str(ROOT/'tmp/test-lists'/ (n+'.jsonl')),'--platform','windows-local','--step',n,'--']+a,'repo/soneflow-ffi' if n=='ffi' else 'repo/soneflow')
    run('contracts-local',['python','tools/contract_tests.py','--lists',str(ROOT/'tmp/test-lists')],expect=1)
    run('ignore-audit',['git','grep','-nE',r'#\[ignore|ignore\)','--','soneflow','soneflow-ffi'])
