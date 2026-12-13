import verify as v
import re,json,shutil
ci=json.loads((v.ROOT/'candidate-ci.json').read_text(encoding='utf-8-sig'))
out=v.ROOT/'ci';out.mkdir(exist_ok=True)
summary=[]
for j in ci['jobs']:
 if not j['name'].startswith('test ('):continue
 p=v.ROOT.parent/'ci-cfe0950'/('test-'+str(j['databaseId'])+'.log')
 text=p.read_text(encoding='utf-8-sig');clean=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',text)
 lines=[line for line in clean.splitlines() if ('test ' in line and ' ... ok' in line) or 'test result:' in line or 'HASH_GATE_DUMP_ONLY' in line]
 (out/(p.stem+'-tests.txt')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
 summary.append({'job':j['name'],'job_id':j['databaseId'],'raw_log_sha256':v.sha(p),'extracted_lines':len(lines),'specific_ok':sum('specific' in l and ' ... ok' in l for l in lines),'conclusion':j['conclusion']})
print(json.dumps(summary,indent=2))
(out/'extraction.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
