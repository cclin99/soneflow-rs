from run import *
run('fmt',['cargo','fmt','--check'])
for target in ['', 'aarch64-unknown-linux-gnu']:
 for feature in ['', 'internals']:
  args=['cargo','clippy','--offline','--locked','--all-targets']
  if target:args+=['--target',target]
  if feature:args+=['--features',feature]
  run('clippy-'+(target or 'x86')+'-'+(feature or 'default'),args+['--','-D','warnings'],extra={'CARGO_TARGET_DIR':str(ROOT/'build-clippy-fresh')})
run('aarch64-release',['cargo','build','--offline','--locked','--release','--target','aarch64-unknown-linux-gnu','--lib'],extra={'CARGO_TARGET_DIR':str(ROOT/'build-arm')})
for feature in ['', 'internals']:
 args=['cargo','doc','--offline','--locked','--no-deps']+(['--features',feature] if feature else [])
 run('rustdoc-'+(feature or 'default'),args,extra={'RUSTDOCFLAGS':'-D warnings'})
 if not feature:run('public-api',['python','tools/public_api.py','--check','--doc-dir',str(ROOT/'build-test/doc/soneflow')],cwd='repo')
for name,args in [('arch-check',['--skip-crap','--json',str(OUT/'source-review/arch.json')]),('module-graph',['soneflow/src']),('fnmetrics',['--check','--out',str(OUT/'source-review/fnmetrics.json')]),('doc-pairs',['--check']),('docs-redaction',['--check','docs'])]:
 tool={'arch-check':'arch_check','module-graph':'module_graph','doc-pairs':'doc_pairs','docs-redaction':'redact_paths','contracts':'contract_tests'}.get(name,name)
 run(name,['python',f'tools/{tool}.py']+args,cwd='repo')
