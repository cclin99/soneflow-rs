from run import *
result={}
for run_dir in (ROOT/'inputs/mutants').iterdir():
 if not run_dir.is_dir():continue
 for platform in run_dir.iterdir():
  p=platform/'mutants.out';key=run_dir.name+'/'+platform.name
  result[key]={status:(p/f'{status}.txt').read_text().splitlines() for status in ['caught','missed','unviable','timeout']}
  print(key,{s:len(x) for s,x in result[key].items()})
  for status,lines in result[key].items():
   for l in lines:print(status,l)
(OUT/'mutants/results.json').write_text(json.dumps(result,indent=2))
