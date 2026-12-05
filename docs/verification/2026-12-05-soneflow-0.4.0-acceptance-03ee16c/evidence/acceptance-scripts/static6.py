import re,hashlib
results=json.loads((E/'objdump-summary.json').read_text())
for r in results:
 h=r['file'].removeprefix('libsoneflow-').removesuffix('.rlib');fp=json.loads((ROOT/f'target/release/.fingerprint/soneflow-{h}/lib-soneflow.json').read_text());r['features']=json.loads(fp['features']);r['dependency_fingerprints']=fp['deps']
assert all(r['objdump_exit']==0 and r['pow_relocations']==20 for r in results)
assert any(r['features']==[] for r in results) and any(r['features']==['internals'] for r in results)
(E/'objdump-summary.json').write_text(json.dumps({'results':results,'initial_harness_assumption':'Expected exactly two rlibs; actual build graph also has a wheel dependency variant. The initial summary assertion exited 1 after all three objdump commands exited 0 and counted 20. Reclassified from existing Cargo fingerprints, without rerunning or discarding output.','verdict':'PASS'},indent=2),encoding='utf-8');print('PASS: two default dependency variants and internals each have 20 pow relocations; no retest')
# Keep hashes of evidence inputs distinct from sanitized delivery hashes.
paths=[ROOT/'BRIEF.md']+sorted((ROOT/'inputs').rglob('*'));items=[]
for p in paths:
 if p.is_file():items.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(E/'input-integrity.json').write_text(json.dumps({'meaning':'SHA-256 of original provided inputs, not copies in this delivery; no raw input files are distributed','files':items},indent=2),encoding='utf-8')
wheel=next((ROOT/'wheels').glob('*.whl'));(E/'wheel-provenance.json').write_text(json.dumps({'source_commit':'03ee16cddbeb6ff00334cb4b11566c5cf069cee6','file':wheel.name,'bytes':wheel.stat().st_size,'sha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),'delivered':False},indent=2))
