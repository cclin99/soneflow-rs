import os, sys, json, subprocess, time, hashlib, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'repo'
OUT=REPO/'docs/verification/2026-12-09-wp4b-step-c-99720bf'
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'logs').mkdir(exist_ok=True)
(ROOT/'tmp/temp').mkdir(parents=True,exist_ok=True)
ENV=os.environ.copy()
ENV.update(TEMP=str(ROOT/'tmp/temp'),TMP=str(ROOT/'tmp/temp'),PYTHONUTF8='1',CARGO_TERM_COLOR='never',CARGO_NET_OFFLINE='true')
def run(name,args,cwd=REPO,env=None,expected=0):
    e=ENV.copy();e.update(env or {})
    start=time.time()
    path=OUT/'logs'/f'{name}.txt'
    with path.open('wb') as log:
        p=subprocess.run(args,cwd=cwd,env=e,stdout=log,stderr=subprocess.STDOUT)
    output=path.read_bytes().decode('utf-8',errors='replace')
    path.write_text(output,encoding='utf-8')
    record=dict(id=name,argv=args,cwd=str(cwd.relative_to(ROOT)),env=env or {},exit_code=p.returncode,expected=expected,seconds=round(time.time()-start,3),log=f'logs/{name}.txt')
    with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
    print(f'{name}: exit={p.returncode} expected={expected} seconds={record["seconds"]}',flush=True)
    return output,p.returncode
def cargo(name,args,base=REPO,env=None,expected=0,crate='soneflow'):
    return run(name,['cargo']+args,base/crate,env,expected)
LIST1='api_errors fp_environment l4_batch_fault nl_zero_init output_grid py_contract_dump sharpness simd_dispatch stream_alloc stream_fault_rt stream_no_rayon stream_sharpness'.split()
LIST2='core_characterization determinism low_freq_correction main_loudness_rounding simd_parity stream_contract stream_scalar zup_eps'.split()
def testargs(names):return sum((['--test',x] for x in names),[])
def preflight():
    expected={'ASTRA-BRIEF-C.md':'44406285','BRIEF-C.md':'905ed444','BRIEF-C-ADDENDUM-1.md':'764d3ca0','plan-excerpt-C.md':'f4a65560','probe-review-excerpt-C.md':'0f3a0b8e','p1-prototype-third_octave_levels-neon.rs.txt':'a44f475a','BRIEF-B.md':'85aba0d5','BRIEF-B2.md':'3c738d02','IMPLEMENTATION-REPORT-B.md':'e99199ad','IMPLEMENTATION-REPORT-B2.md':'74710a87','IMPLEMENTATION-REPORT-C.md':'ad9cd101'}
    hashes=[]
    for file,prefix in expected.items():
        h=hashlib.sha256((ROOT/'inputs'/file).read_bytes()).hexdigest()
        hashes.append(dict(file='inputs/'+file,sha256=h,expected_prefix=prefix,match=h.startswith(prefix)))
        assert h.startswith(prefix)
    (OUT/'input-hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    for n,a in [('head',['rev-parse','HEAD']),('status-before',['status','--short']),('commits',['log','--format=%H %s','639f7cd..99720bf']),('scope-stat',['diff','--stat','639f7cd','99720bf']),('protected-paths',['diff','639f7cd','99720bf','--','docs/','.github/','soneflow/tests/','soneflow/public-api.txt','Cargo.lock','soneflow-ffi/','soneflow-py/','tools/','soneflow/benches/','soneflow/src/simd/']),('agents',['ls-files','*AGENTS.md']),('remotes',['remote','-v'])]:run(n,['git']+a)
    run('toolchain',['rustc','--version','--verbose'])
    run('installed-targets',['rustup','target','list','--installed'])
    run('msrv-targets',['rustup','target','list','--installed','--toolchain','1.88'])
    run('base-worktree',['git','worktree','add','--detach',str(ROOT/'tmp/base'),'639f7cd'])
    run('mutation-worktree',['git','worktree','add','--detach',str(ROOT/'tmp/mutation'),'99720bf'])
def matrix():
    avx={'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'}
    cargo('fmt',['fmt','--check'])
    for target in ['', 'aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
        label=target or 'x86';t=['--target',target] if target else []
        for feat in [[],['--features','internals']]:
            suffix='internals' if feat else 'default'
            for mode in ['--all-targets','--lib']:
                cargo(f'clippy-{label}-{suffix}-{mode[2:]}',['clippy']+t+[mode]+feat+['--','-D','warnings'])
            cargo(f'msrv-{label}-{suffix}',['+1.88','check']+t+['--all-targets','--locked']+feat)
    for feat in [[],['--features','internals']]:
        label='internals' if feat else 'default'
        cargo(f'doc-{label}',['doc','--no-deps']+feat,env={'RUSTDOCFLAGS':'-D warnings'})
        cargo(f'lib-{label}',['test','--lib']+feat,env=avx)
        cargo(f'doctest-{label}',['test','--doc']+feat)
    cargo('integration-default',['test']+testargs(LIST1),env=avx)
    cargo('integration-internals',['test','--features','internals']+testargs(LIST2),env=avx)
    cargo('example-cli',['test','--example','cli'])
    cargo('hash-gate',['test','--test','hash_gate','--','--nocapture'],env=avx)
    cargo('simd-parity',['test','--features','internals','--test','simd_parity','--','--nocapture'],env=avx)
    cargo('stream-specific',['test','--lib','stream_simd_specific_loudness_matches_scalar_end_to_end','--','--nocapture'],env=avx)
    for base,bname in [(REPO,'head'),(ROOT/'tmp/base','base')]:
        for label,args in [('lib-default',['--lib']),('lib-internals',['--lib','--features','internals']),('integration-default',testargs(LIST1)),('integration-internals',['--features','internals']+testargs(LIST2))]:
            cargo(f'list-{bname}-{label}',['test']+args+['--','--list'],base=base,env=avx)
        for feat in [[],['--features','internals']]:
            label='internals' if feat else 'default'
            cargo(f'riscv-{bname}-{label}-all',['clippy','--target','riscv64gc-unknown-linux-gnu','--all-targets','--keep-going']+feat+['--','-D','warnings'],base=base,expected=101)
            if bname=='head':cargo(f'riscv-{bname}-{label}-lib',['clippy','--target','riscv64gc-unknown-linux-gnu','--lib']+feat+['--','-D','warnings'],base=base)
    cargo('ffi-test',['test','--features','test-panic'],crate='soneflow-ffi')
    cargo('ffi-arm-check',['check','--target','aarch64-unknown-linux-gnu','--all-targets'],crate='soneflow-ffi')
    for target in ['', 'aarch64-unknown-linux-gnu']:
        cargo(f'ffi-msrv-{target or "x86"}',['+1.88','check','--all-targets','--locked']+(['--target',target] if target else []),crate='soneflow-ffi')
    run('public-api',['python','../tools/public_api.py','--check'],REPO/'soneflow')
    for name,args in [('module-graph',['tools/module_graph.py','soneflow/src']),('arch-check',['tools/arch_check.py','--skip-crap','--json',str(OUT/'arch-head.json')]),('fnmetrics',['tools/fnmetrics.py','--check','--out',str(OUT/'fnmetrics-head.json')]),('ci-test-lists',['tools/ci_test_lists.py','--check']),('tools-unittest',['-m','unittest','discover','-s','tools','-p','test_*.py']),('doc-pairs',['tools/doc_pairs.py','--check']),('docs-redact-before',['tools/redact_paths.py','--check','--strict','docs'])]:run(name,['python']+args)
    run('references',['python','-c',"import sys; sys.path.insert(0, 'tools'); import contract_tests as c; from pathlib import Path; en = c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh = c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en == zh and en, (en ^ zh); print('refs ok:', len(en))"])
    run('fnmetrics-base',['python','tools/fnmetrics.py','--check','--out',str(OUT/'fnmetrics-base.json')],ROOT/'tmp/base')
if __name__=='__main__':
    if sys.argv[1]=='preflight':preflight()
    elif sys.argv[1]=='matrix':matrix()
    elif sys.argv[1]=='msrv-retry':
        for target in ['', 'aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
            for feat in [[],['--features','internals']]:
                cargo(f'msrv-retry-{target or "x86"}-{"internals" if feat else "default"}',['+1.88','check','--all-targets','--locked']+(['--target',target] if target else [])+feat)
        for target in ['', 'aarch64-unknown-linux-gnu']:
            cargo(f'ffi-msrv-retry-{target or "x86"}',['+1.88','check','--all-targets','--locked']+(['--target',target] if target else []),crate='soneflow-ffi')
