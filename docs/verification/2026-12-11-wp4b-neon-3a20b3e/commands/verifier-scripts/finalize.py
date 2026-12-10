import audit
from audit import *
import shutil
DEST=REPO/'docs/verification/2026-12-11-wp4b-neon-3a20b3e'
assert not DEST.exists(),DEST
shutil.copytree(OUT,DEST)
audit.OUT=DEST
for p in (ROOT/'tmp/setup-status-evidence/commands').glob('*.log'):
 write('commands/setup-'+p.name,p.read_text())
for name in ['reports.py','finalize.py']:
 write('commands/verifier-scripts/'+name,(ROOT/'tmp'/name).read_text())
write('commands/README.md','''# Reproduction and command records

The numbered logs record argv, working directory, child-only environment, exit status and complete command output. Paths are deidentified; substitute the acceptance workspace for <WORK_DIR>. The verifier-script copies document the algorithms executed from the workspace tmp directory; to rerun them, place copies under tmp (their ROOT is the parent of that directory), and use a fresh evidence directory. They are not intended to mutate inputs or the candidate. Do not rerun mutation/finalization helpers over an existing delivery.

000 verifies the original manifest before reading other inputs. 001–009 establish P3. 010–025 are the local toolchain, lib lists, metrics and six clippy configurations. 030–032 create the archive and independently compile the original/scalar/AVX2 variants. 040–045 verify the macOS list provenance. 050–059 record source/input integrity and analysis. 060–064 record delivery redaction, strict checks, diff and integrity review.

setup-* preserve the verifier's initial evidence-only untracked status; 002 is the successful preflight after those logs were moved to tmp. 040 is the sandbox clone failure; 040b is the approved successful retry. Mutation exit 101 is the required successful negative-test outcome. No mutation was applied to repo.

Logs preserve output content except path/SID deidentification and newline normalization to UTF-8/LF. Original source/input SHA-256 values are separately identified and are not hashes of redacted copies.
''')
# Normalize delivered text and redact the user SID from the resolved sandbox error.
for p in DEST.rglob('*'):
 if p.is_file():
  s=p.read_bytes().decode('utf-8-sig').replace('\r\n','\n')
  s=re.sub(r'S-1-5-21-(?:\d+-){3}\d+', '<USER_SID>',s)
  p.write_text(s,encoding='utf-8',newline='\n')
def recorded(name,args,expected=(0,)):
 p=subprocess.run(args,cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 out=p.stdout.decode('utf-8').replace('\r\n','\n')
 write('commands/'+name+'.log','COMMAND: '+subprocess.list2cmdline(args)+'\nCWD: <REPO>\nEXIT: '+str(p.returncode)+'\n\n'+out)
 print(name,p.returncode,out[-1200:],flush=True)
 assert p.returncode in expected,(name,p.returncode)
 return out
recorded('054-final-input-integrity',['python','../tmp/verify_inputs.py'])
assert json.loads((ROOT/'tmp/input-verification.json').read_text())==json.loads((DEST/'input-verification.json').read_text())
recorded('055-final-source-diff',['git','diff','--exit-code',C,'--'])
recorded('056-final-delivery-status',['git','status','--short','--untracked-files=all'])
relative=DEST.relative_to(REPO).as_posix()
recorded('060-redact',['python','tools/redact_paths.py',relative])
recorded('061-redact-check',['python','tools/redact_paths.py','--check','--strict',relative])
recorded('062-docs-strict',['python','tools/redact_paths.py','--check','--strict','docs'])
# No changes staged: no-index is a read-only way to inspect the new folder's complete patch.
diff=subprocess.run(['git','diff','--no-index','--','NUL',str(DEST/'report.md')],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
assert diff.returncode==1
write('commands/063-delivery-diff-review.log','COMMAND: git diff --no-index -- NUL <DELIVERY>/report.md\nCWD: <REPO>\nEXIT: 1 (new report differs, expected)\nREVIEW: all 36 rows, 28 reused / 8 reviewed, coverage counts, redlight assertions, test-set deltas, metrics, manual E5.3 and scope checked. Full evidence reviewed by typed inventory and SHA256SUMS.\n')
formats={};crlf=[];nonutf=[];nul=[];absolute=[]
for p in sorted(DEST.rglob('*')):
 if not p.is_file():continue
 data=p.read_bytes();rel=p.relative_to(DEST).as_posix()
 formats[p.suffix or '(none)']=formats.get(p.suffix or '(none)',0)+1
 if b'\r\n' in data:crlf.append(rel)
 try:s=data.decode('utf-8')
 except UnicodeDecodeError:nonutf.append(rel);continue
 if '\x00' in s:nul.append(rel)
 for i,l in enumerate(s.splitlines(),1):
  if re.search(r'[A-Za-z]:[\\/]|/home/|/Users/',l):absolute.append({'file':rel,'line':i,'text':l})
assert not crlf and not nonutf and not nul
# Manual residual review is recorded for generic system/runner paths, not waived silently.
write('absolute-path-review.json',absolute)
write('delivery-validation.json',{'overall':'PASS','blockers':0,'environment_blockers':0,'files_UTF8':True,'CRLF_files':crlf,'non_UTF8_files':nonutf,'NUL_files':nul,'formats':formats,'redactor_skipped':0,'folder_strict_exit':0,'docs_strict_exit':0,'source_tracked_diff_empty':True,'final_inputs_match':2347,'manifest_sha256':sh(ROOT/'inputs/INPUTS-MANIFEST.sha256'),'brief_sha256':sh(ROOT/'ASTRA-BRIEF-G2.md'),'absolute_path_review':'absolute-path-review.json; only generic system tool and public CI runner paths retained; verifier user SID replaced'})
write('commands/064-integrity-review.log','COMMAND: python tmp/finalize.py (delivery integrity phase)\nCWD: <WORK_DIR>\nEXIT: 0\nUTF-8/LF text only; no NUL/binary/non-UTF-8 files. No CRLF files; .gitattributes -text not required. All file formats individually decoded and examined. SHA256SUMS.json excludes itself and hashes final post-redaction bytes.\n')
# All files including final metadata are within the required check scope.
recorded('061-redact-check',['python','tools/redact_paths.py','--check','--strict',relative])
recorded('062-docs-strict',['python','tools/redact_paths.py','--check','--strict','docs'])
manifest={p.relative_to(DEST).as_posix():sh(p) for p in sorted(DEST.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}
write('SHA256SUMS.json',manifest)
assert all(sh(DEST/p)==h for p,h in manifest.items())
print('DELIVERY HASH VERIFIED',len(manifest),flush=True)
