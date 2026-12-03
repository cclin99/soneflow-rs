from run import *
import shutil
n=int(sys.argv[1]);assert 1<=n<=30
base=OUT/'performance/x86';check=base/f'round-{n:02d}'
assert not check.exists(), 'never overwrite a round'
if n>1:assert (base/f'round-{n-1:02d}/completed.json').exists()
start=datetime.datetime.now().astimezone().isoformat();sideorder=['old','new'] if n%2 else ['new','old']
for side in sideorder:
 exe=next((ROOT/f'build-perf-{side}/release/deps').glob('loudness-*.exe'))
 home=ROOT/f'tmp/criterion-x86/round-{n:02d}/{side}';assert not home.exists();home.mkdir(parents=True)
 p=run(f'x86-round-{n:02d}-{side}',[str(exe),'--bench','--noplot','zwtv_10s_t1|stream_push_10s_480chunk'],cwd=f'perf-{side}/soneflow',extra={'CRITERION_HOME':str(home),'RAYON_NUM_THREADS':'1'})
 assert p.returncode==0
 actual={x.parent.parent.relative_to(home).as_posix():x for x in home.glob('**/new/estimates.json')}
 expected={'zwtv_10s_t1/scalar/480000','zwtv_10s_t1/avx2/480000','stream_push_10s_480chunk/scalar','stream_push_10s_480chunk/avx2'}
 assert actual.keys()==expected,(actual.keys(),expected)
 for bench,src in actual.items():
  dst=check/side/bench/'estimates.json';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  print('MEDIAN_MS',n,side,bench,json.loads(src.read_text())['median']['point_estimate']/1e6,flush=True)
end=datetime.datetime.now().astimezone().isoformat();(check/'completed.json').write_text(json.dumps(dict(round=n,order=sideorder,start=start,end=end),indent=2))
print('ROUND_COMPLETED',n,start,end,flush=True)
