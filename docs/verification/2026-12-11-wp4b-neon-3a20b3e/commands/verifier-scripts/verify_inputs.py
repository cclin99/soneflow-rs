import hashlib,json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'inputs/INPUTS-MANIFEST.sha256'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
brief=sha(root/'ASTRA-BRIEF-G2.md')
mh=sha(p)
assert brief.startswith('8584c173'),brief
assert mh.startswith('289ad510'),mh
lines=p.read_text(encoding='utf-8-sig').splitlines()
assert len(lines)==2347,len(lines)
rows=[]
seen=set()
for line in lines:
    m=re.fullmatch(r'([0-9a-f]{64}) \*(.+)',line)
    assert m,line
    rel=m[2]
    target=(p.parent/rel).resolve()
    assert target.is_relative_to(p.parent.resolve()),rel
    assert rel not in seen,rel
    seen.add(rel)
    actual=sha(target)
    rows.append({'path':rel,'expected':m[1],'actual':actual,'match':actual==m[1]})
bad=[r for r in rows if not r['match']]
out={'brief_sha256':brief,'manifest_sha256':mh,'file_count':len(rows),'mismatches':len(bad),'results':rows}
(root/'tmp/input-verification.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='results'}))
if bad: print(json.dumps(bad));sys.exit(1)
