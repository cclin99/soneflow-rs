import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'source-review'))
from runner import *
import shutil,re
P=OUT/'performance/x86';P.mkdir(parents=True,exist_ok=True)
REG=['zwtv_10s_t1/scalar/480000','zwtv_10s_t1/avx2/480000','stream_push_10s_480chunk/scalar','stream_push_10s_480chunk/avx2']
def stamp():return datetime.datetime.now().astimezone().isoformat()
def measure():
    binaries={a:list((ROOT/f'target-perf-{a}/release/deps').glob('loudness-*.exe')) for a in ['old','new']}
    assert all(len(v)==1 for v in binaries.values()),binaries
    binaries={k:v[0] for k,v in binaries.items()}
    (P/'binaries.json').write_text(json.dumps({k:dict(name=v.name,sha256=hashlib.sha256(v.read_bytes()).hexdigest()) for k,v in binaries.items()},indent=2))
    start=stamp();(P/'times.json').write_text(json.dumps(dict(start=start,end=None),indent=2))
    for kind in ['regression','cost']:
        for i in range(1,31):
            order=(['old','new'] if kind=='regression' else ['off','on'])
            if i%2==0:order.reverse()
            for arm in order:
                binary=binaries[arm] if kind=='regression' else binaries['new']
                filt='zwtv_10s_t1|stream_push_10s_480chunk' if kind=='regression' else ('stream_push_quality_10s_480chunk' if arm=='off' else 'stream_push_sharpness_10s_480chunk')
                home=ROOT/f'crit-{kind}-{i:02}-{arm}';assert not home.exists(),home
                env=os.environ.copy();env.update(CRITERION_HOME=str(home),RAYON_NUM_THREADS='1',CARGO_PROFILE_BENCH_CODEGEN_UNITS='1')
                cmd=[str(binary),'--bench','--noplot',filt]
                print(f'{stamp()} START {kind} round {i:02} arm {arm}',flush=True)
                log=P/f'{kind}-{i:02}-{arm}.log';begin=stamp()
                with log.open('wb') as f:p=subprocess.run(cmd,cwd=ROOT/f'perf-{"old" if arm=="old" else "new"}/soneflow',env=env,stdout=f,stderr=subprocess.STDOUT)
                text=log.read_text(errors='replace');rec=dict(command=cmd,start=begin,end=stamp(),exit_code=p.returncode,round=i,arm=arm,criterion_home=str(home),rayon_num_threads=1,tail=text.splitlines()[-12:])
                (P/f'{kind}-{i:02}-{arm}.json').write_text(json.dumps(rec,indent=2))
                assert p.returncode==0,rec
                estimates=list(home.rglob('new/estimates.json'))
                expected=REG if kind=='regression' else [f'{filt}/scalar',f'{filt}/avx2']
                found=['/'.join(f.relative_to(home).parts[:-2]) for f in estimates]
                assert sorted(found)==sorted(expected),(found,expected)
                for f in estimates:
                    dest=P/kind/f'round-{i:02}'/arm/f.relative_to(home);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
            print(f'{stamp()} ROUND_COMPLETE {kind} {i}/30',flush=True)
    (P/'times.json').write_text(json.dumps(dict(start=start,end=stamp()),indent=2));print('MEASUREMENT_COMPLETE',flush=True)
if __name__=='__main__':measure()
