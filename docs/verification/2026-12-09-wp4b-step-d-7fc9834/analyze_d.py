import collections, hashlib, json, pathlib, re, sys
from verify_d import ROOT, REPO, OUT

def read(name): return (OUT/'logs'/f'{name}.txt').read_text(encoding='utf-8')
def write(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
records=[json.loads(l) for l in (OUT/'commands.jsonl').read_text(encoding='utf-8').splitlines()]
byid={r['id']:r for r in records}
required=set()
for snap in ['d1','dpre']:
    for f in ['default','internals']:
        required.add(f'v1-{snap}-lib-{f}')
        for scope in ['all-targets','lib']:required.add(f'v1-{snap}-arm-clippy-{scope}-{f}')
for f in ['default','internals']:
    for scope in ['all-targets','lib']:required.add(f'v2-clippy-{scope}-{f}')
    for kind in ['doc','lib','doctest','ci']:required.add(f'v2-{kind}-{f}')
    for snap in ['base','final']:
        for kind in ['lib','ci']:required.add(f'v2-list-{snap}-{kind}-{f}')
for kind in ['fmt','cli','hash','parity','stream-parity','api','ffi','module-graph','arch','fnmetrics','ci-lists','tools-unittest','doc-pairs','redact-before','references']:required.add('v2-'+kind)
for target in ['aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
    for f in ['default','internals']:
        for scope in ['all-targets','lib']:required.add(f'v3-{target}-clippy-{scope}-{f}')
for target in ['native','aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
    for f in ['default','internals']:required.add(f'v3-msrv-{target}-{f}')
for target in ['native','aarch64-unknown-linux-gnu']:required.add(f'v3-msrv-ffi-{target}')
required.add('v3-ffi-cross')
for snap in ['base','final']:
    for f in ['default','internals']:
        for kind in ['all','lib','json']:required.add(f'v3-{snap}-riscv-{kind}-{f}')
required.update(['v7-mutation-diff','v7-mutation-test'])
missing=sorted(k for k in required if k not in byid and k+'-retry' not in byid)
write('matrix-coverage.json',{'required_count':len(required),'required_ids':sorted(required),'missing':missing,'coverage_complete':not missing,'note':'Initial all-docs redaction failure is resolved only by delivery-redact-strict and delivery-docs-strict after evidence creation.'})
if sys.argv[1:] not in [['lists-only'],['compare-only']]: assert not missing,missing
def latest(key):
    matches=[r for r in records if re.sub(r'-retry\d*$','',r['id'])==key]
    return read(matches[-1]['id'])

testcomparisons=[]
for group in ['lib-default','lib-internals','ci-default','ci-internals']:
    def collect(snapshot):
        binary='lib'; result=[]
        for line in latest(f'v2-list-{snapshot}-{group}').splitlines():
            m=re.search(r'Running (?:unittests (\S+)|tests[/\\](\S+)\.rs)',line)
            if m: binary=m.group(2) or 'lib'
            m=re.fullmatch(r'(.+): (test|benchmark)',line)
            if m: result.append((binary,m.group(1),m.group(2)))
        assert result, group
        return sorted(set(result))
    b,f=collect('base'),collect('final')
    testcomparisons.append({'group':group,'baseline_count':len(b),'candidate_count':len(f),'removed':sorted(set(b)-set(f)),'added':sorted(set(f)-set(b)),'baseline':b,'candidate':f,'equal':b==f})
write('v2-test-list-comparison.json',testcomparisons)
if sys.argv[1:]==['lists-only']:
    print(json.dumps([{k:v for k,v in x.items() if k not in ['baseline','candidate']} for x in testcomparisons],indent=2))
    raise SystemExit(0)

def normalize_span(s):
    return {k:s.get(k) for k in ['file_name','line_start','line_end','column_start','column_end','is_primary','label']}
def diagnostic(d):
    return {'code': d['code']['code'] if d.get('code') else None,'level':d['level'],'message':d['message'],'spans':[normalize_span(s) for s in d.get('spans',[])],'children':[diagnostic(c) for c in d.get('children',[])]}
diags=[]
for feat in ['default','internals']:
    snapshots={}
    for snap in ['base','final']:
        items=[]
        for line in latest(f'v3-{snap}-riscv-json-{feat}').splitlines():
            if not line.startswith('{'): continue
            v=json.loads(line)
            if v.get('reason')=='compiler-message':
                items.append({'target':v['target']['name'],'kind':v['target']['kind'],'diagnostic':diagnostic(v['message'])})
        assert items, (snap,feat)
        snapshots[snap]=sorted(items,key=lambda x:json.dumps(x,sort_keys=True))
    b={json.dumps(d,sort_keys=True) for d in snapshots['base']};f={json.dumps(d,sort_keys=True) for d in snapshots['final']}
    diags.append({'features':feat,'equal':b==f,'baseline_occurrences':len(snapshots['base']),'candidate_occurrences':len(snapshots['final']),'baseline_unique':len(b),'candidate_unique':len(f),'removed':[json.loads(x) for x in sorted(b-f)],'added':[json.loads(x) for x in sorted(f-b)],'baseline':snapshots['base'],'candidate':snapshots['final']})
write('v3-riscv-diagnostics-comparison.json',diags)

expected_hash=['hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]','sharpness hash gate: asserted ["scalar", "avx2"]']
hash_lines=[l.strip() for l in latest('v2-hash').splitlines() if 'hash gate: asserted' in l]
c=(ROOT/'inputs/IMPLEMENTATION-REPORT-C.md').read_text(encoding='utf-8')
expected=[]
for line in c.splitlines():
    if re.match(r'\| (batch n|batch n_specific|stream n) (bursts|onset) \| max abs',line):
        cols=line.replace('**','').split('|'); expected.append(cols[1].strip()+': '+cols[2].strip())
parity=[l.strip() for l in latest('v2-parity').splitlines() if re.match(r'(batch n|batch n_specific|stream n) (bursts|onset): max abs',l)]
b2=(ROOT/'inputs/IMPLEMENTATION-REPORT-B2.md').read_text(encoding='utf-8')
stream_expected=[l for l in b2.splitlines() if l.startswith('stream n_specific ') and ': max abs ' in l]
stream_actual=[l for l in latest('v2-stream-parity').splitlines() if l.startswith('stream n_specific ') and ': max abs ' in l]
assert len(expected)==6 and len(stream_expected)==2
write('v2-numeric-comparison.json',{'hash':{'expected':expected_hash,'actual':hash_lines,'equal':sorted(expected_hash)==sorted(hash_lines)},'e1_3':{'source':'inputs/IMPLEMENTATION-REPORT-C.md:547-552','expected':expected,'actual':parity,'equal':sorted(expected)==sorted(parity)},'stream_specific':{'source':'inputs/IMPLEMENTATION-REPORT-B2.md:79-80','expected':stream_expected,'actual':stream_actual,'equal':stream_expected==stream_actual}})

if sys.argv[1:]==['compare-only']:
    print(json.dumps([{k:v for k,v in x.items() if k not in ['baseline','candidate']} for x in diags],indent=2))
    raise SystemExit(0 if all(x['equal'] for x in diags) else 1)

mut=latest('v7-mutation-test')
failed=sorted(set(re.findall(r'^test (.+) \.\.\. FAILED$',mut,re.M)))
write('v7-mutation-results.json',{'exit_code':byid['v7-mutation-test']['exit_code'],'failures':failed,'failure_count':len(failed),'test_summaries':re.findall(r'^test result:.*$',mut,re.M),'expected_suffixes':['order1_batch_tol_dispatch_counters_and_precedence','order2_batch_tol_fast_blocks_cold_replay_and_mxcsr_restore','env_tests::worker_environment_decides_each_batch_unit','env_tests::flushing_worker_takes_every_batch_fast_path_bit_exactly']})
(OUT/'v7-mutation.diff').write_text(read('v7-mutation-diff'),encoding='utf-8')

summaries=[]
for r in records:
    txt=(OUT/r['log']).read_text(encoding='utf-8')
    summaries.append({'id':r['id'],'exit':r['exit_code'],'expected':r['expected_exit'],'summary':re.findall(r'^(?:test result:.*|test .* \.\.\. ignored.*|Ran \d+ tests.*|OK(?: \(.*\))?|.*SKIPPED.*|warning:.*|.*skipped.*)$',txt,re.M)})
write('command-results-summary.json',summaries)
print(json.dumps({'test_lists':[{k:v for k,v in x.items() if k not in ['baseline','candidate']} for x in testcomparisons],'riscv':[{k:v for k,v in x.items() if k not in ['baseline','candidate']} for x in diags],'failed_mutation':failed},indent=2))
