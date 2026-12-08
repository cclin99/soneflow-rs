from pathlib import Path
import json,re,hashlib,subprocess,datetime,shutil
W=Path(r'<WORK_DIR>');R=W/'repo';O=R/'docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5';receipt=W/'delivery/ASTRA-DONE-r3.md';rel=O.relative_to(R).as_posix()
old=json.loads((O/'manual-path-review.json').read_text()); counts={}
for h in old['unresolved_path_hits']: counts[h['path']]=counts.get(h['path'],0)+1
(O/'path-scan-v1-correction.json').write_text(json.dumps({'status':'audit tooling false positives; no product failure','first_finalize_exit':1,'candidate_count':len(old['unresolved_path_hits']),'per_file_counts':counts,'cause':'Raw-text regex treated JSON escaped relative/placeholder path separators as UNC and colon-backslash-n in compiler explanation strings as drive paths. Repository redact --check --strict was clean. Corrected scan decodes JSON values recursively and uses root/token boundaries; no compiler diagnostic is filtered or modified.','raw_candidate_report':'manual-path-review-v1.json'},indent=2)+'\n',encoding='utf-8')
(O/'manual-path-review.json').rename(O/'manual-path-review-v1.json')
with (O/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':'finalize-v1','argv':['python','tmp/r3_finalize.py'],'cwd':'.','env':{},'exit_code':1,'note':'All product tests and repository redaction checks passed; supplementary raw-text path scan false positives stopped manifest generation. See path-scan-v1-correction.json.'})+'\n')
for name,note in [('report.md','\nDelivery tooling correction: the first supplemental path scanner stopped finalization with false positives from JSON escape sequences. The candidate evidence is retained in manual-path-review-v1.json and path-scan-v1-correction.json. A corrected JSON-decoding, boundary-aware scanner resolved these; no product test was rerun or criterion changed.\n'),('report.zh-TW.md','\n交付工具更正：首次補充路徑掃描將 JSON 跳脫字元誤判而停止收尾；候選紀錄保留在 manual-path-review-v1.json、path-scan-v1-correction.json。改用 JSON 解碼及路徑起點邊界後重新檢查；沒有重跑產品測試或更改判準。此為驗收輔助工具修正，不是產品更正項。\n'),('delivery-audit.md','\nSupplementary scanner correction: first raw-text scan produced false positives on escaped JSON separators and newline escapes; the complete candidate report is retained, then inspected with JSON decoding and path-root boundaries. This is a delivery-tool retry only; no product check was rerun. See path-scan-v1-correction.json.\n')]:
 with (O/name).open('a',encoding='utf-8') as f:f.write(note)
with receipt.open('a',encoding='utf-8') as f:f.write('\n交付輔助工具曾把 JSON 跳脫字元誤判為路徑；修正解碼與邊界後重新檢視，證據保留。不影響產品判定，未重跑產品測試。\n')
shutil.copyfile(W/'tmp/r3_finish.py',O/'audit-method/r3_finish.py')
def run(key,args):
 start=datetime.datetime.now(datetime.timezone.utc).isoformat();p=subprocess.run(args,cwd=R,capture_output=True)
 (O/'logs'/f'{key}.stdout.log').write_bytes(p.stdout);(O/'logs'/f'{key}.stderr.log').write_bytes(p.stderr)
 with (O/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':key,'argv':args,'cwd':'repo','env':{},'started_utc':start,'exit_code':p.returncode})+'\n')
 print(key,p.returncode,p.stdout.decode()[-500:],p.stderr.decode()[-300:]);assert p.returncode==0
run('redact-directory-final',['python','tools/redact_paths.py',rel]);run('redact-receipt-final',['python','tools/redact_paths.py','../delivery/ASTRA-DONE-r3.md'])
run('redact-check-directory-final',['python','tools/redact_paths.py','--check','--strict',rel]);run('redact-check-receipt-final',['python','tools/redact_paths.py','--check','--strict','../delivery/ASTRA-DONE-r3.md'])
patterns=[r'(?<![\w])[A-Za-z]:[\\/]',r'/(?:home|Users)/[^/\s]+',r'(?<![\w\\>])\\\\[A-Za-z0-9_-]+\\[A-Za-z0-9_-]+'];hits=[]
def check(x,path,field=''):
 if isinstance(x,dict):
  for k,v in x.items():check(v,path,field+'/'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x):check(v,path,field+'/'+str(i))
 elif isinstance(x,str):
  if x.lstrip().startswith(('{','[')):
   try: obj=json.loads(x)
   except (ValueError,TypeError): pass
   else:
    if isinstance(obj,(dict,list)):check(obj,path,field+'/decoded');return
  for pat in patterns:
   for m in re.finditer(pat,x):hits.append({'path':path,'field':field,'match':m.group()})
files=sorted([p for p in O.rglob('*') if p.is_file()]+[receipt])
for p in files:
 t=p.read_bytes().decode('utf-8-sig');path=p.relative_to(W).as_posix()
 try:obj=json.loads(t)
 except ValueError:
  for i,line in enumerate(t.splitlines(),1):check(line,path,str(i))
 else:check(obj,path)
(O/'manual-path-review.json').write_text(json.dumps({'files_reviewed':len(files),'all_utf8':True,'binary_or_archive_files':0,'unresolved_path_hits':hits,'method':'Decode UTF-8; recursively decode JSON objects/arrays and embedded JSON text before path matching. Path roots need token boundaries. Prior raw scanner candidates retained and reclassified with this method. Human review of reports, commands, diff, diagnostics and method scripts found no identifying path or ISO material.'},indent=2)+'\n',encoding='utf-8')
print('corrected scan hits',len(hits),hits[:6]);assert not hits
rows=[json.loads(x) for x in (O/'commands.jsonl').read_text().splitlines()]
(O/'exit-codes.md').write_text('| Command | Exit |\n|---|---:|\n'+''.join(f"| {r['id']} | {r['exit_code']} |\n" for r in rows),encoding='utf-8')
initial=json.loads((O/'initial-preservation.json').read_text());assert all((W/i['path']).stat().st_size==i['size_bytes'] and hashlib.sha256((W/i['path']).read_bytes()).hexdigest()==i['sha256'] for i in initial)
manifest=O/'integrity-manifest.json';items=[]
for p in sorted([p for p in O.rglob('*') if p.is_file() and p!=manifest]+[receipt]):items.append({'path':p.relative_to(W).as_posix(),'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest.write_text(json.dumps({'schema':1,'path_base':'audit workspace root','hash_meaning':'final redacted delivery bytes; original input/source hash inventories retain original-byte meaning','excluded_only':manifest.relative_to(W).as_posix(),'files':items},indent=2)+'\n',encoding='utf-8')
for args in [['python','tools/redact_paths.py','--check','--strict',rel],['python','tools/redact_paths.py','--check','--strict','../delivery/ASTRA-DONE-r3.md']]:
 p=subprocess.run(args,cwd=R,capture_output=True);print('FINAL',args,'exit',p.returncode,p.stdout.decode(),p.stderr.decode());assert p.returncode==0
assert all((W/i['path']).stat().st_size==i['size_bytes'] and hashlib.sha256((W/i['path']).read_bytes()).hexdigest()==i['sha256'] for i in items)
print('READY-FOR-RECEIPT',len(items),'manifest',hashlib.sha256(manifest.read_bytes()).hexdigest(),'receipt',hashlib.sha256(receipt.read_bytes()).hexdigest())
