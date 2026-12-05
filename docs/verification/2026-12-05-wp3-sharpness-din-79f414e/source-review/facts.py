import os
from runner import *
import re,ast,math,struct,collections
S=OUT/'source-review'
def blob(rev,path):return subprocess.check_output(['git','show',f'{rev}:{path}'],cwd=REPO).decode('utf-8')
# Frozen Rust sharpness values were added at ec8fe09 and remained unchanged.
frozen=blob('ec8fe09','soneflow/tests/hash_gate.rs');current=blob('79f414e','soneflow/tests/hash_gate.rs')
assert frozen==current
rows=[]
for platform,arch,job,backend in [('linux','x86_64','test (ubuntu-latest)','scalar'),('linux','x86_64','test (ubuntu-latest)','avx2'),('linux','aarch64','test (ubuntu-24.04-arm)','scalar')]:
    pat=rf'#\[cfg\(all\(target_os = "{platform}", target_arch = "{arch}"\)\)\]\s*const EXPECTED_SHARPNESS_{backend.upper()}:.*?=\s*\(([^)]+)\);'
    values=re.findall('0x[0-9a-f]+',re.search(pat,frozen,re.S).group(1))
    lines=(ROOT/'inputs/ci/run-47344417192-8bef3c7.log').read_text(encoding='utf-8-sig').splitlines()
    matches=[(i,l) for i,l in enumerate(lines,1) if l.startswith(job+'\t') and f'sharpness {backend}:' in l]
    assert matches and all(re.findall('0x[0-9a-f]+',l)==values for i,l in matches)
    rows.append(dict(language='Rust',platform=f'{platform}/{arch}/{backend}',values=values,source='ec8fe09:soneflow/tests/hash_gate.rs',input='run-47344417192-8bef3c7.log',line=matches[0][0],matches=True))
py=blob('7ce87d5','soneflow-py/tests/test_sharpness.py');assert py==blob('79f414e','soneflow-py/tests/test_sharpness.py')
node=next(n for n in ast.parse(py).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='S_HASHES' for t in n.targets));table=ast.literal_eval(node.value)
lines=(ROOT/'inputs/ci/run-47368528170-e99dc84.log').read_text(encoding='utf-8-sig').splitlines()
for arch,job in [('x86_64','test (ubuntu-latest)'),('aarch64','test (ubuntu-24.04-arm)')]:
    values=[f'0x{x:016x}' for x in table[('linux',arch)]];matches=[(i,l) for i,l in enumerate(lines,1) if l.startswith(job+'\t') and 'py-contract sharpness:' in l];assert matches
    assert all(re.findall('0x[0-9a-f]+',l)==values for i,l in matches)
    rows.append(dict(language='Python',platform=f'linux/{arch}',values=values,source='7ce87d5:soneflow-py/tests/test_sharpness.py',input='run-47368528170-e99dc84.log',line=matches[0][0],matches=True))
(S/'frozen-provenance.json').write_text(json.dumps(rows,indent=2))
# Independent table facts from committed bits and the public Bark expression.
table=blob('79f414e','soneflow/src/tables_sharpness.rs');w=[struct.unpack('<d',struct.pack('<Q',int(s,16)))[0] for s in re.findall(r'from_bits\(0x([0-9a-f]+)\)',table)]
z=[.1+(24.-.1)*i/239. for i in range(240)];assert len(w)==240
facts=dict(count=240,above_15_8=sum(v>15.8 for v in z),max_weight=max(w),sum_weight=sum(w),first_above=next(i for i,v in enumerate(z) if v>15.8),linear_bit_mismatches=sum(struct.pack('<d',w[i])!=struct.pack('<d',((.11*.1)*1.)*z[i]) for i in range(158)),max_exp_relative_difference=max(abs(a-((.11*.1)*(.15*math.exp(.42*(b-15.8))+.85))*b)/a for a,b in zip(w[158:],z[158:])))
(S/'weight-facts.json').write_text(json.dumps(facts,indent=2));print(json.dumps(facts))
# README sections and released changelog remain byte-identical git blobs.
checks={}
for path in ['README.md','README.zh-TW.md']:
    old,new=[blob(r,path) for r in ['9c0a43b','79f414e']]
    headers=['Measured results (0.3.0)','Agreement with MoSQITo 1.2.1'] if path=='README.md' else []
    for h in headers:
        def section(t):return re.search(r'^#{2,3} '+re.escape(h)+r'\n.*?(?=^#{2,3} |\Z)',t,re.S|re.M).group(0)
        checks[path+' '+h]=section(old)==section(new)
old,new=[blob(r,'CHANGELOG.md') for r in ['9c0a43b','79f414e']]
# Everything from the next version header following Unreleased is unchanged.
old_tail=re.split(r'^## ',old,flags=re.M)[2:];new_tail=re.split(r'^## ',new,flags=re.M)[2:];checks['CHANGELOG released sections unchanged']=old_tail==new_tail
(S/'document-preservation.json').write_text(json.dumps(checks,indent=2));print(checks)
# Evidence of original test preservation: unchanged files plus full-line subsequences in changed integration files.
checks={}
for path in ['soneflow/tests/hash_gate.rs','soneflow/tests/py_contract_dump.rs','soneflow/tests/stream_alloc.rs','soneflow/tests/stream_no_rayon.rs','soneflow/src/zwtv/stream/test_stream_hooks.rs']:
    a,b=[blob(r,path).splitlines() for r in ['9c0a43b','79f414e']]
    a=[l for l in a if not l.startswith('use ')];b=[l for l in b if not l.startswith('use ')];it=iter(b);checks[path]=all(any(l==n for n in it) for l in a)
assert all(checks.values());(S/'old-test-lines-subsequence.json').write_text(json.dumps(checks,indent=2));print('frozen provenance and assertion preservation passed')

