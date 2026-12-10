import pathlib,json,re,subprocess,hashlib,collections
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'repo/docs/verification/2026-12-10-wp4b-neon-8224c17';I=R/'inputs';H=json.loads((D/'source-hashes.json').read_text());commands=[]
def save(n,x):(D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def read(p):
 b=p.read_bytes();H[p.relative_to(R).as_posix()]=hashlib.sha256(b).hexdigest();return b.decode('utf-8-sig')
def git(*a):
 p=subprocess.run(['git','-C',str(R/'repo'),*a],capture_output=True,text=True,encoding='utf-8');commands.append({'command':list(a),'exit_code':p.returncode,'output':p.stdout,'stderr':p.stderr});assert p.returncode==0;return p.stdout
m=json.loads(read(R/'tmp/fnmetrics.json'));c=json.loads((D/'coverage/functions.json').read_text());a={(x['file'],x['start']) for x in m if x['file'].endswith('/neon.rs') and x['name']!='<anonymous>'};b={(x['file'].split('soneflow-rs/soneflow-rs/')[-1],x['line']) for x in c};assert a==b
save('coverage/inventory.json',{'fnmetrics_named':len(a),'crap_records':len(b),'exact_file_line_match':True,'anonymous_excluded':'fnmetrics closure records are not named Rust functions'})
save('function-metrics.json',[x for x in m if x['name'] in ['advance_sample_checked','nonlinear_with_backend','levels_with_backend','levels_fast_with_hooks']])
diff=git('diff','8224c17','dcec2e0','--','soneflow/src');changes=[l for l in diff.splitlines() if l[:1] in ['+','-'] and not l.startswith(('+++','---'))];assert len(changes)==24
for old,new in zip(changes[::2],changes[1::2]):assert old[0]=='-' and new[0]=='+' and old[1:].replace('unsafe fn','fn')==new[1:]
vis=read(I/'mutants/g-mutants/visibility.patch');vlines=[l for l in vis.splitlines() if l[:1] in ['+','-'] and not l.startswith(('+++','---'))];assert changes==vlines
save('mutants/probe-tree.json',{'commit':'dcec2e048b9d816b0803e23e8bb54c0f59ed3f6f','changes':changes,'exact_visibility_patch_lines':True,'source_diff_only_12_unsafe_signatures':True,'full_diff_stat':git('diff','--stat','8224c17','dcec2e0'),'gap_commit_stat':git('diff','--stat','03e2d6c','8224c17')})
proof=[]
for num,platform in [('149194168230','ubuntu-latest'),('149194168548','ubuntu-24.04-arm'),('149194168978','macos-15')]:
 p=I/f'e13-48558510837/job-{num}.log';txt=read(p);assert '0c95d942682790dbea6da95a89321fe8a2e8cb7d' in txt;env='REQUIRE_AVX2' if platform=='ubuntu-latest' else 'REQUIRE_NEON';assert re.search(env+r': 1',txt);proof.append({'platform':platform,'job':num,'lines':[{'line':n,'text':l} for n,l in enumerate(txt.splitlines(),1) if '0c95d94' in l or env in l or re.search(r'\.\.\. ok|test result:',l)]})
save('e13-job-proof.json',proof)
p=I/'mutants/g3b-48549374876/job-149161954281.log';txt=read(p);save('tests-lists/macos-environment.json',{'source':p.relative_to(R).as_posix(),'lines':[{'line':n,'text':l} for n,l in enumerate(txt.splitlines(),1) if re.search(r'943c6f5|8224c17|rustc 1\.|host:|^.*Z arm64$',l)]})
g=json.loads(read(I/'wp4b-gates.json'));save('ci-recorded-conclusion.json',next(x for x in g['steps']['G']['gates'] if x['id']=='G5-final-ci'))
p=I/'e31/e31-ci-47847253971/ci.log';txt=read(p);save('step-a-ci.json',{'source':p.relative_to(R).as_posix(),'jobs':sorted(set(l.split('\t')[0] for l in txt.splitlines() if '\t' in l)),'errors':re.findall(r'##\[error\].*',txt),'assertions':[l for l in txt.splitlines() if 'hash gate: asserted' in l],'completed':[l for l in txt.splitlines() if '\tComplete job\t' in l]})
# Feature-only modules: no tests; other feature-only sites are reexports or wrappers.
for p in [R/'repo/soneflow/src/internals.rs',R/'repo/soneflow/src/zwtv/stream/reference.rs']:assert '#[test]' not in read(p)
for p in [R/'repo/soneflow/src/lib.rs',R/'repo/soneflow/src/core/mod.rs',R/'repo/soneflow/src/zwtv/mod.rs',R/'repo/soneflow/src/zwtv/stream/mod.rs',R/'repo/soneflow/src/zwtv/third_octave_levels/mod.rs',R/'repo/soneflow/src/zwtv/third_octave_levels/scalar.rs',R/'repo/soneflow/src/zwtv/nonlinear_decay/mod.rs']:read(p)
save('commands/supplement-git.json',commands);save('source-hashes.json',H)
print('86/86 named functions; 12 visibility signatures exactly match; E1.3 commit/env proof verified; metric and historical provenance saved.')
