from verify import *
import difflib
paths,_=run('changed-paths',['git','diff','--name-only','639f7cd','99720bf'])
changed=paths.splitlines()
run('source-diff',['git','diff','639f7cd','99720bf','--','soneflow/src'])
run('v6-diff',['git','diff','639f7cd','99720bf','--','soneflow/src/zwtv/third_octave_levels/avx2.rs','soneflow/src/zwtv/nonlinear_decay/avx2.rs','soneflow/src/zwtv/batch_checked/avx2.rs','soneflow/src/zwtv/simd_common.rs','soneflow/src/zwtv/nonlinear_decay/scalar.rs'])
run('fast-path-call-sites',['git','grep','-n','fast_path_backends()','--','soneflow/src'])
run('dispatch-references',['git','grep','-n','-E','(set_force_scalar\\(|use_neon\\(|neon_available\\()','--','soneflow/src'])
run('explicit-backend-references',['git','grep','-n','-E','(with_backend|fast_path_backends|simd_fast_blocks|record_simd)','--','soneflow/src/zwtv/stream','soneflow/src/zwtv/batch_checked'])
run('cross-comparison-search',['git','grep','-n','-E','(levels_with_backend|loudness_zwtv|ZwtvProcessor|zwtv_reference|third_octave_levels)','--','soneflow/src/zwtv/stream/*tests.rs'],expected=1)
run('neon-constant-state',['git','grep','-n','EXPECTED_NEON','--','soneflow/tests/hash_gate.rs'])
hashes=[];counts=[]
for p in changed:
    old=ROOT/'tmp/base'/p; new=REPO/p
    before=old.read_text(encoding='utf-8') if old.exists() else ''
    after=new.read_text(encoding='utf-8')
    hashes.append(dict(file=p,sha256=hashlib.sha256(new.read_bytes()).hexdigest()))
    stats=lambda t:{'unsafe_blocks':len(re.findall(r'\bunsafe\s*\{',t)), 'safety_comments':t.count('// SAFETY:'),'unsafe_fn':len(re.findall(r'\bunsafe fn\b',t)),'safety_docs':t.count('# Safety'),'undocumented_expect':t.count('expect(\n    clippy::undocumented_unsafe_blocks')+t.count('expect(\n        clippy::undocumented_unsafe_blocks')}
    counts.append(dict(file=p,before=stats(before),after=stats(after)))
(OUT/'source-hashes.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
(OUT/'safety-counts.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
diff=(OUT/'logs/source-diff.txt').read_text(encoding='utf-8')
waivers=[x for x in diff.splitlines() if x.startswith('+') and not x.startswith('+++') and re.search(r'\b(?:allow|expect)\s*\(',x)]
assert not waivers,waivers
def body(t,name):
    m=re.search(r'\bfn '+re.escape(name)+r'\b',t);assert m,name
    i=t.index('{',m.start());d=1;j=i+1
    while d:
        if t[j]=='{':d+=1
        if t[j]=='}':d-=1
        j+=1
    return t[i:j]
old=(ROOT/'tmp/base/soneflow/src/zwtv/third_octave_levels/avx2.rs').read_text(encoding='utf-8')
new=(REPO/'soneflow/src/zwtv/simd_common.rs').read_text(encoding='utf-8')
equal=body(old,'merge_fault')==body(new,'merge_fault')
assert equal
methodsets=[]
for stage,types in [('third_octave_levels',['TolGroupState']),('nonlinear_decay',['NlConsts','NlGroupState'])]:
    a=(REPO/f'soneflow/src/zwtv/{stage}/avx2.rs').read_text(encoding='utf-8');n=(REPO/f'soneflow/src/zwtv/{stage}/neon.rs').read_text(encoding='utf-8')
    for typ in types:
        def methods(t):
            start=t.index('impl '+typ+' {');end=t.index('\n}',start)+2
            return sorted(re.findall(r'\bfn (\w+)',t[start:end]))
        methodsets.append(dict(type=typ,avx2=methods(a),neon=methods(n),equal=methods(a)==methods(n)))
assert all(x['equal'] for x in methodsets)
totals={side:{key:sum(x[side][key] for x in counts) for key in counts[0][side]} for side in ['before','after']}
summary={'merge_fault_body_identical':equal,'new_waivers':waivers,'method_sets':methodsets,'safety_totals':totals}
(OUT/'static-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
# Only the test's call and assertion lines are indexed here; the reviewer reads
# referenced full source regions separately. No restricted data paths are opened.
index=[]
for p in ['batch_checked/env_tests.rs','batch_checked/tests.rs','stream/env_tests.rs','stream/sharpness_tests.rs','stream/tests.rs']:
    t=(REPO/'soneflow/src/zwtv'/p).read_text(encoding='utf-8'); lines=t.splitlines()
    fns=list(re.finditer(r'^fn (\w+)\(',t,re.M))
    for i,m in enumerate(fns):
        stop=fns[i+1].start() if i+1<len(fns) else len(t); segment=t[m.start():stop]
        if 'fast_path_backends()' not in segment:continue
        lineno=t[:m.start()].count('\n')+1
        index.append(f'## {p}:{lineno} {m[1]}\n')
        for j,line in enumerate(segment.splitlines()):
            if re.search(r'assert|with_backend|fast_path_backends|\.new\(|::new\(|twin|run_|FpEnv|TolKernel',line):index.append(f'{lineno+j}: {line}')
(OUT/'test-review-index.txt').write_text('\n'.join(index),encoding='utf-8')
