import os
from runner import *
import importlib.util
REV='e52e658'
def blob(path,rev=REV):
 p=subprocess.run(['git','show',f'{rev}:{path}'],cwd=REPO,capture_output=True);assert p.returncode==0;return p.stdout.decode('utf-8')
def excerpt(path,ranges):
 ls=blob(path).splitlines();return '\n'.join(f'{path}:{i}: {ls[i-1]}' for a,b in ranges for i in range(a,min(b,len(ls))+1))
def main():
 selections={'soneflow/src/numeric_guard.rs':[(118,140),(295,335)],'soneflow/src/zwtv/stream/mod.rs':[(290,327),(377,403),(496,540)],'soneflow/src/zwtv/stream/emitter.rs':[(395,452),(456,634)],'soneflow/src/zwtv/stream/sharpness_tests.rs':[(858,885)],'soneflow/src/core/sharpness.rs':[(18,49)],'README.md':[(234,254)],'README.zh-TW.md':[(234,254)],'docs/BEHAVIOUR-CONTRACTS.md':[(69,100)],'docs/BEHAVIOUR-CONTRACTS.zh-TW.md':[(69,100)],'CHANGELOG.md':[(9,42)],'docs/DOCUMENTATION-LANGUAGE-POLICY.md':[(30,40)]}
 out=[]
 for path,ranges in selections.items():
  text=excerpt(path,ranges);(E/'source-review'/(path.replace('/','_')+'.txt')).write_text(text,encoding='utf-8');out.append(text)
 spec=importlib.util.spec_from_file_location('contract_tests',REPO/'tools/contract_tests.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 refs={}
 for rev in ['79f414e','e52e658']:
  for path in ['docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md']:refs[rev+':'+path]=sorted(m.references(blob(path,rev)))
 a=next(iter(refs.values()));assert len(a)==159 and all(v==a for v in refs.values())
 (E/'source-review/contract-references.json').write_text(json.dumps(dict(count=159,all_four_sets_equal=True,sets=refs),indent=2));print('references: 159 each; old/new and English/Chinese sets identical')
 # Public installed MoSQITo sources are read, never imported or executed.
 mosq=ROOT/'venv-mosq/Lib/site-packages/mosqito/sq_metrics/sharpness/sharpness_din';facts=[]
 for fn in ['sharpness_din_from_loudness.py','sharpness_din_st.py']:
  p=mosq/fn;text=p.read_text();ls=text.splitlines();start=next(i for i,l in enumerate(ls,1) if ('# 1D-array' in l if 'from_loudness' in fn else '# Compute loudness' in l));facts.append(dict(file=fn,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),start=start,end=len(ls),reason='Public MoSQITo 1.2.1 package source, read-only; no numeric execution'))
  print('\n'.join(f'{fn}:{i}: {ls[i-1]}' for i in range(start,len(ls)+1)))
 (E/'source-review/mosqito-source-identity.json').write_text(json.dumps(facts,indent=2))
if __name__=='__main__':main()
