import pathlib,json,statistics,math,csv,sys,hashlib
ROOT=pathlib.Path(sys.argv[1]); OUT=pathlib.Path(sys.argv[2])
def describe(x):return dict(n=len(x),mean_ns=statistics.mean(x),sd_ns=statistics.stdev(x),median_ns=statistics.median(x),min_ns=min(x),max_ns=max(x))
def compare(old,new,arch):
 d=[n-o for o,n in zip(old,new)]; sd=statistics.stdev(d);se=sd/math.sqrt(len(d));avg=statistics.mean(d);upper=avg+1.699*se;limit=statistics.mean(old)*.01 if arch=='x86' else 0
 decision='PASS' if (upper<=limit if arch=='x86' else upper<0) else ('UNDETERMINED' if (1.699*se>limit if arch=='x86' else avg<0) else 'FAIL')
 return dict(old=describe(old),new=describe(new),paired=dict(dbar_ns=avg,sd_ns=sd,se_ns=se,upper_ns=upper,limit_ns=limit,margin_ns=1.699*se),decision=decision)
results={};rows=[]
for batch in sorted((ROOT/'inputs/bench').iterdir()):
 for art in sorted(batch.iterdir()):
  if not art.is_dir():continue
  key=batch.name+'/'+art.name;checks={};benches={}; paths=[]
  assert sorted(p.name for p in art.glob('round-*'))==[f'round-{n:02d}' for n in range(1,31)]
  for bench in ['stream_push_10s_480chunk/scalar','zwtv_10s_t1/scalar/480000']:
   vals={side:[] for side in ['old','new']}
   for n in range(1,31):
    for side in vals:
     p=art/f'round-{n:02d}'/side/bench/'new/estimates.json';data=json.loads(p.read_text());v=data['median']['point_estimate'];vals[side].append(v)
     rows.append([key,n,side,bench,v,p.relative_to(ROOT).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()]);paths.append(p)
   benches[bench]=compare(vals['old'],vals['new'],'arm')
  # Only after independent calculation, compare published summary and CSV.
  published=json.loads((art/'summary.json').read_text());maxerr=0
  for b,x in benches.items():
   for section in ['old','new','paired']:
    for metric,val in x[section].items():
     if metric in published['benches'][b][section]:maxerr=max(maxerr,abs(val-published['benches'][b][section][metric]))
  csvrows=list(csv.DictReader((art/'rounds.csv').open())); assert len(csvrows)==120
  lookup={(int(r['round']),r['side'],r['bench']):float(r['median_ns']) for r in csvrows};assert len(lookup)==120
  raw=[r for r in rows if r[0]==key];assert all(lookup[(r[1],r[2],r[3])]==r[4] for r in raw)
  checks['published_summary_max_abs_difference_ns']=maxerr;checks['csv_values_equal_raw']=True
  checks['csv_declared_orders_alternate']=all(r['order']==('old-new' if int(r['round'])%2 else 'new-old') for r in csvrows)
  checks['filesystem_mtimes_prove_order']=False # all were reset while materializing artifact
  results[key]=dict(environment=(art/'environment.txt').read_text(),benches=benches,checks=checks,raw_estimates_count=len(paths))
  print(key,{b:(x['decision'],round(x['paired']['upper_ns']/1e6,6),round(x['new']['mean_ns']/1e6,6)) for b,x in benches.items()},checks)
OUT.mkdir(parents=True,exist_ok=True);(OUT/'recomputed.json').write_text(json.dumps(results,indent=2))
with (OUT/'rounds.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['artifact','round','side','bench','median_ns','source','source_sha256']);w.writerows(rows)
