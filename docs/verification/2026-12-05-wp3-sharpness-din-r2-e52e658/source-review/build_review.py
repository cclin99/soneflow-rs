import os
from runner import *
from source_check import blob
import re,collections
old='79f414e';new='e52e658';S=E/'source-review'
def main():
 docs=['README.md','README.zh-TW.md','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','CHANGELOG.md']
 spans={'Onset peaks / 起音尖峰':[[240],[240],[91],[91],[35,36,37]],'N < 0.1 -> S = 0 / 低響度正零':[[239],[239],[77,90],[77,90],[31,32]],'MoSQITo stationary difference / 穩態差異':[[239],[239],[90],[90],[33,34]],'DIN implementation and MoSQITo agreement / 對外說法':[[236],[236],[71,97],[71,97],[13,14,15]],'Unsupported target / 平台限制':[[253],[253],[98],[98],[38,39]]}
 matrix={};lines={p:blob(p).splitlines() for p in docs}
 for prop,locations in spans.items():matrix[prop]={p:[dict(line=i,text=lines[p][i-1]) for i in loc] for p,loc in zip(docs,locations)}
 (S/'property-matrix.json').write_text(json.dumps(dict(commit='e52e65872d7ee93dcbfa50942d52ad2bd3291ed1',properties=matrix),ensure_ascii=False,indent=2))
 table='| Property / 性質 | README EN | README ZH | CONTRACTS EN | CONTRACTS ZH | CHANGELOG Unreleased |\n|---|---|---|---|---|---|\n'
 for prop,locations in spans.items():table+='| '+prop+' | '+' | '.join(', '.join(map(str,x)) for x in locations)+' |\n'
 (S/'property-matrix.md').write_text('# Property x document matrix / 性質 × 文件\n\nAll line numbers refer to LF Git blobs at e52e65872d7ee93dcbfa50942d52ad2bd3291ed1. Full exact sentences are in property-matrix.json. CONTRACTS EN/ZH mean docs/BEHAVIOUR-CONTRACTS.md and docs/BEHAVIOUR-CONTRACTS.zh-TW.md.\n\n'+table+'\nThe compatibility cells in the contracts combine the DIN 45692 section heading (71) with the MoSQITo agreement statement (97); they do not claim validated DIN conformity. CHANGELOG is English-only as allowed by the language policy line 36.\n',encoding='utf-8')
 # Read prior delivery only for preserved identity/integrity, not to recompute V1-V4.
 prior=ROOT/'delivery/2026-12-05-wp3-sharpness-din-79f414e';manifest=prior/'MANIFEST.sha256';entries={}
 for row in manifest.read_text().splitlines():h,n=row.split('  ',1);entries[n]=h
 actual={p.relative_to(prior).as_posix() for p in prior.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256'};assert actual==set(entries)
 for n,h in entries.items():assert hashlib.sha256((prior/n).read_bytes()).hexdigest()==h,n
 (S/'prior-delivery-integrity.json').write_text(json.dumps(dict(folder=prior.name,manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),file_count=len(entries),exact_set=True,all_hashes_valid=True,numerical_recalculation=False),indent=2))
 ci=json.loads((S/'ci-evidence.json').read_text());jobs=[]
 for line in (ROOT/'inputs2/ci/run-47482796209-e52e658.jobs.txt').read_text(encoding='utf-8-sig').splitlines():
  status,name=line.split('\t',1);jobs.append(dict(job=name,conclusion=status))
 assert len(jobs)==len({x['job'] for x in jobs})==17 and all(x['conclusion']=='success' for x in jobs)
 text=lambda j:'\n'.join(x['text'] for x in ci[j])
 assert 'matched 159/159' in text('contracts')
 for count in [234,10]:assert f'Ran {count} tests' in text('tools')
 for category in ['cycles','layers','unruled','unsupported','crap','size','forbid']:assert category+': PASS' in text('arch')
 for job in ['arch','test (ubuntu-latest)']:
  assert 'hash gate: asserted ["scalar", "scalar mosqito_tail", "avx2", "avx2 mosqito_tail"]' in text(job)
  assert 'sharpness hash gate: asserted ["scalar", "avx2"]' in text(job)
 for job in ['coverage-aarch64','test (ubuntu-24.04-arm)']:
  assert 'hash gate: asserted ["scalar", "scalar mosqito_tail"]' in text(job)
  assert 'sharpness hash gate: asserted ["scalar"]' in text(job)
 for job in ['py (macos-15)','py (windows-latest)','py (ubuntu-24.04-arm)','py (ubuntu-latest)']:assert '84 passed in' in text(job)
 raw=(ROOT/'inputs2/ci/run-47482796209-e52e658.log').read_text(encoding='utf-8-sig').splitlines();semver=[dict(line=i,text=l.split('\t',2)[-1]) for i,l in enumerate(raw,1) if l.startswith('semver\t') and ('229 checks:' in l or 'no semver update required' in l)]
 assert len(semver)==2;ci['semver']=semver;(S/'ci-evidence.json').write_text(json.dumps(ci,ensure_ascii=False,indent=2))
 # Bind job logs to the candidate checkout, independently of the supplied checker narrative.
 headjobs={}
 for job in [x['job'] for x in jobs]:
  hits=[i for i,l in enumerate(raw,1) if l.startswith(job+'\t') and 'e52e65872d7ee93dcbfa50942d52ad2bd3291ed1' in l];assert hits,job;headjobs[job]=hits
 (S/'ci-results.json').write_text(json.dumps(dict(run=47482796209,candidate='e52e65872d7ee93dcbfa50942d52ad2bd3291ed1',jobs=jobs,head_evidence_lines=headjobs,contracts=[159,159],tools_counts=[234,10],arch_categories=7,semver=dict(passed=229,skipped=31,summary='no semver update required'),python_passed_each=84),indent=2))
 # Per-commit file lists and whitespace gate, all scoped.
 git('commit-one-files','diff-tree','--no-commit-id','--name-only','-r','204de6700992bd9480f6d7876ed514550d11d530','--','.')
 git('commit-two-files','diff-tree','--no-commit-id','--name-only','-r','e52e65872d7ee93dcbfa50942d52ad2bd3291ed1','--','.')
 git('diff-check','diff','--check','79f414e','e52e658','--','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','CHANGELOG.md')
 hashes={p:dict(old=hashlib.sha256(blob(p,old).encode()).hexdigest(),new=hashlib.sha256(blob(p,new).encode()).hexdigest()) for p in docs}
 (S/'document-blob-hashes.json').write_text(json.dumps(hashes,indent=2))
 print('PASS: 5-property x 5-document matrix; prior delivery 878 files intact; 17 successful jobs bound to candidate; all required raw-log anchors present')
if __name__=='__main__':main()
