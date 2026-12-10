import os,sys,json,pathlib,subprocess,datetime,hashlib
root=pathlib.Path(__file__).resolve().parent.parent
batch=int(sys.argv[1]); out=root/'tmp/performance-x86'/f'batch-{batch}'
out.mkdir(parents=True,exist_ok=False)
env=os.environ.copy(); env.update(CARGO_PROFILE_BENCH_CODEGEN_UNITS='1',RAYON_NUM_THREADS='1')
expected={'zwtv_10s_t1/scalar/480000','zwtv_10s_t1/avx2/480000','stream_push_10s_480chunk/scalar','stream_push_10s_480chunk/avx2'}
exes={}
for side in ['old','new']:
 found=list((root/f'target-perf-{side}/release/deps').glob('loudness-*.exe')); assert len(found)==1,found; exes[side]=found[0]
metadata={'batch':batch,'env':{k:env[k] for k in ['CARGO_PROFILE_BENCH_CODEGEN_UNITS','RAYON_NUM_THREADS']},'executables':{k:{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for k,p in exes.items()},'start':datetime.datetime.now().astimezone().isoformat(),'commands':[]}
def snapshot(name):
 cmd=['pwsh','-NoProfile','-Command',"Get-Date -Format o; Get-Process | Sort-Object CPU -Descending | Select-Object -First 20 Id,ProcessName,CPU,StartTime | Format-Table -AutoSize; Get-Process | Where-Object { $_.ProcessName -match 'cargo|rustc|loudness|codex|claude' } | Select-Object Id,ProcessName,CPU,StartTime | Format-Table -AutoSize"]
 p=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace'); (out/f'processes-{name}.txt').write_text(p.stdout,encoding='utf-8'); metadata[f'processes_{name}_exit']=p.returncode
snapshot('before')
print('MEASUREMENT_START '+metadata['start'],flush=True)
try:
 for n in range(1,31):
  for side in (['old','new'] if n%2 else ['new','old']):
   dest=out/f'round-{n:02d}'/side; dest.mkdir(parents=True,exist_ok=False); assert not list(dest.iterdir())
   childenv=env.copy(); childenv['CRITERION_HOME']=str(dest); childenv['CARGO_TARGET_DIR']=str(root/f'target-perf-{side}')
   cmd=[str(exes[side]),'--bench','--noplot','zwtv_10s_t1|stream_push_10s_480chunk']
   record={'round':n,'side':side,'command':cmd,'cwd':str(root/f'perf-{side}'),'criterion_home':str(dest),'start':datetime.datetime.now().astimezone().isoformat()}
   print(f'ROUND {n:02d}/30 {side} START '+record['start'],flush=True)
   with (out/f'round-{n:02d}'/f'{side}.log').open('w',encoding='utf-8') as log:
    proc=subprocess.Popen(cmd,cwd=root/f'perf-{side}',env=childenv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    for line in proc.stdout:
     log.write(line); log.flush(); print(line,end='',flush=True)
    code=proc.wait()
   record.update(exit_code=code,end=datetime.datetime.now().astimezone().isoformat()); metadata['commands'].append(record)
   (out/'execution.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
   assert code==0,record
   got={str(p.parent.parent.relative_to(dest)).replace('\\','/') for p in dest.glob('**/new/estimates.json')}
   assert got==expected,(got,expected)
   print(f'ROUND {n:02d}/30 {side} COMPLETE exit=0 four expected groups',flush=True)
  print(f'ROUND {n:02d}/30 COMPLETE',flush=True)
finally:
 metadata['end']=datetime.datetime.now().astimezone().isoformat(); snapshot('after'); (out/'execution.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
 print('MEASUREMENT_END '+metadata['end'],flush=True)
