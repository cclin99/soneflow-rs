from pathlib import Path
import re, json, hashlib
w = Path(__file__).resolve().parent
lines = (w/'arm-disassembly.txt').read_text(encoding='utf-8-sig').splitlines()
names = ['push_impl', 'flush_impl', 'push_with_quality', 'flush_with_quality']
exact = ['<<soneflow::zwtv::stream::ZwtvStream>::push>:', '<<soneflow::zwtv::stream::ZwtvStream>::flush>:']
out=[]
for i,line in enumerate(lines):
    if re.match(r'^0+ <',line) and (any(n in line for n in names) or any(n in line for n in exact)):
        j=i+1
        while j<len(lines) and not lines[j].startswith('Disassembly of section'): j+=1
        out.append(f'ORIGINAL DISASSEMBLY LINES {i+1}-{j}\n'+'\n'.join(lines[i:j]))
(w/'evidence/f3-disassembly-excerpts.txt').write_text('\n\n'.join(out),encoding='utf-8')
ranges=[(15702,15763),(16810,16833),(39834,39892)]
(w/'evidence/f2-batch-excerpts.txt').write_text('\n\n'.join(f'ORIGINAL DISASSEMBLY LINES {a}-{b}\n'+'\n'.join(lines[a-1:b]) for a,b in ranges),encoding='utf-8')
records=[]
for crate in ['soneflow','soneflow-ffi','soneflow-py','soneflow-internals']:
    a=(w/f'base-{crate}.expanded.rs').read_bytes(); b=(w/f'tested-{crate}.expanded.rs').read_bytes()
    records.append(dict(crate=crate,baseline_sha256=hashlib.sha256(a).hexdigest(),tested_sha256=hashlib.sha256(b).hexdigest(),bytes=len(a),byte_equal=a==b))
assert all(r['byte_equal'] for r in records)
(w/'evidence/x3-comparison.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))
