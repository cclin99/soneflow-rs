import hashlib
paths=['soneflow/src/core/sharpness.rs','soneflow/src/sharpness/mod.rs','soneflow/src/zwtv/stream/emitter.rs','soneflow/src/zwtv/stream/mod.rs'];rows=[]
for path in paths:
 original=subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT/'mut2');actual=(ROOT/'mut2'/path).read_bytes();blob=subprocess.check_output(['git','rev-parse','HEAD:'+path],cwd=ROOT/'mut2').decode().strip();normalized=subprocess.check_output(['git','hash-object','--path='+path,path],cwd=ROOT/'mut2').decode().strip();rows.append({'path':path,'head_blob':blob,'normalized_worktree_blob':normalized,'original_blob_sha256':hashlib.sha256(original).hexdigest(),'worktree_raw_sha256':hashlib.sha256(actual).hexdigest(),'raw_bytes_equal':original==actual,'normalized_equal':blob==normalized,'CR_count':actual.count(b'\r')});assert original==actual and blob==normalized
(E/'mutation-restoration-bytes.json').write_text(json.dumps({'note':'First normal status reports M although diff is empty; verify raw original Git blob bytes and Git-normalized blob before index refresh. No source checkout/reset/write performed.','files':rows},indent=2),encoding='utf-8')
run('mut2-index-refresh',['git','update-index','--refresh'],ROOT/'mut2')
run('mut2-refreshed-status',['git','status','--porcelain'],ROOT/'mut2')
run('mut2-refreshed-diff',['git','diff','--exit-code','--','.',':!docs/verification'],ROOT/'mut2')
