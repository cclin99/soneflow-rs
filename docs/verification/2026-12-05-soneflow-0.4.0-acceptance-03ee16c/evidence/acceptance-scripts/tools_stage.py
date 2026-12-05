# Capture initial missing dependency, then provision only the already-installed locked SciPy.
p=run('scipy-prerequisite',[PY,'-c','import scipy; print(scipy.__version__)'])
if p.returncode:
    import shutil, hashlib
    src=ROOT/'venv-mosq/Lib/site-packages'; dst=ROOT/'venv-py/Lib/site-packages'; entries=[]
    for folder in ['scipy','scipy.libs','scipy-1.17.1.dist-info']:
        for f in (src/folder).rglob('*'):
            if f.is_file():entries.append({'path':str(f.relative_to(src)), 'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
        shutil.copytree(src/folder,dst/folder)
    (E/'scipy-provision.json').write_text(json.dumps({'method':'copy existing locked installation within acceptance root; venv-mosq unchanged','files':entries},indent=2),encoding='utf-8')
run('python-freeze-provisioned',[PY,'-m','pip','freeze'])
for name,args,cwd in [
 ('tools-unittest',[PY,'-m','unittest','discover','-s','tools'],REPO),
 ('doc-pairs',[PY,'tools/doc_pairs.py','--check'],REPO),
 ('gen-tables',[PY,'tools/gen_tables.py','--check'],REPO),
 ('gen-sharpness',[PY,'tools/gen_sharpness_weights.py','--check'],REPO),
]:
    run(name,args,cwd)
