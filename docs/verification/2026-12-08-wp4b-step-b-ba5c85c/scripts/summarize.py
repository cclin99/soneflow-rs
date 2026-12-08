from verify import *
import re,json

def inventory(log):
 rows=set();binary='lib'
 for line in log.splitlines():
  m=re.search(r'Running .*?tests[\\/]([A-Za-z0-9_]+)\.rs',line)
  if m:binary=m.group(1)
  m=re.fullmatch(r'(\S+): test',line.strip())
  if m:rows.add((binary+'::' if binary!='lib' else '')+m.group(1))
 return rows

def summaries():
 groups={}
 for group in ['lib-0','lib-1','plain','internals','hash']:
  old=inventory((OUT/f'logs/list-base-{group}.txt').read_text(encoding='utf-8'))
  new=inventory((OUT/f'logs/list-head-{group}.txt').read_text(encoding='utf-8'))
  mapped={x.replace('::avx2::checked_tests::','::simd_kernel_tests::').replace('order5_batch_avx2_lane_isolation_tol_and_nl','order5_batch_simd_lane_isolation_tol_and_nl') for x in old}
  groups[group]={'baseline_count':len(old),'head_count':len(new),'missing':sorted(mapped-new),'added':sorted(new-mapped),'renamed':[{'old':x,'new':x.replace('::avx2::checked_tests::','::simd_kernel_tests::').replace('order5_batch_avx2_lane_isolation_tol_and_nl','order5_batch_simd_lane_isolation_tol_and_nl')} for x in sorted(old) if x not in mapped]}
  assert not mapped-new,(group,mapped-new)
  expected={'lib-0':(186,190),'lib-1':(186,190),'plain':(37,38),'internals':(45,49),'hash':(1,1)}[group]
  assert (len(old),len(new))==expected,(group,len(old),len(new),expected)
 (OUT/'inventory-comparison.json').write_text(json.dumps(groups,indent=2),encoding='utf-8')
 a=(OUT/'logs/base-hash-gate.txt').read_text();b=(OUT/'logs/hash-gate.txt').read_text()
 lines=lambda text:[x for x in text.splitlines() if 'hash gate: asserted [' in x]
 assert lines(a)==lines(b)==['hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]','sharpness hash gate: asserted ["scalar", "avx2"]']
 (OUT/'hash-assertion-comparison.txt').write_text('\n'.join(lines(a))+'\nBaseline and HEAD lines are identical; both executions exited 0.\n',encoding='utf-8')
 assert 'test result: ok. 10 passed; 0 failed' in (OUT/'logs/base-checked-kernels.txt').read_text()
 for kind in ['batch','stream']:
  t=(OUT/f'logs/mutation-{kind}.txt').read_text()
  assert 'test result: FAILED. 0 passed; 1 failed' in t
  assert 'Compiling soneflow v0.4.0' in t and 'tmp\\mutation\\soneflow' in t,t[:2000]
  assert 'target-mutation-'+kind in t
  assert ('levels ran no SIMD unit' if kind=='batch' else 'the automatic stream backend ran no SIMD fast-path block') in t
 print(json.dumps(groups,indent=2))
if __name__=='__main__':summaries()
