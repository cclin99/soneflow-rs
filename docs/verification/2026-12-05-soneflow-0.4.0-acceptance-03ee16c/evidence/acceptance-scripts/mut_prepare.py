MUT=ROOT/'mut';MUT.mkdir(exist_ok=False)
run('mutation-archive',['git','archive','03ee16c','--format=tar','--output',str(ROOT/'tmp/mut.tar')])
run('mutation-extract',[r'C:\Windows\System32\tar.exe','-xf',str(ROOT/'tmp/mut.tar'),'-C',str(MUT)],ROOT)
run('mutation-git-init',['git','init'],MUT)
run('mutation-git-add',['git','add','.'],MUT)
run('mutation-git-commit',['git','-c','user.name=Independent Acceptance','-c','user.email=acceptance@example.invalid','commit','-m','Frozen 03ee16c acceptance snapshot'],MUT)
args=['cargo','mutants','--list','--json','--in-place','-p','soneflow','--file','soneflow/src/core/sharpness.rs','--file','soneflow/src/sharpness/mod.rs','--file','soneflow/src/zwtv/stream/emitter.rs','--file','soneflow/src/zwtv/stream/mod.rs','--re',r'core/sharpness.rs|src/sharpness/mod.rs|wants_spec|frame_sharpness|push_with_sharpness_din|flush_with_sharpness_din|emitter.rs:(50[3-6]|61[0-3]):','--','--lib','--test','sharpness','--test','stream_sharpness','--test','hash_gate','--test','api_errors','--no-fail-fast']
run('mutation-list-all',args,MUT/'soneflow')
(ROOT/'tmp/mutation-list-args.json').write_text(json.dumps(args))
