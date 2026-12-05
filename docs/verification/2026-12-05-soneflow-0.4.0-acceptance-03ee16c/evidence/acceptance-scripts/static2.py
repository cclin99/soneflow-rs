import re,csv,statistics,math,hashlib,tomllib
summary={}
def blob(rev,path):
 p=subprocess.run(['git','show',rev+':'+path],cwd=REPO,capture_output=True); assert p.returncode==0; return p.stdout
head='03ee16c'
summary['crates']={p:tomllib.loads(blob(head,p).decode())['package'] for p in ['soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml']}
lock=tomllib.loads(blob(head,'Cargo.lock').decode());summary['lock_versions']={p['name']:p['version'] for p in lock['package'] if p['name'] in ['soneflow','soneflow-ffi','soneflow-py','cast']}
header=blob(head,'soneflow-ffi/include/soneflow.h');summary['header']={'ascii':header.isascii(),'has_cr':b'\r' in header,'sha256':hashlib.sha256(header).hexdigest()}
for p in ['soneflow-py/pyproject.toml','soneflow-py/Cargo.toml']:
 key='requires-python' if p.endswith('pyproject.toml') else 'abi3-py39'
 summary[p+'_compatibility']=[s for s in blob('v0.3.0',p).decode().splitlines() if key in s]==[s for s in blob(head,p).decode().splitlines() if key in s]
ch=blob(head,'CHANGELOG.md').decode(); old=blob('cf4e0a7','CHANGELOG.md').decode(); tools=ch.split('### Tools\n',1)[1].split('\n## ',1)[0].strip();summary['changelog_tools_verbatim']=tools in old
for p in ['docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md']:
 rows=lambda x:[line.rsplit('|',2)[-2].strip() for line in x.splitlines() if line.startswith('|')]
 summary[p+'_test_references_unchanged']=rows(blob(head,p).decode())==rows(blob('cf4e0a7',p).decode())
ci=ROOT/'inputs/ci/run-47519577160-03ee16c.log'; lines=ci.read_text(encoding='utf-8-sig').splitlines(); relevant=[]
for i,line in enumerate(lines,1):
 if any(k in line for k in ['hash gate:','py-contract:','py-contract sharpness:','sharpness scalar:','sharpness avx2:']) or (line.startswith(('semver\t','arch\t','contracts\t','tools\t')) and any(k in line for k in ['PASS','0 major','0 minor','Checking','Checked','v0.3.0','clean','CRAP','contract_tests:','arch_check:'])):
  relevant.append({'line':i,'text':line})
summary['ci']={'metadata':json.loads((ROOT/'inputs/ci/run-47519577160-03ee16c.json').read_text()),'log_sha256':hashlib.sha256(ci.read_bytes()).hexdigest(),'selected_observations':relevant}
M=ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388'; B=ROOT/'inputs/measure/2026-12-01-0.3.0-5487de6'
medians={str(p.relative_to(M)):json.loads(p.read_text())['median']['point_estimate']/1e6 for p in (M/'estimates').rglob('estimates.json')};summary['criterion_medians_ms']=medians
summary['mstat_equal']=[l for l in (M/'mosqito_stats_synthetic.txt').read_text().splitlines() if l.startswith('MSTAT')]==[l for l in (B/'mosqito_stats_synthetic.txt').read_text().splitlines() if l.startswith('MSTAT')]
rows=list(csv.DictReader((M/'probe-ab-t1-avx2/ab.csv').open()));assert len(rows)==60
pairs={i:{} for i in range(1,31)}
for r in rows:
 i=int(r['round']);assert r['side'] not in pairs[i]; assert r['order']==('old-new' if i%2 else 'new-old');pairs[i][r['side']]=float(r['median_ns'])/1e6
old=[p['old'] for p in pairs.values()];new=[p['new'] for p in pairs.values()];d=[n-o for o,n in zip(old,new)];sd=statistics.stdev(d);se=sd/math.sqrt(30);up=statistics.mean(d)+1.699*se
summary['ab_recalculation']={'rows':len(rows),'rounds':len(pairs),'alternating_order':True,'duplicates':False,'old_mean_ms':statistics.mean(old),'new_mean_ms':statistics.mean(new),'dbar_ms':statistics.mean(d),'sample_sd_ms':sd,'se_ms':se,'upper_ms':up,'upper_pct':up/statistics.mean(old)*100}
summary['tarball_sha256']=hashlib.sha256((ROOT/'inputs/mosqito/mosqito-1.2.1.tar.gz').read_bytes()).hexdigest()
(E/'static-audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({k:v for k,v in summary.items() if k not in ['crates','ci','criterion_medians_ms']},indent=2))
print('MEDIANS',json.dumps(medians,indent=2)); print('CI SELECTED',json.dumps(relevant,indent=2))
