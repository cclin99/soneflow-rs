import os
from pathlib import Path
import json,statistics as st,math,csv
ROOT=Path(os.environ['WP3_ACCEPTANCE_ROOT']);P=ROOT/'tmp/evidence/performance/x86'
def stats(x):return dict(n=len(x),mean=st.mean(x),sd=st.stdev(x),median=st.median(x),minimum=min(x),maximum=max(x))
rows=[];result={}
for kind,arms in [('regression',['old','new']),('cost',['off','on'])]:
    per={}
    for i in range(1,31):
        for arm in arms:
            files=list((P/kind/f'round-{i:02}'/arm).rglob('estimates.json'));assert len(files)==(4 if kind=='regression' else 2)
            for f in files:
                bench='/'.join(f.relative_to(P/kind/f'round-{i:02}'/arm).parts[:-2]);key=bench if kind=='regression' else bench.rsplit('/',1)[1];v=json.loads(f.read_text())['median']['point_estimate']
                rows.append(dict(kind=kind,round=i,arm=arm,bench=bench,median_ns=v));per.setdefault(key,{}).setdefault(arm,[]).append(v)
    result[kind]={}
    for key,x in per.items():
        a,b=[x[k] for k in arms];assert len(a)==len(b)==30
        paired=[y-z for z,y in zip(a,b)] if kind=='regression' else [y/z for z,y in zip(a,b)]
        p=stats(paired);se=p['sd']/math.sqrt(30);margin=1.699*se;upper=p['mean']+margin;limit=.01*st.mean(a) if kind=='regression' else 1.10
        verdict='PASS' if upper<=limit else ('UNDETERMINED' if ((margin>limit) if kind=='regression' else (p['mean']<=1.10)) else 'FAIL')
        result[kind][key]={arms[0]:stats(a),arms[1]:stats(b),'paired':p,'se':se,'t':1.699,'margin':margin,'upper':upper,'limit':limit,'verdict':verdict,'paired_values':paired}
(P/'summary.json').write_text(json.dumps(result,indent=2))
with (P/'rounds.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(json.dumps(result,indent=2))
