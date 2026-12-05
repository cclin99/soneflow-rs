p=run('wheel-build',[str(ROOT/'venv-py/Scripts/maturin.exe'),'build','--release','--offline','--out',str(ROOT/'wheels'),'-i',PY],REPO/'soneflow-py')
if p.returncode:raise SystemExit('STOP wheel build')
wheels=list((ROOT/'wheels').glob('*.whl')); assert len(wheels)==1
for name,py in [('py',PY),('mosq',MOSQ)]:
 p=run('install-wheel-'+name,[py,'-m','pip','install','--no-deps','--force-reinstall',str(wheels[0])])
 if p.returncode:raise SystemExit('STOP install')
p=run('python-contract',[PY,'-m','pytest','tests/test_smoke.py','tests/test_sharpness.py','tests/test_stream.py','tests/test_quality_v1.py','-v','-rP'],REPO/'soneflow-py')
if p.returncode:raise SystemExit('STOP python contract')
run('python-all-allowed',[PY,'-m','pytest','tests','--ignore=tests/test_parity_mosqito.py','-v','-rP'],REPO/'soneflow-py')
run('python-typeerror',[PY,'-c','import numpy,soneflow\ntry: soneflow.sharpness_din_from_loudness(10**400,numpy.zeros(240))\nexcept TypeError as e: print(type(e).__name__+": "+str(e))\nelse: raise AssertionError("TypeError was not raised")'])
p=run('t13',[MOSQ,'tools/compare_sharpness_mosqito.py','--out',str(E/'t13.json'),'--source','03ee16c'])
if p.returncode:raise SystemExit('STOP T13')
