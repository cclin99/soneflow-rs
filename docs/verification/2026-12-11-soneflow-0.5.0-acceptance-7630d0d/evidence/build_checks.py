from auditlib import *
import re
print('BUILD CHECKS BEGIN',flush=True)
run('tool-rustc',['rustc','-Vv'])
run('tool-cargo',['cargo','-V'])
run('tool-python',[PY,'--version'])
run('tool-freeze',[PY,'-m','pip','freeze'])
run('initial-pip-soneflow',[PY,'-m','pip','show','soneflow'],REPO/'soneflow-py')
git('initial-head','rev-parse','HEAD')
git('initial-status','status','--porcelain=v1')
git('initial-remotes','remote','-v')
git('initial-source-index','ls-files','-s')
run('cargo-tree-serde',['cargo','tree','-i','serde_json','--offline'])
run('tool-semver',['cargo','semver-checks','--version'])
run('semver-local',['cargo','semver-checks','-p','soneflow','--default-features','--release-type','patch','--baseline-rev','v0.4.0'])
run('msrv-workspace',['cargo','+1.88.0','check','--workspace','--all-targets','--locked','--offline'])
run('msrv-internals',['cargo','+1.88.0','check','-p','soneflow','--all-targets','--features','internals','--locked','--offline'])
crate=REPO/'soneflow'
run('hash-debug',['cargo','test','--test','hash_gate','--offline','--','--nocapture'],crate)
run('hash-release',['cargo','test','--test','hash_gate','--release','--offline','--','--nocapture'],crate)
run('wheel-build',[ROOT/'venv-py/Scripts/maturin.exe','build','--release','--locked','--offline','-i',PY,'--out',ROOT/'tmp/dist'],REPO/'soneflow-py')
whls=list((ROOT/'tmp/dist').glob('soneflow-0.5.0-*.whl'))
if len(whls)==1:
    run('wheel-install',[PY,'-m','pip','install','--no-deps','--no-index',whls[0]],REPO/'soneflow-py')
    run('python-hashes',[PY,'-m','pytest','tests/test_smoke.py','tests/test_stream.py','tests/test_quality_v1.py','tests/test_sharpness.py','-v','-rP'],REPO/'soneflow-py')
    run('wheel-loaded',[PY,'-c','import soneflow,importlib.metadata; print(importlib.metadata.version("soneflow")); print(soneflow.__file__)'],REPO/'soneflow-py')
run('fmt',['cargo','fmt','--check'],crate)
for feat in [[],['--features','internals']]:
    suffix='internals' if feat else 'default'
    run('clippy-'+suffix,['cargo','clippy','--all-targets','--offline',*feat,'--','-D','warnings'],crate)
    run('lib-'+suffix,['cargo','test','--lib','--offline',*feat],crate)
    run('doc-'+suffix,['cargo','test','--doc','--offline',*feat],crate)
    run('doc-list-c2-'+suffix,['cargo','test','--doc','--offline',*feat,'--','--list'],crate)
run('example-cli',['cargo','test','--example','cli','--offline'],crate)
default='api_errors fp_environment l4_batch_fault nl_zero_init output_grid py_contract_dump sharpness simd_dispatch stream_alloc stream_fault_rt stream_no_rayon stream_sharpness'.split()
internal='core_characterization determinism low_freq_correction main_loudness_rounding simd_parity stream_contract stream_scalar zup_eps'.split()
for label,names,feat in [('integration-default',default,[]),('integration-internals',internal,['--features','internals'])]:
    run(label,['cargo','test','--offline',*feat,*[v for n in names for v in ['--test',n]]],crate)
run('ffi-test',['cargo','test','--features','test-panic','--offline'],REPO/'soneflow-ffi')
tests='test_arch_check test_redact_paths test_env_guards test_public_api test_contract_tests test_fnmetrics test_module_graph test_gen_tables test_gen_sharpness_weights test_compare_sharpness_mosqito test_ci_test_lists'.split()
run('tools-unittest',[PY,'-m','unittest','-v',*[f'tools/{t}.py' for t in tests]])
run('list-tests-unittest',[PY,'-m','unittest','-v','tools/test_list_tests.py'])
for tool in ['doc_pairs','ci_test_lists','gen_tables','gen_sharpness_weights']:
    run(tool,[PY,f'tools/{tool}.py','--check'])
denv=ENV.copy();denv['CARGO_TARGET_DIR']=str(ROOT/'tdoc')
run('public-api-doc',['cargo','doc','--no-deps','--offline'],crate,denv)
run('public-api-check',[PY,'tools/public_api.py','--doc-dir',ROOT/'tdoc/doc/soneflow','--check'])
run('tool-cbindgen',['cbindgen','--version'])
for path,dest in [('soneflow-ffi/cbindgen.toml','cbindgen.toml'),('soneflow-ffi/include/soneflow.h','reference.h')]:
    # Write raw git blob bytes without PowerShell transcoding.
    cmd=['git','cat-file','blob','7630d0d:'+path]
    p=subprocess.run(cmd,cwd=REPO,env=ENV,capture_output=True)
    (ROOT/'tmp'/dest).write_bytes(p.stdout)
    with (ROOT/'tmp/command-ledger.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':'blob-'+dest,'cwd':str(REPO),'argv':cmd,'exit_code':p.returncode,'output':'tmp/'+dest,'tail':['Raw bytes redirected by subprocess; sha256='+sha(ROOT/'tmp'/dest)]})+'\n')
run('cbindgen-regenerate',['cbindgen','--config',ROOT/'tmp/cbindgen.toml','--crate','soneflow-ffi','--output',ROOT/'tmp/regenerated.h'],REPO/'soneflow-ffi')
run('cbindgen-compare',[PY,'-c','import pathlib,hashlib; a=pathlib.Path("../tmp/reference.h").read_bytes(); b=pathlib.Path("../tmp/regenerated.h").read_bytes(); print("reference",hashlib.sha256(a).hexdigest()); print("regenerated",hashlib.sha256(b).hexdigest()); print("identical",a==b); assert a==b'])
git('baseline-archive','archive','--format=tar','-o',str(ROOT/'tmp/base.tar'),'6791b5d','Cargo.toml','Cargo.lock','soneflow','soneflow-ffi','soneflow-py')
(ROOT/'base').mkdir(exist_ok=True)
run('baseline-extract',[r'C:\Windows\System32\tar.exe','-xf',ROOT/'tmp/base.tar','-C',ROOT/'base'])
benv=ENV.copy();benv['CARGO_TARGET_DIR']=str(ROOT/'tb')
for feat in [[],['--features','internals']]:
    run('doc-list-base-'+('internals' if feat else 'default'),['cargo','test','--doc','--offline',*feat,'--','--list'],ROOT/'base/soneflow',benv)
for feat in [[],['--features','internals']]:
    suffix='internals' if feat else 'default'
    env=ENV.copy(); env['CARGO_TARGET_DIR']=str(ROOT/('tpow-'+suffix))
    run('pow-build-'+suffix,['cargo','build','--release','--offline',*feat],crate,env)
    code,sysroot=run('sysroot-'+suffix,['rustc','--print','sysroot'])
    objdump=pathlib.Path(sysroot.strip())/'lib/rustlib/x86_64-pc-windows-msvc/bin/llvm-objdump.exe'
    for lib in (pathlib.Path(env['CARGO_TARGET_DIR'])/'release/deps').glob('libsoneflow-*.rlib'):
        run('objdump-'+suffix+'-'+lib.stem,[objdump,'-d','-r',lib],crate,env,show=False)
print('BUILD CHECKS FINISHED',flush=True)
