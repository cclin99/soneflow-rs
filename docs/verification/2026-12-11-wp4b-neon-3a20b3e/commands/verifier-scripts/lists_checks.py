from audit import *
R1=ROOT/'inputs/round1/2026-12-10-wp4b-neon-8224c17'
comparisons=[]
def compare(label,old,new):
 assert old<=new and new-old=={TEST},(label,len(old),len(new),sorted(old-new),sorted(new-old))
 comparisons.append({'label':label,'old_count':len(old),'new_count':len(new),'removed':sorted(old-new),'added':sorted(new-old),'PASS':True})
def listing(p,strict=False):
 lines=p.read_text(encoding='utf-8-sig').splitlines()
 if strict:assert all(not l or l.endswith(': test') for l in lines),str(p)
 names=[l[:-6] for l in lines if l.endswith(': test')]
 assert names and len(set(names))==len(names),str(p)
 return set(names)
def artifact(base,platform):
 p=base/f'artifacts/test-list-test-{platform}/lib.jsonl'
 rows=[json.loads(l) for l in p.read_text().splitlines()]
 assert all(not r['ignored'] for r in rows)
 names=[r['test'] for r in rows];assert len(set(names))==len(names)
 return set(names)
def liblog(base,job):
 p=base/f'job-{jobs(base)[job][0]}.log';s=clean(p.read_text(encoding='utf-8-sig'))
 start=s.index('Running unittests src/lib.rs');end=s.index('test result:',start)
 section=s[start:end]
 names=re.findall(r'^test (\S+)(?: - should panic)? \.\.\. ok$',section,re.M)
 summary=s[end:].splitlines()[0];m=re.search(r'(\d+) passed; 0 failed; 0 ignored;',summary)
 assert m and int(m[1])==len(names) and len(set(names))==len(names),(job,summary,len(names))
 return set(names)
local={}
for feature,tag in [('default','011'),('internals','012')]:
 old=listing(R1/f'commands/{tag}-lib-new-{feature}.log');new=listing(OUT/f'commands/{tag}-lib-new-{feature}.log')
 compare('local x86_64 '+feature,old,new);local[feature]=(old,new)
 for base,sets in [(ROOT/'inputs/fix/G9fix-baseline',old)]:
  candidates=list(base.glob('*'+feature+'*'))
  for p in candidates:
   if p.is_file() and ': test' in p.read_text(encoding='utf-8-sig'):assert listing(p)==sets
for platform in ['ubuntu-latest','windows-latest','ubuntu-24.04-arm','macos-15']:
 old,new=artifact(OLD,platform),artifact(NEW,platform);compare(platform+' default CI',old,new)
 if platform in ['ubuntu-latest','windows-latest']:assert (old,new)==local['default']
 ignored=[]
 for base in [OLD,NEW]:
  rows=[]
  for p in (base/f'artifacts/test-list-test-{platform}').glob('*.jsonl'):
   rows.extend((r['src'],r['test']) for line in p.read_text().splitlines() if (r:=json.loads(line))['ignored'])
  ignored.append(sorted(rows))
 assert ignored[0]==ignored[1],(platform,ignored)
 write('tests-lists/ignored-'+platform+'.json',{'old':ignored[0],'new':ignored[1],'equal':True})
for label,job in [('x86_64 internals CI','arch'),('ubuntu-24.04-arm internals CI','coverage-aarch64')]:
 old,new=liblog(OLD,job),liblog(NEW,job);compare(label,old,new)
 if job=='arch':assert (old,new)==local['internals']
mac=ROOT/'inputs/maclist-48585680811/lib-lists-macos-15';oldmac=ROOT/'inputs/round1-g3b/lib-lists-macos-15'
for feature in ['default','internals']:
 old=listing(mac/f'{P}-{feature}.txt',True);new=listing(mac/f'{C}-{feature}.txt',True)
 compare('macos-15 '+feature+' real lib lists',old,new)
 if feature=='default':assert (old,new)==(artifact(OLD,'macos-15'),artifact(NEW,'macos-15'))
 for suffix in [feature,feature+'-ignored']:
  p=mac/f'{P}-{suffix}.txt';assert p.read_bytes()==(oldmac/p.name).read_bytes()
 for commit in [P,C]:assert (mac/f'{commit}-{feature}-ignored.txt').read_bytes()==b''
for tag in ['013-lib-ignored-default','014-lib-ignored-internals']:
 s=(OUT/f'commands/{tag}.log').read_text();assert not any(l.endswith(': test') for l in s.splitlines()) and '0 tests, 0 benchmarks' in s
write('tests-lists/comparisons.json',comparisons)
md='# Test-set comparisons / 測試集合比較\n\nAll rows: old subset of new; exactly one addition; no removal. Addition: `'+TEST+'`.\n\n|Source|Old|New|Result|\n|---|---:|---:|---|\n'
for r in comparisons:md+=f"|{r['label']}|{r['old_count']}|{r['new_count']}|PASS|\n"
write('tests-lists/comparisons.md',md)
write('tests-lists/sets.json',{feature:{'old':sorted(v[0]),'new':sorted(v[1])} for feature,v in local.items()})
print('LISTS PASS',json.dumps(comparisons))
