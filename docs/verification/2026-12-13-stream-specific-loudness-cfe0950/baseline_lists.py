import verify as v
import re,json
src=v.ROOT/'source-old';env=v.ENV.copy();env['CARGO_TARGET_DIR']=str(v.ROOT/'target-old-checks')
summary={}
for feat in [False,True]:
 name='test-list'+('-internals' if feat else '')
 cmd=['cargo','test','-p','soneflow','--lib']+(['--features','internals'] if feat else [])+['--','--list']
 log=v.ROOT/'checks'/('baseline-'+name+'.log');v.run(cmd,src,log,env)
 old=set(re.findall(r'^(.+): test$',log.read_text(encoding='utf-8'),re.M))
 new=set(re.findall(r'^(.+): test$',(v.ROOT/'checks'/(name+'.log')).read_text(encoding='utf-8'),re.M))
 summary[name]={'baseline_count':len(old),'candidate_count':len(new),'missing':sorted(old-new),'added':sorted(new-old)}
 if old-new:raise RuntimeError('Existing tests missing')
(v.ROOT/'test-inventory.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('EXISTING TEST INVENTORY PASS',flush=True)
