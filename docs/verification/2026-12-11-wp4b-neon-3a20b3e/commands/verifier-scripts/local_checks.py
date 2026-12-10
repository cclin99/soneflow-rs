from audit import *
baseenv={'CARGO_TARGET_DIR':str(ROOT/'target-candidate')}
run('010-toolchain',['rustc','-Vv'])
run('011-lib-new-default',['cargo','test','-p','soneflow','--lib','--','--list'],env=baseenv)
run('012-lib-new-internals',['cargo','test','-p','soneflow','--lib','--features','internals','--','--list'],env=baseenv)
run('013-lib-ignored-default',['cargo','test','-p','soneflow','--lib','--','--list','--ignored'],env=baseenv)
run('014-lib-ignored-internals',['cargo','test','-p','soneflow','--lib','--features','internals','--','--list','--ignored'],env=baseenv)
run('015-fnmetrics-check',['python','tools/fnmetrics.py','--check'])
run('016-ci-test-lists',['python','tools/ci_test_lists.py','--check'])
run('017-fnmetrics-out',['python','tools/fnmetrics.py','--out',str(OUT/'function-metrics.json')])
run('018-workflows',['git','ls-tree','--name-only',C,'.github/workflows/'])
for i,target in enumerate([None,'aarch64-unknown-linux-gnu','aarch64-apple-darwin']):
 for j,feat in enumerate([False,True]):
  cmd=['cargo','clippy','-p','soneflow','--all-targets']
  if target:cmd+=['--target',target]
  if feat:cmd+=['--features','internals']
  run(f'{20+i*2+j:03d}-clippy-'+str(target)+'-'+str(feat),cmd+['--','-D','warnings'],env=baseenv)
