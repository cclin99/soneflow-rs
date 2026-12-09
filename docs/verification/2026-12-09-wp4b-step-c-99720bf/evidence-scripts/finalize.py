import json,csv,hashlib,re,shutil
from verify import ROOT,REPO,OUT,run
from finish import table,manifest

for name in ['done.py','finalize.py']:
    shutil.copyfile(ROOT/'tmp'/name,OUT/'evidence-scripts'/name)
_,code=run('docs-redact-delivery-final',['python','tools/redact_paths.py','--check','--strict','docs']);assert code==0
table()
files=[p for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json']
for p in files:
    s=p.read_bytes().decode('utf-8')
    assert '\x00' not in s and '\ufffd' not in s,p
    assert not re.search(r'(?i)\b[A-Z]:[\\/]',s),p
    if p.suffix=='.json':json.loads(s)
    if p.suffix=='.jsonl':
        for line in s.splitlines():json.loads(line)
    if p.suffix=='.csv':list(csv.reader(s.splitlines()))
(OUT/'format-path-audit.json').write_text(json.dumps(dict(files_checked=len(files),all_utf8=True,unsupported_or_binary=0,nul_bytes=0,replacement_characters=0,drive_path_candidates=[],json_jsonl_csv_parsed=True),indent=2)+'\n',encoding='utf-8')
manifest()
m=OUT/'SHA256SUMS.json'; mh=hashlib.sha256(m.read_bytes()).hexdigest();entries=json.loads(m.read_text())['files']
done=ROOT/'delivery/ASTRA-DONE.md';s=done.read_text(encoding='utf-8')
assert s.count('MANIFEST_HASH_PENDING')==s.count('MANIFEST_COUNT_PENDING')==1
done.write_text(s.replace('MANIFEST_HASH_PENDING',mh).replace('MANIFEST_COUNT_PENDING',str(len(entries))),encoding='utf-8')
assert not re.search(r'(?i)\b[A-Z]:[\\/]',done.read_text(encoding='utf-8'))
print('done sha256:',hashlib.sha256(done.read_bytes()).hexdigest())
print('ledger commands:',len((OUT/'commands.jsonl').read_text().splitlines()))
