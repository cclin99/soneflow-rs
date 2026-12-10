import pathlib,hashlib,json
root=pathlib.Path.cwd(); manifest=root/'inputs/INPUTS-MANIFEST.sha256'
checks=[]
for line in manifest.read_text().splitlines():
 h,p=line.split(' *',1); f=root/'inputs'/p; actual=hashlib.sha256(f.read_bytes()).hexdigest(); checks.append({'path':p,'expected':h,'actual':actual,'ok':h.lower()==actual})
assert len(checks)==1061, len(checks)
assert all(x['ok'] for x in checks),[x for x in checks if not x['ok']]
out=root/'tmp/astra-input-check.json'; out.write_text(json.dumps({'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'count':len(checks),'checks':checks},indent=2))
print('PASS: all 1061 inputs match; manifest',hashlib.sha256(manifest.read_bytes()).hexdigest())
