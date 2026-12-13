import argparse, hashlib, json, math, os, pathlib, re, statistics, subprocess, sys, tarfile, time
ROOT=pathlib.Path(__file__).resolve().parent
REPO=ROOT.parent/'repo'
OLD='77729f1bc8ec444b5c2708e4950872c0eded6f1a'
NEW='cfe0950dfc9fb7dabbadb78771ebb8b13791d56b'
ENV=os.environ.copy()
ENV.update(CARGO_PROFILE_BENCH_CODEGEN_UNITS='1',RAYON_NUM_THREADS='1',REQUIRE_AVX2='1')
ENV.pop('HASH_GATE_DUMP_ONLY',None)
AIDS=[f'zwtv_10s_t1/{b}/480000' for b in ('scalar','avx2')]+[f'stream_push{p}_10s_480chunk/{b}' for p in ('','_quality','_sharpness') for b in ('scalar','avx2')]
AFILTER='zwtv_10s_t1|stream_push_10s_480chunk|stream_push_quality_10s_480chunk|stream_push_sharpness_10s_480chunk'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,cwd,log,env=None):
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w',encoding='utf-8') as f:
        f.write(json.dumps({'cmd':cmd,'cwd':str(cwd),'start':time.time()})+'\n');f.flush()
        r=subprocess.run(cmd,cwd=cwd,env=env or ENV,stdout=f,stderr=subprocess.STDOUT)
        f.write('\n'+json.dumps({'exit':r.returncode,'end':time.time()})+'\n')
    print(f'{log.name}: exit {r.returncode}',flush=True)
    if r.returncode: raise RuntimeError(f'Failed: {log}')
def prepare():
    meta={}
    for arm,commit in [('old',OLD),('new',NEW)]:
        src=ROOT/('source-'+arm); target=ROOT/('target-'+arm); arc=ROOT/(arm+'.tar')
        if src.exists(): raise RuntimeError('Source exists; refusing overwrite')
        subprocess.run(['git','archive','--format=tar',f'--output={arc}',commit],cwd=REPO,check=True)
        src.mkdir()
        with tarfile.open(arc) as tf:
            names=tf.getnames()
            if any(n.startswith(('data/','private/')) for n in names): raise RuntimeError('Restricted archive entry')
            tf.extractall(src,filter='data')
        meta[arm]={'commit':commit,'archive_sha256':sha(arc),'source':str(src),'target':str(target)}
    (ROOT/'sources.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
def build():
    meta=json.loads((ROOT/'sources.json').read_text())
    for arm in ('old','new'):
        m=meta[arm];env=ENV.copy();env['CARGO_TARGET_DIR']=m['target']
        run(['cargo','bench','-p','soneflow','--bench','loudness','--no-run'],m['source'],ROOT/'logs'/f'build-{arm}.log',env)
        exes=list(pathlib.Path(m['target']).glob('release/deps/loudness-*.exe'))
        if len(exes)!=1: raise RuntimeError(str(exes))
        m.update(exe=str(exes[0]),exe_sha256=sha(exes[0]))
    (ROOT/'binaries.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
def bench(phase,round_,arm,backend='',single=None,batch=1):
    binaries=json.loads((ROOT/'binaries.json').read_text());which=arm if phase=='A' else 'new';m=binaries[which]
    if sha(pathlib.Path(m['exe']))!=m['exe_sha256']: raise RuntimeError('Binary changed')
    home=ROOT/'criterion'/f'batch-{batch}'/phase/(backend or 'all')/f'{round_:02d}'/arm
    if home.exists(): raise RuntimeError('Refusing overwrite '+str(home))
    home.mkdir(parents=True)
    filt=AFILTER if phase=='A' else f'^stream_push_{"quality" if arm=="off" else "specific"}_10s_480chunk/{backend}$'
    ids=AIDS if phase=='A' else [f'stream_push_{"quality" if arm=="off" else "specific"}_10s_480chunk/{backend}']
    if single: filt='^'+re.escape(single)+'$';ids=[single]
    env=ENV.copy();env['CRITERION_HOME']=str(home)
    run([m['exe'],filt,'--bench','--noplot'],m['source'],home/'stdout.log',env)
    vals={}
    for p in home.rglob('new/benchmark.json'):
        b=json.loads(p.read_text());fid=b['full_id'];e=p.with_name('estimates.json');vals[fid]=json.loads(e.read_text())['median']['point_estimate']
    if sorted(vals)!=sorted(ids): raise RuntimeError(f'full_id mismatch: {vals.keys()} expected {ids}')
    record={'phase':phase,'round':round_,'arm':arm,'backend':backend,'batch':batch,'values':vals}
    with (ROOT/'measurements.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(record)+'\n')
    return vals
def measure():
    gate=json.loads((ROOT/'authorization.json').read_text())
    if gate['candidate']!=NEW or gate['ci_conclusion']!='success':raise RuntimeError('Not authorized')
    p=pathlib.Path(gate['prereg_path'])
    if sha(p)!=gate['prereg_sha256'].lower():raise RuntimeError('Prereg mismatch')
    for r in range(1,31):
        for arm in (['old','new'] if r%2 else ['new','old']): bench('A',r,arm)
        for backend in ('avx2','scalar'):
            for arm in (['off','on'] if r%2 else ['on','off']): bench('B',r,arm,backend)
        print(f'ROUND {r}/30 COMPLETE',flush=True)
    analyze()
def analyze():
    rows=[json.loads(x) for x in (ROOT/'measurements.jsonl').read_text().splitlines()]
    results=[]
    for phase,group in [('A',x) for x in AIDS]+[('B',x) for x in ('avx2','scalar')]:
        a=[];b=[]
        batches=sorted({x['batch'] for x in rows if x['phase']==phase and (group in x['values'] if phase=='A' else x['backend']==group)})
        batch=max(batches)
        for r in range(1,31):
            def val(arm):
                matches=[x for x in rows if x['batch']==batch and x['phase']==phase and x['round']==r and x['arm']==arm and (group in x['values'] if phase=='A' else x['backend']==group)]
                if len(matches)!=1:raise RuntimeError('Missing/duplicate measurement')
                return matches[0]['values'][group] if phase=='A' else next(iter(matches[0]['values'].values()))
            a.append(val('old' if phase=='A' else 'off'));b.append(val('new' if phase=='A' else 'on'))
        delta=[y-x if phase=='A' else y/x for x,y in zip(a,b)];mean=statistics.mean(delta);margin=1.699*statistics.stdev(delta)/math.sqrt(30)
        limit=statistics.mean(a)*.01 if phase=='A' else 1.10;noise=limit if phase=='A' else .01
        status='PASS' if mean+margin<=limit else (('REMEASURE' if batch==1 else 'BLOCKED') if margin>noise else 'FAIL')
        results.append(dict(phase=phase,group=group,batch=batch,n=30,old_or_off_mean=statistics.mean(a),new_or_on_mean=statistics.mean(b),mean=mean,margin=margin,upper=mean+margin,limit=limit,status=status,first_old_or_off=statistics.mean(delta[::2]),first_new_or_on=statistics.mean(delta[1::2])))
    (ROOT/('analysis-batch-'+str(max(x['batch'] for x in rows))+'.json')).write_text(json.dumps(results,indent=2),encoding='utf-8');print(json.dumps(results,indent=2),flush=True)
def remeasure():
    results=json.loads((ROOT/'analysis-batch-1.json').read_text())
    if any(x['status']=='FAIL' for x in results): raise RuntimeError('STOP: formal FAIL; no further measurement')
    for x in results:
        if x['status']!='REMEASURE':continue
        phase=x['phase'];group=x['group']
        for r in range(1,31):
            arms=['old','new'] if phase=='A' else ['off','on']
            if not r%2:arms.reverse()
            for arm in arms:bench(phase,r,arm,group,single=group if phase=='A' else None,batch=2)
            print(f'REMEASURE {phase} {group} ROUND {r}/30 COMPLETE',flush=True)
        analyze()
        final=json.loads((ROOT/'analysis-batch-2.json').read_text())
        if any(t['status'] in ('FAIL','BLOCKED') for t in final): raise RuntimeError('STOP: second batch FAIL/BLOCKED')
if __name__=='__main__': globals()[sys.argv[1]]()

