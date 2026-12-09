import json, csv, hashlib, shutil, sys, re
from verify import ROOT, REPO, OUT, run

def table():
    records=[json.loads(x) for x in (OUT/'commands.jsonl').read_text(encoding='utf-8').splitlines()]
    with (OUT/'command-exit-codes.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(['id','cwd_relative_to_workspace','command_argv_json','env_overrides_json','exit_code','expected','seconds','log'])
        for r in records:writer.writerow([r['id'],r['cwd'],json.dumps(r['argv'],ensure_ascii=False),json.dumps(r['env'],ensure_ascii=False),r['exit_code'],r['expected'],r['seconds'],r['log']])

def preserve():
    details=[]
    for manifest in ['input-hashes.json','source-hashes.json']:
        entries=json.loads((OUT/manifest).read_text(encoding='utf-8'))
        for row in entries:
            file=row.get('file',row.get('path'))
            path=ROOT/file if file.startswith('inputs/') else REPO/file
            actual=hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual==row['sha256'],file
            details.append(dict(file=file,sha256=actual,unchanged=True))
    (OUT/'preservation-check.json').write_text(json.dumps(details,indent=2)+'\n',encoding='utf-8')
    print('unchanged input/source hashes:',len(details))

def compare():
    if not (OUT/'arch-head.json').exists():
        _,code=run('arch-check-json',['python','tools/arch_check.py','--skip-crap','--json',str(OUT.relative_to(REPO)/'arch-head.json')]);assert code==0
    _,code=run('comparisons',['python','tmp/compare.py'],ROOT);assert code==0
    _,code=run('tracked-diff-after',['git','diff','--exit-code','HEAD']);assert code==0
    run('status-after',['git','status','--short'])
    _,code=run('preservation',['python','tmp/finish.py','preserve'],ROOT);assert code==0

def reports():
    _,code=run('build-reports',['python','tmp/report_builder.py'],ROOT);assert code==0
    scripts=OUT/'evidence-scripts';scripts.mkdir(exist_ok=True)
    for name in ['verify.py','static_review.py','mutation.py','base_hash.py','compare.py','report_builder.py','finish.py']:
        shutil.copyfile(ROOT/'tmp'/name,scripts/name)
    table()

def warnings():
    results=[]
    for path in sorted((OUT/'logs').glob('*.txt')):
        selected=[]
        for n,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            if re.search(r'(?i)(^warning[:\[]|\bskipped\b|\.\.\. ignored|not Linux|SKIP_DIRS|^Ran \d+ tests|^OK$)',line):
                selected.append(dict(line=n,text=line))
        if selected:results.append(dict(log=path.relative_to(OUT).as_posix(),items=selected))
    (OUT/'warning-skip-index.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
    for row in results:
        print(row['log'])
        for x in row['items']:print(' ',x['line'],x['text'])

def redact():
    rel=OUT.relative_to(REPO).as_posix()
    _,code=run('doc-pairs-final',['python','tools/doc_pairs.py','--check']);assert code==0
    _,code=run('delivery-redact',['python','tools/redact_paths.py',rel]);assert code==0
    _,code=run('delivery-redact-check',['python','tools/redact_paths.py','--check','--strict',rel]);assert code==0
    _,code=run('docs-redact-final',['python','tools/redact_paths.py','--check','--strict','docs']);assert code==0
    table()
    issues=[];files=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file():continue
        text=p.read_bytes().decode('utf-8')
        if '\x00' in text:issues.append([p.relative_to(OUT).as_posix(),'NUL byte'])
        # Literal file paths only. Patterns embedded in the copied redaction
        # audit code (not a path value) are inspected manually.
        for line in text.splitlines():
            if re.search(r'(?i)\b[A-Z]:[\\/]',line):issues.append([p.relative_to(OUT).as_posix(),line])
        files.append(p.relative_to(OUT).as_posix())
    (OUT/'format-path-audit.json').write_text(json.dumps(dict(files_checked=len(files),all_utf8=True,unsupported_or_binary=0,nul_bytes=0,drive_path_candidates=issues),indent=2)+'\n',encoding='utf-8')
    assert not issues,issues
    print('manual supplemental audit: UTF-8 files',len(files),'drive-path candidates 0')

def manifest():
    files=[]
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.name!='SHA256SUMS.json':
            b=p.read_bytes();files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    target=OUT/'SHA256SUMS.json'
    target.write_text(json.dumps(dict(scope='All delivery-folder files except this self-referential manifest; hashes describe final redacted bytes. Input/source hashes inside their own JSON retain the original-file meaning.',files=files),indent=2)+'\n',encoding='utf-8')
    for x in files:assert hashlib.sha256((OUT/x['path']).read_bytes()).hexdigest()==x['sha256']
    print('integrity entries:',len(files));print('manifest sha256:',hashlib.sha256(target.read_bytes()).hexdigest())

if __name__=='__main__':globals()[sys.argv[1]]()
