from verify import *
import re,sys
sys.path.insert(0,str(REPO/'tools'))
import redact_paths

def final_redaction():
 receipt=ROOT/'delivery/ASTRA-DONE.md'
 files=sorted(OUT.rglob('*'))+[receipt]
 original={str(p.relative_to(ROOT)):p.read_bytes() for p in files if p.is_file()}
 # All evidence is text; unknown/binary formats are rejected, never silently ignored.
 for p,b in original.items():b.decode('utf-8')
 def action(label,args):
  raw=ROOT/'tmp'/f'{label}.raw.txt'
  with raw.open('wb') as f:p=subprocess.run(args,cwd=REPO,stdout=f,stderr=subprocess.STDOUT)
  txt=raw.read_text(encoding='utf-8');safe,n=redact_paths.redact_text(txt)
  (OUT/'logs'/f'{label}.txt').write_text(safe,encoding='utf-8')
  with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':label,'cwd':'repo','argv':args,'exit_code':p.returncode,'log':f'logs/{label}.txt'},ensure_ascii=False)+'\n')
  assert p.returncode==0,(label,txt)
  return safe
 first=action('redact-evidence',['python','tools/redact_paths.py',str(OUT),str(receipt)])
 changes=[]
 for rel,before in original.items():
  if rel.endswith('logs\\redact-evidence.txt'):continue # this action rewrites its own log
  after=(ROOT/rel).read_bytes()
  # The command ledger is appended by action itself; compare its original prefix only.
  expected,count=redact_paths.redact_text(before.decode('utf-8'))
  if rel.endswith('commands.jsonl'):assert after.decode('utf-8').startswith(expected)
  else:assert after==expected.encode('utf-8'),rel
  if before!=after:changes.append({'path':rel,'redaction_replacements':count,'only_expected_path_replacements':True})
 # Redact the just-appended command line itself and the redaction logs; then check everything.
 second=action('redact-ledger',['python','tools/redact_paths.py',str(OUT),str(receipt)])
 # action appended raw command paths; normalize that line before strict checking.
 p=OUT/'commands.jsonl';p.write_text(redact_paths.redact_text(p.read_text(encoding='utf-8'))[0],encoding='utf-8')
 checked=action('redact-strict-check',['python','tools/redact_paths.py','--check','--strict',str(OUT),str(receipt)])
 p.write_text(redact_paths.redact_text(p.read_text(encoding='utf-8'))[0],encoding='utf-8')
 assert 'skipped' not in checked.lower(),checked
 findings=[]
 for p in sorted(OUT.rglob('*'))+[receipt]:
  if not p.is_file():continue
  text=p.read_text(encoding='utf-8')
  # Independent drive/profile/UNC sweep, in addition to the project's known-prefix rules.
  for i,line in enumerate(text.splitlines(),1):
   if re.search(r'(?i)(?:[A-Z]:[\\/]|/Users/|<USER_HOME>|\\\\[A-Za-z0-9_.-]+\\)',line):findings.append({'path':str(p.relative_to(ROOT)),'line':i,'text':line})
 # Manually reviewed candidates from the first independent scan: escaped relative
 # paths in JSON, escaped newlines after colon in source strings, and regex code.
 reviewed=json.loads((ROOT/'tmp/manual-path-candidates.json').read_text())
 known={(x['path'],x['text']) for x in reviewed}
 json_relative=lambda x: (x['path'].endswith(('commands.jsonl','manual-path-review.json','redaction-audit.json')) and not re.search(r'(?i)(?<![a-z])[a-z]:[\\/]|/Users/|/home/',x['text']) and ('<WORK_DIR>' in x['text'] or '"path": "repo' in x['text'] or '"cwd": "tmp' in x['text']))
 unresolved=[x for x in findings if not json_relative(x) and (x['path'],x['text']) not in known and not (x['path'].endswith('scripts\\redact_delivery.py') and 're.search(' in x['text'])]
 assert not unresolved,unresolved
 manual=[{'path':x['path'],'line':x['line'],'classification':'escaped relative JSON path' if x['path'].endswith('commands.jsonl') else 'source string newline or regular-expression literal; not an absolute identity path'} for x in findings]
 (OUT/'manual-path-review.json').write_text(json.dumps({'reviewed_false_positives':manual,'unresolved':[]},indent=2),encoding='utf-8')
 audit={'scope':['repo/docs/verification/2026-12-08-wp4b-step-b-ba5c85c','delivery/ASTRA-DONE.md'],'redaction_exit':0,'strict_check_exit':0,'skipped':0,'warnings':0,'all_files_utf8':True,'binary_or_zip_files':0,'manual_unknown_path_candidates':0,'reviewed_false_positives':len(findings),'initial_redaction_log':'logs/redact-initial-evidence.txt','diff_review':changes,'diff_review_note':'Each originally delivered text compared exactly with the project redactor output; command ledger append accounted for. No non-path content edits during redaction.','original_hash_meaning':'input/source hash manifests refer to untouched original files; integrity.json refers to redacted delivery bytes.','scope_exclusion':'Historical docs not scanned; BRIEF-B additional pre-delivery bullet deferred to user to avoid old ISO evidence.'}
 (OUT/'redaction-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
 # Human-readable command / exit index, generated after path normalization.
 rows=[json.loads(x) for x in (OUT/'commands.jsonl').read_text().splitlines()]
 idx='# Command and exit index\n\nFull argv/environment: commands.jsonl. Inherited defaults: CARGO_NET_OFFLINE=true; TMP/TEMP=<WORK_DIR>/tmp for post-restart runs.\n\n| ID | Exit | Log |\n|---|---:|---|\n'
 for r in rows:idx+=f"| {r['id']} | {r['exit_code']} | {r.get('log') or 'Interrupted; see bootstrap.md'} |\n"
 (OUT/'command-index.md').write_text(idx,encoding='utf-8')
 # Last validation is read-only; capture outside evidence, then store its clean result.
 result=subprocess.run(['python','tools/redact_paths.py','--check','--strict',str(OUT),str(receipt)],cwd=REPO,capture_output=True,text=True)
 assert result.returncode==0,(result.stdout,result.stderr)
 assert 'skipped' not in (result.stdout+result.stderr).lower()
 (OUT/'logs/final-redaction-check.txt').write_text(redact_paths.redact_text(result.stdout+result.stderr)[0],encoding='utf-8')
 final_record={'id':'final-redaction-check','cwd':'repo','argv':['python','tools/redact_paths.py','--check','--strict',str(OUT),str(receipt)],'exit_code':result.returncode,'log':'logs/final-redaction-check.txt'}
 safe_record=redact_paths.redact_text(json.dumps(final_record,ensure_ascii=False))[0]
 with (OUT/'commands.jsonl').open('a',encoding='utf-8') as stream:stream.write(safe_record+'\n')
 with (OUT/'command-index.md').open('a',encoding='utf-8') as stream:stream.write('| final-redaction-check | 0 | logs/final-redaction-check.txt |\n')
 manifest={'algorithm':'SHA-256','scope':'Final redacted evidence files, plus separate external receipt; excludes integrity.json itself only.','tested_commit':'ba5c85c31dbf341070acbde64316fae86f2734d4','files':[]}
 for p in sorted(OUT.rglob('*')):
  if p.is_file() and p.name!='integrity.json':
   b=p.read_bytes();b.decode('utf-8');manifest['files'].append({'path':p.relative_to(OUT).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 b=receipt.read_bytes();manifest['receipt']={'path':'delivery/ASTRA-DONE.md','sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
 (OUT/'integrity.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 for x in manifest['files']:assert hashlib.sha256((OUT/x['path']).read_bytes()).hexdigest()==x['sha256']
 assert hashlib.sha256(receipt.read_bytes()).hexdigest()==manifest['receipt']['sha256']
 print('DELIVERY FINALIZED',len(manifest['files']),'evidence files plus external receipt; all hashes verified; FAIL B1, correction C1.')
if __name__=='__main__':final_redaction()
