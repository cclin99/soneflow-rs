spec=json.loads((ROOT/'tmp-r2/mutation-launch-compliant.json').read_text());args=spec['argv'];assert args[-2:]==['--no-fail-fast','--offline'];args.pop();(ROOT/'tmp-r2/mutation-launch-compliant.json').write_text(json.dumps(spec,indent=2),encoding='utf-8');(E/'mutation-command.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/'mut2-target');assert 'HASH_GATE_DUMP_ONLY' not in env
p=run('mutations-compliant',args,ROOT/'mut2/soneflow',env)
run('mut2-complete-status',['git','status','--porcelain'],ROOT/'mut2')
run('mut2-complete-diff',['git','diff','--exit-code','--','.',':!docs/verification'],ROOT/'mut2')
