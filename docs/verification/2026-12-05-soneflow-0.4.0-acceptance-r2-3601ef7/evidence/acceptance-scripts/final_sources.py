import hashlib
scope=['soneflow','soneflow-ffi','soneflow-py','.github','Cargo.toml','Cargo.lock','README.md','README.zh-TW.md']
p=run('tested-tree',['git','rev-parse',*['3601ef7:'+x for x in scope]]);q=run('mut2-archive-tree',['git','rev-parse',*['HEAD:'+x for x in scope]],ROOT/'mut2');assert p.returncode==q.returncode==0 and p.stdout.strip()==q.stdout.strip()
files=[ROOT/'tffi/release/soneflow_ffi.dll',ROOT/'tffi/release/soneflow_ffi.lib',ROOT/'tmp-r2/c-smoke/smoke.exe',ROOT/'tmp-r2/c-smoke/quality_v1_smoke.exe']
(E/'native-artifact-provenance.json').write_text(json.dumps({'tested_commit':'3601ef702b1ae71a548b075c9de0bc155ffc950e','meaning':'Original local native artifacts used by this acceptance. No binaries are delivered; these hashes do not claim equality with redacted text or future user builds.','source_tree_matches_mut2_archive':True,'compared_tree_and_blob_paths':scope,'files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()}},indent=2),encoding='utf-8')
exec((ROOT/'tmp-r2/readiness.py').read_text(encoding='utf-8-sig'))
print('Frozen archive tree and first-round delivery verified; native artifact hashes recorded.')
