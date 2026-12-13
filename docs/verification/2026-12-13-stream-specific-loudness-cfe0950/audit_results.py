import verify as v
import json,math,pathlib,re,datetime
rows=[json.loads(x) for x in (v.ROOT/'measurements.jsonl').read_text().splitlines()]
assert len(rows)==180
all_medians=0; windows=[]
for x in rows:
 home=v.ROOT/'criterion'/'batch-1'/x['phase']/(x['backend'] or 'all')/f"{x['round']:02d}"/x['arm']
 vals={}
 for p in home.rglob('new/benchmark.json'):
  k=json.loads(p.read_text())['full_id']; val=json.loads(p.with_name('estimates.json').read_text())['median']['point_estimate']
  assert math.isfinite(val) and val>0 and k not in vals
  vals[k]=val;all_medians+=1
 assert vals==x['values']
 lines=(home/'stdout.log').read_text(encoding='utf-8').splitlines();start=json.loads(lines[0]);end=json.loads(lines[-1]);assert end['exit']==0
 assert start['cmd'][-2:]==['--bench','--noplot']
 windows.append((start['start'],end['end']))
assert all_medians==600
assert all(windows[i][1]<=windows[i+1][0] for i in range(len(windows)-1))
for r in range(1,31):
 rr=[x for x in rows if x['round']==r]
 expected=['old','new','off','on','off','on'] if r%2 else ['new','old','on','off','on','off']
 assert [x['arm'] for x in rr]==expected
 assert [x['backend'] for x in rr]==['','','avx2','avx2','scalar','scalar']
results=json.loads((v.ROOT/'analysis-batch-1.json').read_text())
for result in results:
 phase=result['phase'];g=result['group'];aa=[];bb=[]
 for r in range(1,31):
  rr=[x for x in rows if x['phase']==phase and x['round']==r and (phase=='A' or x['backend']==g)]
  byarm={x['arm']:x['values'] for x in rr}
  if phase=='A':a=byarm['old'][g];b=byarm['new'][g]
  else:a=next(iter(byarm['off'].values()));b=next(iter(byarm['on'].values()))
  aa.append(a);bb.append(b)
 ds=[b-a if phase=='A' else b/a for a,b in zip(aa,bb)]
 avg=sum(ds)/30;sd=math.sqrt(sum((d-avg)**2 for d in ds)/29);margin=1.699*sd/math.sqrt(30)
 limit=sum(aa)/30*.01 if phase=='A' else 1.1
 assert math.isclose(avg,result['mean'],rel_tol=1e-12,abs_tol=1e-8)
 assert math.isclose(margin,result['margin'],rel_tol=1e-12,abs_tol=1e-8)
 assert avg+margin<=limit and result['status']=='PASS'
binaries=json.loads((v.ROOT/'binaries.json').read_text())
for arm,b in binaries.items():
 assert v.sha(pathlib.Path(b['exe']))==b['exe_sha256']
 assert v.sha(v.ROOT/(arm+'.tar'))==b['archive_sha256']
assert v.sha(v.ROOT/'verify.py').upper() in (v.ROOT/'runner-hash-before.txt').read_text(encoding='utf-8-sig').upper()
tz=datetime.timezone(datetime.timedelta(hours=8))
audit={'status':'PASS','invocations':180,'criterion_medians':600,'pairs_per_group':30,'groups':10,'alternating_order':'verified','no_overlap':'verified','raw_to_ledger':'exact equality','second_formula_calculation':'PASS','binary_archive_runner_hashes':'unchanged','start_taipei':datetime.datetime.fromtimestamp(windows[0][0],tz).isoformat(),'end_taipei':datetime.datetime.fromtimestamp(windows[-1][1],tz).isoformat(),'duration_seconds':windows[-1][1]-windows[0][0],'remeasurement':'not applicable; every first-batch upper bound passed'}
(v.ROOT/'raw-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8');print(json.dumps(audit,indent=2))
