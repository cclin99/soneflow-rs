# Run only after an explicit user quiet-machine confirmation has been relayed.
args=json.loads((ROOT/'tmp-r2/mutation-args.json').read_text());args=[x for x in args if x not in ['--list','--json']];at=args.index('--');args[at:at]=['--no-shuffle','--output',str(ROOT/'tmp-r2/mutation'),'--caught','--unviable']
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/'mut2-target');assert 'HASH_GATE_DUMP_ONLY' not in env
p=run('mutations-run',args,ROOT/'mut2/soneflow',env)
run('mut2-run-final-status',['git','status','--porcelain'],ROOT/'mut2')
run('mut2-run-final-diff',['git','diff','--exit-code','--','.',':!docs/verification'],ROOT/'mut2')
