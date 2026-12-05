import hashlib
args=json.loads((ROOT/'tmp-r2/mutation-args.json').read_text());args=[x for x in args if x not in ['--list','--json']];at=args.index('--');args[at:at]=['--no-shuffle','--jobs','1','--output',str(ROOT/'tmp-r2/mutation'),'--caught','--unviable']
spec={'status':'NOT RUN: explicit quiet-machine confirmation still required','cwd':str(ROOT/'mut2/soneflow'),'argv':args,'environment':{'TEMP':str(ROOT/'tmp-r2'),'TMP':str(ROOT/'tmp-r2'),'CARGO_TARGET_DIR':str(ROOT/'mut2-target'),'CARGO_NET_OFFLINE':'true','HASH_GATE_DUMP_ONLY':'unset'},'selected_count':60,'selected_names_sha256':hashlib.sha256(json.dumps(sorted(json.loads((E/'mutation-selection.json').read_text())['selected']),ensure_ascii=False).encode()).hexdigest(),'launcher':str(ROOT/'venv-py/Scripts/python.exe')+' '+str(ROOT/'tmp-r2/runner.py')+' mutate.py'}
(ROOT/'tmp-r2/mutation-launch.json').write_text(json.dumps(spec,indent=2),encoding='utf-8');(E/'mutation-command.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
# Test only the transformation in memory, not the product or mutation run.
sys.path.insert(0,str(REPO/'tools'));import redact_paths
clean,n=redact_paths.redact_text(json.dumps(spec));changed=json.loads(clean)
for flag in ['--re','--exclude-re']:
 i=args.index(flag)+1;assert changed['argv'][i]==args[i]
assert changed['argv'][changed['argv'].index('--')+1:]==args[args.index('--')+1:]
(E/'mutation-command-redaction-check.json').write_text(json.dumps({'phase':'in-memory preflight; repeat after actual final redaction','filter_regex_unchanged':True,'test_whitelist_unchanged':True,'selected_count':60,'same_names_as_first_round':True,'intentional_path_substitutions':n},indent=2),encoding='utf-8')
print('Prepared exact foreground mutation command; redaction preserves regex and whitelist.')
