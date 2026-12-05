import hashlib
p=run('cbindgen-config-blob',['git','show','03ee16c:soneflow-ffi/cbindgen.toml']);(ROOT/'tmp/cbindgen.toml').write_bytes(p.stdout)
p=run('cbindgen-regenerate',['cbindgen','--config',str(ROOT/'tmp/cbindgen.toml'),'--crate','soneflow-ffi','--output',str(ROOT/'tmp/soneflow.h')],REPO/'soneflow-ffi')
if p.returncode:raise SystemExit(p.returncode)
header=subprocess.check_output(['git','show','03ee16c:soneflow-ffi/include/soneflow.h'],cwd=REPO);generated=(ROOT/'tmp/soneflow.h').read_bytes()
result={'byte_equal':header==generated,'header_sha256':hashlib.sha256(header).hexdigest(),'generated_sha256':hashlib.sha256(generated).hexdigest(),'ascii':header.isascii(),'contains_CR':b'\r' in header}
(E/'cbindgen-comparison.json').write_text(json.dumps(result,indent=2));print(result);assert result['byte_equal']
