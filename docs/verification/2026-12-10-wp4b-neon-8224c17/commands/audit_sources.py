import pathlib,json,re,subprocess,hashlib,difflib
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'repo/docs/verification/2026-12-10-wp4b-neon-8224c17';I=R/'inputs';commands=[]
def git(*a):
 p=subprocess.run(['git','-C',str(R/'repo'),*a],capture_output=True,text=True,encoding='utf-8');commands.append({'command':['git','-C','repo',*a],'exit_code':p.returncode,'output':p.stdout,'stderr':p.stderr});assert p.returncode in [0,1];return p.stdout
def save(name,x):(D/name).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
def func(txt,name):
 m=re.search(r'\bfn '+re.escape(name)+r'\s*\(',txt);assert m,name
 start=m.start();brace=txt.index('{',m.end());depth=1;i=brace+1
 while depth:
  if txt[i]=='{':depth+=1
  elif txt[i]=='}':depth-=1
  i+=1
 return txt[start:i]
rows=[]
for module in ['third_octave_levels','nonlinear_decay']:
 op=f'soneflow/src/zwtv/{module}/avx2.rs';np=f'soneflow/src/zwtv/{module}/simd_kernel_tests.rs';old=git('show','943c6f5:'+op);new=(R/'repo'/np).read_text()
 for name in re.findall(r'#\[test\]\s*fn (\w+)',new):
  a=func(old,name);b=func(new,name);rows.append({'old':f'zwtv::{module}::avx2::checked_tests::{name}','new':f'zwtv::{module}::simd_kernel_tests::{name}','old_path':op,'new_path':np,'old_asserts':len(re.findall(r'\bassert(?:_eq|_ne)?!',a)),'new_asserts':len(re.findall(r'\bassert(?:_eq|_ne)?!',b)),'old_body':a,'new_body':b})
op='soneflow/src/zwtv/batch_checked/tests.rs';a=func(git('show','943c6f5:'+op),'order5_batch_avx2_lane_isolation_tol_and_nl');b=func((R/'repo'/op).read_text(),'order5_batch_simd_lane_isolation_tol_and_nl');rows.append({'old':'zwtv::batch_checked::tests::order5_batch_avx2_lane_isolation_tol_and_nl','new':'zwtv::batch_checked::tests::order5_batch_simd_lane_isolation_tol_and_nl','old_path':op,'new_path':op,'old_asserts':len(re.findall(r'\bassert(?:_eq|_ne)?!',a)),'new_asserts':len(re.findall(r'\bassert(?:_eq|_ne)?!',b)),'old_body':a,'new_body':b})
assert len(rows)==11;save('tests-lists/renamed-test-bodies.json',rows)
for x in rows:
 p=D/'tests-lists'/(x['new'].split('::')[-1]+'.diff');p.write_text(''.join(difflib.unified_diff(x['old_body'].splitlines(True),x['new_body'].splitlines(True),fromfile='baseline',tofile='candidate')),encoding='utf-8')
# exact additions including new unsafe and attributes
patch=git('diff','--unified=0','943c6f5','8224c17','--','soneflow/src','soneflow/tests','soneflow-ffi/src','soneflow-py/src');file=None;line=0;added=[]
for l in patch.splitlines():
 if l.startswith('+++ b/'):file=l[6:]
 elif l.startswith('@@'):
  line=int(re.search(r'\+(\d+)',l)[1])-1
 elif l.startswith('+'):
  line+=1
  if re.search(r'\b(expect|allow|unsafe)\b|// SAFETY:',l):added.append({'file':file,'line':line,'text':l[1:]})
 elif not l.startswith('-'):line+=1
save('unsafe-added-lines.json',added)
newfiles=git('diff','--name-only','--diff-filter=A','943c6f5','8224c17','--','soneflow/src').splitlines();counts=[]
for f in newfiles:
 txt=(R/'repo'/f).read_text();counts.append({'file':f,'unsafe_blocks':len(re.findall(r'\bunsafe\s*\{',txt)),'safety_comments':len(re.findall(r'// SAFETY:',txt)),'attributes':[l for l in txt.splitlines() if re.search(r'#.*(?:expect|allow)\(',l)]})
save('unsafe-new-files.json',counts)
(D/'commands/internals-cfg.txt').write_text(git('grep','-n','feature = "internals"','8224c17','--','soneflow/src'),encoding='utf-8')
# ABI and Python hash constants: source-only snapshots used for comparison.
for ref in ['943c6f5','8224c17']:
 for f in ['soneflow-py/tests/test_smoke.py','soneflow-py/tests/test_sharpness.py','soneflow/tests/py_contract_dump.rs','soneflow/tests/hash_gate.rs']:
  txt=git('show',ref+':'+f);(D/'commands'/f'{ref}-{pathlib.Path(f).name}.txt').write_text(txt,encoding='utf-8')
save('commands/source-git-commands.json',commands)
print('11 renamed tests:',[(x['new'].split('::')[-1],x['old_asserts'],x['new_asserts']) for x in rows]);print('New file safety:',counts);print('Added exemptions:',[x for x in added if re.search(r'#.*(?:expect|allow)\(',x['text'])])

