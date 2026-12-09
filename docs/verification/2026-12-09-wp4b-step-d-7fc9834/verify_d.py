import datetime, hashlib, json, os, pathlib, re, subprocess, sys, threading, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = ROOT / 'repo'
OUT = REPO / 'docs/verification/2026-12-09-wp4b-step-d-7fc9834'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'logs').mkdir(exist_ok=True)
LOCK = threading.Lock()

def run(key, args, cwd=REPO, env=None, expected=0):
    e = os.environ.copy()
    tempdir=ROOT/'tmp'/'process-temp'
    tempdir.mkdir(exist_ok=True)
    e.update({'TEMP':str(tempdir),'TMP':str(tempdir),'TMPDIR':str(tempdir)})
    e.update({'CARGO_TERM_COLOR':'never', 'HASH_GATE_DUMP_ONLY':'0', 'CARGO_BUILD_JOBS':'1'})
    if env: e.update(env)
    start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    t = time.monotonic()
    p = subprocess.run(args, cwd=cwd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    raw = p.stdout.decode('utf-8', errors='replace')
    original_key=key
    attempt=0
    while (OUT/'logs'/f'{key}.txt').exists():
        attempt+=1
        key=original_key+('-retry' if attempt==1 else f'-retry{attempt}')
    (OUT/'logs'/f'{key}.txt').write_text(raw, encoding='utf-8')
    item = {'id':key,'argv':args,'cwd':str(cwd),'env':{'CARGO_TERM_COLOR':'never','HASH_GATE_DUMP_ONLY':'0','CARGO_BUILD_JOBS':'1','TEMP':str(tempdir),'TMP':str(tempdir),'TMPDIR':str(tempdir)} | (env or {}),'started_utc':start,'duration_seconds':round(time.monotonic()-t,3),'exit_code':p.returncode,'expected_exit':expected,'log':f'logs/{key}.txt'}
    with LOCK:
        with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps(item,ensure_ascii=False)+'\n')
        print(f'{key}: exit={p.returncode} expected={expected} ({item["duration_seconds"]}s)',flush=True)
    return p.returncode, raw

DEFAULT = ['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','sharpness','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon','stream_sharpness']
INTERNAL = ['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps']
def tests(names): return [x for n in names for x in ['--test',n]]
def cfg(snapshot):
    repo = REPO if snapshot == 'final' else ROOT/'tmp'/snapshot
    return repo, {'CARGO_TARGET_DIR':str(ROOT/'tmp'/('target-'+snapshot))}

def preflight():
    expected={'ASTRA-BRIEF-D.md':'fadef55dcf53de4f4c9943dcc208f873cd06de6dc96f2adac45ff39f2673bbb4','BRIEF-D.md':'9e30927c','plan-excerpt-D.md':'e868bbd6','BRIEF-C.md':'905ed444','BRIEF-C-ADDENDUM-1.md':'764d3ca0','IMPLEMENTATION-REPORT-B.md':'e99199ad','IMPLEMENTATION-REPORT-B2.md':'74710a87','IMPLEMENTATION-REPORT-C.md':'ad9cd101','IMPLEMENTATION-REPORT-D.md':'ef3e80a9'}
    hashes={n:hashlib.sha256((ROOT/'inputs'/n).read_bytes()).hexdigest() for n in expected}
    (OUT/'input-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
    assert all(hashes[n].startswith(h) for n,h in expected.items())
    for key,args in [('head',['git','rev-parse','HEAD']),('status-initial',['git','status','--porcelain=v1']),('remotes',['git','remote','-v']),('log',['git','log','--format=fuller','6b4ff5d..7fc9834']),('diff-stat',['git','diff','--stat','6b4ff5d','7fc9834']),('diff',['git','diff','6b4ff5d','7fc9834','--','soneflow/src']),('final-commit',['git','show','--format=fuller','7fc9834']),('rustc',['rustc','-Vv']),('cargo',['cargo','-V']),('targets',['rustup','target','list','--installed']),('toolchains',['rustup','toolchain','list'])]:
        run('preflight-'+key,args)
    protected=['docs','.github','soneflow/tests','soneflow/public-api.txt','Cargo.lock','soneflow-ffi','soneflow-py','tools','soneflow/benches','soneflow/src/zwtv/batch_checked/avx2.rs','soneflow/src/zwtv/third_octave_levels/avx2.rs','soneflow/src/zwtv/nonlinear_decay/avx2.rs']
    run('v1-protected-diff',['git','diff','--exit-code','6b4ff5d','7fc9834','--']+protected)
    for name,commit in [('base','6b4ff5d'),('d1','0d63bc5'),('dpre','ac3d761'),('mutation','7fc9834')]:
        run('worktree-'+name,['git','worktree','add','--detach',str(ROOT/'tmp'/name),commit])

def intermediate(name):
    repo,env=cfg(name)
    for label,feat in [('default',[]),('internals',['--features','internals'])]:
        run(f'v1-{name}-lib-{label}',['cargo','test','--lib']+feat,repo/'soneflow',env|{'REQUIRE_AVX2':'1'})
        for scope in ['--all-targets','--lib']:
            run(f'v1-{name}-arm-clippy-{scope[2:]}-{label}',['cargo','clippy','--target','aarch64-unknown-linux-gnu',scope]+feat+['--','-D','warnings'],repo/'soneflow',env)

def final_native():
    repo,env=cfg('final'); cwd=repo/'soneflow'
    run('v2-fmt',['cargo','fmt','--check'],cwd,env)
    for label,feat in [('default',[]),('internals',['--features','internals'])]:
        for scope in ['--all-targets','--lib']:
            run(f'v2-clippy-{scope[2:]}-{label}',['cargo','clippy',scope]+feat+['--','-D','warnings'],cwd,env)
        run(f'v2-doc-{label}',['cargo','doc','--no-deps']+feat,cwd,env|{'RUSTDOCFLAGS':'-D warnings'})
        run(f'v2-lib-{label}',['cargo','test','--lib']+feat,cwd,env|{'REQUIRE_AVX2':'1'})
        run(f'v2-doctest-{label}',['cargo','test','--doc']+feat,cwd,env)
    for label,feat,names in [('default',[],DEFAULT),('internals',['--features','internals'],INTERNAL)]:
        run(f'v2-ci-{label}',['cargo','test']+feat+tests(names),cwd,env|{'REQUIRE_AVX2':'1'})
    run('v2-cli',['cargo','test','--example','cli'],cwd,env)
    run('v2-hash',['cargo','test','--test','hash_gate','--','--nocapture'],cwd,env|{'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
    run('v2-parity',['cargo','test','--features','internals','--test','simd_parity','--','--nocapture'],cwd,env|{'REQUIRE_AVX2':'1'})
    run('v2-stream-parity',['cargo','test','--lib','stream_simd_specific_loudness_matches_scalar_end_to_end','--','--nocapture'],cwd,env|{'REQUIRE_AVX2':'1'})
    run('v2-api',['python','../tools/public_api.py','--check'],cwd,env)
    run('v2-ffi',['cargo','test','--features','test-panic'],repo/'soneflow-ffi',env)

def cross(name='final'):
    repo,env=cfg(name); cwd=repo/'soneflow'
    if name=='final':
        for target in ['aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
            for label,feat in [('default',[]),('internals',['--features','internals'])]:
                for scope in ['--all-targets','--lib']:
                    run(f'v3-{target}-clippy-{scope[2:]}-{label}',['cargo','clippy','--target',target,scope]+feat+['--','-D','warnings'],cwd,env)
        for target in ['native','aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
            args=[] if target=='native' else ['--target',target]
            for label,feat in [('default',[]),('internals',['--features','internals'])]:
                run(f'v3-msrv-{target}-{label}',['cargo','+1.88','check','--all-targets','--locked']+args+feat,cwd,env)
        for target in ['native','aarch64-unknown-linux-gnu']:
            args=[] if target=='native' else ['--target',target]
            run(f'v3-msrv-ffi-{target}',['cargo','+1.88','check','--all-targets','--locked']+args,repo/'soneflow-ffi',env)
        run('v3-ffi-cross',['cargo','check','--target','aarch64-unknown-linux-gnu','--all-targets'],repo/'soneflow-ffi',env)
    for label,feat in [('default',[]),('internals',['--features','internals'])]:
        run(f'v3-{name}-riscv-all-{label}',['cargo','clippy','--target','riscv64gc-unknown-linux-gnu','--all-targets','--keep-going']+feat+['--','-D','warnings'],cwd,env,101)
        run(f'v3-{name}-riscv-lib-{label}',['cargo','clippy','--target','riscv64gc-unknown-linux-gnu','--lib']+feat+['--','-D','warnings'],cwd,env)
        run(f'v3-{name}-riscv-json-{label}',['cargo','clippy','--target','riscv64gc-unknown-linux-gnu','--all-targets','--keep-going','--message-format=json']+feat+['--','-D','warnings'],cwd,env,101)

def lists(name):
    repo,env=cfg(name); cwd=repo/'soneflow'
    for label,feat in [('default',[]),('internals',['--features','internals'])]:
        run(f'v2-list-{name}-lib-{label}',['cargo','test','--lib']+feat+['--','--list'],cwd,env|{'REQUIRE_AVX2':'1'})
    for label,feat,names in [('default',[],DEFAULT),('internals',['--features','internals'],INTERNAL)]:
        run(f'v2-list-{name}-ci-{label}',['cargo','test']+feat+tests(names)+['--','--list'],cwd,env|{'REQUIRE_AVX2':'1'})

def tooling():
    for key,args in [('module-graph',['tools/module_graph.py','soneflow/src']),('arch',['tools/arch_check.py','--skip-crap']),('fnmetrics',['tools/fnmetrics.py','--check']),('ci-lists',['tools/ci_test_lists.py','--check']),('tools-unittest',['-m','unittest','discover','-s','tools','-p','test_*.py']),('doc-pairs',['tools/doc_pairs.py','--check']),('redact-before',['tools/redact_paths.py','--check','--strict','docs'])]:
        run('v2-'+key,['python']+args)
    code="import sys; sys.path.insert(0, 'tools'); import contract_tests as c; from pathlib import Path; en = c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh = c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en == zh and en, (en ^ zh); print('refs ok:', len(en))"
    run('v2-references',['python','-c',code])

def mutation():
    repo,env=cfg('mutation')
    file=repo/'soneflow/src/zwtv/batch_checked/avx2.rs'
    src=file.read_text(encoding='utf-8'); needle='    super::test_counters::record_simd_fast_block();'
    assert src.count('super::test_counters::record_simd_fast_block();')==2
    # Remove only the first call, in product levels_fast, and its unattached cfg(test) attribute.
    old='    #[cfg(test)]\n'+needle
    assert old in src
    file.write_text(src.replace(old,'',1),encoding='utf-8')
    run('v7-mutation-diff',['git','diff','--','soneflow/src/zwtv/batch_checked/avx2.rs'],repo)
    run('v7-mutation-test',['cargo','test','--lib'],repo/'soneflow',env|{'REQUIRE_AVX2':'1'},101)

def msrv_retry(toolchain='+1.88.0'):
    repo,env=cfg('final')
    run('msrv-toolchain-version',['rustup','run','1.88.0','rustc','-Vv'],repo,env)
    for target in ['native','aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
        args=[] if target=='native' else ['--target',target]
        for label,feat in [('default',[]),('internals',['--features','internals'])]:
            run(f'v3-msrv-{target}-{label}',['cargo',toolchain,'check','--all-targets','--locked']+args+feat,repo/'soneflow',env)
    for target in ['native','aarch64-unknown-linux-gnu']:
        args=[] if target=='native' else ['--target',target]
        run(f'v3-msrv-ffi-{target}',['cargo',toolchain,'check','--all-targets','--locked']+args,repo/'soneflow-ffi',env)

def msrv_clean():
    repo,env=cfg('final')
    env['CARGO_TARGET_DIR']=str(ROOT/'tmp/target-msrv-clean')
    code,_=run('v3-msrv-native-default',['cargo','+1.88','check','--all-targets','--locked'],repo/'soneflow',env)
    if code:
        print('Clean-target MSRV native failed; identical-cause remaining retries are not started.',flush=True)
        raise SystemExit(1)
    for target in ['native','aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
        args=[] if target=='native' else ['--target',target]
        for label,feat in [('default',[]),('internals',['--features','internals'])]:
            if target=='native' and label=='default':continue
            run(f'v3-msrv-{target}-{label}',['cargo','+1.88','check','--all-targets','--locked']+args+feat,repo/'soneflow',env)
    for target in ['native','aarch64-unknown-linux-gnu']:
        args=[] if target=='native' else ['--target',target]
        run(f'v3-msrv-ffi-{target}',['cargo','+1.88','check','--all-targets','--locked']+args,repo/'soneflow-ffi',env)

if __name__=='__main__':
    action=sys.argv[1]
    if action=='preflight': preflight()
    elif action=='intermediate': intermediate(sys.argv[2])
    elif action=='native': final_native(); lists('final')
    elif action=='base': lists('base'); cross('base')
    elif action=='cross': cross()
    elif action=='tools': tooling()
    elif action=='mutation': mutation()
    elif action=='msrv-original': msrv_retry('+1.88')
    elif action=='msrv-clean': msrv_clean()
    elif action=='api-fix':
        msrv_retry()
        run('v2-api',['python','../tools/public_api.py','--check'],REPO/'soneflow',{'CARGO_TARGET_DIR':str(REPO/'target')})
    elif action=='remaining':
        intermediate('d1'); intermediate('dpre'); lists('base'); cross('base'); cross(); mutation()
