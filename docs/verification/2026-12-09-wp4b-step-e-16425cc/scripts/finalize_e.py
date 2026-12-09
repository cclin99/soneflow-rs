import collections,datetime,hashlib,json,pathlib,re,shutil,subprocess,sys
R=pathlib.Path('<WORK_DIR>');P=R/'repo';REL='docs/verification/2026-12-09-wp4b-step-e-16425cc';O=P/REL;L=O/'logs';INDEX=O/'commands.jsonl'
sys.path.insert(0,str(P/'tools'));import redact_paths
def clean(s):return redact_paths.redact_text(s)[0]
def run(name,args,expect=0):
    original=name;attempt=1
    while (L/(name+'.log')).exists():
        name=original+'-retry-'+str(attempt);attempt+=1
    start=datetime.datetime.now().isoformat();p=subprocess.run(args,cwd=P,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8')
    meta={'id':name,'cwd':'<WORK_DIR>/repo','argv':args,'env':{},'started':start,'finished':datetime.datetime.now().isoformat(),'expected_exit':expect,'exit_code':p.returncode,'log':'logs/'+name+'.log'}
    text=json.dumps(meta,ensure_ascii=False)+'\n'+p.stdout+'\nEXIT_CODE='+str(p.returncode)+'\n'
    (L/(name+'.log')).write_text(clean(text),encoding='utf-8')
    with INDEX.open('a',encoding='utf-8') as f:f.write(clean(json.dumps(meta,ensure_ascii=False))+'\n')
    print(name,p.returncode,p.stdout.strip()[-250:],flush=True)
    assert p.returncode==expect
    return p.stdout
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=P,text=True).strip()=='16425cc266e31c6804b55827d0357fda22ca85d7'
initial=json.loads((O/'input-hashes.json').read_text(encoding='utf-8'))
actual={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'inputs').iterdir() if p.is_file()}
assert initial==actual
src=json.loads((O/'source-hashes.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((P/p).read_bytes()).hexdigest()==v['working_file_sha256'] for p,v in src.items())
run('tracked-diff-final',['git','diff','--exit-code'])
run('staged-diff-final',['git','diff','--cached','--exit-code'])
status=run('status-final',['git','status','--porcelain=v1'])
assert status.strip()=='?? '+REL+'/'
(O/'preservation.json').write_text(json.dumps({'head':'16425cc266e31c6804b55827d0357fda22ca85d7','inputs_sha256_unchanged':True,'six_changed_source_files_sha256_unchanged_since_start':True,'tracked_diff_empty':True,'staged_diff_empty':True,'only_untracked':REL+'/','existing_tmp_run_log':'not actively written or overwritten; no opening hash; no byte-invariance claim'},indent=2),encoding='utf-8')
shutil.copyfile(R/'tmp/finalize_e.py',O/'scripts/finalize_e.py')
notes='''# Audit execution notes

The initial interactive `git -C repo status --short` had no output before this delivery folder was created. The logged status-start invocation ran after folder creation and correctly lists this delivery as untracked. Final tracked and staged diffs are empty.

The existing tmp/astra-e-run.log is managed outside this audit helper. It was never actively appended, replaced or deleted by the verifier. No opening hash was captured; it is neither a frozen source nor part of the delivery manifest.

The MSRV native default sandbox failure and two approved retries are retained in full. A later interactive `Stop-Process -Id 23964,22812 -Force` returned exit1 with both PIDs not found; the cargo process had naturally returned101 before that attempt. No termination occurred. This note transcribes that tool result; it is not presented as a subprocess log.

The tools unittest initial run used the system default temporary directory; a second complete334-test run used this workspace tmp/runtime. Both logs are retained. The public API original check failed only because collect uses its fixed default doc path while cargo honors CARGO_TARGET_DIR. The existing --doc-dir option checked this round's default-feature rustdoc successfully without changing source.

Scripts in this delivery are redacted inspection/reproduction aids: replace <WORK_DIR> with this acceptance workspace before running. Do not rerun an entire script blindly: original failures and resumes are recorded separately. Restricted data/ISO checks are never included in the executable matrix.
'''
(O/'execution-notes.md').write_text(notes,encoding='utf-8')
redact=run('redact-delivery',['python','tools/redact_paths.py',REL])
check=run('redact-delivery-strict',['python','tools/redact_paths.py','--check','--strict',REL])
assert check.strip()=='clean'
doc=run('doc-pairs-final',['python','tools/doc_pairs.py','--check'])
whole=run('redact-docs-final',['python','tools/redact_paths.py','--check','--strict','docs'])
assert whole.strip()=='clean'
rows=[json.loads(l) for l in INDEX.read_text(encoding='utf-8').splitlines()]
cmd=['# Commands and exit codes','','Complete argv, cwd, per-command environment, start/end times and log pointers are in commands.jsonl. Every log has an EXIT_CODE trailer. Expected nonzero gates are distinct from unresolved environment failures and corrected audit configuration failures.','','| ID | Exit | Expected | Command | Log |','|---|---:|---:|---|---|']
for x in rows:cmd.append('| '+x['id']+' | '+str(x['exit_code'])+' | '+str(x['expected_exit'])+' | `'+subprocess.list2cmdline(x['argv']).replace('|','\\|')+'` | [log]('+x['log']+') |')
(O/'commands.md').write_text(clean('\n'.join(cmd)+'\n'),encoding='utf-8')
(O/'exit-codes.json').write_text(json.dumps([{k:x[k] for k in ['id','exit_code','expected_exit','log']} for x in rows],indent=2),encoding='utf-8')
formats=collections.Counter();unknown=[];files=[]
for p in sorted(O.rglob('*')):
    if not p.is_file() or p.name=='SHA256SUMS.json':continue
    data=p.read_bytes();text=data.decode('utf-8');assert '\x00' not in text
    assert redact_paths.redact_text(text)[1]==0,p
    formats[p.suffix]+=1
    for line in text.splitlines():
        if re.search(r'(?<![A-Za-z])[A-Za-z]:[/\\]',line):
            if not ('Program Files' in line or "r'(?<![A-Za-z])" in line):unknown.append({'file':p.relative_to(O).as_posix(),'line':line})
    files.append(p.relative_to(O).as_posix())
assert not unknown,unknown
audit={'all_delivery_files_utf8_text':True,'nul_bytes':0,'binary_or_zip_files':0,'redaction_tool_skipped_files':0,'residual_known_identifying_paths':0,'manual_unknown_drive_path_hits':unknown,'retained_standard_installation_path':'C:/Program Files/Git/bin/bash.exe only; generic software location, no user identifier','formats_before_this_audit_file':dict(formats),'delivery_diff_review':'new untracked folder only; report/log/command/inventory/script text inspected; tracked/staged diffs empty','manifest_semantics':'SHA256SUMS.json hashes final redacted delivery bytes and excludes itself; source/input hashes retain original semantics'}
(O/'delivery-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
manifest={p.relative_to(O).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(O.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}
(O/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
assert all(hashlib.sha256((O/p).read_bytes()).hexdigest()==h for p,h in manifest.items())
assert set(manifest)=={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file() and p.name!='SHA256SUMS.json'}
manifest_hash=hashlib.sha256((O/'SHA256SUMS.json').read_bytes()).hexdigest()
done=R/'delivery/ASTRA-DONE.md'
with done.open('a',encoding='utf-8') as f:f.write(f'\n最終交付檢查：redact_paths修改、交付strict check、全docs strict check均exit0且0 skipped；doc_pairs exit0；全部交付檔為UTF-8文字，沒有binary/ZIP。SHA256SUMS.json共{len(manifest)}項逐一重算相符、無漏列；manifest SHA256 `{manifest_hash}`。inputs及受追蹤來源保全核對通過。\n')
print('FINAL_DELIVERY_FILES',len(manifest),'MANIFEST_SHA256',manifest_hash)
