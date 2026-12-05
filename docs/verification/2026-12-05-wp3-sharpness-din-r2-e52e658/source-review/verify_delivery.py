from pathlib import Path
import hashlib,json,sys
D=Path(sys.argv[1]);rows=(D/'MANIFEST.sha256').read_text().splitlines();names={}
for row in rows:
 h,n=row.split('  ',1);assert n not in names;names[n]=h
actual={p.relative_to(D).as_posix() for p in D.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256'};assert set(names)==actual
for n,h in names.items():assert hashlib.sha256((D/n).read_bytes()).hexdigest()==h,n
sp=D.parent/'SUMMARY.md';h,n=(D.parent/'SUMMARY.sha256').read_text().strip().split('  ',1);assert n=='SUMMARY.md' and hashlib.sha256(sp.read_bytes()).hexdigest()==h
summary=sp.read_text();assert D.name in summary and 'Overall PASS' in summary and 3<=len(summary.splitlines())<=10
z=(D/'report.md').read_text();e=(D/'report.en.md').read_text();tables=lambda s:[l for l in s.splitlines() if l.startswith('|')];assert tables(z)==tables(e)
assert (D/'.gitattributes').read_text()=='* -text\n'
prior=D.parent/'2026-12-05-wp3-sharpness-din-79f414e';identity=json.loads((D/'source-review/prior-delivery-integrity.json').read_text());assert hashlib.sha256((prior/'MANIFEST.sha256').read_bytes()).hexdigest()==identity['manifest_sha256']
oldnames={}
for row in (prior/'MANIFEST.sha256').read_text().splitlines():oldh,oldn=row.split('  ',1);oldnames[oldn]=oldh;assert hashlib.sha256((prior/oldn).read_bytes()).hexdigest()==oldh
assert set(oldnames)=={p.relative_to(prior).as_posix() for p in prior.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256'}
print(json.dumps(dict(files=len(names),manifest_sha256=hashlib.sha256((D/'MANIFEST.sha256').read_bytes()).hexdigest(),summary_sha256=h,full_set_and_hashes_valid=True,bilingual_tables_equal=True,prior_files=len(oldnames),prior_unchanged=True),indent=2))
