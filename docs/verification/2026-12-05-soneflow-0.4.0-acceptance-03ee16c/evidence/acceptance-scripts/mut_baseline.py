import re
allmut=json.loads((E/'mutation-list-all.log').read_text()); omitted=[allmut[2]['name'],allmut[61]['name']]
args=json.loads((ROOT/'tmp/mutation-list-args.json').read_text());at=args.index('--');args[at:at]=['--exclude-re','|'.join('^'+re.escape(x)+'$' for x in omitted)]
args[args.index('--re')+1]=args[args.index('--re')+1].replace('61[0-3]','60[0-2]')
p=run('mutation-list-selected',args,ROOT/'mut/soneflow');selected=json.loads(p.stdout);assert len(selected)==60
(E/'mutation-selection.json').write_text(json.dumps({'candidate_count':62,'selected_count':60,'omitted':omitted,'reason':'Omit two redundant negative constant-return alternatives; retain zero and one replacements for both functions and all numerical operators, boundary comparisons and public entry-point mutants. No outcome-based selection.','selected':[x['name'] for x in selected],'write_branch_note':'Default cargo-mutants generation emits no mutant for assignment-only sharpness write branches; wants_spec and frame_sharpness generated mutants are retained.'},indent=2),encoding='utf-8')
(ROOT/'tmp/mutation-selected-args.json').write_text(json.dumps(args))
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/'mut-target')
p=run('mutation-unmutated-hash',['cargo','test','--offline','--test','hash_gate','--','--nocapture'],ROOT/'mut/soneflow',env)
assert p.returncode==0 and b'hash gate: asserted' in p.stdout and b'sharpness hash gate: asserted' in p.stdout
