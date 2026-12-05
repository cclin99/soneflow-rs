import hashlib,re
p=run('release-internals-lib',['cargo','build','--offline','--release','--lib','--features','internals'],REPO/'soneflow')
if p.returncode:raise SystemExit(p.returncode)
sysroot=subprocess.check_output(['rustc','--print','sysroot'],cwd=REPO/'soneflow').decode().strip();obj=str(pathlib.Path(sysroot)/'lib/rustlib/x86_64-pc-windows-msvc/bin/llvm-objdump.exe')
results=[]
for lib in sorted((ROOT/'target/release/deps').glob('libsoneflow-*.rlib')):
 name='objdump-'+lib.stem;start=time.time();p=subprocess.run([obj,'-d','-r',str(lib)],cwd=REPO/'soneflow',capture_output=True);raw=p.stdout.decode('utf-8',errors='replace');(ROOT/'tmp'/(name+'.txt')).write_bytes(p.stdout)
 blocks=re.split(r'(?=^[0-9a-f]+ <)',raw,flags=re.M);selected=[b for b in blocks if re.match(r'^[0-9a-f]+ <[^\n]*init_mp1_table_rn',b)];text='\n'.join(selected);count=len(re.findall(r'IMAGE_REL_AMD64_REL32\s+pow(?:\s|$)',text));result={'file':lib.name,'binary_sha256':hashlib.sha256(lib.read_bytes()).hexdigest(),'objdump_exit':p.returncode,'raw_output_sha256':hashlib.sha256(p.stdout).hexdigest(),'init_blocks':len(selected),'pow_relocations':count};results.append(result)
 (E/(name+'.log')).write_text(json.dumps(result,indent=2)+'\n'+text,encoding='utf-8');rec={'name':name,'cwd':str(REPO/'soneflow'),'argv':[obj,'-d','-r',str(lib)],'exit':p.returncode,'seconds':round(time.time()-start,2),'tail':raw.splitlines()[-5:]}
 with (ROOT/'tmp/commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec)+'\n')
 print(result)
(E/'objdump-summary.json').write_text(json.dumps(results,indent=2));assert len(results)==2 and all(r['pow_relocations']==20 for r in results)
