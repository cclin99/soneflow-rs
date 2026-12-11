from auditlib import *
import re,yaml
refs={};out={}
def read(p):
    refs[p.relative_to(ROOT).as_posix()]=sha(p);return p.read_text(encoding='utf-8-sig')
for name in ['c1-48696230966','c2-48700122204']:
    dr=ROOT/'inputs/ci'/name
    jobs=[]
    for line in read(dr/'jobs.tsv').splitlines():
        id_,verdict,start,end,job=line.split('\t');jobs.append({'id':id_,'name':job,'conclusion':verdict,'start':start,'end':end})
    out[name]={'metadata':json.loads(read(dr/'run.json')),'jobs':jobs,'job_count':len(jobs),'all_success':all(j['conclusion']=='success' for j in jobs)}
    if name.startswith('c1'):continue
    for j in jobs:
        p=dr/('job-'+j['id']+'.log');text_=read(p)
        matches=[]
        for n,line in enumerate(text_.splitlines(),1):
            if re.search(r'hash gate:|py-contract|asserted on|sharpness.*asserted|scalar.*asserted|baseline=|Checking soneflow|229 checks|semver update|REQUIRE_NEON|REQUIRE_AVX2|simd_parity|finished;|test result:|public_api|public API|cbindgen|diff -u|--release-type|cargo check --workspace|cargo check -p soneflow|1.88.0|redact_paths.py --check --strict docs|clean$|contracts|contract-tests|doc_pairs|ci_test_lists|cargo deny',line):
                # Retain a source index, not a copy of the input log.
                matches.append({'line':n,'text':line})
        j['source']=p.relative_to(ROOT).as_posix();j['matches']=matches
ci=yaml.safe_load((REPO/'.github/workflows/ci.yml').read_text(encoding='utf-8'))
out['workflow_job_count']=sum(len(j.get('strategy',{}).get('matrix',{}).get('os',[None])) for j in ci['jobs'].values())
out['workflow_jobs']=list(ci['jobs'])
reviews=[]
for p in sorted((ROOT/'inputs/reviews').glob('*')):
    if not p.is_file():continue
    text_=read(p);lines=text_.splitlines();nonempty=[(i,l) for i,l in enumerate(lines,1) if l.strip()]
    verdicts=[{'line':i,'text':l} for i,l in enumerate(lines,1) if 'VERDICT:' in l]
    reviews.append({'source':p.relative_to(ROOT).as_posix(),'last_line_number':nonempty[-1][0],'last_line':nonempty[-1][1],'verdicts':verdicts})
out['reviews']=reviews
(EV/'ci-results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
(EV/'ci-input-references.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
print('CI jobs',out['workflow_job_count'],[(k,out[k]['job_count'],out[k]['all_success']) for k in out if k.startswith('c') and k!='reviews'])
for r in reviews:print(r['source'],r['last_line_number'],r['last_line'])
