import os
from pathlib import Path
import json,statistics as st,math,csv,re,hashlib
ROOT=Path(os.environ['WP3_ACCEPTANCE_ROOT']);OUT=ROOT/'tmp/evidence/performance/aarch64';OUT.mkdir(parents=True,exist_ok=True)
def stats(a):return dict(n=len(a),mean_ns=st.mean(a),sd_ns=st.stdev(a),median_ns=st.median(a),min_ns=min(a),max_ns=max(a))
allruns={}
for run in ['47457599698','47457603297']:
    runroot=ROOT/'inputs/bench'/f'run-{run}';base=next(p for p in runroot.iterdir() if p.is_dir());env=(base/'environment.txt').read_text()
    assert 'old: 9c0a43b63a7ff17a088010cd8872dea207ec6949' in env and 'new: 79f414e43084f429e5e583e90081b706feaf6ee3' in env
    assert sorted(p.name for p in base.glob('round-*'))==[f'round-{i:02}' for i in range(1,31)]
    rows=[];groups={};files=[]
    for i in range(1,31):
        for arm in ['old','new']:
            paths=list((base/f'round-{i:02}'/arm).rglob('estimates.json'))
            # artifact has only current estimates; explicitly select /new/ if other directories exist.
            paths=[p for p in paths if p.parent.name=='new']
            assert len(paths)==2,(i,arm,len(paths))
            for p in paths:
                rel=p.relative_to(base/f'round-{i:02}'/arm);key='/'.join(rel.parts[:-2]);v=json.loads(p.read_text())['median']['point_estimate']
                rows.append(dict(round=i,arm=arm,bench=key,median_ns=v,file=str(p.relative_to(ROOT/'inputs/bench'))))
                groups.setdefault(key,{}).setdefault(arm,[]).append(v)
                files.append(dict(path=str(p.relative_to(ROOT/'inputs/bench')),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    summary={}
    for key,g in groups.items():
        d=[b-a for a,b in zip(g['old'],g['new'])];se=st.stdev(d)/math.sqrt(30)
        summary[key]={'old':stats(g['old']),'new':stats(g['new']),'paired':dict(n=30,dbar_ns=st.mean(d),sd_ns=st.stdev(d),se_ns=se,t=1.699,upper_ns=st.mean(d)+1.699*se,differences_ns=d),'verdict':'REPORT_ONLY'}
    supplied=json.loads((base/'summary.json').read_text())['benches'];differences=[]
    for k,v in summary.items():
        for arm in ['old','new','paired']:
            for field,value in v[arm].items():
                if field=='differences_ns': continue
                expected=supplied[k][arm][field]
                if not math.isclose(value,expected,rel_tol=1e-14,abs_tol=1e-8):differences.append([k,arm,field,value,expected])
    suppliedrows=list(csv.DictReader((base/'rounds.csv').open()))
    print(run,'rows.csv columns',list(suppliedrows[0]),'rows',len(suppliedrows))
    allruns[run]=dict(artifact=base.name,environment_fields=[l for l in env.splitlines() if any(l.startswith(x) for x in ['runner label:','old:','new:','rounds:','filter:','RAYON','rustc','host:','Apple','Model name:','CPU(s):'])],benches=summary,supplied_summary_differences=differences,raw_files=files)
    with (OUT/f'{run}-rounds.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(OUT/'recomputed.json').write_text(json.dumps(allruns,indent=2))
print(json.dumps({r:{k:{'dbar_ns':v['paired']['dbar_ns'],'upper_ns':v['paired']['upper_ns']} for k,v in x['benches'].items()} for r,x in allruns.items()},indent=2))
