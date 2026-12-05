for name,tool,args,target in [
 ('msrv188-workspace','+1.88.0',['check','--workspace','--all-targets','--locked','--offline'],'t188'),
 ('msrv188-internals','+1.88.0',['check','-p','soneflow','--all-targets','--features','internals','--locked','--offline'],'t188'),
 ('msrv187-negative','+1.87.0',['check','--workspace','--all-targets','--locked','--ignore-rust-version','--offline'],'t187')]:
 env=os.environ.copy();env['CARGO_TARGET_DIR']=str(ROOT/target);run(name,['cargo',tool]+args,REPO/'soneflow',env)
