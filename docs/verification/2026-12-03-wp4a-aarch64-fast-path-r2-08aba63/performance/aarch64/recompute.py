import json,csv,math,statistics,re,hashlib,sys
from pathlib import Path
# Run from acceptance root; default output is this script's directory.
root=Path.cwd(); out=Path(__file__).resolve().parent
batch=root/'inputs2/bench/batch3-08aba63'
results=[]; provenance=[];orders=[]
def stats(v):return dict(mean=statistics.mean(v),sd=statistics.stdev(v),median=statistics.median(v),min=min(v),max=max(v))
for runner,runid in [('ubuntu-24.04-arm','47115542875'),('macos-15','47115547642')]:
 artifact=batch/f'bench-ab-{runner}-{runid}'
 for bench in ['stream_push_10s_480chunk/scalar','zwtv_10s_t1/scalar/480000']:
  vals={s:[] for s in ['old','new']}
  for i in range(1,31):
   for side in vals:
    p=artifact/f'round-{i:02}'/side/bench/'new/estimates.json'
    raw=p.read_bytes();v=json.loads(raw)['median']['point_estimate'];vals[side].append(v)
    provenance.append({'file':str(p.relative_to(root)).replace('\\','/'),'sha256':hashlib.sha256(raw).hexdigest(),'median_ns':v})
  d=[n-o for o,n in zip(vals['old'],vals['new'])];se=statistics.stdev(d)/math.sqrt(30);upper=statistics.mean(d)+1.699*se
  results.append({'runner':runner,'run':runid,'bench':bench,'units':'ns','old':stats(vals['old']),'new':stats(vals['new']),'d_mean':statistics.mean(d),'d_sd':statistics.stdev(d),'SE':se,'upper':upper,'pass':upper<0,'new_faster_rounds':sum(x<0 for x in d),'old_values':vals['old'],'new_values':vals['new']})
 # Only after independent recomputation read the provided csv and summary.
 csvrows=list(csv.DictReader((artifact/'rounds.csv').open()));lookup={(int(x['round']),x['side'],x['bench']):float(x['median_ns']) for x in csvrows}
 diffs=[]
 for r in results:
  if r['runner']!=runner:continue
  for side in ['old','new']:
   for i,v in enumerate(r[side+'_values'],1):
    if v!=lookup[i,side,r['bench']]:diffs.append([i,side,r['bench'],v,lookup[i,side,r['bench']]])
 log=(batch/f'run-{runid}.log').read_text();events=[];shas=[]
 for lineno,l in enumerate(log.splitlines(),1):
  m=re.search(r'(\d{4}-\d\d-\d\dT\S+Z) round (\d+) (old|new) (\S+): median ([0-9.]+) ms',l)
  if m:events.append({'line':lineno,'timestamp':m[1],'round':int(m[2]),'side':m[3],'bench':m[4],'logged_ms':float(m[5])})
  if re.search(r'\b(OLD_SHA|NEW_SHA): [0-9a-f]{40}',l):shas.append({'line':lineno,'text':l})
 roundorders=[]
 for i in range(1,31):
  e=[e for e in events if e['round']==i];seq=[]
  for x in e:
   if not seq or seq[-1]!=x['side']:seq.append(x['side'])
  exp=['old','new'] if i%2 else ['new','old']
  assert len(e)==4 and seq==exp,(runner,i,e)
  assert [x['timestamp'] for x in e]==sorted(x['timestamp'] for x in e)
  for x in e:assert abs(x['logged_ms']-lookup[i,x['side'],x['bench']]/1e6)<=.000501
  roundorders.append({'round':i,'observed_order':seq,'events':e,'pass':True})
 provided=json.loads((artifact/'summary.json').read_text());md=(artifact/'summary.md').read_text();summary_diffs=[];md_matches=[]
 for r in results:
  if r['runner']!=runner:continue
  supplied=provided['benches'][r['bench']]
  for side in ['old','new']:
   for k in ['mean','sd','median','min','max']:summary_diffs.append(abs(r[side][k]-supplied[side][k+'_ns']))
   row='| '+side+' | 30 | '+' | '.join(f"{r[side][k]/1e6:.3f}" for k in ['mean','sd','median','min','max'])+' |'
   md_matches.append(row in md)
  for ours,theirs in [('d_mean','dbar_ns'),('d_sd','sd_ns'),('SE','se_ns'),('upper','upper_ns')]:summary_diffs.append(abs(r[ours]-supplied['paired'][theirs]))
  md_matches.append(f"dbar = {r['d_mean']/1e6:.3f} ms" in md)
  md_matches.append(f"dbar + t * SE = {r['upper']/1e6:.3f} ms" in md)
 orders.append({'runner':runner,'run':runid,'csv_differences':diffs,'summary_max_abs_diff_ns':max(summary_diffs),'summary_md_rounded_values_match':all(md_matches),'sha_log_evidence':shas,'rounds':roundorders})
for name,obj in [('results.json',results),('input-hashes.json',provenance),('run-order.json',orders)]:
 (out/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
for r in results:print(r['runner'],r['bench'],'d,SE,upper,T/new(ms)',*[f'{r[x]/1e6:.9f}' for x in ['d_mean','SE','upper']],f"{r['new']['mean']/1e6:.9f}")
print('raw files',len(provenance),'round order verified',sum(len(x['rounds']) for x in orders),'csv differences',sum(len(x['csv_differences']) for x in orders))
