import hashlib
paths=['soneflow/src/core/sharpness.rs','soneflow/src/sharpness/mod.rs','soneflow/src/zwtv/stream/emitter.rs','soneflow/src/zwtv/stream/mod.rs'];before={p:hashlib.sha256((ROOT/'mut2'/p).read_bytes()).hexdigest() for p in paths}
run('mut2-same-blob-index-restat',['git','-c','core.autocrlf=false','add','--renormalize','--',*paths],ROOT/'mut2')
run('mut2-restat-status',['git','status','--porcelain'],ROOT/'mut2')
run('mut2-restat-diff',['git','diff','--exit-code','HEAD','--','.',':!docs/verification'],ROOT/'mut2')
after={p:hashlib.sha256((ROOT/'mut2'/p).read_bytes()).hexdigest() for p in paths};assert before==after
# Metadata-only comparison; do not open historical verification content or forbidden tools.
def tree(revision,cwd):
 raw=subprocess.check_output(['git','ls-tree','-r',revision,'--','tools'],cwd=cwd).decode();out={}
 for l in raw.splitlines():
  meta,path=l.split('\t',1);mode,typ,obj=meta.split();out[path]={'mode':mode,'type':typ,'object':obj}
 return out
original=tree('3601ef7',REPO);snapshot=tree('HEAD',ROOT/'mut2');differences=[{'path':p,'tested':original.get(p),'mut2_initial_commit':snapshot.get(p)} for p in sorted(set(original)|set(snapshot)) if original.get(p)!=snapshot.get(p)]
(E/'snapshot-metadata-audit.json').write_text(json.dumps({'comparison':'mut2 initial self-created commit versus tested 3601ef7; not a run-before/run-after content change','tools_differences':differences,'source_restoration_raw_sha256_before_after_index_restat_equal':before==after,'restored_source_sha256':after},indent=2),encoding='utf-8')
print(json.dumps(differences,indent=2))
