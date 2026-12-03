from run import *
import re,collections
comparison={}
for feat in ['default','internals']:
 def names(side):return set(re.findall(r'^(.+): test$',(OUT/f'commands/{side}-list-{feat}.log').read_text(),re.M))
 a,b=names('old'),names('new');comparison[feat]=dict(old_count=len(a),new_count=len(b),removed=sorted(a-b),added=sorted(b-a),subset=a<=b)
print(comparison);(OUT/'source-review/test-name-comparison.json').write_text(json.dumps(comparison,indent=2))
records=[];counts={}
for item in json.loads((ROOT/'tmp/astra/tests.json').read_text(encoding='utf-8-sig')):
 name=item['name'];p=OUT/'commands'/f'{name}.log'
 if not p.exists():continue
 txt=p.read_text();counts[name]=re.findall(r'test result: ([^\n]+)',txt)
 if name.startswith(('lib-','integration-','example-')) or name=='hash-gate':
  src='soneflow/src/lib.rs'
  for l in txt.splitlines():
   m=re.search(r'Running (?:unittests )?(\S+)',l)
   if m:src='soneflow/'+m.group(1).replace('\\','/')
   m=re.match(r'test (.+) \.\.\. (ok|ignored)',l)
   if m:records.append(dict(src=src,test=m.group(1),ignored=m.group(2)=='ignored',platform='local-windows-x86_64',step=name))
(OUT/'source-review/local-tests.json').write_text(json.dumps(counts,indent=2))
inv=ROOT/'tmp/astra/local-lists';inv.mkdir(exist_ok=True);(inv/'executed.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
run('contracts-local',['python','tools/contract_tests.py','--lists',str(inv)],cwd='repo')
run('error-enum-zero-diff',['git','diff','--exit-code','48782cd','6d80036','--','soneflow/src/error.rs'],cwd='repo')
# Record exact commit snapshot IDs and archive/executable hashes before measurement.
h={}
for side in ['old','new']:
 tar=ROOT/f'perf-{side}.tar';exe=next((ROOT/f'build-perf-{side}/release/deps').glob('loudness-*.exe'))
 h[side]=dict(archive_sha256=hashlib.sha256(tar.read_bytes()).hexdigest(),exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),exe=str(exe.relative_to(ROOT)))
(OUT/'performance/x86/build-inputs.json').write_text(json.dumps(h,indent=2));print('local counts',counts)
