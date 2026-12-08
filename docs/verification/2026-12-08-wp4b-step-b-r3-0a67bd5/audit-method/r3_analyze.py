from pathlib import Path
import json,re,hashlib,collections,shutil
W=Path(r'<WORK_DIR>'); R=W/'repo'; O=R/'docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5'
def write(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def norm(x):
 if isinstance(x,list): return [norm(v) for v in x]
 if isinstance(x,dict): return {k:norm(v) for k,v in x.items() if k not in ['rendered','line_start','line_end','byte_start','byte_end']}
 if isinstance(x,str):
  for root in [W/'tmp/r3-baseline',W/'tmp/r3-previous',R]: x=x.replace(str(root),' <SNAPSHOT>').replace(root.as_posix(),' <SNAPSHOT>')
 return x
comparisons={}
for feat in ['default','internals']:
 bags={}
 for label in ['baseline','head']:
  raw=[]; rendered=[]
  for line in (O/'logs'/f'riscv-{label}-{feat}.stdout.log').read_text(encoding='utf-8').splitlines():
   obj=json.loads(line)
   if obj.get('reason')=='compiler-message':
    msg=obj['message']; raw.append({'target':obj['target']['name'],'message':norm(msg)})
    rendered.append(msg.get('rendered',''))
  write(f'riscv-{label}-{feat}-diagnostics.json',raw)
  (O/f'riscv-{label}-{feat}-rendered.log').write_text(''.join(rendered),encoding='utf-8')
  bags[label]=collections.Counter(json.dumps(d,sort_keys=True) for d in raw)
 new=bags['head']-bags['baseline']; gone=bags['baseline']-bags['head']
 comparisons[feat]={'equal_multiset':bags['head']==bags['baseline'],'baseline_count':sum(bags['baseline'].values()),'head_count':sum(bags['head'].values()),'new':[json.loads(k) for k in new.elements()],'removed':[json.loads(k) for k in gone.elements()]}
write('riscv-comparison.json',{'method':'Complete compiler-message diagnostic multisets; preserve level, code, message, child diagnostics, primary/secondary spans, column positions, source text, labels and suggestions. Normalize only snapshot absolute prefixes, line numbers, byte offsets implied by line displacement; rendered duplicated text retained separately. No error or warning filtered. Build progress and Cargo summary stderr retained separately.','features':comparisons})
prev=W/'tmp/r3-previous'; hp=(prev/'soneflow/tests/hash_gate.rs').read_text(); hh=(R/'soneflow/tests/hash_gate.rs').read_text(); sp=(prev/'soneflow/tests/simd_parity.rs').read_text(); sh=(R/'soneflow/tests/simd_parity.rs').read_text()
old='#[cfg(not(target_arch = "aarch64"))]\n    let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);'
new='#[cfg(target_arch = "x86_64")]\n    let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);\n    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))]\n    let sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);'
snew='#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))]\nfn simd_parity_signal()'
attrs=[]
for m in re.finditer(r'((?:#\[[^\n]+\]\n)+)fn (\w+)\(',sh):
 if '#[test]' in m[1]: attrs.append({'name':m[2],'attributes':m[1].strip(),'line':sh[:m.start()].count('\n')+1})
base=['automatic_dispatch_is_the_detected_simd_backend','stream_simd_matches_scalar_end_to_end','batch_simd_matches_scalar_end_to_end','filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64']
static={'hash_only_exact_decl_replacement':hp.count(old)==1 and hp.replace(old,new)==hh,'simd_only_exact_helper_cfg_insertion':sh.count(snew)==1 and sh.replace(snew,'fn simd_parity_signal()')==sp,'aarch64_order':'Linux assertion mode: scalar :277; scalar tail :279-282; sharpness :299 -> :193-196; NEON guard :301 -> :207 -> common/mod.rs:157. macOS dump mode: :269 -> :207 -> common/mod.rs:157 before return. R3 changes after :327 are cfg-false on aarch64; full earlier flow identical to 46071f7. Static conclusion; not ARM execution.','test_attributes':attrs,'x86_set':sorted(base+['filter_bank_avx2_matches_scalar','nl_loudness_avx2_matches_scalar']),'aarch64_set':sorted(base+['filter_bank_neon_matches_scalar','nl_loudness_neon_matches_scalar']),'call_sites':[{'line':303,'cfg':'x86_64'},{'line':352,'cfg':'aarch64'},{'line':447,'cfg':'x86_64 or aarch64'}]}
write('static-checks.json',static)
lists={label:(O/'logs'/f'simd-list-{label}.stdout.log').read_text().splitlines() for label in ['previous','head']}
write('test-set-comparison.json',{'equal_stdout':lists['previous']==lists['head'],'previous':lists['previous'],'head':lists['head'],'aarch64':'Static proof: sole helper cfg added is true on ARM; all test functions and attributes byte-identical; both ARM target/feature clippy compile checks recorded separately.'})
expected=['hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]','sharpness hash gate: asserted ["scalar", "avx2"]']
text=(O/'logs/hash-gate.stderr.log').read_text(); actual=[line for line in text.splitlines() if 'hash gate: asserted ' in line]
write('asserted-comparison.json',{'expected_from_brief':expected,'actual':actual,'exact_equal':expected==actual})
for name in ['r3_run.py','r3_analyze.py']:
 shutil.copyfile(W/'tmp'/name,O/'audit-method'/name)
print(json.dumps({'riscv':comparisons,'static_exact':[static['hash_only_exact_decl_replacement'],static['simd_only_exact_helper_cfg_insertion']],'asserted_equal':expected==actual,'test_lists_equal':lists['previous']==lists['head']},indent=2))
