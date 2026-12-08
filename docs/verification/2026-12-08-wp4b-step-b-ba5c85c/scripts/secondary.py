from verify import *
import re, difflib
plain=['api_errors','fp_environment','l4_batch_fault','nl_zero_init','output_grid','py_contract_dump','sharpness','simd_dispatch','stream_alloc','stream_fault_rt','stream_no_rayon','stream_sharpness']
internal=['core_characterization','determinism','low_freq_correction','main_loudness_rounding','simd_parity','stream_contract','stream_scalar','zup_eps']
env={'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0','CARGO_TARGET_DIR':str(ROOT/'tmp/target-base')}
run('baseline-identity',['git','rev-parse','HEAD'],ROOT/'tmp/base')
(OUT/'decisions.md').write_text('''# Verification decisions\n\nCompletion criteria, fixed before work: (1) input and snapshot identity; (2) all V1-V7 assessed; (3) bilingual reports and evidence; (4) redaction and integrity verification. No product changes or scope extension.\n\nV5 decision probe, registered before mutation: if removing a batch or stream execution record makes the corresponding positive-counter test fail at its > 0 assertion, accept that counter detector; if it stays green or only fails to compile, reject its effectiveness. Budget: two mutations, one per record point, no additional probe matrix. Only the tmp/mutation worktree is changed. No threshold relaxation.\n\nCold-build interruption: an initial host clippy process was terminated during dependency preparation after prolonged inactivity; its Windows exit was 4294967295. The orchestrator was then restarted with explicit CARGO_NET_OFFLINE=true and TMP/TEMP within the authorized tmp directory, plus direct-to-file logs. Source and dependency files were not changed. Successful reruns supersede this interrupted attempt, which is not a product failure.\n''',encoding='utf-8')
for label,root in [('base',ROOT/'tmp/base'),('head',REPO)]:
  env['CARGO_TARGET_DIR']=str(ROOT/'tmp'/('target-'+label))
  for f in [False,True]:
    run(f'list-{label}-lib-{int(f)}',['cargo','test','--lib']+(['--features','internals'] if f else [])+['--','--list','--format','terse'],root/'soneflow',env)
  for group,tests,feat in [('plain',plain,[]),('internals',internal,['--features','internals']),('hash',['hash_gate'],[])]:
    run(f'list-{label}-{group}',['cargo','test']+feat+sum((['--test',t] for t in tests),[])+['--','--list','--format','terse'],root/'soneflow',env)
env['CARGO_TARGET_DIR']=str(ROOT/'tmp/target-base')
run('base-checked-kernels',['cargo','test','--lib','avx2::checked_tests','--','--nocapture'],ROOT/'tmp/base/soneflow',env)
run('base-hash-gate',['cargo','test','--test','hash_gate','--','--nocapture'],ROOT/'tmp/base/soneflow',env)
env['CARGO_TARGET_DIR']=str(ROOT/'tmp/target-head')
run('head-e1-3-metrics',['cargo','test','--features','internals','--test','simd_parity','simd_matches_scalar_end_to_end','--','--nocapture'],REPO/'soneflow',env)
run('mutation-worktree',['git','worktree','add','--detach',str(ROOT/'tmp/mutation'),'ba5c85c'])
mut=ROOT/'tmp/mutation'
for name,path,needle,test in [
 ('batch','soneflow/src/zwtv/batch_checked/avx2.rs','        #[cfg(test)]\n        super::test_counters::record_simd(true);','zwtv::batch_checked::tests::automatic_batch_backend_runs_simd_units'),
 ('stream','soneflow/src/zwtv/stream/tol_stage.rs','    #[cfg(test)]\n    super::test_stream_hooks::record_simd_fast_block();','zwtv::stream::tests::automatic_stream_backend_runs_simd_fast_blocks')]:
  env['CARGO_TARGET_DIR']=str(ROOT/'tmp'/('target-mutation-'+name))
  p=mut/path; original=p.read_bytes(); content=p.read_text(encoding='utf-8'); assert content.count(needle)==1
  try:
    p.write_text(content.replace(needle,'    // ASTRA V5 mutation: execution record removed.'),encoding='utf-8')
    run(f'mutation-{name}-diff',['git','diff','--',path],mut)
    run(f'mutation-{name}',['cargo','test','--lib',test,'--','--exact','--nocapture'],mut/'soneflow',env)
  finally:p.write_bytes(original)
run('mutation-restored',['git','diff','--exit-code'],mut)
