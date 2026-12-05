steps=[
('rust-fmt',['cargo','fmt','--check']),
('rust-clippy',['cargo','clippy','--offline','--all-targets','--','-D','warnings']),
('rust-clippy-internals',['cargo','clippy','--offline','--all-targets','--features','internals','--','-D','warnings']),
('rust-lib',['cargo','test','--offline','--lib']),
('rust-doc',['cargo','test','--offline','--doc']),
('rust-doc-internals',['cargo','test','--offline','--doc','--features','internals']),
('rust-example',['cargo','test','--offline','--example','cli']),
('rust-default-tests',['cargo','test','--offline']+sum([['--test',x] for x in 'api_errors fp_environment l4_batch_fault nl_zero_init output_grid py_contract_dump sharpness simd_dispatch stream_alloc stream_fault_rt stream_no_rayon stream_sharpness'.split()],[])),
('rust-internals-tests',['cargo','test','--offline','--features','internals']+sum([['--test',x] for x in 'core_characterization determinism low_freq_correction main_loudness_rounding simd_parity stream_contract stream_scalar zup_eps'.split()],[])),
('msrv-188-workspace',['cargo','+1.88.0','check','--offline','--workspace','--all-targets','--locked']),
('msrv-188-internals',['cargo','+1.88.0','check','--offline','-p','soneflow','--all-targets','--features','internals','--locked']),
('msrv-187-negative',['cargo','+1.87.0','check','--offline','--workspace','--all-targets','--locked','--ignore-rust-version'])]
for name,args in steps:
 p=run(name,args,REPO/'soneflow')
 if p.returncode and name!='msrv-187-negative': raise SystemExit('STOP unexpected failure '+name)
p=run('ffi-tests',['cargo','test','--offline','--features','test-panic'],REPO/'soneflow-ffi')
if p.returncode:raise SystemExit('STOP ffi failure')
run('public-api',[PY,'tools/public_api.py','--check'])
