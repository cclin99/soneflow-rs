from auditlib import *
import re,types,difflib,tomllib,yaml
C2='7630d0d'; B='6791b5d'; P='7db3717'
results={}
def g(label,*args):
    c,t=git(label,*args)
    assert c==0,(label,c)
    return t
def blob(rev,p):
    cmd=['git','show',rev+':'+p];raw=subprocess.check_output(cmd,cwd=REPO)
    with (ROOT/'tmp/command-ledger.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':'read-blob-'+rev+'-'+p,'cwd':str(REPO),'argv':cmd,'exit_code':0,'tail':['Read git blob; SHA256='+hashlib.sha256(raw).hexdigest()]})+'\n')
    return raw.decode('utf-8')
paths=['soneflow/src','soneflow-ffi/src','soneflow-py/src','soneflow/benches','soneflow/examples','Cargo.toml','soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml','Cargo.lock']
g('diff-release-status','diff','--no-renames','--name-status',P,C2,'--','.',':!docs/verification')
g('diff-release-all','diff','--no-renames','-U3',B,C2,'--','.',':!docs/verification',':!README.md',':!README.zh-TW.md')
g('diff-v040-readme','diff','-U0','v0.4.0',C2,'--','README.md','README.zh-TW.md')
g('diff-v040-status','diff','--no-renames','--name-status','v0.4.0',C2,'--','.',':!docs/verification')
g('diff-c1-c2-status','diff','--name-status','bb35b66',C2,'--','.',':!docs/verification')
g('diff-wp4b-link','diff','--numstat','8224c17',P,'--',*paths)
g('diff-v040-link','diff','--stat','v0.4.0','943c6f5','--','soneflow/src','soneflow-ffi/src','soneflow-py/src','soneflow/benches','soneflow/Cargo.toml')
g('diff-v040-api','diff','v0.4.0',C2,'--','soneflow/public-api.txt','soneflow-ffi/include/soneflow.h','soneflow-py/src','soneflow-py/python','soneflow-py/pyproject.toml','soneflow-py/Cargo.toml')
g('diff-v040-hashes','diff','v0.4.0',C2,'--','soneflow/tests/hash_gate.rs','soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py')
g('diff-wp4b-hashes','diff',P,C2,'--','soneflow/tests/hash_gate.rs','soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py')
g('diff-policy','diff',P,C2,'--','tools/arch_rules.toml','deny.toml')
g('diff-workflows','diff','--name-status',P,C2,'--','.github','tools')
g('grep-v040','grep','-n','-F','0.4.0',C2,'--','.',':!docs/verification')
allow=[]
for rev in [P,C2]:
    text_=g('lint-'+rev,'grep','-c','-E',r'#!?\[(allow|expect)\(',rev,'--','soneflow','soneflow-ffi','soneflow-py')
    allow.append([s.split(':',1)[1] for s in text_.splitlines()])
results['lint_counts_equal']=allow[0]==allow[1]
run('e27-supplied',[PY,ROOT/'inputs/e27_check.py','.',B,C2])
# Independent implementation uses the same verified repository lexical helper,
# not the supplied e27 driver, and compares every changed Rust file at 7db3717.
sys.path.insert(0,str(REPO/'tools'))
from rust_source import strip_comments
status=g('independent-rust-status','diff','--no-renames','--name-status',P,C2,'--','*.rs')
rust=[]; changed_strings=[]
for row in status.splitlines():
    kind,path=row.split('\t')
    a,b=blob(P,path),blob(C2,path)
    norm=lambda s:[l.rstrip() for l in strip_comments(s).splitlines() if l.rstrip()]
    aa,bb=norm(a),norm(b)
    delta=list(difflib.unified_diff(aa,bb,n=0,lineterm=''))
    rust.append({'path':path,'status':kind,'comments_only':aa==bb,'diff':delta})
    removed=[l[1:] for l in delta if l.startswith('-') and not l.startswith('---')]
    added=[l[1:] for l in delta if l.startswith('+') and not l.startswith('+++')]
    for old,new in zip(removed,added):
        oldshape=re.sub(r'"(?:[^"\\]|\\.)*"','"<literal>"',old)
        newshape=re.sub(r'"(?:[^"\\]|\\.)*"','"<literal>"',new)
        changed_strings.append({'path':path,'old':old,'new':new,'literal_only':oldshape==newshape})
    # Audit every changed documentation-comment line, including both removed
    # and added text; changed files contain no block documentation comments.
    hunks=list(difflib.unified_diff(a.splitlines(),b.splitlines(),n=0,lineterm=''))
    docs=[l for l in hunks if l[:1] in ['+','-'] and re.match(r'^\s*//[/!]',l[1:])]
    rust[-1]['changed_doc_lines']=docs
    rust[-1]['block_doc_present']=bool(re.search(r'/\*[*!]',a+b))
results['rust']=rust;results['changed_strings']=changed_strings
results['ci_yaml_equal']=yaml.safe_load(blob(P,'.github/workflows/ci.yml'))==yaml.safe_load(blob(C2,'.github/workflows/ci.yml'))
versions={p:tomllib.loads(blob(C2,p))['package'] for p in ['soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml']}
results['crate_versions']={p:{k:d[k] for k in ['version','rust-version']} for p,d in versions.items()}
results['independent_cargo_deltas']={}
for path in ['soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml']:
    a=tomllib.loads(blob(P,path));b=tomllib.loads(blob(C2,path));oldver=a['package'].pop('version');newver=b['package'].pop('version')
    results['independent_cargo_deltas'][path]={'old':oldver,'new':newver,'equal_except_version':a==b}
results['workspace_toml_identical']=blob(P,'Cargo.toml')==blob(C2,'Cargo.toml')
names=subprocess.check_output(['git','ls-tree','-r','--name-only',C2],cwd=REPO).decode('utf-8').splitlines()
results['build_configs']=[n for n in names if n.endswith('build.rs') or n.startswith('.cargo/') or '/.cargo/' in n]
locka=tomllib.loads(blob(P,'Cargo.lock'));lockb=tomllib.loads(blob(C2,'Cargo.lock'));lv={}
for d,label in [(locka,'old'),(lockb,'new')]:
    for pkg in d['package']:
        if pkg['name'] in ['soneflow','soneflow-ffi','soneflow-py'] and 'source' not in pkg:lv.setdefault(pkg['name'],{})[label]=pkg.pop('version')
results['lock_equal_except_three_versions']=locka==lockb;results['lock_versions']=lv
for rev in [B,C2]:
    results['cargo_'+rev]=tomllib.loads(blob(rev,'Cargo.lock'))
names=g('changed-files-for-redaction','diff','--name-only','--diff-filter=AM','v0.4.0',C2,'--','.',':!docs/verification').splitlines()
run('changed-files-redaction',[PY,'tools/redact_paths.py','--check','--strict',*names])
for rev in [B,C2,'v0.4.0']:
    for p in ['README.md','README.zh-TW.md']:
        txt=blob(rev,p)
        # Only display measured-results and platform material; deliberately
        # exclude the unchanged ISO subsection body from our evidence.
        lines=txt.splitlines(); keep=[]; skipping=False; measured=False
        for i,line in enumerate(lines,1):
            if line.startswith('## ') and ('Measured results' in line or '實測結果' in line):measured=True
            elif line.startswith('## ') and measured:measured=False
            if line.startswith('### '):
                if 'ISO 532-1 Annex B' in line: skipping=True; continue
                if skipping:skipping=False
            if (23<=i<=49 or measured) and not skipping:keep.append(f'{i}: {line}')
        (EV/('readme-'+rev+'-'+p+'.txt')).write_text('\n'.join(keep),encoding='utf-8')
(EV/'static-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('STATIC RESULTS',len(rust),'Rust files,',len(changed_strings),'literal changes; CI YAML identical=',results['ci_yaml_equal'],flush=True)
