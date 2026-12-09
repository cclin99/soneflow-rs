import collections,json,pathlib,re,sys
R=pathlib.Path('<WORK_DIR>');O=R/'repo/docs/verification/2026-12-09-wp4b-step-e-16425cc';L=O/'logs'
def read(n):return (L/(n+'.log')).read_text(encoding='utf-8')
def inventory(text):
    current=None;items=[]
    for line in text.splitlines():
        m=re.search(r'Running (?:unittests )?([^ ]+\.rs) \(',line)
        if m:current=m.group(1).replace('\\','/')
        if line.endswith(': test'):
            assert current
            items.append(current+'::'+line[:-6])
    return set(items)
rows=[]
for group in ['lib','lib-internals','hash','integration','internals','py','py-ignored']:
    b=inventory(read('base-list-'+group));n=inventory(read('candidate-list-'+group));assert b
    row={'group':group,'baseline_count':len(b),'candidate_count':len(n),'removed':sorted(b-n),'added':sorted(n-b)}
    rows.append(row);assert not row['removed']
    (O/('test-list-'+group+'.json')).write_text(json.dumps({'baseline':sorted(b),'candidate':sorted(n)},indent=2),encoding='utf-8')
(O/'test-list-comparison.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
lines=['# V7 Test inventory comparison','', '| Group | Baseline | Candidate | Removed | Added |','|---|---:|---:|---:|---:|']
lines += ['| '+r['group']+' | '+str(r['baseline_count'])+' | '+str(r['candidate_count'])+' | '+str(len(r['removed']))+' | '+str(len(r['added']))+' |' for r in rows]
lines+=['','Counts include ignored tests where listed. Each identity includes the test target/source plus the libtest name. The Linux-aarch64-only new assertion test is not compiled on this Windows x86_64 host.']
(O/'test-list-comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
def diagnostics(name):
    result=[]
    for l in read(name).splitlines():
        try:d=json.loads(l)
        except ValueError:continue
        if d.get('reason')!='compiler-message' or d['message']['level'] not in ('error','warning'):continue
        m=d['message'];data={'target':d['target']['name'],'kind':d['target']['kind'],'message':m}
        raw=json.dumps(data,sort_keys=True)
        for snap in ('repo','tmp/base'):
            for p in [str(R/snap),str(R/snap).replace('\\','/')]:raw=raw.replace(json.dumps(p)[1:-1],'<SNAPSHOT>')
        result.append(json.loads(raw))
    return sorted(result,key=lambda d:json.dumps(d,sort_keys=True))
diagrows=[]
for f in ['default','internals']:
    b=diagnostics('base-riscv-'+f);n=diagnostics('candidate-riscv-'+f)
    (O/('riscv-diagnostics-'+f+'.json')).write_text(json.dumps({'baseline':b,'candidate':n},indent=2),encoding='utf-8')
    row={'feature':f,'baseline_count':len(b),'candidate_count':len(n),'complete_diagnostics_equal':b==n,'categories':dict(collections.Counter(x['target']+': '+x['message']['message'] for x in b))}
    diagrows.append(row);assert b and b==n
(O/'riscv-comparison.json').write_text(json.dumps(diagrows,indent=2),encoding='utf-8')
lines=['# V7 riscv64 diagnostic comparison','','All four all-targets commands exit 101 as preregistered. Both snapshots pass --lib in both feature configurations. Complete compiler error/warning objects (including child diagnostics, spans, source text, line numbers and rendered messages) are compared after replacing only the snapshot root path.']
for d in diagrows:lines+=['',f"- {d['feature']}: baseline {d['baseline_count']}, candidate {d['candidate_count']}, full equality {d['complete_diagnostics_equal']}."]+[f'  - {k}: {v}' for k,v in d['categories'].items()]
(O/'riscv-comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
def asserted(n):return [l for l in read(n).splitlines() if l.startswith(('hash gate: asserted','sharpness hash gate: asserted'))]
b=asserted('base-hash');n=asserted('hash');assert len(b)==2 and b==n
(O/'x86-hash-comparison.json').write_text(json.dumps({'baseline':b,'candidate':n,'equal':True},indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2));print(json.dumps(diagrows,indent=2));print('x86 asserted lines identical')
