import pathlib,json,statistics,math,csv,sys
root=pathlib.Path(__file__).resolve().parent.parent
def stats(x):
 return dict(mean=statistics.mean(x),sd=statistics.stdev(x),median=statistics.median(x),minimum=min(x),maximum=max(x))
def paired(old,new,threshold):
 d=[b-a for a,b in zip(old,new)]; sd=statistics.stdev(d); se=sd/math.sqrt(len(d)); margin=1.699*se; upper=statistics.mean(d)+margin
 passed=upper<=statistics.mean(old)*.01 if threshold=='x86' else upper<0
 verdict='PASS' if passed else ('INDETERMINATE' if (margin>statistics.mean(old)*.01 if threshold=='x86' else statistics.mean(d)<0) else 'FAIL')
 return dict(n=len(d),old=stats(old),new=stats(new),mean_difference=statistics.mean(d),sd_difference=sd,se=se,t=1.699,margin=margin,upper=upper,threshold=statistics.mean(old)*.01 if threshold=='x86' else 0,old_first_mean_difference=statistics.mean(d[::2]),new_first_mean_difference=statistics.mean(d[1::2]),speedup=statistics.mean(old)/statistics.mean(new),verdict=verdict)
if __name__=='__main__':
 src=pathlib.Path(sys.argv[1]); dest=pathlib.Path(sys.argv[2]); mode=sys.argv[3]; dest.mkdir(parents=True,exist_ok=True)
 groups=['zwtv_10s_t1/scalar/480000','zwtv_10s_t1/avx2/480000','stream_push_10s_480chunk/scalar','stream_push_10s_480chunk/avx2'] if mode=='x86' else ['stream_push_10s_480chunk']
 rows=[]; summary={}
 for group in groups:
  values={s:[] for s in ['old','new']}
  for n in range(1,31):
   for side in ['old','new']:
    name=group if mode=='x86' else group+('/scalar' if side=='old' else '/neon')
    p=src/f'round-{n:02d}'/side/name/'new/estimates.json'
    v=json.loads(p.read_text())['median']['point_estimate']; values[side].append(v)
   rows.append(dict(group=group,round=n,first='old' if n%2 else 'new',old_ns=values['old'][-1],new_ns=values['new'][-1],difference_ns=values['new'][-1]-values['old'][-1]))
  summary[group]=paired(values['old'],values['new'],mode)
 (dest/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 with (dest/'rounds.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
 print(json.dumps(summary,indent=2))
