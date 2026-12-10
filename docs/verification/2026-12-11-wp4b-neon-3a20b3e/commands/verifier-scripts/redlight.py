from audit import *
run('030-archive',['git','archive','--format=tar','--output=../redlight.tar',C])
red=ROOT/'redlight';red.mkdir(exist_ok=True)
run('031-extract',['C:/Windows/System32/tar.exe','-xf',str(ROOT/'redlight.tar'),'-C',str(red)],cwd=ROOT)
cmd=['cargo','test','-p','soneflow','--lib','--','--exact',TEST]
def test(tag):
 return run('032-'+tag,cmd,cwd=red,env={'REQUIRE_AVX2':'1','CARGO_TARGET_DIR':str(ROOT/('target-red-'+tag))},expect=(0,) if tag=='original' else (101,))
s=test('original');assert '1 passed; 0 failed' in s
changes=[]
for tag,file,old in [
 ('scalar','levels.rs','levels_scalar_checked_from_snapshot(fresh, 0, 0, 0, signal_slice, band, row)'),
 ('avx2','avx2.rs','unsafe { levels_checked_from_snapshot(fresh, 0, 0, 0, signal_slice, group, out, n) }')]:
 p=red/'soneflow/src/zwtv/batch_checked'/file
 original=p.read_bytes();t=original.decode('utf-8');assert t.count(old)==1
 line=t[:t.index(old)].count('\n')+1
 p.write_bytes(t.replace(old,'Ok(fresh)').encode('utf-8'))
 try:
  s=test(tag);assert 'FAILED' in s and '0 passed; 1 failed' in s
  changes.append({'variant':tag,'file':'soneflow/src/zwtv/batch_checked/'+file,'line':line,'replacement':'Ok(fresh)','exit':101,'assertion':s[s.index('---- '+TEST):s.index('failures:',s.index('---- '+TEST))]})
 finally:p.write_bytes(original)
write('redlight/changes.json',changes)
for tag in ['original','scalar','avx2']:
 write('redlight/'+tag+'.log',(OUT/('commands/032-'+tag+'.log')).read_text())
