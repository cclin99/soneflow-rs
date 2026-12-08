from r2_run import *
import re,difflib,hashlib
# Decision probes: absent counter or scalar-only run must fail specifically at the final
# counter assertion; otherwise R2-V1 FAIL. Two mutations, one run each. P6 probe:
# projected other-architecture branch warning => blocker under any-configuration rule.
base=TMP/'base-r2'
run('base-worktree',['git','worktree','add',str(base),'ba5c85c'])
for dump in ['0','1']:
  for label,repo in [('base',base),('head',REPO)]:
    run(f'hash-{label}-{dump}',['cargo','test','--test','hash_gate','--','--nocapture'],repo/'soneflow',{'CARGO_TARGET_DIR':str(TMP/f'target-r2-{label}'),'HASH_GATE_DUMP_ONLY':dump})
name='zwtv::stream::sharpness_tests::stream_simd_specific_loudness_matches_scalar_end_to_end'
for label in ['counter','backend']:
  copy=TMP/f'mutation-r2-{label}'
  code,_=run(f'mutation-{label}-worktree',['git','worktree','add','--detach',str(copy),'46071f7'])
  if code:raise RuntimeError('worktree failed')
  if label=='counter':
    path=copy/'soneflow/src/zwtv/stream/tol_stage.rs'; old=path.read_text(); needle='    #[cfg(test)]\n    super::test_stream_hooks::record_simd_fast_block();'; assert old.count(needle)==1; new=old.replace(needle,'    // R2 mutation: remove the test-only SIMD fast-path record.')
  else:
    path=copy/'soneflow/src/zwtv/stream/sharpness_tests.rs';old=path.read_text();needle='let (simd, blocks) = stream_specific_loudness(true, &signal);';assert old.count(needle)==1;new=old.replace(needle,'let (simd, blocks) = stream_specific_loudness(false, &signal);')
  path.write_text(new,encoding='utf-8')
  run(f'mutation-{label}-diff',['git','diff'],copy)
  run(f'mutation-{label}-test',['cargo','test','--lib',name,'--','--exact','--nocapture'],copy/'soneflow',{'CARGO_TARGET_DIR':str(TMP/f'target-r2-mutation-{label}')})
# Standalone cfg projection: no false claim of cross-target whole-crate execution.
head=(REPO/'soneflow/tests/hash_gate.rs').read_text()
helper=head[head.index('type Hashes ='):head.index('/// The NEON loudness')]
probe=TMP/'r2_p6.rs'
probe.write_text('const EXPECTED_SHARPNESS_SCALAR: (u64,u64,u64) = (0,0,0);\n'+helper+'fn main() {\n let sharpness_scalar = (0,0,0);\n let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);\n eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");\n}\n',encoding='utf-8')
(OUT/'p6-projection.rs').write_text(probe.read_text(),encoding='utf-8')
run('p6-projection',['rustc','--edition=2024','--emit=metadata','-D','warnings',str(probe),'-o',str(TMP/'r2_p6.rmeta')],TMP)
# Compare all cargo output preserving raw logs; exact program lines separately.
results={}
for dump in ['0','1']:
  a=(OUT/'logs'/f'hash-base-{dump}.txt').read_text();b=(OUT/'logs'/f'hash-head-{dump}.txt').read_text()
  (OUT/f'hash-raw-{dump}.diff').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='base raw',tofile='head raw')),encoding='utf-8')
  def program(t):return '\n'.join(x for x in t.splitlines() if x.startswith(('scalar:','scalar mosqito_tail:','avx2:','avx2 mosqito_tail:','sharpness scalar:','sharpness avx2:','hash gate:','sharpness hash gate:')))+'\n'
  pa,pb=program(a),program(b)
  for label,t in [('base',pa),('head',pb)]: (OUT/f'hash-program-{label}-{dump}.txt').write_text(t,encoding='utf-8')
  # Remove ONLY cargo metadata, test harness timing (not any application lines).
  def normalized(t):
    lines=[]
    for x in t.splitlines():
      if re.match(r'^\s*(Compiling |Finished |Running )',x):continue
      x=re.sub(r'finished in [0-9.]+s','finished in <elapsed>',x)
      lines.append(x)
    return '\n'.join(lines)+'\n'
  na,nb=normalized(a),normalized(b)
  (OUT/f'hash-normalized-{dump}.diff').write_text(''.join(difflib.unified_diff(na.splitlines(True),nb.splitlines(True),fromfile='base normalized',tofile='head normalized')),encoding='utf-8')
  results[dump]={'raw_equal':a==b,'program_equal':pa==pb,'program_lines':len(pa.splitlines()),'normalized_equal':na==nb,'normalization':'drop Cargo Compiling/Finished/Running metadata; replace harness elapsed duration only; preserve all other lines, order, whitespace and values'}
(OUT/'hash-comparison.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(results)
