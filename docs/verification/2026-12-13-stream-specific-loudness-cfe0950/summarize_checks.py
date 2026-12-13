import verify as v
import re,json
results=[]
for p in sorted((v.ROOT/'checks').glob('*.log')):
 text=p.read_text(encoding='utf-8');lines=text.splitlines()
 if not lines or not lines[-1].startswith('{"exit"'):continue
 command=json.loads(lines[0]);result=json.loads(lines[-1]);results.append({'log':p.name,**command,**result,'test_results':re.findall(r'^test result: .+$',text,re.M)})
(v.ROOT/'checks-summary.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
assert all(x['exit']==0 for x in results)
print(len(results),'completed commands: all exit 0')
