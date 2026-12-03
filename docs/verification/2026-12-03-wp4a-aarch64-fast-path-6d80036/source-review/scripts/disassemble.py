from run import *
obj=pathlib.Path(r'<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\lib\rustlib\x86_64-pc-windows-msvc\bin\llvm-objdump.exe')
rlib=ROOT/'build-arm/aarch64-unknown-linux-gnu/release/libsoneflow.rlib';dest=ROOT/'tmp/astra/arm-disassembly.txt'
args=[str(obj),'-d','-r','--demangle',str(rlib)]
with dest.open('w',encoding='utf-8') as f:p=subprocess.run(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
rec=dict(command=args,exit_code=p.returncode,rlib_sha256=hashlib.sha256(rlib.read_bytes()).hexdigest(),tail=dest.read_text().splitlines()[-5:])
(OUT/'commands/disassembly.json').write_text(json.dumps(rec,indent=2));print('exit',p.returncode,'rlib',rec['rlib_sha256'])
import re
lines=dest.read_text().splitlines();symbols=[]
for i,l in enumerate(lines):
 if re.match(r'^[0-9a-f]+ <',l):
  if any(t in l for t in ['push_impl','cold_replay','nl_band','temporal_with','slopes_into_d0','levels_with_backend']):symbols.append((i+1,l))
(OUT/'disassembly/symbol-index.txt').write_text('\n'.join(f'{i}: {l}' for i,l in symbols)+'\n')
for i,l in symbols:print(i,l)
