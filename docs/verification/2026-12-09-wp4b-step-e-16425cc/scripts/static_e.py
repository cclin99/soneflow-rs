import ast,collections,hashlib,json,pathlib,re,subprocess,sys
R=pathlib.Path('<WORK_DIR>'); P=R/'repo'; O=P/'docs/verification/2026-12-09-wp4b-step-e-16425cc'
def read(p):return (P/p).read_text(encoding='utf-8')
def git(*args):return subprocess.check_output(['git',*args],cwd=P,text=True,encoding='utf-8')
def old(p):return git('show','b71c7cc:'+p)
def dictval(text,name):
    for n in ast.parse(text).body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):return ast.literal_eval(n.value)
def constants(text):
    return [(n,tuple(int(x.replace('_',''),16) if x.startswith('0x') else int(x) for x in re.findall(r'0x[0-9a-fA-F_]+|\b0\b',v))) for n,v in re.findall(r'const (\w+): \([^;=]+\)\s*=\s*\(([^;]+)\);',text)]
h=read('soneflow/tests/hash_gate.rs'); py=read('soneflow/tests/py_contract_dump.rs')
src=(R/'inputs/ci-excerpts-48286704905.md').read_text(encoding='utf-8')
table=[]
for name,label in [('EXPECTED_NEON','neon:'),('EXPECTED_NEON_MOSQITO_TAIL','neon mosqito_tail:'),('EXPECTED_SHARPNESS_NEON','sharpness neon:')]:
    got=dict(constants(h))[name] # last is unfrozen, select first instead
    got=next(v for n,v in constants(h) if n==name)
    lines=[l for l in src.splitlines() if l.startswith(label)]
    values=[tuple(int(x,16) for x in re.findall(r'0x[0-9a-f]+',l)) for l in lines]
    assert len(values)==2 and all(v==got for v in values)
    table.append({'item':name,'value':[hex(x) for x in got],'source':label,'source_occurrences':len(values),'debug_equals_release_cov':True,'result':'PASS'})
for f,n,label in [('test_smoke.py','N_HASHES','N'),('test_sharpness.py','S_HASHES','S')]:
    path='soneflow-py/tests/'+f; current=dictval(read(path),n); baseline=dictval(old(path),n)
    assert all(current[k]==v for k,v in baseline.items() if k!=('linux','aarch64'))
    new=current['linux','aarch64']; prev=baseline['linux','aarch64']
    c=dict(constants(py));assert c['NEON_'+label]==new and c['SCALAR_'+label]==prev
    if label=='N':want=tuple(int(re.search(r'^'+re.escape(prefix)+r'.*?n=(0x[0-9a-f]+)',src,re.M).group(1),16) for prefix in ('py-contract:','py-contract mosqito_tail:'))
    else:want=tuple(int(x,16) for x in re.findall(r'0x[0-9a-f]+',re.search(r'^py-contract sharpness:.*',src,re.M).group(0)))
    assert new==want
    table.append({'item':n+"[(linux,aarch64)] and NEON_"+label,'value':[hex(x) for x in new],'old_scalar':[hex(x) for x in prev],'scalar_retained_in':'SCALAR_'+label,'source':'CI py-contract dump; Python assertion failure excerpt','result':'PASS'})
assert [(n,v) for n,v in constants(h) if 'NEON' not in n]==[(n,v) for n,v in constants(old('soneflow/tests/hash_gate.rs')) if 'NEON' not in n]
added=[l[1:] for l in git('diff','--unified=0','b71c7cc','16425cc').splitlines() if l.startswith('+') and not l.startswith('+++')]
for pat in [r'#\!?\[\s*(?:allow|expect)\s*\(',r'\bunsafe\b']:assert not any(re.search(pat,l) for l in added)
(O/'frozen-values.json').write_text(json.dumps(table,indent=2),encoding='utf-8')
lines=['# V2 Frozen-value comparison','', '| Item | Source | Value | Result |','|---|---|---|---|']
for t in table:lines.append('| '+t['item']+' | '+t['source']+' | '+', '.join(t['value'])+' | PASS |')
lines+=['','Both debug and release + llvm-cov excerpt occurrences match all three Rust NEON tuples. These are supplied CI excerpts, not newly fetched CI logs. All non-NEON Rust tuples and all non-Linux-aarch64 Python keys are unchanged. Tuple order: Rust (n, spec, time), sharpness (st, tv, tv_tail), Python N (zero, mosqito_tail). New NEON literals are independent of AVX2 constants.','', 'Old scalar Python tuples are preserved as SCALAR_N and SCALAR_S inside the Linux-aarch64 test:']
for t in table:
    if 'old_scalar' in t:lines.append('- '+t['scalar_retained_in']+': '+', '.join(t['old_scalar']))
(O/'frozen-values.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
sys.path.insert(0,str(P/'tools'));import contract_tests as c
refs=c.references(read('docs/BEHAVIOUR-CONTRACTS.md'));assert refs==c.references(read('docs/BEHAVIOUR-CONTRACTS.zh-TW.md'))
pyrefs=sorted((p,n) for p,n in refs if p.endswith('.py'))
aud=[]
allowed={'test_smoke.py','test_stream.py','test_quality_v1.py','test_sharpness.py'}
for p in sorted(set(p for p,n in pyrefs)):
    assert pathlib.PurePosixPath(p).name in allowed
    text=read(p);tree=ast.parse(text);defs=collections.Counter(n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)))
    assert not re.search(r'(?:pytest\.)?(?:skip|skipif|xfail)\s*\(',text)
    for pp,n in pyrefs:
        if pp==p:
            assert defs[n]==1
            d=next(x for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name==n)
            aud.append({'reference':p+'::'+n,'line':d.lineno,'unique_in_file':True,'skip_xfail_absent':True,'collection':'py / pytest-junit (four runners)','status':'STATIC ONLY; CI pending'})
(O/'python-reference-audit.json').write_text(json.dumps(aud,indent=2),encoding='utf-8')
rustrefs=sorted((p,n) for p,n in refs if p.endswith('.rs'));dups=[]
for p,n in rustrefs:
    found=git('grep','-nE',r'fn\s+'+n+r'\s*\(','--','soneflow/src','soneflow/tests','soneflow-ffi/src','soneflow-ffi/tests').splitlines()
    if len(found)!=1:dups.append({'reference':p+'::'+n,'definitions':found})
    assert found and all(l.split(':')[0]==p for l in found)
(O/'duplicate-reference-audit.json').write_text(json.dumps(dups,indent=2),encoding='utf-8')
paths=git('diff','--name-only','b71c7cc','16425cc').splitlines()
(O/'source-hashes.json').write_text(json.dumps({p:{'working_file_sha256':hashlib.sha256((P/p).read_bytes()).hexdigest(),'git_blob':git('rev-parse','16425cc:'+p).strip()} for p in paths},indent=2),encoding='utf-8')
print('V2 frozen comparisons PASS; invariant constants PASS; added allow/expect/unsafe=0')
print('references',len(refs),'Python',len(pyrefs),'Rust',len(rustrefs),'duplicate-name references',len(dups));print(json.dumps(dups,indent=2))
