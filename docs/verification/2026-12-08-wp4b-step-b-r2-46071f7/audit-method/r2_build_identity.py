from r2_run import *
import hashlib,json,re
ids={'new-test-0':'head','new-test-1':'head','hash-base-0':'base','hash-base-1':'base','hash-head-0':'head','hash-head-1':'head','mutation-counter-test':'mutation-counter','mutation-backend-test':'mutation-backend'}
items=[]
for id,kind in ids.items():
 text=(OUT/'logs'/f'{id}.txt').read_text();matches=re.findall(r'^\s*Running .* \(([^\r\n]+\.exe)\)',text,re.M);assert len(matches)==1,(id,matches)
 p=Path(matches[0]);target=TMP/f'target-r2-{kind}';assert p.is_relative_to(target)
 source=REPO if kind=='head' else TMP/('base-r2' if kind=='base' else 'mutation-r2-'+kind.split('-')[1])
 rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
 items.append({'command':id,'source':str(source.relative_to(ROOT)),'commit':rev,'target':str(target.relative_to(ROOT)),'binary':str(p.relative_to(ROOT)),'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'meaning':'hash of original compiled local executable; binary not delivered; distinct source/target binding validated from Running line'})
(OUT/'build-identities.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
print('source/target identities verified',len(items))
