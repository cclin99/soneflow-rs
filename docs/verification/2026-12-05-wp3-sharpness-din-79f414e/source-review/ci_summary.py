import os
from runner import *
import re,json,collections,ast
S=OUT/'source-review';S.mkdir(exist_ok=True)
ci=(ROOT/'inputs/ci/run-47454348164-79f414e.log').read_text(encoding='utf-8-sig').splitlines()
by=collections.defaultdict(list)
for i,l in enumerate(ci,1):
    p=l.split('\t',2)
    if len(p)==3:by[p[0]].append((i,p[1],p[2]))
result={}
for job,lines in by.items():
    rusttests=sorted(set(re.findall(r'test ([\w:]+)(?: - should panic)? \.\.\. ok', '\n'.join(l[2] for l in lines))))
    pytests=sorted(set(re.findall(r'(tests/.*?) PASSED', '\n'.join(l[2] for l in lines))))
    keylines=[dict(line=i,step=s,text=l) for i,s,l in lines if any(re.search(p,l) for p in [r'hash gate:',r'py-contract',r'sharpness T5:',r'stream sharpness T6:',r'PASS native C ABI sharpness:',r'sharpness ok:',r'\d+ passed',r'matched \d+/\d+',r'Ran \d+ tests',r'^.*\bPASS\b',r'CRAP',r'semver-checks',r'Checking.*v0']) and not any(t in l for t in ['annexb','golden_','stream_golden'])]
    result[job]=dict(rust_tests=rusttests,python_tests=pytests,evidence=keylines)
(S/'ci-current-summary.json').write_text(json.dumps(result,indent=2))
for job in sorted(result):
    r=result[job]; print(job,'rust tests',len(r['rust_tests']),'python',len(r['python_tests']))
    if job.startswith('py') or job in ['contracts','arch','tools','semver']:
        for l in r['evidence']:
            if any(x in l['text'] for x in ['passed','matched','Ran ','CRAP','PASS','semver-checks','py-contract']):print(' ',l['text'][:500])
