from pathlib import Path
import subprocess,os,json,hashlib,datetime,time
W=Path(r'<WORK_DIR>'); R=W/'repo'; O=R/'docs/verification/2026-12-08-wp4b-step-b-r3-0a67bd5'
O.mkdir(exist_ok=False); (O/'logs').mkdir(); (O/'audit-method').mkdir()
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(paths): return [{'path':p.relative_to(W).as_posix(),'size_bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(paths)]
def save(n,x): (O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
old=[R/'docs/verification/2026-12-08-wp4b-step-b-ba5c85c',R/'docs/verification/2026-12-08-wp4b-step-b-r2-46071f7']
protected=list((W/'inputs').glob('*'))+[W/'delivery/ASTRA-DONE.md',W/'delivery/ASTRA-DONE-r2.md']
for d in old: protected+=list(p for p in d.rglob('*') if p.is_file())
save('initial-preservation.json',inventory(protected))
commands=[]
def run(key,args,cwd=R,env=None):
 e=os.environ.copy(); e.update({'CARGO_TERM_COLOR':'never'}); e.update(env or {})
 start=datetime.datetime.now(datetime.timezone.utc).isoformat(); p=subprocess.run(args,cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (O/'logs'/f'{key}.stdout.log').write_bytes(p.stdout); (O/'logs'/f'{key}.stderr.log').write_bytes(p.stderr)
 row={'id':key,'argv':args,'cwd':str(cwd),'env':env or {},'started_utc':start,'exit_code':p.returncode}; commands.append(row)
 with (O/'commands.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps(row)+'\n')
 print(key,'exit',p.returncode,flush=True); return p
run('head',['git','rev-parse','HEAD']); run('status-initial',['git','status','--short']); run('remote',['git','remote','-v'])
run('scope-log',['git','log','--oneline','46071f7..0a67bd5']); run('scope-numstat',['git','diff','--numstat','46071f7','0a67bd5']); run('scope-diff',['git','diff','46071f7','0a67bd5']); run('scope-protected',['git','diff','--exit-code','46071f7','0a67bd5','--','soneflow/src','soneflow-ffi','soneflow-py','Cargo.lock','Cargo.toml','soneflow/Cargo.toml','docs/public-api.txt','public-api.txt'])
run('rustc',['rustc','-Vv']); run('cargo',['cargo','-V']); run('targets',['rustup','target','list','--installed'])
for label,rev in [('baseline','65b0edd'),('previous','46071f7')]:
 dest=W/'tmp'/('r3-'+label)
 p=run('worktree-'+label,['git','worktree','add','--detach',str(dest),rev]); assert p.returncode==0
run('worktrees',['git','worktree','list','--porcelain'])
source=[]
for label,root in [('head',R),('baseline',W/'tmp/r3-baseline'),('previous',W/'tmp/r3-previous')]:
 for name in ['soneflow/tests/hash_gate.rs','soneflow/tests/simd_parity.rs','soneflow/tests/common/mod.rs','soneflow/Cargo.toml','Cargo.toml','Cargo.lock']:
  p=root/name; source.append({'snapshot':label,'path':name,'sha256':digest(p),'size_bytes':p.stat().st_size})
save('source-hashes.json',source)
for label,root in [('baseline',W/'tmp/r3-baseline'),('head',R)]:
 for feat in [False,True]:
  args=['cargo','clippy','--target','riscv64gc-unknown-linux-gnu','--all-targets','--keep-going','--message-format=json']+(['--features','internals'] if feat else [])+['--','-D','warnings']
  run('riscv-'+label+('-internals' if feat else '-default'),args,root/'soneflow',{'CARGO_TARGET_DIR':str(W/'tmp'/('r3-target-'+label))})
he={'CARGO_TARGET_DIR':str(W/'tmp/r3-target-head')}
run('fmt',['cargo','fmt','--check'],R/'soneflow',he)
for target in [None,'aarch64-unknown-linux-gnu','aarch64-apple-darwin']:
 for feat in [False,True]:
  args=['cargo','clippy']+(['--target',target] if target else [])+['--all-targets']+(['--features','internals'] if feat else [])+['--','-D','warnings']
  run('clippy-'+(target or 'x86')+('-internals' if feat else '-default'),args,R/'soneflow',he)
run('hash-gate',['cargo','test','--test','hash_gate','--','--nocapture'],R/'soneflow',dict(he,REQUIRE_AVX2='1',HASH_GATE_DUMP_ONLY='0'))
run('simd-parity',['cargo','test','--features','internals','--test','simd_parity'],R/'soneflow',dict(he,REQUIRE_AVX2='1'))
for label,root in [('previous',W/'tmp/r3-previous'),('head',R)]:
 run('simd-list-'+label,['cargo','test','--features','internals','--test','simd_parity','--','--list'],root/'soneflow',{'CARGO_TARGET_DIR':str(W/'tmp'/('r3-target-'+label))})
save('final-preservation.json',{'unchanged':inventory(protected)==json.loads((O/'initial-preservation.json').read_text(encoding='utf-8')),'files':inventory(protected)})
run('status-final',['git','status','--short']); run('tracked-final',['git','diff','--exit-code','HEAD'])
(O/'exit-codes.md').write_text('| Command | Exit |\n|---|---:|\n'+''.join(f"| {r['id']} | {r['exit_code']} |\n" for r in commands),encoding='utf-8')
print('MATRIX COMPLETE',flush=True)
