from run import *
import re,collections
runs={}
for rid in ['46925639287','46979582409','46989091493']:
 lines=(ROOT/f'inputs/ci/run-{rid}.log').read_text(encoding='utf-8-sig').splitlines();jobs=collections.defaultdict(list);current={}; queues=collections.defaultdict(list)
 for n,l in enumerate(lines,1):
  l=re.sub(r'\^\[\[[0-9;]*m','',l);l=re.sub(r'\x1b\[[0-9;]*m','',l)
  p=l.split('\t',2)
  if len(p)!=3:continue
  j,step,body=p
  if 'Running ' in body:
   m=re.search(r'Running (?:unittests )?(\S+)',body)
   if m:
    current[(j,step)]=m.group(1);queues[(j,step)].append(m.group(1))
  if 'test result:' in body and queues[(j,step)]:current[(j,step)]=queues[(j,step)].pop(0)
  if 'annexb_validator' in step or 'annexb_validator' in current.get((j,step),''):continue
  if (step=='Run cargo test --lib' and (' ... ' in body or 'panicked at' in body or 'test result:' in body)) or ('test result:' in body and (step.startswith('Run cargo test') or j.startswith('ffi '))) or ('hash gate:' in body) or ('test_bitwise_contract_' in body) or ('python N hash:' in body):
   jobs[j].append(dict(line=n,step=step,binary=current.get((j,step)),text=body))
  if j=='arch' and step in ['Run python tools/arch_check.py --crap crap.json','CRAP over both architectures','Run actions/download-artifact@v6']:
   if any(k in body for k in ['PASS','CRAP ','allowed unmatched','lcov-aarch64','cat lcov','crap:','crap diagnostics']):jobs['architecture-detail'].append(dict(line=n,text=body))
  if j=='semver' and any(k in body for k in ['Checking','Finished','Summary','required','required:','passed','baseline','no semver']):jobs['semver-detail'].append(dict(line=n,text=body))
 runs[rid]=dict(jobs)
(OUT/'source-review/ci-executed-tests.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2),encoding='utf-8')
for rid in runs:
 for j in ['test (ubuntu-24.04-arm)','test (macos-15)']:
  lib=[x for x in runs[rid][j] if x['step']=='Run cargo test --lib'];fails=[x for x in lib if ' ... FAILED' in x['text']]
  print(rid,j,'failures',len(fails))
for j in ['test (ubuntu-24.04-arm)','test (macos-15)']:
 print(j)
 for x in runs['46989091493'][j]:
  if 'test result:' in x['text']: print(x['binary'],re.sub(r'^.*?test result:', 'test result:',x['text']))

