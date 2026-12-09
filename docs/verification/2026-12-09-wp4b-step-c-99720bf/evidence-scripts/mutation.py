from verify import *
base=ROOT/'tmp/mutation'
p=base/'soneflow/src/zwtv/stream/tol_stage.rs'
original=p.read_text(encoding='utf-8')
needle='    #[cfg(test)]\n    super::test_stream_hooks::record_simd_fast_block();\n'
assert original.count(needle)==1
p.write_text(original.replace(needle,''),encoding='utf-8')
diff,code=run('mutation-diff',['git','diff','--','soneflow/src/zwtv/stream/tol_stage.rs'],base)
(OUT/'mutation.diff').write_text(diff,encoding='utf-8')
assert code==0
output,code=cargo('mutation-lib',['test','--lib'],base=base,env={'REQUIRE_AVX2':'1'},expected=101)
failed=sorted(re.findall(r'^test (\S+) \.\.\. FAILED$',output,re.M))
expected=sorted(['zwtv::stream::tests::automatic_stream_backend_runs_simd_fast_blocks','zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end'])
(OUT/'mutation-result.json').write_text(json.dumps(dict(exit_code=code,failed=failed,expected=expected,matched=code==101 and failed==expected),indent=2),encoding='utf-8')
print(json.dumps(dict(exit_code=code,failed=failed,matched=code==101 and failed==expected)))
