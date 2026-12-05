import re,csv,statistics,math,hashlib
s=json.loads((E/'static-audit.json').read_text(encoding='utf-8'));M=ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388'
med={str(p.relative_to(M)):json.loads(p.read_text())['median']['point_estimate']/1e6 for p in (M/'estimates').rglob('*.json')};assert med;s['criterion_medians_ms']=med
baseline={'batch_scalar':181.193,'batch_avx2':89.660,'stream_scalar':173.330,'stream_avx2':73.564};trip={}
for backend in ['scalar','avx2']:
 v=statistics.median([v for k,v in med.items() if 't1_run' in k and k.endswith(backend+'.json')]);trip['batch_'+backend]={'new_ms':v,'baseline_ms':baseline['batch_'+backend],'pct':100*(v/baseline['batch_'+backend]-1)}
 v=next(v for k,v in med.items() if 't12/stream_push_10s_480chunk__'+backend in k.replace('\\','/'));trip['stream_'+backend]={'new_ms':v,'baseline_ms':baseline['stream_'+backend],'pct':100*(v/baseline['stream_'+backend]-1)}
s['tripwire']=trip
lines=(ROOT/'inputs/ci/run-47519577160-03ee16c.log').read_text(encoding='utf-8-sig').splitlines();obs=[]
for i,line in enumerate(lines,1):
 fields=line.split('\t');job=fields[0];step=fields[1] if len(fields)>1 else '';msg=fields[-1]
 if any(x in msg for x in ['hash gate:','py-contract ','py-contract:','sharpness scalar:','sharpness avx2:']) or (job=='semver' and step=='check patch compatibility for soneflow') or (job=='tools' and step=='Run python tools/redact_paths.py --check --strict docs') or (job=='arch' and step=='Run python tools/arch_check.py --crap crap.json') or (job=='contracts' and step=='Run python tools/contract_tests.py --lists test-lists'):
  obs.append({'line':i,'job':job,'step':step,'text':msg})
s['ci']['selected_observations']=obs
(E/'static-audit.json').write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'medians':med,'tripwire':trip},indent=2));print('\n'.join(f"{x['line']} {x['job']} {x['text']}" for x in obs if any(v in x['text'] for v in ['asserted','PASS','pass','clean','matched','0 major','0 minor','v0.3.0'])))

