import hashlib,re,shutil,collections
src=ROOT/'tmp-r2/mutation-compliant/mutants.out';result=json.loads((src/'outcomes.json').read_text());assert result['end_time'] is not None
mut=[o for o in result['outcomes'] if isinstance(o['scenario'],dict)];selected=json.loads((E/'mutation-selection.json').read_text())['selected'];names=[o['scenario']['Mutant']['name'] for o in mut];assert sorted(names)==sorted(selected) and len(names)==60 and len(set(names))==60
required={'--lib','--test=sharpness','--test=stream_sharpness','--test=hash_gate','--test=api_errors'};phase_count=0
md=['# Mutation subprocess commands','', 'cwd for every command: `<WORK_DIR>/mut2`. Each phase below records its natural status, exact argv and captured output tail. All build/test commands are restricted to the five allowed targets.','']
for outcome in result['outcomes']:
 name='Unmutated baseline' if outcome['scenario']=='Baseline' else outcome['scenario']['Mutant']['name']
 log=(src/outcome['log_path']).read_text(encoding='utf-8');lines=log.splitlines();starts=[i for i,l in enumerate(lines) if l.startswith('*** ') and 'cargo.exe test ' in l];assert len(starts)==len(outcome['phase_results'])
 md+=['## '+name,'', 'Summary: '+outcome['summary'],'']
 for ix,phase in enumerate(outcome['phase_results']):
  args=phase['argv'];selectors={x for x in args if x=='--lib' or x.startswith('--test=')};assert selectors==required and '--offline' in args
  expected=['test']+(['--no-run'] if phase['phase']=='Build' else [])+['--verbose','--package=soneflow@0.4.0','--lib','--test=sharpness','--test=stream_sharpness','--test=hash_gate','--test=api_errors','--offline']+(['--no-fail-fast'] if phase['phase']=='Test' else []);assert args[1:]==expected,args
  assert phase['phase']=='Build' or '--no-fail-fast' in args
  assert '--workspace' not in args and '--all-targets' not in args
  phase_count+=1;end=starts[ix+1] if ix+1<len(starts) else len(lines);chunk=lines[starts[ix]+1:end];tail=chunk[-12:]
  md+=['### '+phase['phase'],'','```json',json.dumps(args),'```','', 'Status: `'+json.dumps(phase['process_status'])+'`; duration: '+str(phase['duration'])+' s','', '```text','\n'.join(tail),'```','']
(E/'mutation-phase-commands.md').write_text('\n'.join(md),encoding='utf-8')
raw={}
for source,label in [(src,'mutants.out'),(ROOT/'tmp-r2/mutation/mutants.out','interrupted-mutants.out')]:
 for p in sorted(source.rglob('*')):
  if not p.is_file() or p.name=='lock.json':continue
  data=p.read_bytes();data.decode('utf-8');assert b'\0' not in data and not data.startswith(b'PK\x03\x04')
  relative=p.relative_to(source);dest=E/label/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);raw[label+'/'+relative.as_posix()]=hashlib.sha256(data).hexdigest()
(E/'mutation-original-output-hashes.json').write_text(json.dumps({'meaning':'SHA-256 of original local tool text before delivery redaction; delivery MANIFEST hashes redacted copies. Transient lock.json omitted.','sha256':raw},indent=2),encoding='utf-8')
summary={'counts':{k:result[k] for k in ['total_mutants','caught','missed','unviable','timeout']},'all_selected_names_exactly_once':True,'phase_count':phase_count,'all_build_and_test_whitelists_verified':True,'all_offline':True,'all_test_no_fail_fast':True,'start_time':result['start_time'],'end_time':result['end_time'],'cargo_mutants_version':result['cargo_mutants_version'],'outcomes':[{'name':o['scenario']['Mutant']['name'],'summary':o['summary'],'log':'mutants.out/'+o['log_path'],'diff':'mutants.out/'+o['diff_path'],'phase_statuses':[{'phase':p['phase'],'status':p['process_status'],'duration':p['duration']} for p in o['phase_results']]} for o in mut]}
(E/'mutation-audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary['counts']));print('Every actual phase command verified:',phase_count)
