import os
from pathlib import Path
import subprocess,os,json,datetime,hashlib,sys,time
ROOT=Path(os.environ['WP3_ACCEPTANCE_ROOT']); REPO=ROOT/'repo'; OUT=ROOT/'tmp'/'evidence'; OUT.mkdir(parents=True,exist_ok=True)
(OUT/'commands').mkdir(exist_ok=True)
os.environ.update(TEMP=str(ROOT/'tmp'),TMP=str(ROOT/'tmp'),CARGO_TARGET_DIR=str(ROOT/'target-check'),CARGO_NET_OFFLINE='true',REQUIRE_AVX2='1')
os.environ.pop('HASH_GATE_DUMP_ONLY',None)
os.environ.pop('VIRTUAL_ENV',None)
PY=str(ROOT/'venv-py/Scripts/python.exe'); MQ=str(ROOT/'venv-mosq/Scripts/python.exe')
def run(name,args,cwd=REPO,env=None):
    e=os.environ.copy(); e.update(env or {})
    start=datetime.datetime.now().astimezone().isoformat()
    print(f'START {name}: {start}',flush=True)
    live=OUT/'commands'/f'{name}.log'
    with live.open('wb') as f:p=subprocess.run(args,cwd=cwd,env=e,stdout=f,stderr=subprocess.STDOUT)
    output=live.read_bytes().decode('utf-8',errors='replace')
    rec=dict(name=name,command=args,cwd=str(cwd),environment={k:e.get(k) for k in ['TEMP','TMP','CARGO_TARGET_DIR','CARGO_NET_OFFLINE','REQUIRE_AVX2','HASH_GATE_DUMP_ONLY','VIRTUAL_ENV','RUSTDOCFLAGS','CARGO_PROFILE_BENCH_CODEGEN_UNITS','RAYON_NUM_THREADS']},start=start,end=datetime.datetime.now().astimezone().isoformat(),exit_code=p.returncode,tail=output.splitlines()[-16:])
    (OUT/'commands'/f'{name}.log').write_text(output,encoding='utf-8')
    (OUT/'commands'/f'{name}.json').write_text(json.dumps(rec,indent=2),encoding='utf-8')
    print(f'{name}: exit {p.returncode}\n'+ '\n'.join(rec['tail'][-4:]),flush=True)
    return p.returncode,output

def phase1():
    run('identity',['git','rev-parse','HEAD'])
    run('initial-status',['git','status','--short'])
    run('remotes',['git','remote','-v'])
    run('rustc',['rustc','-Vv'])
    run('targets',['rustup','target','list','--installed'])
    run('py-freeze',[PY,'-m','pip','freeze'])
    run('mosq-freeze',[MQ,'-m','pip','freeze'])
    for label,rev in [('old','9c0a43b63a7ff17a088010cd8872dea207ec6949'),('new','79f414e43084f429e5e583e90081b706feaf6ee3')]:
        dest=ROOT/f'perf-{label}';dest.mkdir(exist_ok=True)
        run(f'archive-{label}',['git','archive','--format=tar',f'--output={ROOT/f"perf-{label}.tar"}',rev])
        run(f'extract-{label}',[r'C:\Windows\System32\tar.exe','-xf',str(ROOT/f'perf-{label}.tar'),'-C',str(dest)])
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'BRIEF.md',ROOT/'inputs/reports/prereg.md',ROOT/'inputs/mosqito/mosqito-1.2.1.tar.gz',ROOT/'perf-old.tar',ROOT/'perf-new.tar']}
    (OUT/'inputs-hashes.json').write_text(json.dumps(hashes,indent=2))
    sf=REPO/'soneflow'
    for name,args in [('hash',['--test','hash_gate','--','--nocapture']),('lib',['--lib']),('lib-internals',['--lib','--features','internals']),('doc',['--doc']),('doc-internals',['--doc','--features','internals']),('example',['--example','cli'])]:
        run(name,['cargo','test','--locked','--offline']+args,sf)
    lists=[('integration',[],['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','sharpness','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon','stream_sharpness']),('internals',['--features','internals'],['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps'])]
    for name,flags,tests in lists:
        args=['cargo','test','--locked','--offline']+flags+sum((['--test',t] for t in tests),[])
        run(name,args,sf)
    run('ffi-test',['cargo','test','--locked','--offline','--features','test-panic'],REPO/'soneflow-ffi')
    for label,base in [('old',ROOT/'perf-old'),('new',REPO)]:
        for feature in [False,True]:
            run(f'list-lib-{label}-{feature}',['cargo','test','--locked','--offline','--lib']+(['--features','internals'] if feature else [])+['--','--list'],base/'soneflow',{'CARGO_TARGET_DIR':str(ROOT/f'target-list-{label}')})
    run('maturin',[str(ROOT/'venv-py/Scripts/maturin.exe'),'build','--release','--locked','--offline','--out',str(ROOT/'dist'),'-i',PY],REPO/'soneflow-py')
    wheels=list((ROOT/'dist').glob('*.whl'))
    if len(wheels)==1:
        wheel=wheels[0]
        (OUT/'wheel-hash.json').write_text(json.dumps({'file':wheel.name,'sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),'source':'79f414e43084f429e5e583e90081b706feaf6ee3'},indent=2))
        for label,py in [('py',PY),('mosq',MQ)]:run(f'install-{label}',[py,'-m','pip','install','--force-reinstall','--no-deps',str(wheel)])
        files=['tests/test_smoke.py','tests/test_stream.py','tests/test_quality_v1.py','tests/test_sharpness.py']
        run('pytest',[PY,'-m','pytest']+files+['-v','-rP'],REPO/'soneflow-py')
        run('t13',[MQ,'tools/compare_sharpness_mosqito.py','--out',str(OUT/'t13.json'),'--source','79f414e43084f429e5e583e90081b706feaf6ee3'])
    for name,args in [('arch',['tools/arch_check.py','--skip-crap','--json',str(OUT/'arch.json')]),('graph',['tools/module_graph.py','soneflow/src']),('fnmetrics',['tools/fnmetrics.py','--check']),('weights',['tools/gen_sharpness_weights.py','--check']),('doc-pairs',['tools/doc_pairs.py','--check']),('docs-redact',['tools/redact_paths.py','--check','--strict','docs']),('t13-unit',['-m','unittest','-v','tools/test_compare_sharpness_mosqito.py'])]:
        run(name,[MQ]+args)
    run('fmt',['cargo','fmt','--check'],sf)
    for name,cwd,flags in [('clippy',sf,[]),('clippy-internals',sf,['--features','internals']),('clippy-arm',sf,['--target','aarch64-unknown-linux-gnu']),('clippy-arm-internals',sf,['--target','aarch64-unknown-linux-gnu','--features','internals']),('clippy-ffi',REPO/'soneflow-ffi',['--all-features']),('clippy-py',REPO/'soneflow-py',[])]:
        run(name,['cargo','clippy','--offline','--locked','--all-targets']+flags+['--','-D','warnings'],cwd,{'CARGO_TARGET_DIR':str(ROOT/'target-lint'),'PYO3_PYTHON':PY})
    for feat in [False,True]:run(f'rustdoc-{feat}',['cargo','doc','--offline','--locked','--no-deps']+(['--features','internals'] if feat else []),sf,{'RUSTDOCFLAGS':'-D warnings'})
    run('public-api',[PY,'../tools/public_api.py','--check'],sf)
    run('ffi-build',['cargo','build','--release','--locked','--offline'],REPO/'soneflow-ffi')
    for label in ['old','new']:
        run(f'bench-build-{label}',['cargo','bench','--manifest-path',str(ROOT/f'perf-{label}/soneflow/Cargo.toml'),'--bench','loudness','--no-run','--locked','--offline'],ROOT/f'perf-{label}/soneflow',{'CARGO_TARGET_DIR':str(ROOT/f'target-perf-{label}'),'CARGO_PROFILE_BENCH_CODEGEN_UNITS':'1','RAYON_NUM_THREADS':'1'})
if __name__=='__main__':phase1()
