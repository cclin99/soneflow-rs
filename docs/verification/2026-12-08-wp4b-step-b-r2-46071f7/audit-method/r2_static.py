from r2_run import *
import re,hashlib,json,textwrap
paths=['soneflow/src/zwtv/stream/sharpness_tests.rs','soneflow/src/zwtv/stream/test_stream_hooks.rs','soneflow/src/zwtv/stream/mod.rs','soneflow/src/zwtv/stream/emitter.rs','soneflow/src/zwtv/stream/tol_stage.rs','soneflow/tests/hash_gate.rs','soneflow/tests/simd_parity.rs','soneflow/tests/common/mod.rs','soneflow/src/numeric_guard/test_env.rs','.github/workflows/wp4b-neon-red.yml','.github/workflows/ci.yml']
sha=lambda b:hashlib.sha256(b).hexdigest()
(OUT/'source-hashes.json').write_text(json.dumps({p:sha((REPO/p).read_bytes()) for p in paths},indent=2),encoding='utf-8')
def function(src,name):
 start=src.index('fn '+name+'('); brace=src.index('{',start); depth=1;i=brace+1
 while depth:
  if src[i]=='{':depth+=1
  if src[i]=='}':depth-=1
  i+=1
 return textwrap.dedent(src[brace+1:i-1]).strip()
a=(REPO/paths[0]).read_text();b=(REPO/'soneflow/tests/simd_parity.rs').read_text()
checks={n:function(a,n)==function(b,n) for n in ['lcg','synthetic_signals','end_to_end_signals']};assert all(checks.values())
# Both FS definitions 48_000.0; only wrapper indentation / visibility differs.
checks['FS_same']=bool(re.search(r'const FS: f64 = 48_000\.0;',a) and re.search(r'const FS: f64 = 48_000\.0;',b))
head=(REPO/'soneflow/tests/hash_gate.rs').read_text();base=subprocess.check_output(['git','show','ba5c85c:soneflow/tests/hash_gate.rs'],cwd=REPO,text=True)
checks['all_frozen_constants_prefix_identical']=head[:head.index('fn run_hashes')]==base[:base.index('fn run_hashes')]
y=(REPO/'.github/workflows/wp4b-neon-red.yml').read_text();yb=subprocess.check_output(['git','show','ba5c85c:.github/workflows/wp4b-neon-red.yml'],cwd=REPO,text=True)
stripcomments=lambda s:'\n'.join(l for l in s.splitlines() if not l.lstrip().startswith('#'))
checks['workflow_noncomment_exact_equal']=stripcomments(y)==stripcomments(yb)
checks['new_lint_exemptions']=re.findall(r'^\+.*#\[\s*(?:allow|expect)\b', (OUT/'logs/diff.txt').read_text(),re.M)
checks['new_unsafe_lines']=re.findall(r'^\+.*\bunsafe\b',(OUT/'logs/diff.txt').read_text(),re.M)
checks['record_point_unchanged']=subprocess.check_output(['git','diff','ba5c85c','46071f7','--','soneflow/src/zwtv/stream/emitter.rs'],cwd=REPO)==b''
(OUT/'static-checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
# Exact line-numbered scope of source review; no material data paths opened.
regions={paths[0]:[(70,160),(220,250),(990,1176)],paths[1]:[(130,150),(185,250)],paths[2]:[(38,47),(150,180),(675,684)],paths[3]:[(435,445)],paths[4]:[(230,250)],'soneflow/tests/hash_gate.rs':[(185,350)],'soneflow/tests/common/mod.rs':[(135,164)],'soneflow/src/numeric_guard/test_env.rs':[(320,365)]}
lines=[]
for p,rs in regions.items():
 s=(REPO/p).read_text().splitlines();lines.append('\nFILE '+p)
 for lo,hi in rs:
  lines.extend(f'{i}: {s[i-1]}' for i in range(lo,min(hi,len(s))+1))
(OUT/'source-review-excerpts.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Red list unchanged entries refer to unchanged files; G7 and R13 reviewed separately.
old=(ROOT/'inputs/IMPLEMENTATION-REPORT-B.md').read_text();sec=old.split('## 6. ARM')[1].split('### 6.4')[0]
ids=re.findall(r'^\| (G\d+|R\d+) \|',sec,re.M)
assert len(ids)==22 and len(set(ids))==22
(OUT/'red-list-audit.json').write_text(json.dumps({'frozen_ids':ids,'changed':['G7'],'added':['R13'],'counts':{'guard':10,'2a':3,'2b':10,'total':23,'lib_per_feature':12},'basis':'Diff changes only G7 source, cfg(test) recorder storage and new R13; existing T9 asserts augmented, earlier tests not changed. R13 in both feature builds on both ARM architectures; no additional ARM-pass test.'},indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2))
