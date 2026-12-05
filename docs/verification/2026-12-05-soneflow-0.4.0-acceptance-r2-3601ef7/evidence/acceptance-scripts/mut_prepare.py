import re
MUT=ROOT/'mut2';MUT.mkdir(exist_ok=False)
run('mut2-archive',['git','archive','3601ef7','--format=tar','--output',str(ROOT/'tmp-r2/mut2.tar')])
run('mut2-extract',[r'C:\Windows\System32\tar.exe','-xf',str(ROOT/'tmp-r2/mut2.tar'),'-C',str(MUT)],ROOT)
run('mut2-init',['git','init'],MUT)
run('mut2-add',['git','add','.'],MUT)
run('mut2-commit',['git','-c','user.name=Independent Acceptance','-c','user.email=acceptance@example.invalid','commit','-m','Frozen 3601ef7 acceptance snapshot'],MUT)
old=json.loads((PRIOR/'evidence/command-records.json').read_text(encoding='utf-8'))['subprocess_commands'];args=next(r['argv'] for r in old if r['name']=='mutation-list-selected');args+=['--offline']
p=run('mut2-list',args,MUT/'soneflow');selected=json.loads(p.stdout)
prior=json.loads((PRIOR/'evidence/mutation-selection.json').read_text());names=[m['name'] for m in selected];assert sorted(names)==sorted(prior['selected']) and len(names)==60
(E/'mutation-selection.json').write_text(json.dumps({'selected_count':60,'identical_to_prior':True,'prior_path':'../'+PRIOR.name+'/evidence/mutation-selection.json','reason':prior['reason'],'omitted':prior['omitted'],'selected':names,'generator_limit':prior['write_branch_note']},indent=2),encoding='utf-8');(ROOT/'tmp-r2/mutation-args.json').write_text(json.dumps(args),encoding='utf-8')
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/'mut2-target')
p=run('mut2-unmutated-hash',['cargo','test','--offline','--test','hash_gate','--','--nocapture'],MUT/'soneflow',env)
assert p.returncode==0 and b'hash gate: asserted' in p.stdout and b'sharpness hash gate: asserted' in p.stdout
