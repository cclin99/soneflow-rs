from auditlib import *
import re,collections
run('hash-env-confirmation',[PY,'-c','import os; print("HASH_GATE_DUMP_ONLY="+repr(os.environ.get("HASH_GATE_DUMP_ONLY"))); print("VIRTUAL_ENV="+repr(os.environ.get("VIRTUAL_ENV")))'])
git('test-only-linkage','grep','-n','-B','1','mod tests;','7630d0d','--','soneflow/src/zwtv/batch_checked/mod.rs')
git('workflow-c1-source','show','bb35b66:.github/workflows/compare-mosqito.yml')
git('workflow-source-invariance','diff','6791b5d','bb35b66','--','.github/workflows/bench-ab.yml','.github/workflows/compare-mosqito.yml')
git('third-party-version-scan','grep','-n','-E',r'version|0\.[0-9]\.0|release|20[0-9][0-9]','7630d0d','--','THIRD_PARTY_NOTICES.md','SECURITY.md','.github/ISSUE_TEMPLATE','.github/PULL_REQUEST_TEMPLATE.md')
new=subprocess.check_output(['git','diff','--name-only','--diff-filter=A','v0.4.0','7630d0d'],cwd=REPO).decode('utf-8').splitlines()
nonv=[p for p in new if not p.startswith('docs/verification/')]
forbidden=[p for p in new if p.startswith(('data/','private/')) or pathlib.Path(p).suffix.lower() in {'.exe','.dll','.so','.rlib','.zip','.7z','.pyd','.whl','.pfx','.pem','.key'}]
secret=[];hashes={}
for path in nonv:
    raw=subprocess.check_output(['git','show','7630d0d:'+path],cwd=REPO);hashes[path]=hashlib.sha256(raw).hexdigest()
    text_=raw.decode('utf-8')
    for n,line in enumerate(text_.splitlines(),1):
        if re.search(r'BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|github_pat_[A-Za-z0-9]{20}|gh[pousr]_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}',line):secret.append({'path':path,'line':n})
doclines={}
for name in ['report.zh-TW.md']:
    for folder in ['2026-12-10-wp4b-neon-8224c17','2026-12-11-wp4b-neon-3a20b3e']:
        p=REPO/'docs/verification'/folder/name
        doclines[str(p.relative_to(ROOT)).replace('\\','/')]={'sha256':sha(p),'used_lines':[3,5,55,68,74,75,76,77] if '8224c17' in folder else [3,5,14,15,16,17,18,19,20,22,42]}
result={'new_files_total':len(new),'new_nonverification_files':nonv,'forbidden_name_hits':forbidden,'credential_pattern_hits':secret,'extension_counts':dict(collections.Counter(pathlib.Path(p).suffix for p in new)),'new_nonverification_blob_sha256':hashes,'prior_report_references':doclines}
(EV/'extra-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('NEW FILES',len(new),'non-verification',len(nonv),'forbidden names',forbidden,'credential patterns',secret)
