from pathlib import Path
import hashlib,json,re,sys
D=Path(sys.argv[1]);summary=D.parent/'SUMMARY.md'
rows=(D/'MANIFEST.sha256').read_text().splitlines();listed={}
for row in rows:
 h,name=row.split('  ',1);assert name not in listed;listed[name]=h
actual={p.relative_to(D).as_posix() for p in D.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256'}
assert actual==set(listed),(actual-set(listed),set(listed)-actual)
for name,h in listed.items():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==h,name
sh,name=(D.parent/'SUMMARY.sha256').read_text().strip().split('  ',1);assert name=='SUMMARY.md';assert hashlib.sha256(summary.read_bytes()).hexdigest()==sh
zh=(D/'report.md').read_text();en=(D/'report.en.md').read_text();tables=lambda s:[line for line in s.splitlines() if line.startswith('|')];assert tables(zh)==tables(en)
p=json.loads((D/'performance/x86/summary.json').read_text());s=summary.read_text();assert 3<=len(s.splitlines())<=10
for kind,groups in p.items():
 for key,v in groups.items():
  assert v['verdict']=='PASS'
  for field in ['upper','limit']:assert f'{v[field]:.12g}' in s,(key,field)
  for doc in [zh,en]:assert f"{v['upper']:.10g}" in doc
raw=json.loads((D/'performance/x86/raw-estimates-integrity.json').read_text());assert len(raw)==360
for x in raw:assert hashlib.sha256((D/x['path']).read_bytes()).hexdigest()==x['sha256']
assert (D/'.gitattributes').read_text()=='* -text\n'
print(json.dumps(dict(files=len(listed),manifest_sha256=hashlib.sha256((D/'MANIFEST.sha256').read_bytes()).hexdigest(),summary_sha256=sh,manifest_exact_file_set=True,all_hashes_valid=True,bilingual_tables_equal=True,summary_matches_perf=True,raw_estimate_files=360),indent=2))
