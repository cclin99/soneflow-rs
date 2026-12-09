from verify import cargo, ROOT
_,code=cargo('hash-gate-base',['test','--test','hash_gate','--','--nocapture'],base=ROOT/'tmp/base',env={'REQUIRE_AVX2':'1','HASH_GATE_DUMP_ONLY':'0'})
raise SystemExit(code)
