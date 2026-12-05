import hashlib,re,decimal
run('snapshot',['git','rev-parse','HEAD'])
run('status-initial',['git','status','--porcelain'])
run('scope-stat',['git','diff','--stat','03ee16c','3601ef7','--','.',':!docs/verification'])
run('scope-diff',['git','diff','03ee16c','3601ef7','--','README.md','README.zh-TW.md'])
run('unchanged-code-tests-tools',['git','diff','03ee16c','3601ef7','--','soneflow','soneflow-ffi','soneflow-py','tools','.github','docs','CHANGELOG.md','CITATION.cff','Cargo.toml','Cargo.lock',':!docs/verification'])
run('python-freeze',[PY,'-m','pip','freeze'])
run('codepage',['cmd','/c','chcp'])
# Verify the explicitly reusable first-round delivery without modifying it.
manifest=(PRIOR/'MANIFEST.sha256').read_text();items=[x.split('  ',1) for x in manifest.splitlines()];mismatch=[p for h,p in items if hashlib.sha256((PRIOR/p).read_bytes()).hexdigest()!=h];assert not mismatch
ci=ROOT/'inputs/ci/run-47524397813-3601ef7.log';meta=json.loads((ROOT/'inputs/ci/run-47524397813-3601ef7.json').read_text());obs=[]
for i,l in enumerate(ci.read_text(encoding='utf-8-sig').splitlines(),1):
 f=l.split('\t');job=f[0];step=f[1] if len(f)>1 else '';msg=f[-1]
 if any(x in msg for x in ['hash gate:','py-contract ','py-contract:']) or (job=='semver' and step=='check patch compatibility for soneflow'):
  obs.append({'line':i,'job':job,'step':step,'text':msg})
summary={'commit':'3601ef702b1ae71a548b075c9de0bc155ffc950e','prior_manifest':{'sha256':hashlib.sha256((PRIOR/'MANIFEST.sha256').read_bytes()).hexdigest(),'entries':len(items),'mismatch':mismatch},'ci':{'metadata':meta,'sha256':hashlib.sha256(ci.read_bytes()).hexdigest(),'observations':obs}}
assert meta['headSha']==summary['commit'] and len(meta['jobs'])==17 and all(j['conclusion']=='success' for j in meta['jobs'])
(E/'scope-ci-summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8');print('17 CI jobs success; prior 98-file manifest unchanged.')
# Audit every numeric item in the sharpness rows/paragraph from original raw values.
a=json.loads((PRIOR/'evidence/t13.json').read_text()); st=[s['stationary']['end_to_end'] for s in a['signals'].values() if 'stationary' in s];tv=[s['time_varying'] for s in a['signals'].values() if 'time_varying' in s]
values={'stationary_abs':max(s['max_abs_diff'] for s in st),'stationary_rel':max(s['max_rel_diff'] for s in st),'tv_abs':max(s['mosqito_tail']['trimmed']['max_abs_diff'] for s in tv),'tv_rel':max(s['mosqito_tail']['trimmed']['max_rel_diff'] for s in tv),'formula':a['formula_max_rel'],'zero_whole_abs':max(s['zero']['whole']['max_abs_diff'] for s in tv),'zero_trim_abs':max(s['zero']['trimmed']['max_abs_diff'] for s in tv)}
rounding={k:{'original':v,'direct_2sig':format(v,'.2g')} for k,v in values.items()}
(E/'readme-numeric-audit.json').write_text(json.dumps({'rounding':rounding,'stationary_signal_count':len(st),'tv_signal_count':len(tv),'stationary_frequencies_hz':[250,1000,4000,8000],'rules':a['rules'],'current_readme_sections':{p:subprocess.check_output(['git','show','3601ef7:'+p],cwd=REPO).decode().splitlines()[316:326] for p in ['README.md','README.zh-TW.md']}},indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(rounding,indent=2))
