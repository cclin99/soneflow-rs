from verify import *
import re
# This analysis consumes only the source diff and explicitly named Rust test sources.
diff=(OUT/'logs/source-diff.txt').read_text(encoding='utf-8')
added=[]; path=''; lineno=0
for line in diff.splitlines():
 if line.startswith('+++ b/'):path=line[6:]
 elif line.startswith('@@'):lineno=int(re.search(r'\+(\d+)',line).group(1))-1
 elif line.startswith('+'):
  lineno+=1;added.append((path,lineno,line[1:]))
 elif not line.startswith('-') and not line.startswith('\\'):lineno+=1
unsafe=[]; exemptions=[]
for path,n,line in added:
 if not path.endswith('.rs'):continue
 if re.search(r'#\!?\[(?:allow|expect)\(',line):exemptions.append({'path':path,'line':n,'text':line})
 if re.search(r'\bunsafe\b',line) and not line.lstrip().startswith('//'):
  source=(REPO/path).read_text(encoding='utf-8').splitlines(); context='\n'.join(source[max(0,n-16):n-1]); isfn=bool(re.search(r'unsafe fn',line))
  unsafe.append({'path':path,'line':n,'kind':'fn' if isfn else 'block','documented':('# Safety' in context) if isfn else ('// SAFETY:' in '\n'.join(source[max(0,n-7):n-1]))})
assert all(x['documented'] for x in unsafe)
assert len(exemptions)==1 and exemptions[0]['path']=='soneflow/tests/common/mod.rs'
result={'new_unsafe':unsafe,'new_exemptions':exemptions,'new_safety_comment_lines':sum('// SAFETY:' in x[2] for x in added)}
(OUT/'safety-audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('unsafe fn',sum(x['kind']=='fn' for x in unsafe),'blocks',sum(x['kind']=='block' for x in unsafe),'SAFETY comments',result['new_safety_comment_lines'],'allowed exemptions',len(exemptions))
paths=sorted({p for p,n,line in added})
source_hash={p:hashlib.sha256((REPO/p).read_bytes()).hexdigest() for p in paths}
(OUT/'source-sha256.json').write_text(json.dumps(source_hash,indent=2),encoding='utf-8')
# Inventory every fast_path_backends call, excluding its declaration.
for ref in ['65b0edd','ba5c85c']:
 content=subprocess.run(['git','grep','-n','fast_path_backends(',ref,'--','soneflow/src'],cwd=REPO,capture_output=True,text=True,check=True).stdout
 rows=[]
 for line in content.splitlines():
  commit,path,no,text=line.split(':',3)
  if 'fn fast_path_backends' in text:continue
  n=int(no);source=subprocess.run(['git','show',f'{ref}:{path}'],cwd=REPO,capture_output=True,text=True,check=True).stdout.splitlines()
  names=[(i+1,re.search(r'^fn (\w+)\(',s).group(1)) for i,s in enumerate(source[:n]) if re.search(r'^fn (\w+)\(',s)]
  rows.append({'path':path,'line':n,'test':names[-1][1]})
 (OUT/f'fast-path-{ref}.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 print(ref,'call sites',len(rows))
