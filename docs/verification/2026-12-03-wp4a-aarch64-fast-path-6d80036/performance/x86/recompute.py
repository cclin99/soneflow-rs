import pathlib,json,statistics,math,csv,sys
root=pathlib.Path(sys.argv[1]); groups=['zwtv_10s_t1/scalar/480000','zwtv_10s_t1/avx2/480000','stream_push_10s_480chunk/scalar','stream_push_10s_480chunk/avx2']
def describe(x):return dict(n=len(x),mean_ms=statistics.mean(x),sd_ms=statistics.stdev(x),median_ms=statistics.median(x),min_ms=min(x),max_ms=max(x))
rows=[];result={};previous=None
for n in range(1,31):
 p=root/f'round-{n:02d}';m=json.loads((p/'completed.json').read_text());assert m['round']==n and m['order']==(['old','new'] if n%2 else ['new','old']);assert previous is None or previous<=m['start'];previous=m['end'];assert len(list(p.glob('**/estimates.json')))==8
 for g in groups:
  vals={s:json.loads((p/s/g/'estimates.json').read_text())['median']['point_estimate']/1e6 for s in ['old','new']}; rows.append(dict(round=n,group=g,order='->'.join(m['order']),start=m['start'],end=m['end'],old_ms=vals['old'],new_ms=vals['new'],difference_ms=vals['new']-vals['old']))
for g in groups:
 r=[x for x in rows if x['group']==g];o=[x['old_ms'] for x in r];v=[x['new_ms'] for x in r];d=[x['difference_ms'] for x in r];se=statistics.stdev(d)/math.sqrt(30);margin=1.699*se;upper=statistics.mean(d)+margin;limit=statistics.mean(o)*.01
 result[g]=dict(old=describe(o),new=describe(v),difference=describe(d),SE_ms=se,margin_ms=margin,upper_ms=upper,limit_ms=limit,decision='PASS' if upper<=limit else ('UNDETERMINED' if margin>limit else 'FAIL'))
(root/'recomputed.json').write_text(json.dumps(result,indent=2)+'\n')
with (root/'rounds.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(result,indent=2))
