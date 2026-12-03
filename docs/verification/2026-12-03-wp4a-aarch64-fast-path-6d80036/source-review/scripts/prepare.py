from run import *
for label,rev in [('old','48782cd'),('new','6d80036')]:
 p=run('archive-'+label,['git','archive','--format=tar','--output='+str(ROOT/f'perf-{label}.tar'),rev],cwd='repo');assert p.returncode==0
 snap=ROOT/f'perf-{label}';snap.mkdir(exist_ok=True)
 p=run('extract-'+label,[r'C:\Windows\System32\tar.exe','-xf',str(ROOT/f'perf-{label}.tar'),'-C',str(snap)],cwd='.');assert p.returncode==0
 print('SHA256',label,hashlib.sha256((ROOT/f'perf-{label}.tar').read_bytes()).hexdigest(),flush=True)
 run('bench-build-'+label,['cargo','bench','--manifest-path',str(snap/'soneflow/Cargo.toml'),'--bench','loudness','--no-run','--locked','--offline'],cwd=f'perf-{label}/soneflow',extra={'CARGO_TARGET_DIR':str(ROOT/f'build-perf-{label}')})
 if label=='old':
  for feat in [[],['--features','internals']]:run('old-list-'+('internals' if feat else 'default'),['cargo','test','--offline','--locked','--lib']+feat+['--','--list'],cwd='perf-old/soneflow',extra={'CARGO_TARGET_DIR':str(ROOT/'build-old-tests')})
