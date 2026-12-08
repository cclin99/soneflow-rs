from pathlib import Path
import subprocess,json,hashlib,datetime,re,os,shutil
W=Path(r'<WORK_DIR>'); R=W/'repo'; O=R/'docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5'; receipt=W/'delivery/ASTRA-DONE-r3.md'
def save(n,x): (O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def run(key,args,cwd=R):
 started=datetime.datetime.now(datetime.timezone.utc).isoformat()
 p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (O/'logs'/f'{key}.stdout.log').write_bytes(p.stdout); (O/'logs'/f'{key}.stderr.log').write_bytes(p.stderr)
 row={'id':key,'argv':args,'cwd':cwd.relative_to(W).as_posix(),'env':{},'started_utc':started,'exit_code':p.returncode}
 with (O/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
 print(key,p.returncode,p.stdout.decode('utf-8',errors='replace')[-1200:],p.stderr.decode('utf-8',errors='replace')[-500:],flush=True)
 assert p.returncode==0; return p
run('analyze',['python','../tmp/r3_analyze.py'])
run('scope-protected-explicit-api',['git','diff','--exit-code','46071f7','0a67bd5','--','soneflow/public-api.txt','Cargo.lock','soneflow-ffi/include'])
run('reports',['python','../tmp/r3_report.py'])
initial=json.loads((O/'initial-preservation.json').read_text(encoding='utf-8'))
final=[]
for item in initial:
 p=W/item['path']; final.append({'path':item['path'],'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
assert final==initial
save('final-preservation.json',{'unchanged':True,'files':final})
(O/'delivery-audit.md').write_text('''# Delivery audit

All R3-V1–V3 evidence is complete; PASS is narrow to this brief. Protected inputs and both prior deliveries/receipts have unchanged original size/SHA-256. No tracked file changed. All original source/input hash semantics are distinct from final delivery hashes.

The directory and the new receipt were run through tools/redact_paths.py, then --check --strict. See command ledger and redaction logs for exits, counts, warnings/skips. The new final command ledger contains only relative locations. The final manifest is generated after redaction and manually contains only relative paths and SHA-256 values; it is then included in a final read-only strict scan whose output remains in the session (avoids changing hashed evidence).

Manual inspection covers reports, receipt, command ledger, scope diff, all compiler messages/raw rendered logs, all audit scripts and all JSON inventories. Every new delivered file decodes as UTF-8, no binary/ZIP or unsupported encoding exists, and supplementary Windows drive/UNC/POSIX profile path scanning has no unresolved hit. The machine scan is corroborative, not a claim that the repository redactor detects every possible path. Prior files were only hashed/read, never redacted or rewritten. No official ISO source, excerpt, workbook reference series, binary or archive is in the new delivery; the forbidden ISO checker was not run and remains user-only.

Manifest schema 1 uses paths relative to the acceptance workspace root. Each files entry has path, size_bytes and sha256. Scope is every file under the R3 evidence directory plus delivery/ASTRA-DONE-r3.md; only integrity-manifest.json itself is excluded. The parent agent should independently verify scope and every hash, and recheck original protected inventories. READY-FOR-RECEIPT is not a substitute for that check.

The verification runner, analysis and report generators are retained as redacted audit-method text. Their redacted absolute-root constants are placeholders for reproducibility, not executable workstation paths. No decision probe was needed; all executed product checks were specified by R3. One preflight default-permission process query returned access denied; authorized read-only process tree inspection succeeded. No build process was interrupted or retried.
''',encoding='utf-8')
shutil.copyfile(W/'tmp/r3_finalize.py',O/'audit-method/r3_finalize.py')
rel=O.relative_to(R).as_posix()
run('redact-directory',['python','tools/redact_paths.py',rel])
run('redact-receipt',['python','tools/redact_paths.py','../delivery/ASTRA-DONE-r3.md'])
run('redact-check-directory',['python','tools/redact_paths.py','--check','--strict',rel])
run('redact-check-receipt',['python','tools/redact_paths.py','--check','--strict','../delivery/ASTRA-DONE-r3.md'])
files=sorted([p for p in O.rglob('*') if p.is_file()]+[receipt]); hits=[]
patterns=[r'[A-Za-z]:[\\/]',r'/(?:home|Users)/[^/\s]+',r'\\\\[A-Za-z0-9_-]+\\[A-Za-z0-9_-]+']
for p in files:
 t=p.read_bytes().decode('utf-8-sig')
 for i,line in enumerate(t.splitlines(),1):
  if any(re.search(pat,line) for pat in patterns):hits.append({'path':p.relative_to(W).as_posix(),'line':i,'text':line})
save('manual-path-review.json',{'files_reviewed':len(files),'all_utf8':True,'binary_or_archive_files':0,'unresolved_path_hits':hits,'method':'Strict UTF-8 decode of each file; supplemental drive/UNC/profile regex scan; human review of reports, commands, diff, all diagnostic types and audit-method text. No skipped formats or hidden binary payloads.'})
assert not hits,hits
rows=[json.loads(x) for x in (O/'commands.jsonl').read_text().splitlines()]
(O/'exit-codes.md').write_text('| Command | Exit |\n|---|---:|\n'+''.join(f"| {r['id']} | {r['exit_code']} |\n" for r in rows),encoding='utf-8')
# No mutation after manifest creation; this final strict check is a session record only.
manifest=O/'integrity-manifest.json'
items=[]
for p in sorted([p for p in O.rglob('*') if p.is_file() and p!=manifest]+[receipt]):
 items.append({'path':p.relative_to(W).as_posix(),'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
save('integrity-manifest.json',{'schema':1,'path_base':'audit workspace root','hash_meaning':'final redacted delivery bytes; original input/source hashes in their own inventories retain original-byte meaning','excluded_only':manifest.relative_to(W).as_posix(),'files':items})
for args in [['python','tools/redact_paths.py','--check','--strict',rel],['python','tools/redact_paths.py','--check','--strict','../delivery/ASTRA-DONE-r3.md']]:
 p=subprocess.run(args,cwd=R,capture_output=True); print('FINAL',args,'exit',p.returncode,p.stdout.decode(),p.stderr.decode()); assert p.returncode==0
assert all((W/i['path']).stat().st_size==i['size_bytes'] and hashlib.sha256((W/i['path']).read_bytes()).hexdigest()==i['sha256'] for i in items)
print('READY-FOR-RECEIPT',len(items),'manifest',hashlib.sha256(manifest.read_bytes()).hexdigest(),'receipt',hashlib.sha256(receipt.read_bytes()).hexdigest(),flush=True)

