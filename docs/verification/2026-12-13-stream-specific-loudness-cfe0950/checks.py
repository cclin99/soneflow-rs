import verify as v
src=v.ROOT/'source-new'; env=v.ENV.copy();env['CARGO_TARGET_DIR']=str(v.ROOT/'target-checks')
checks=[
('fmt',['cargo','fmt','--check']),
('clippy',['cargo','clippy','--all-targets','--','-D','warnings']),
('clippy-internals',['cargo','clippy','--all-targets','--features','internals','--','-D','warnings']),
('clippy-aarch64',['cargo','clippy','-p','soneflow','--all-targets','--target','aarch64-unknown-linux-gnu','--','-D','warnings']),
('lib',['cargo','test','-p','soneflow','--lib','--release']),
('lib-internals',['cargo','test','-p','soneflow','--lib','--release','--features','internals']),
('doc',['cargo','test','-p','soneflow','--doc']),
('doc-internals',['cargo','test','-p','soneflow','--doc','--features','internals']),
('hash-gate',['cargo','test','-p','soneflow','--test','hash_gate','--','--nocapture']),
('integration',['cargo','test','-p','soneflow','--release']+sum([['--test',t] for t in 'api_errors fp_environment l4_batch_fault nl_zero_init output_grid py_contract_dump sharpness simd_dispatch stream_alloc stream_fault_rt stream_no_rayon stream_sharpness stream_specific'.split()],[])),
('integration-internals',['cargo','test','-p','soneflow','--release','--features','internals']+sum([['--test',t] for t in 'core_characterization determinism low_freq_correction main_loudness_rounding simd_parity stream_contract stream_scalar zup_eps'.split()],[])),
('t1-numbers',['cargo','test','-p','soneflow','--release','--test','stream_specific','--','--nocapture']),
('t8-numbers',['cargo','test','-p','soneflow','--release','--lib','specific','--','--nocapture']),
('arch',['python','tools/arch_check.py','--skip-crap']),
('fnmetrics-check',['python','tools/fnmetrics.py','--check']),
('fnmetrics',['python','tools/fnmetrics.py']),
('ci-lists',['python','tools/ci_test_lists.py','--check']),
('doc-pairs',['python','tools/doc_pairs.py','--check']),
('test-list',['cargo','test','-p','soneflow','--lib','--','--list']),
('test-list-internals',['cargo','test','-p','soneflow','--lib','--features','internals','--','--list']),
]
for name,cmd in checks:v.run(cmd,src,v.ROOT/'checks'/(name+'.log'),env)
env['RUSTDOCFLAGS']='-D warnings'
v.run(['cargo','doc','-p','soneflow','--no-deps'],src,v.ROOT/'checks'/'rustdoc.log',env)
v.run(['python','tools/public_api.py','--doc-dir',str(v.ROOT/'target-checks'/'doc'/'soneflow'),'--check'],src,v.ROOT/'checks'/'public-api.log',env)
print('LOCAL CHECKS COMPLETE',flush=True)
