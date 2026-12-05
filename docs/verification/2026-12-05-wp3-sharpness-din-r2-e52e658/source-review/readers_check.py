import os
from runner import *
from source_check import blob,excerpt
for path in ['soneflow-py/pyproject.toml','soneflow/Cargo.toml','soneflow-ffi/Cargo.toml','soneflow-py/Cargo.toml']:
 print(path+'\n'+blob(path))
for path in ['.github/workflows/ci.yml','tools/doc_pairs.py']:
 ls=blob(path).splitlines();indices=set()
 for i,l in enumerate(ls):
  if any(w in l for w in ['doc_pairs','redact_paths','contract_tests','PAIR','README','CHANGELOG','BEHAVIOUR','rglob','glob(','read_text','--doc']):indices.update(range(max(0,i-3),min(len(ls),i+5)))
 print('\n'.join(f'{path}:{i+1}: {ls[i]}' for i in sorted(indices)))
print(excerpt('soneflow/src/zwtv/stream/mod.rs',[(338,375),(538,578)]))
