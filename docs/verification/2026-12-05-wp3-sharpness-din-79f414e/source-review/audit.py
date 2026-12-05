import os
from runner import *
import re,ast,statistics,math,collections
S=OUT/'source-review';S.mkdir(exist_ok=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=REPO).decode('utf-8')
def save(n,x):(S/n).write_text(json.dumps(x,indent=2,ensure_ascii=False) if not isinstance(x,str) else x,encoding='utf-8')
paths=['soneflow/src/zwtv/third_octave_levels','soneflow/src/zwtv/nonlinear_decay','soneflow/src/zwst','soneflow/src/zwtv/temporal_weighting.rs','Cargo.lock','.github/workflows/bench-ab.yml','docs/verification']
for i,p in enumerate(paths):run(f'protected-{i}',['git','diff','--exit-code','9c0a43b','79f414e','--',p])
for name,ps in [('scope',['.']),('product',['soneflow/src','soneflow-ffi/src','soneflow-py/src']),('api',['soneflow/public-api.txt','soneflow-ffi/include/soneflow.h']),('tests',['soneflow/tests/hash_gate.rs','soneflow/tests/stream_alloc.rs','soneflow/tests/stream_no_rayon.rs','soneflow/tests/py_contract_dump.rs','soneflow/src/zwtv/stream/test_stream_hooks.rs','soneflow-py/tests/test_smoke.py']),('docs',['README.md','README.zh-TW.md','soneflow/README.md','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','docs/ROADMAP.md','docs/ROADMAP.zh-TW.md','CHANGELOG.md']),('rules',['tools/arch_rules.toml']),('boundary',['tools/test_compare_sharpness_mosqito.py'])]:
    if name=='scope': args=['git','diff','--stat','9c0a43b','79f414e','--','.']
    elif name=='boundary': args=['git','diff','c73f023','82ac0a7','--']+ps
    else:args=['git','diff','9c0a43b','79f414e','--']+ps
    run('diff-'+name,args)
# Check every baseline tracked test file has identical text or additive changes only.
files=git('ls-tree','-r','--name-only','9c0a43b','--','soneflow/src','soneflow/tests','soneflow-ffi/tests','soneflow-py/tests','tools').splitlines()
forbidden=('annexb','golden_','stream_golden','test_parity_mosqito','gen_golden','golden_manifest','setup_env')
changed=[];unchanged=[];excluded=[]
for f in files:
    if any(x in f for x in forbidden):excluded.append(f);continue
    if not ('test' in f or f.startswith('soneflow/src/')):continue
    d=git('diff','--unified=3','9c0a43b','79f414e','--',f)
    if not d:unchanged.append(f)
    else:changed.append({'file':f,'removed':[l[1:] for l in d.splitlines() if l.startswith('-') and not l.startswith('---')],'added_lines':sum(l.startswith('+') and not l.startswith('+++') for l in d.splitlines())})
save('baseline-test-content-audit.json',dict(unchanged=unchanged,changed=changed,excluded_user_only=excluded))
# CI evidence selected lines only; no prohibited test bodies/materials are copied.
patterns=[r'hash gate:',r'sharpness (scalar|avx2):',r'py-contract',r'sharpness T5:',r'stream sharpness T6:',r'PASS native C ABI sharpness:',r'sharpness ok:',r'test .*sharpness.* \.\.\. ok',r'test (batch_matches_rust_bitwise_on_synthetic_signals|batch_errors_match_rust_codes_without_output_writes|stream_matches_rust_on_signed_synthetic_chunks|stream_matches_batch_tv_bitwise|stream_push_errors_are_atomic|stream_flush_errors_are_atomic) \.\.\. ok',r'test (push_and_flush_do_not_allocate|stream_does_not_initialize_rayon_pool).*ok',r'test_sharpness.py::.*PASSED',r'test_smoke.py::.*bitwise.*PASSED',r'=+ .*passed',r'matched \d+/\d+',r'Ran \d+ tests',r'CRAP|crap.*[0-9]',r'\bPASS\b',r'cargo semver-checks',r'cargo fmt --check|cargo clippy|cargo doc',r'Process completed with exit code',r'head.*conclusion']
for f in (ROOT/'inputs/ci').glob('*.log'):
    lines=f.read_text(encoding='utf-8-sig').splitlines()
    selected=[{'line':i,'text':l} for i,l in enumerate(lines,1) if any(re.search(p,l) for p in patterns) and not any(x in l for x in ['annexb','golden_','stream_golden','test_parity_mosqito'])]
    save(f.stem+'-excerpts.json',selected)
# Scope assertions with git blob text (avoids autocrlf differences).
num=git('diff','--numstat','9c0a43b','79f414e','--','soneflow/public-api.txt','soneflow-ffi/include/soneflow.h')
save('api-line-counts.txt',num)
# Newly added unsafe/allow locations by unified diff line tracking.
d=git('diff','--unified=0','9c0a43b','79f414e','--','soneflow/src','soneflow-ffi/src','soneflow-py/src'); rows=[];file='';ln=0
for l in d.splitlines():
    if l.startswith('+++ b/'):file=l[6:]
    elif l.startswith('@@'):ln=int(re.search(r'\+(\d+)',l).group(1))-1
    elif l.startswith('+'):
        ln+=1
        if re.search(r'#\[(allow|expect)\(|\bunsafe\b',l):rows.append(dict(file=file,line=ln,text=l[1:]))
    elif not l.startswith('-'):ln+=1
save('added-unsafe-allow.json',rows)
run('references',['git','grep','-n',r'§7\|§8\|§9','--','docs',':!docs/verification','README.md','README.zh-TW.md'])
print('AUDIT INITIAL COMPLETE')
