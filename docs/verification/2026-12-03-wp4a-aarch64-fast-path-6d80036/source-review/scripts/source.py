from run import *
import re,difflib
fixed=['soneflow/public-api.txt','soneflow-ffi','soneflow-py','soneflow/tests','soneflow/benches','soneflow/Cargo.toml','Cargo.toml','Cargo.lock','soneflow/src/lib.rs','soneflow/src/internals.rs','soneflow/src/zwtv/third_octave_levels/avx2.rs','soneflow/src/zwtv/nonlinear_decay/avx2.rs','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md','.github/workflows/ci.yml']
run('fixed-zero-diff',['git','diff','--exit-code','48782cd','6d80036','--']+fixed,cwd='repo')
for name,paths in [('scope',['soneflow','soneflow-ffi','soneflow-py','tools','.github','README.md','README.zh-TW.md','CHANGELOG.md','docs/ROADMAP.md','docs/ROADMAP.zh-TW.md']),('source',['soneflow/src']),('docs',['README.md','README.zh-TW.md','docs/ROADMAP.md','docs/ROADMAP.zh-TW.md','CHANGELOG.md']),('avx2-rules',['soneflow/src/zwtv/batch_checked/avx2.rs','tools/arch_rules.toml'])]:
 args=['git','diff']+(['--stat'] if name=='scope' else [])+['48782cd','6d80036','--']+paths
 p=run('diff-'+name,args,cwd='repo');(OUT/'source-review'/f'{name}.diff').write_text(p.stdout)
run('call-sites',['git','grep','-n','-E','unit_qualified|capture_unit_env|read_unit_env|restore_unit_env','--','soneflow/src'],cwd='repo')
def show(rev,path):return subprocess.check_output(['git','show',rev+':'+path],cwd=ROOT/'repo',text=True,encoding='utf-8')
old=show('48782cd','soneflow/src/zwtv/stream/fast_x86.rs');new=show('6d80036','soneflow/src/zwtv/stream/fast.rs')
(OUT/'source-review/fast-rename.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='48782cd/fast_x86.rs',tofile='6d80036/fast.rs')))
bits=[22,23,8,9,10,11,12,15,25,1,0,2];mask=sum(1<<b for b in bits)
assert mask==0x02c09f07 and all(mask&(1<<b)==0 for b in [24,19,26])
(OUT/'source-review/mask.json').write_text(json.dumps(dict(disqualifying_bits=bits,mask=hex(mask),excluded_bits=[24,19,26]),indent=2))
# Per-test assertion inventory, supplemented by full changed-expression review.
def functions(text):
 # test functions are top level within their module, four-space or zero-space fn.
 out={}; lines=text.splitlines(True)
 for m in re.finditer(r'(?m)^\s*fn\s+(\w+)\s*\(',text):
  prefix=text[max(0,m.start()-100):m.start()]
  # include helpers also: stronger conservation inventory; brace count adequate for these inspected files.
  start=text.find('{',m.end());depth=1;i=start+1
  while i<len(text) and depth:
   if text[i]=='{':depth+=1
   elif text[i]=='}':depth-=1
   i+=1
  body=text[start:i];out[m.group(1)]=len(re.findall(r'\b(?:assert|assert_eq|assert_ne|debug_assert|debug_assert_eq|debug_assert_ne)!',body))
 return out
inventory={}
for path in ['soneflow/src/zwtv/stream/tests.rs','soneflow/src/zwtv/batch_checked/tests.rs']:
 a=functions(show('48782cd',path));b=functions(show('6d80036',path));inventory[path]={n:{'old':c,'new':b.get(n),'not_reduced':b.get(n,-1)>=c} for n,c in a.items() if c}
assert all(x['not_reduced'] for f in inventory.values() for x in f.values())
(OUT/'source-review/assertion-counts.json').write_text(json.dumps(inventory,indent=2))
print('mask',hex(mask),'assertion inventory',sum(len(f) for f in inventory.values()),'functions; none reduced')
