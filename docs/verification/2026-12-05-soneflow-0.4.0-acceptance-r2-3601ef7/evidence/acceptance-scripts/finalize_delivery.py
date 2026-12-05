import hashlib,re,datetime
sys.path.insert(0,str(REPO/'tools'));import redact_paths
before=json.loads((E/'mutation-command.json').read_text());before_selection=json.loads((E/'mutation-selection.json').read_text())['selected']
# All prose and command appendices must be final before invoking this script.
checks=[]
def redact_call(name,args):
 p=subprocess.run([PY,'tools/redact_paths.py',*args],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 output=p.stdout.decode('utf-8');safe=redact_paths.redact_text(output)[0];(E/(name+'.log')).write_text(safe,encoding='utf-8')
 row={'name':name,'cwd':'<WORK_DIR>/repo','argv':[ '<WORK_DIR>/venv-py/Scripts/python.exe','tools/redact_paths.py',*[str(a).replace(str(ROOT),'<WORK_DIR>') for a in args]],'exit':p.returncode,'tail':safe.splitlines()[-15:]};checks.append(row)
 with (OUT/'commands.md').open('a',encoding='utf-8') as f:f.write('\n## '+name+'\n\ncwd: `<WORK_DIR>/repo`\n\n```json\n'+json.dumps(row['argv'])+'\n```\n\nexit: '+str(p.returncode)+'\n\n```text\n'+'\n'.join(row['tail'])+'\n```\n')
 assert p.returncode==0 and 'skipped' not in output.lower() and 'warning' not in output.lower(),row
 return output
redact_call('redaction-normal',[str(OUT)])
strict=redact_call('redaction-strict',['--check','--strict',str(OUT)]);assert strict.strip()=='clean'
after=json.loads((E/'mutation-command.json').read_text())
for flag in ['--re','--exclude-re']:
 assert after['argv'][after['argv'].index(flag)+1]==before['argv'][before['argv'].index(flag)+1]
assert [x for x in before['argv'] if x.startswith('--cargo-arg=')]==[x for x in after['argv'] if x.startswith('--cargo-arg=')]
assert after['argv'][after['argv'].index('--')+1:]==before['argv'][before['argv'].index('--')+1:]
assert json.loads((E/'mutation-selection.json').read_text())['selected']==before_selection
(E/'mutation-command-redaction-check.json').write_text(json.dumps({'phase':'after actual normal redaction and strict check','filter_regex_unchanged':True,'build_test_whitelist_unchanged':True,'test_no_fail_fast_unchanged':True,'selected_names_unchanged':True,'selected_count':60,'path_placeholders_are_intentional':True},indent=2),encoding='utf-8')
files=[p for p in OUT.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256'];formats={};bad=[];replacements=[]
for p in files:
 data=p.read_bytes()
 try:text=data.decode('utf-8-sig')
 except UnicodeDecodeError:bad.append(str(p.relative_to(OUT)));continue
 if b'\0' in data or data.startswith((b'PK\x03\x04',b'MZ')):bad.append(str(p.relative_to(OUT)))
 if '\ufffd' in text:replacements.append(str(p.relative_to(OUT)))
 formats[p.suffix or '<no suffix>']=formats.get(p.suffix or '<no suffix>',0)+1
assert not bad and not replacements,{'bad':bad,'replacement_chars':replacements}
report={'stage':'final delivery','redaction':checks,'strict_clean':True,'skipped':0,'warnings':0,'utf8_files_checked_before_this_summary':len(files),'extensions':formats,'binary_zip_non_utf8':[],'replacement_char_files':[],'regex_and_whitelist_preserved':True,'note':'Original input/output/binary hashes retain original meaning. MANIFEST is generated after all redaction and hashes delivered bytes.'}
(E/'delivery-checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
strict=redact_call('redaction-final-strict',['--check','--strict',str(OUT)]);assert strict.strip()=='clean'
# Final check output and command appendix contain only generic placeholders/clean; verify in memory.
for p in OUT.rglob('*'):
 if p.is_file() and p.name!='MANIFEST.sha256':assert redact_paths.redact_text(p.read_text(encoding='utf-8-sig'))[1]==0,str(p)
files=sorted(p for p in OUT.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256');manifest=OUT/'MANIFEST.sha256';manifest.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(OUT).as_posix()+'\n' for p in files),encoding='utf-8')
entries=[l.split('  ',1) for l in manifest.read_text().splitlines()];listed={p for _,p in entries};actual={p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file() and p!=manifest};missing=[p for _,p in entries if not (OUT/p).is_file()];mismatch=[p for h,p in entries if (OUT/p).is_file() and hashlib.sha256((OUT/p).read_bytes()).hexdigest()!=h];unlisted=sorted(actual-listed);assert not missing and not mismatch and not unlisted
proof={'entries':len(entries),'missing':missing,'mismatch':mismatch,'unlisted':unlisted,'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'strict_clean':True,'strict_exit':0};(ROOT/'tmp-r2/final-integrity.json').write_text(json.dumps(proof,indent=2),encoding='utf-8');print(json.dumps(proof))
