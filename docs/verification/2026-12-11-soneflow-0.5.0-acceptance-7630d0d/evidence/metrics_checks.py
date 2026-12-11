from auditlib import *
import csv,io,statistics,math,re
refs={}
def read(p):
    p=pathlib.Path(p); raw=p.read_bytes()
    refs[p.relative_to(ROOT).as_posix()]=hashlib.sha256(raw).hexdigest()
    return raw.decode('utf-8-sig')
def js(p):return json.loads(read(p))
def env_fields(text_):
    prefixes=('runner label:','image:','workflow ref:','run:','old:','new:','commit:','rounds:','filter:','new_filter:','threads:','RAYON_NUM_THREADS:','rustc ','Python ','CPU(s):','Model name:','Apple ','hw.ncpu:','ProductVersion:','soneflow installed:','numpy==','scipy==','matplotlib==','pyuff==','maturin==')
    return {str(i):line.strip() for i,line in enumerate(text_.splitlines(),1) if line.startswith(prefixes)}
res={}; prereg=ROOT/'inputs/prereg.md';read(prereg)
stamp=datetime.datetime.fromisoformat('2026-12-11T10:12:16+08:00')
execution=read(ROOT/'inputs/claude-execution-log.md')
res['prereg']={'sha256':sha(prereg),'timestamp':stamp.isoformat(),'sha_record_matches':sha(prereg) in execution}
arms=[]
for dr in sorted((ROOT/'inputs/bench').iterdir()):
    if not dr.is_dir():continue
    meta=js(dr/'run.json'); art=next((dr/'artifacts').iterdir())
    summary=js(art/'summary.json'); rows=list(csv.DictReader(io.StringIO(read(art/'rounds.csv'))))
    env=read(art/'environment.txt'); logp=next(dr.glob('job-*.log')); log=read(logp)
    key=next(iter(summary['benches'])); s=summary['benches'][key]
    pairs={i:{r['side']:r for r in rows if int(r['round'])==i} for i in range(1,31)}
    assert len(rows)==60 and all(set(v)=={'old','new'} for v in pairs.values())
    old=[float(pairs[i]['old']['median_ns']) for i in pairs];new=[float(pairs[i]['new']['median_ns']) for i in pairs]
    diff=[b-a for a,b in zip(old,new)]
    calc={'old_mean':statistics.mean(old),'new_mean':statistics.mean(new),'old_sd':statistics.stdev(old),'new_sd':statistics.stdev(new),'dbar':statistics.mean(diff),'sd':statistics.stdev(diff),'se':statistics.stdev(diff)/math.sqrt(30)}
    calc['upper']=calc['dbar']+1.699*calc['se'];calc['ratio']=calc['old_mean']/calc['new_mean']
    calc['old_cv_pct']=100*calc['old_sd']/calc['old_mean'];calc['new_cv_pct']=100*calc['new_sd']/calc['new_mean']
    calc['old_first']=statistics.mean(diff[::2]);calc['new_first']=statistics.mean(diff[1::2])
    match={k:math.isclose(calc[k],v,rel_tol=1e-12,abs_tol=1e-6) for k,v in {'old_mean':s['old']['mean_ns'],'new_mean':s['new']['mean_ns'],'old_sd':s['old']['sd_ns'],'new_sd':s['new']['sd_ns'],'dbar':s['paired']['dbar_ns'],'sd':s['paired']['sd_ns'],'se':s['paired']['se_ns'],'upper':s['paired']['upper_ns'],'old_first':s['paired']['dbar_old_first_ns'],'new_first':s['paired']['dbar_new_first_ns']}.items()}
    samples=[]
    for i in [1,2,30]:
        for side in ['old','new']:
            row=pairs[i][side];path=art/f'round-{i:02d}'/side/row['criterion_bench']/'new/estimates.json'
            est=js(path)['median']['point_estimate'];samples.append({'round':i,'side':side,'source':path.relative_to(ROOT).as_posix(),'median_ns':est,'matches_csv':est==float(row['median_ns'])})
    order=all(row['order']==('old-new' if int(row['round'])%2 else 'new-old') for row in rows)
    relevant=[]
    for n,line in enumerate(log.splitlines(),1):
        if any(w in line for w in ['OLD:','NEW:','ROUNDS:','FILTER:','NEW_FILTER:','THREADS:','RAYON_NUM_THREADS:','old=','new=','round 01','round 02','round 30']):relevant.append({'line':n,'text':line})
    item={'run':dr.name,'metadata':meta,'created_taipei':datetime.datetime.fromisoformat(meta['createdAt'].replace('Z','+00:00')).astimezone(stamp.tzinfo).isoformat(),'after_prereg':datetime.datetime.fromisoformat(meta['createdAt'].replace('Z','+00:00'))>stamp,'bench':key,'round_count':len(pairs),'order_alternates':order,'recomputed':calc,'matches_summary':match,'samples':samples,'environment_fields':env_fields(env),'log_source':logp.relative_to(ROOT).as_posix(),'log_lines':relevant,'threshold_met':calc['upper']<0,'readme_values':{'old_ms':f"{calc['old_mean']/1e6:.1f}",'new_ms':f"{calc['new_mean']/1e6:.1f}",'ratio':f"{calc['ratio']:.2f}",'se_ms':f"{calc['se']/1e6:.2g}"}}
    arms.append(item)
    print(dr.name, item['readme_values'],'upper_ms',calc['upper']/1e6,'all_stats_equal',all(match.values()))
res['arm']=arms
wp=REPO/'docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/batch-1/analysis/summary.json'
prior=js(wp);wp_rows=[]
for k,d in prior.items():
    upper=d['mean_difference']+1.699*d['se'];threshold=.01*d['old']['mean']
    wp_rows.append({'bench':k,'old_mean_ns':d['old']['mean'],'new_mean_ns':d['new']['mean'],'dbar_ns':d['mean_difference'],'se_ns':d['se'],'upper_ns':upper,'threshold_ns':threshold,'matches_recorded':math.isclose(upper,d['upper'],abs_tol=1e-7),'pass':upper<=threshold})
res['wp4b']=wp_rows
x=ROOT/'inputs/measure/2026-12-11-0.5.0-bb35b66';oldx=ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388'
med=[]
for p in sorted((x/'criterion').rglob('new/estimates.json')):
    n=js(p)['median']['point_estimate'];med.append({'path':p.relative_to(ROOT).as_posix(),'batch':p.relative_to(x/'criterion').parts[0],'bench':'/'.join(p.relative_to(x/'criterion').parts[1:-2]),'ns':n,'ms':n/1e6,'display_ms':f'{n/1e6:.1f}' if n>=1e7 else f'{n/1e6:.2f}'})
res['x86_medians']=med
trip=[]
for bench,baseline in [('zwtv_10s_t1/scalar/480000',183.6),('zwtv_10s_t1/avx2/480000',91.5),('stream_push_10s_480chunk/scalar',172.4),('stream_push_10s_480chunk/avx2',74.2)]:
    candidates=sorted([v for v in med if v['bench']==bench],key=lambda v:v['ns']);selected=candidates[len(candidates)//2]
    pct=(selected['ms']/baseline-1)*100
    trip.append({'bench':bench,'baseline_ms':baseline,'candidates_ms':[v['ms'] for v in candidates],'selected_source':selected['path'],'selected_ms':selected['ms'],'pct':pct,'pass':pct<=3,'display_ms':f"{selected['ms']:.1f}"})
res['x86_tripwire']=trip
res['x86_started']=[]
for p in sorted(x.glob('*.txt')):
    t=read(p)
    m=re.search(r'^# started: (.+)$',t,re.M)
    if m:
        dt=datetime.datetime.fromisoformat(m[1]);res['x86_started'].append({'source':p.relative_to(ROOT).as_posix(),'started':m[1],'after_prereg':dt>stamp,'exit':re.search(r'^# exit: (.+)$',t,re.M)[1] if re.search(r'^# exit: (.+)$',t,re.M) else None})
def loud(t):
    d={}
    for line in t.splitlines():
        if line.startswith(('soneflow Rust binding:','MoSQITo:')):
            label='soneflow' if line.startswith('soneflow') else 'mosqito'
            d[label]={k:float(v) for k,v in re.findall(r'(mean|sample_sd|min|max|real_time)=([0-9.eE+-]+)',line)}
        if line.startswith('relative speed'):d['speed']=float(re.search(r'([\d.]+)x$',line)[1])
        if line.startswith('max abs N(t)'):d['N_abs']=float(line.split(':')[1].split()[0])
        if line.startswith('max abs N_specific'):d['Ns_abs']=float(line.split(':')[1].split()[0])
    return d
py_runs=[{'run':i,**loud(read(x/f'compare_mosqito_run{i}.txt'))} for i in [1,2,3]]
res['x86_python_runs']=py_runs;res['x86_python_selected']=sorted(py_runs,key=lambda a:a['soneflow']['mean'])[1]
res['x86_tail']=loud(read(x/'compare_mosqito_tail.txt'))
res['tables_pass']='PASS' in read(x/'compare_mosqito_tables.txt')
def sharp(d):
    sta=[s['stationary']['end_to_end'] for s in d['signals'].values() if 'stationary' in s]
    tv=[s['time_varying']['mosqito_tail']['trimmed'] for s in d['signals'].values() if 'time_varying' in s]
    zwhole=[s['time_varying']['zero']['whole'] for s in d['signals'].values() if 'time_varying' in s]
    ztrim=[s['time_varying']['zero']['trimmed'] for s in d['signals'].values() if 'time_varying' in s]
    return {'stationary_abs':max(v['max_abs_diff'] for v in sta),'stationary_rel':max(v['max_rel_diff'] for v in sta),'tv_abs':max(v['max_abs_diff'] for v in tv),'tv_rel':max(v['max_rel_diff'] for v in tv),'formula':d['formula_max_rel'],'zero_whole_abs':max(v['max_abs_diff'] for v in zwhole),'zero_trim_abs':max(v['max_abs_diff'] for v in ztrim),'verdict':d['verdict'],'violations':d['violations'],'versions':d['versions']}
sx=js(x/'compare_sharpness.json');so=js(oldx/'t13_compare_sharpness.json');res['x86_sharpness']=sharp(sx)
res['sharpness_old_identical_except_versions']={k:v for k,v in sx.items() if k!='versions'}=={k:v for k,v in so.items() if k!='versions'}
mstat=[]
for dr in [oldx,x]:mstat.append([line for line in read(dr/'mosqito_stats_synthetic.txt').splitlines() if line.startswith('MSTAT')])
res['mstat']={'old_count':len(mstat[0]),'new_count':len(mstat[1]),'identical':mstat[0]==mstat[1],'rows':mstat[1]}
mosqs=[]
for dr in sorted((ROOT/'inputs/mosq').iterdir()):
    art=next((dr/'artifacts').iterdir());meta=js(dr/'run.json');sp=sharp(js(art/'sharpness.json'))
    pp=next(dr.glob('job-*.log')); log=read(pp)
    l=loud(read(art/'loudness-zero.txt'));tail=loud(read(art/'loudness-mosqito-tail.txt'))
    q4={k:format(sp[k],'.2g')==format(res['x86_sharpness'][k],'.2g') for k in ['stationary_abs','stationary_rel','tv_abs','tv_rel','formula']}
    q4.update({k:format(l[k],'.2g')==format(res['x86_python_selected'][k],'.2g') for k in ['N_abs','Ns_abs']})
    mosqs.append({'run':dr.name,'metadata':meta,'after_prereg':datetime.datetime.fromisoformat(meta['createdAt'].replace('Z','+00:00'))>stamp,'environment_fields':env_fields(read(art/'environment.txt')),'sdist_hash':re.search(r'sha256=([a-f0-9]{64})',read(art/'mosqito-sdist.txt'))[1],'exit_codes':dict(re.findall(r'^(\S+) exit code: (\d+)',read(art/'exit-codes.txt'),re.M)),'loudness':l,'tail':tail,'sharpness':sp,'q4_equal_x86':q4,'log_source':pp.relative_to(ROOT).as_posix(),'log_lines':[{'line':n,'text':line} for n,line in enumerate(log.splitlines(),1) if any(w in line for w in ['COMMIT:','ITERATIONS:','git archive','maturin build','soneflow installed','--iterations','nl-init'])]})
res['mosq']=mosqs
for p in [ROOT/'inputs/plan-excerpt.md',ROOT/'inputs/parking-lot-r2-excerpt.md',ROOT/'inputs/e27_check.py']:read(p)
(EV/'metrics-results.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8')
(EV/'metrics-input-references.json').write_text(json.dumps(refs,indent=2,ensure_ascii=False),encoding='utf-8')
print('x86 tripwire',[(a['bench'],a['pct']) for a in trip]);print('Python middle run',res['x86_python_selected']);print('sharpness',res['x86_sharpness']);print('MSTAT',res['mstat']);print('Q4',[(m['run'],m['q4_equal_x86']) for m in mosqs])
