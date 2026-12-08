from r2_run import *
import json,re,difflib
old=OUT/'hash-comparison.json';(OUT/'hash-comparison-v1.json').write_bytes(old.read_bytes())
results=json.loads(old.read_text())
for dump in ['0','1']:
 def normalize(text):
  lines=[]
  for line in text.splitlines():
   if re.match(r'^\s*(Compiling |Finished |Running |Blocking waiting for file lock on build directory$)',line):continue
   lines.append(re.sub(r'finished in [0-9.]+s','finished in <elapsed>',line))
  return '\n'.join(lines)+'\n'
 a=normalize((OUT/'logs'/f'hash-base-{dump}.txt').read_text());b=normalize((OUT/'logs'/f'hash-head-{dump}.txt').read_text())
 (OUT/f'hash-normalized-v2-{dump}.diff').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='base normalized v2',tofile='head normalized v2')),encoding='utf-8')
 for label,t in [('base',a),('head',b)]: (OUT/f'hash-normalized-v2-{label}-{dump}.txt').write_text(t,encoding='utf-8')
 results[dump]['normalized_equal']=a==b
 results[dump]['normalization']='drop Cargo Compiling/Finished/Running and exact Blocking waiting for file lock on build directory metadata; replace harness elapsed duration only; preserve all other lines, order, whitespace and values'
 results[dump]['v1_difference']='Only HEAD Cargo build-directory lock-wait line; retained in hash-normalized-{dump}.diff and hash-comparison-v1.json'.replace('{dump}',dump)
old.write_text(json.dumps(results,indent=2),encoding='utf-8')
print(results)
p=TMP/'r2_reports.py';t=p.read_text();t=t.replace('sharpness_tests.rs:1170\' in t','sharpness_tests.rs:1170\' in t')
t=t.replace('hash-normalized-*.diff','hash-normalized-v2-*.diff').replace('Cargo Compiling/Finished/Running metadata','Cargo Compiling/Finished/Running/build-lock-wait metadata').replace('Cargo Compiling/Finished/Running metadata','Cargo Compiling/Finished/Running/build-lock-wait metadata')
t=t.replace('只剔除 Cargo Compiling/Finished/Running metadata','只剔除 Cargo Compiling/Finished/Running/build-lock-wait metadata')
p.write_text(t,encoding='utf-8')
