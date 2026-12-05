import os
from runner import *
from source_check import blob,excerpt
import re,collections
for path,ranges in {'soneflow/src/zwtv/stream/emitter.rs':[(424,455)],'soneflow/src/zwtv/stream/mod.rs':[(234,281),(338,376),(538,581)],'.github/workflows/ci.yml':[(1,30)]}.items():
 print(excerpt(path,ranges))
lines=(ROOT/'inputs2/ci/run-47482796209-e52e658.log').read_text(encoding='utf-8-sig').splitlines();by=collections.defaultdict(list)
for i,l in enumerate(lines,1):
 parts=l.split('\t',2)
 if len(parts)==3:by[parts[0]].append(dict(line=i,step=parts[1],text=parts[2]))
result={}
for job,records in by.items():
 patterns=[r'hash gate: asserted',r'contract_tests: matched',r'Ran \d+ tests',r'^.*(?:cycles|layers|unruled|unsupported|crap|size|forbid): PASS',r'\d+ passed in',r'PASS.*semver',r'No semver',r'checks pass',r'Checked.*checks',r'Finished.*check',r'e52e65872d7ee93dcbfa50942d52ad2bd3291ed1']
 hits=[r for r in records if any(re.search(p,r['text']) for p in patterns)]
 if hits:result[job]=hits
(E/'source-review/ci-evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('\nCI SELECTED')
for job in ['contracts','tools','arch','semver','test (ubuntu-latest)','test (ubuntu-24.04-arm)','coverage-aarch64','py (macos-15)','py (windows-latest)','py (ubuntu-24.04-arm)','py (ubuntu-latest)']:
 print(job)
 for r in result.get(job,[]):
  if 'e52e65872d7' not in r['text']:print(r['line'],r['text'])
