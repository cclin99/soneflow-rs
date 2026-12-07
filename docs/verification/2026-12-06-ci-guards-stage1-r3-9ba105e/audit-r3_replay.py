from r3_common import *
ci=S/'.github/workflows/ci.yml'; original=ci.read_text(encoding='utf-8'); results=[]
for ix,d in enumerate(prior,1):
 for diff in sorted(d.glob('*-mutation.diff')):
  name=f'replay-r{ix}-'+diff.stem.removesuffix('-mutation'); text=diff.read_text(encoding='utf-8'); added=re.findall(r'Added empty file: ([^\r\n]+)',text)
  patch=text.split('Added empty file:')[0]; write(name+'-mutation.diff',text)
  ci.write_text(original,encoding='utf-8')
  apply=None
  if patch.strip():
   patchfile=W/'tmp/current-r3.patch';patchfile.write_text(patch,encoding='utf-8')
   apply,_=run(name+'-apply',['git','apply',patchfile],S);assert apply==0,name
  for f in added:
   path=S/f;assert not path.exists(); path.write_bytes(b'')
  code,_=run(name,[P,'tools/ci_test_lists.py','--check'],S)
  results.append(dict(name=name,origin=str(diff.relative_to(R)),source_sha256=hashlib.sha256(diff.read_bytes()).hexdigest(),apply_exit=apply,added_empty_files=added,empty_file_method='explicit Path.write_bytes after textual Added empty file metadata' if added else None,exit_code=code,expected=[1,2],passed=code in [1,2]))
  for f in added:(S/f).unlink()
# Three original empty-file canaries had no diff files. Replay from their structured mutation ledger too.
for item in json.loads((prior[0]/'mutations.json').read_text()):
 if item['ci_text_changed']:continue
 name='replay-r1-'+item['name'];f=item['added_empty_file'];ci.write_text(original,encoding='utf-8');(S/f).write_bytes(b'');write(name+'-mutation.diff','Added empty file: '+f+'\n')
 code,_=run(name,[P,'tools/ci_test_lists.py','--check'],S);results.append(dict(name=name,origin='round1/mutations.json',added_empty_files=[f],exit_code=code,expected=[1,2],passed=code in [1,2]));(S/f).unlink()
ci.write_text(original,encoding='utf-8');write('replay-results.json',results)
print('REPLAY TOTAL',len(results),'PASS',sum(r['passed'] for r in results),flush=True)

