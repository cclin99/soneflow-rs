import json, pathlib, subprocess, sys
root=pathlib.Path.cwd(); repo=root/'repo'
sys.path.insert(0,str(repo/'tools'))
from arch_check import code_lines
before=json.loads((root/'tmp/static-kernel-base-metrics.json').read_text())
after=json.loads((root/'tmp/static-kernel-final-metrics.json').read_text())
cmd=['git','-C','repo','diff','--name-only','6b4ff5d','7fc9834','--','soneflow/src']
p=subprocess.run(cmd,text=True,capture_output=True)
with (root/'tmp/static-kernel-commands.jsonl').open('a') as f: f.write(json.dumps({'command':' '.join(cmd),'exit_code':p.returncode})+'\n')
p.check_returncode(); files=p.stdout.splitlines()
rows=[]
for file in files:
    old=(root/'tmp/base'/file).read_text(encoding='utf-8')
    new=(repo/file).read_text(encoding='utf-8')
    rows.append({'file':file,'non_test_lines_before':code_lines(old),'non_test_lines_after':code_lines(new),'product_functions_before':sum(r['file']==file and not r['test'] for r in before),'product_functions_after':sum(r['file']==file and not r['test'] for r in after)})
result={'file_metrics':rows,'totals':{'before':{'all':len(before),'product':sum(not r['test'] for r in before)},'after':{'all':len(after),'product':sum(not r['test'] for r in after)}},'batch_levels':[{k:r[k] for k in ('file','name','start','end','cc','ploc','test')} for r in after if r['file'] in ['soneflow/src/zwtv/batch_checked/neon.rs','soneflow/src/zwtv/batch_checked/avx2.rs'] and r['start']<420],'specified_functions':{tag:[r for r in rr if (r['name'] in ['use_simd','neon_available','levels_with_backend','nonlinear_with_backend','third_octave_levels_with_mode_and_backend','nl_loudness_with']) or (r['name']=='advance_sample_checked' and r['file'].endswith('tol_stage.rs'))] for tag,rr in [('before',before),('after',after)]}}
(root/'tmp/static-kernel-metrics-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
for r in rows: print(f"{r['file']} | {r['non_test_lines_before']} -> {r['non_test_lines_after']} | {r['product_functions_before']} -> {r['product_functions_after']}")
for r in result['batch_levels']: print(r)
print('specified')
for tag, rr in result['specified_functions'].items():
 for r in rr: print(tag, r['file'],r['name'],r['start'],r['cc'],r['ploc'])
