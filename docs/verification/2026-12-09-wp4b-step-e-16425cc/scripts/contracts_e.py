import ast,collections,json,pathlib,re,shutil,sys
R=pathlib.Path('<WORK_DIR>');P=R/'repo';O=P/'docs/verification/2026-12-09-wp4b-step-e-16425cc';sys.path.insert(0,str(P/'tools'));import contract_tests as c
refs=c.references((P/'docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8'))
records=[]
dest=O/'test-lists';dest.mkdir(exist_ok=True)
for p in sorted((R/'tmp/test-lists').glob('*.jsonl')):
    records.extend(json.loads(l) for l in p.read_text(encoding='utf-8').splitlines());shutil.copyfile(p,dest/p.name)
matched,problems=c.problems_for(refs,records);assert all(': missing ' in p for p in problems)
missing=sorted((p,n) for p,n in refs if not any(c.matches(p,n,r) for r in records))
arm={
 'rounding_rejection_is_atomic_and_follows_domain_checks_aarch64':('lib','core::calc_slopes::checked_tests::',151),
 'fpcr_rounding_modes_are_read_only':('lib','numeric_guard::tests::',583),
 'guard_sets_fz_and_restores_fpcr_and_fpsr':('lib','zwtv::stream::denormal::tests::',85),
 'push_and_flush_restore_fpcr_and_fpsr':('integration','',295),
 'filter_bank_neon_matches_scalar':('internals','',345),
 'nl_loudness_neon_matches_scalar':('internals','',364)}
audit=[]
for p,n in missing:
    text=(P/p).read_text(encoding='utf-8')
    if p.endswith('.py'):
        d=next(x for x in ast.walk(ast.parse(text)) if isinstance(x,ast.FunctionDef) and x.name==n)
        row={'reference':p+'::'+n,'category':'Python; no local pytest execution','source_line':d.lineno,'cfg':'all four py runners','collection_step':'pytest-junit','expected_src':p,'expected_test':n,'ignored':False,'evidence':'python-reference-audit.json; ci.yml:429-433'}
    else:
        assert n in arm
        step,prefix,line=arm[n]
        assert '#[cfg(all(test, target_arch = "aarch64"))]' in text if n.startswith('guard_sets') else '#[cfg(target_arch = "aarch64")]' in text
        row={'reference':p+'::'+n,'category':'Rust aarch64-only; local architecture is x86_64','source_line':next(i for i,l in enumerate(text.splitlines(),1) if re.search(r'fn '+n+r'\(',l)),'cfg_line':line,'cfg':'aarch64; both ubuntu-24.04-arm and macos-15','collection_step':step,'expected_src':'soneflow/src/lib.rs' if '/src/' in p else p,'expected_test':prefix+n,'ignored':False,'evidence':'logs/arm-cfg-audit.log; denormal.rs:85-86; ci.yml collection commands'}
    synthetic={'src':row['expected_src'],'test':row['expected_test']}
    assert c.matches(p,n,synthetic)
    row['static_path_rule_matches']=True;row['evidence_boundary']='STATIC PREDICTION, NOT AN EXECUTED OR COLLECTED ARM/PYTHON TEST'
    audit.append(row)
counts=collections.Counter(r['category'] for r in audit)
result={'references':len(refs),'actual_local_rows':len(records),'actual_matched':matched,'actual_missing':len(missing),'actual_ambiguous':0,'actual_ignored_references':0,'categories':dict(counts),'missing':audit}
(O/'contract-reference-classification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
lines=['# V8 Local contract inventories and missing references','',f'Actual local result: {matched}/{len(refs)} references matched from {len(records)} inventory rows; {len(missing)} missing, 0 ambiguous, 0 ignored/skipped references. contract_tests.py exits 1 as expected. The six Rust omissions are due to this host being x86_64 (not merely non-Linux); those tests compile on both Linux and macOS aarch64. Python was not executed or collected locally.','', '| Missing reference | Category | Source line / cfg line | Future collection | Static path rule |','|---|---|---|---|---|']
for r in audit:lines.append('| '+r['reference']+' | '+r['category']+' | '+str(r['source_line'])+' / '+str(r.get('cfg_line','none'))+' | '+r['collection_step']+' | matches |')
lines+=['','The expected_src/expected_test fields in the JSON are static predictions only, never merged into actual test inventories. All 28 Python references occur once in their file; the four workflow files contain no skip/skipif/xfail calls/decorators. HASH_GATE_DUMP_ONLY returns normally and does not emit a JUnit skipped testcase.','', 'The expanded ignore search (`git grep -nE \'#\\[ignore|ignore\\)\' -- soneflow soneflow-ffi`) has four hits: two local-only golden helpers, the manual py_contract_dump helper, and stream_contract throughput helper. None is a contract reference. Two Rust references have duplicate function names: quality_v1 environment modules are x86_64 versus aarch64; main_loudness_rounding functions are any(x86_64,aarch64) versus its negation. They are mutually exclusive within every platform/step.','', 'Prediction: after all prerequisite jobs succeed, contracts matches 164/164 and exits 0. This is code-based prediction; the real CI inventories and job remain pending.']
(O/'contract-reference-classification.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='missing'},indent=2))
