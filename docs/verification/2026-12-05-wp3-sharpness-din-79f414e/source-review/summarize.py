import os
from runner import *
import re,json,statistics,ast
S=OUT/'source-review'
def lines(name):return (OUT/'commands'/f'{name}.log').read_text(encoding='utf-8').splitlines()
def rustlist(name,integration=False):
    result=set();file='lib'
    for l in lines(name):
        m=re.search(r'Running tests[\\/]([^ .]+)\.rs',l)
        if m:file=m.group(1)
        if l.endswith(': test'):result.add((file+'::' if integration else '')+l[:-6])
    return result
def pylst(name):return {l.strip() for l in lines(name) if l.startswith('tests/') and '::' in l}
comparisons={}
for feature in [False,True]:
    a=rustlist(f'list-lib-old-{feature}');b=rustlist(f'list-lib-new-{feature}');assert a and b
    comparisons[f'lib-internals-{feature}']=dict(old_count=len(a),new_count=len(b),removed=sorted(a-b),added=sorted(b-a))
for kind,fn in [('integration',lambda n:rustlist(n,True)),('pytest',pylst)]:
    a=fn(f'{kind}-'+('list' if kind=='integration' else 'collect')+'-old');b=fn(f'{kind}-'+('list' if kind=='integration' else 'collect')+'-new');assert a and b
    comparisons[kind]=dict(old_count=len(a),new_count=len(b),removed=sorted(a-b),added=sorted(b-a))
comparisons['tools']=json.loads((S/'unit-collection-comparison.json').read_text())
assert all(not x['removed'] for x in comparisons.values())
(S/'test-collection-comparison.json').write_text(json.dumps(comparisons,indent=2))
# Assert old x86 lib names in both current x86 CI runs. This uses actual names, not job greenness.
ci=json.loads((S/'ci-current-summary.json').read_text());old=rustlist('list-lib-old-False')
ci_sets={job:dict(old_lib_count=len(old),missing=sorted(old-set(ci[job]['rust_tests']))) for job in ['test (ubuntu-latest)','test (windows-latest)']};assert not any(x['missing'] for x in ci_sets.values())
(S/'ci-old-lib-preservation.json').write_text(json.dumps(ci_sets,indent=2))
# Recorded command result inventory, including failures rather than suppressing them.
commands=[]
for f in sorted((OUT/'commands').glob('*.json')):
    r=json.loads(f.read_text());name=r.get('name',f.stem);tests=[]
    if (f.with_suffix('.log')).exists():
        text=f.with_suffix('.log').read_text();tests=[dict(passed=int(a),failed=int(b),ignored=int(c),filtered=int(d)) for a,b,c,d in re.findall(r'test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored; \d+ measured; (\d+) filtered out',text)]
    commands.append(dict(name=name,exit_code=r.get('exit_code'),test_groups=tests))
(S/'command-outcomes.json').write_text(json.dumps(commands,indent=2))
metrics=json.loads((OUT/'fnmetrics.json').read_text());new=[];old_files={}
for r in metrics:
    if r['test']:continue
    if r['file'] not in old_files:
        p=subprocess.run(['git','show','9c0a43b:'+r['file']],cwd=REPO,capture_output=True);old_files[r['file']]=p.stdout.decode('utf-8')
    old=old_files[r['file']];short=r['name'].split('::')[-1]
    if not re.search(r'\bfn\s+'+re.escape(short)+r'\b',old):new.append(r)
new.sort(key=lambda r:(-r['cc'],-r['ploc'],r['file'],r['start']))
(S/'new-function-metrics.json').write_text(json.dumps(new,indent=2))
print('collections', {k:(v['old_count'],v['new_count'],len(v['removed'])) for k,v in comparisons.items()})
print('new top CC',new[:3])
# Hash original supplied input files; no input copies enter delivery.
inputs=json.loads((OUT/'inputs-hashes.json').read_text())
for p in (ROOT/'inputs/ci').glob('*'):
    if p.is_file():inputs[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
(OUT/'inputs-hashes.json').write_text(json.dumps(inputs,indent=2))
