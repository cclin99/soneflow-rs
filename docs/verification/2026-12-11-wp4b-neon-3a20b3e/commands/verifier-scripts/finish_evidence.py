from audit import *
R1=ROOT/'inputs/round1/2026-12-10-wp4b-neon-8224c17'
old=json.loads((R1/'function-metrics.json').read_text());new=json.loads((OUT/'function-metrics.json').read_text())
wanted={'advance_sample_checked','nonlinear_with_backend','levels_with_backend'}
selected=[]
for r in new:
 if r['name'] in wanted and r['file'].startswith('soneflow/src/'):
  prior=[o for o in old if (o['file'],o['name'])==(r['file'],r['name'])]
  assert len(prior)==1 and all(prior[0][k]==r[k] for k in ['cc','ploc','start','test'])
  selected.append({k:r[k] for k in ['file','name','start','cc','ploc','test']})
assert len(selected)==3
write('metrics-comparison.json',{'same_as_round1':True,'functions':selected})
extracts=[]
targets={'arch':['python tools/fnmetrics.py --check','python tools/arch_check.py --crap'], 'tools':['python tools/ci_test_lists.py --check']}
for platform in ['ubuntu-latest','windows-latest','ubuntu-24.04-arm','macos-15']:targets['test ('+platform+')']=['cargo clippy --all-targets']
for job,patterns in targets.items():
 jid=jobs(NEW)[job][0];lines=(NEW/f'job-{jid}.log').read_text(encoding='utf-8-sig').splitlines()
 for i,l in enumerate(lines):
  if '##[group]Run ' in l and any(x in l for x in patterns):
   end=next((j for j in range(i+1,len(lines)) if '##[group]Run ' in lines[j] or 'Post job cleanup.' in lines[j]),len(lines))
   extracts.append({'job':job,'id':jid,'start_line':i+1,'end_line':end,'text':'\n'.join(clean(x) for x in lines[i:end])})
write('ci-required-step-outputs.json',extracts)
assert len([e for e in extracts if e['job']=='arch'])==2
assert len([e for e in extracts if e['job']=='tools'])==1
for job in targets:
 if job.startswith('test ('):assert len([e for e in extracts if e['job']==job])==2
for job in ['arch','coverage-aarch64']:
 sets=[]
 for base in [OLD,NEW]:
  jid=jobs(base)[job][0];s=clean((base/f'job-{jid}.log').read_text(encoding='utf-8-sig'))
  sets.append(sorted(re.findall(r'^test (\S+)(?: - should panic)? \.\.\. ignored(?:,.*)?$',s,re.M)))
 assert sets[0]==sets[1]
 write('tests-lists/ignored-'+job+'.json',{'old':sets[0],'new':sets[1],'equal':True})
files=['ASTRA-BRIEF-G2.md','inputs/INPUTS-MANIFEST.sha256','inputs/plan-wp4b.md','inputs/plan-stage-g.md','inputs/prereg.md','inputs/user-local-report.md','inputs/fix/plan-g9fix.md','inputs/fix/IMPLEMENTATION-REPORT-G9fix.md']
source={p:sh(ROOT/p) for p in files}
for p in [R1/'report.md',R1/'report.zh-TW.md',R1/'coverage/functions.md']:source[p.relative_to(ROOT).as_posix()]=sh(p)
write('source-hashes.json',source)
run('050-final-tracked-diff',['git','diff','--exit-code',C,'--'])
run('051-final-status',['git','status','--short'])
run('052-final-head',['git','rev-parse','HEAD'])
raw=subprocess.run(['git','show',C+':soneflow/src/zwtv/batch_checked/tests.rs'],cwd=REPO,capture_output=True,check=True).stdout
assert b'\r' not in raw
import tarfile
for f in ['levels.rs','avx2.rs']:
 raw=subprocess.run(['git','show',C+':soneflow/src/zwtv/batch_checked/'+f],cwd=REPO,capture_output=True,check=True).stdout
 restored=(ROOT/'redlight/soneflow/src/zwtv/batch_checked'/f).read_bytes()
 with tarfile.open(ROOT/'redlight.tar') as archive: archived=archive.extractfile('soneflow/src/zwtv/batch_checked/'+f).read()
 assert archived==restored and raw==restored.replace(b'\r\n',b'\n')
write('source-integrity.json',{'HEAD':C,'tracked_diff_empty':True,'redlight_sources_restored':True,'tests_blob_CR_bytes':0})
for name in ['verify_inputs.py','audit.py','local_checks.py','static_checks.py','redlight.py','lists_checks.py','finish_evidence.py']:
 write('commands/verifier-scripts/'+name,(ROOT/'tmp'/name).read_text())
write('commands/000-input-integrity.log','COMMAND: python tmp/verify_inputs.py\nCWD: '+str(ROOT)+'\nEXIT: 0\nbrief 8584c173f2ea97ebd2fa15105e1fb89ccf15c238b6d7c4dd77046102c1f82f12\nmanifest 289ad51008555557f7607334b6cf427d5a93834c85e3285265e3ac8826bc5cb1\n2347 files, 0 mismatches\n')
write('commands/053-analysis-scripts.log','Commands run from acceptance workspace, PowerShell; Python subprocess runners preserve argv, cwd, child-only environment, exit and complete output.\npython tmp/audit.py: EXIT 0, P3 PASS, 64 raw hash lines / 60 unique per-job lines, 8 asserted lines.\npython tmp/local_checks.py: EXIT 0, all 15 child checks EXIT 0.\npython tmp/redlight.py: EXIT 0, original EXIT 0, scalar EXIT 101, AVX2 EXIT 101 (required outcomes).\npython tmp/static_checks.py: EXIT 0, coverage and mac provenance PASS.\npython tmp/lists_checks.py: EXIT 0, 10 comparisons PASS.\npython tmp/finish_evidence.py: EXIT 0, metrics and source integrity PASS.\n')
write('commands/procedural-corrections.md','''# Verifier procedure corrections

The first audit helper created two delivery log files before checking git status. Status correctly showed only those two new evidence files. The verifier moved that exact evidence directory into tmp, confirmed the tracked candidate was unchanged, and reran P3 with all logs outside repo. The successful preflight status is commands/002-status.log. No candidate file was repaired.

The checkout parser initially assumed the Unix git executable spelling and did not match the quoted Windows git.exe command. It was corrected to recognize the command suffix and then independently validated all 19 checkout SHAs. This was a parser failure, not a mismatched checkout.

The coverage parser initially assumed every entry belonged to soneflow/src; soneflow-ffi entries required stripping the common CI root instead. The displayed coverage unit was corrected to percent before final evidence generation. Both final 86-name alignment and coverage thresholds were checked after correction.

The maclist clone first exited 128 with CreateFileMapping Win32 error 5. The same local clone was approved for sandbox-external execution and exited 0 (040b). Fetch and all provenance checks then succeeded; environment blockers: zero.

No acceptance threshold, source content, inputs or brief was altered for these corrections. Mutation warnings (scalar: signal_slice,row; AVX2: signal_slice,out,n) follow from replacing the replay call with Ok(fresh); the mutation binaries compiled and then failed the required assertion. No cargo-fix suggestion was executed.
''')
print('FINAL EVIDENCE PASS',selected)
