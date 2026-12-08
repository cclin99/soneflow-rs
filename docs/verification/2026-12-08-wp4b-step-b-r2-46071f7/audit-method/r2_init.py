from pathlib import Path
import subprocess,json,os,time,hashlib
ROOT=Path(r'<WORK_DIR>'); REPO=ROOT/'repo'; OUT=REPO/'docs/verification/2026-12-08-wp4b-step-b-r2-46071f7'; TMP=ROOT/'tmp'
OUT.mkdir(exist_ok=False); (OUT/'logs').mkdir()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs={p.name:digest(p) for p in (ROOT/'inputs').glob('*.md')}
old=REPO/'docs/verification/2026-12-08-wp4b-step-b-ba5c85c'
preserved={str(p.relative_to(ROOT)):digest(p) for p in old.rglob('*') if p.is_file()}; preserved['delivery/ASTRA-DONE.md']=digest(ROOT/'delivery/ASTRA-DONE.md')
(OUT/'initial-hashes.json').write_text(json.dumps({'inputs':inputs,'preserved_r1':preserved},indent=2),encoding='utf-8')
(OUT/'environment-note.txt').write_text('Initial default-sandbox attempt to write tmp/r2_init.py was denied (PowerShell command exit 1); Python could not open the nonexistent script (Errno 2). Identical initialization retried with authorized escalation. No input or R1 file modified.\n',encoding='utf-8')
