from auditlib import *
import re,shutil,collections
rel=OUT.relative_to(REPO).as_posix()
receipt=ROOT/'delivery/ASTRA-DONE.md'
receipt.parent.mkdir(exist_ok=True)
for name in ['finalize_delivery.py','write_commands.py']:
    shutil.copyfile(ROOT/'tmp'/name,EV/name)

# The repository redactor does not cover this public macOS CI root spelling.
# Normalize only generated delivery copies; original input bytes/hashes remain intact.
ci_root='/'+'Users/runner/work/soneflow-rs/soneflow-rs'
for p in OUT.rglob('*'):
    if p.is_file() and p.name!='MANIFEST.sha256':
        text_=p.read_text(encoding='utf-8-sig')
        if ci_root in text_:p.write_text(text_.replace(ci_root,'<CI_MAC_WORKSPACE>'),encoding='utf-8')

def invoke(args):
    p=subprocess.run([str(x) for x in args],cwd=REPO,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    return p.returncode,p.stdout.decode('utf-8')

cmd=[PY,'tools/redact_paths.py',rel]
c1,o1=invoke(cmd)
with (OUT/'commands.md').open('a',encoding='utf-8') as f:
    f.write('\n## First delivery redaction result\n\ncwd: repo\n\n```text\npython tools/redact_paths.py '+rel+'\n'+o1.rstrip()+'\n```\n\nExit: '+str(c1)+'. Second pass and final strict/manifest verification are recorded only in delivery/ASTRA-DONE.md.\n')
assert c1==0,(c1,o1)
c2,o2=invoke(cmd);assert c2==0,(c2,o2)
manifest=OUT/'MANIFEST.sha256'
files=sorted(p for p in OUT.rglob('*') if p.is_file() and p!=manifest)
manifest.write_text(''.join(sha(p)+'  '+p.relative_to(OUT).as_posix()+'\n' for p in files),encoding='utf-8',newline='\n')
strict=[PY,'tools/redact_paths.py','--check','--strict',rel]
cs,os_=invoke(strict)
assert cs==0 and os_.strip()=='clean',(cs,os_)
extensions=collections.Counter();invalid=[];binary=[];path_hits=[]
for p in [*files,manifest]:
    raw=p.read_bytes();extensions[p.suffix or '<no extension>']+=1
    try:text_=raw.decode('utf-8-sig')
    except UnicodeDecodeError:invalid.append(p.name);continue
    if b'\x00' in raw:binary.append(p.name)
    # Check common machine identity forms beyond merely trusting an exit code.
    for pattern in [r'(?i)[A-Z]:[\\/]+Users[\\/]+(?!<)',r'(?i)[A-Z]:[\\/]+soneflow[\w.-]*',r'(?i)<USER_HOME><)[^/\s]+']:
        if re.search(pattern,text_):path_hits.append(p.relative_to(OUT).as_posix())
assert not invalid and not binary and not path_hits,(invalid,binary,path_hits)
manifest_matches=all(sha(OUT/line.split('  ',1)[1])==line[:64] for line in manifest.read_text().splitlines())
assert manifest_matches
assert (OUT/'.gitattributes').read_bytes()==b'* -text\n'
text_='''# Astra acceptance completion

總判定 / Overall: **PASS**
阻擋項 / Blockers: **0**
更正項 / Corrections: **1**, plan/brief statistical-method wording; resolved with the plan's summary fields and unchanged thresholds, plus independent verification.
新停車場項 / New parking-lot items: **0**
環境與非環境無法判斷 / Unknowns: **0 / 0**
Matrix: **34 rows; 30 PASS; E1.9, E2.8, E5.4, E5.5 out of round.**

Tested C2: `7630d0d701446c6da8072a751f61ab2b94890299`
Baseline: `v0.4.0` (`5ea009e`)
CI: `48700122204`, 19/19 success.

Delivery: `'''+str(OUT)+'''`

No tested content, brief or inputs were changed. Initial/final manifest SHA-256 and all 3830 input hashes match, HEAD/index/tracked working tree are unchanged. No commit, push, tag or release was made. No ISO material/data program or prohibited test was executed; no performance or mutation test was rerun. User-only checks and evidence commit are still subsequent gates.

## Finalization commands

Working directory: `'''+str(REPO)+'''`
Interpreter: `'''+str(PY)+'''`

First redaction command (also recorded in commands.md):

```text
python tools/redact_paths.py '''+rel+'\n'+o1.rstrip()+'''
```

Exit: '''+str(c1)+'''

Second redaction command, after appending the first result:

```text
python tools/redact_paths.py '''+rel+'\n'+o2.rstrip()+'''
```

Exit: '''+str(c2)+'''

Manifest generation: `python -B tmp/finalize_delivery.py` (cwd: acceptance workspace; script copied into evidence). SHA-256 is computed from the post-redaction bytes of every delivery file except MANIFEST.sha256 itself. Paths are relative and use `/`. Completed with exit 0.

Required strict check:

```text
python tools/redact_paths.py --check --strict '''+rel+'\n'+os_.rstrip()+'''
```

Exit: '''+str(cs)+'''

Skipped: 0. Redaction warnings: 0. Non-UTF-8 files: 0. Binary/NUL-containing files: 0. Additional identifying-path hits: 0. The tool scans all file extensions, including .gitattributes and MANIFEST.sha256; all files were separately decoded as UTF-8 and checked. The intentional non-identifying system executable path C:\\Windows\\System32\\tar.exe and public toolchain version strings are not user identity. Original-source hashes are not hashes of redacted copies. No inputs are copied into delivery.

Manifest entries: '''+str(len(files))+'''
Manifest verification: all match.
MANIFEST.sha256 SHA-256: `'''+sha(manifest)+'''`
Delivered format counts (including manifest): `'''+json.dumps(dict(extensions),sort_keys=True)+'''`

No delivery files were changed after the final strict check. Root-agent final read-only integrity review follows this receipt.

Finalization retry note: the first finalizer exited 1 after the repository strict check had printed clean. The additional manual scanner found the standard macOS CI workspace root in two generated JSON indexes. Delivery copies were normalized to <CI_MAC_WORKSPACE>; inputs and original source hashes were not changed. Both redaction passes, the manifest and the strict check were then regenerated successfully. This is delivery cleanup, not a product/test failure.
'''
receipt.write_text(text_,encoding='utf-8')
print('FINALIZED',len(files),'files; strict clean; manifest',sha(manifest))
