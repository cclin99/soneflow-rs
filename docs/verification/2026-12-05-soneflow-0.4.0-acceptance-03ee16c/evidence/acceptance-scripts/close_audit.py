import decimal,re,hashlib
run('final-repo-diff',['git','diff','--exit-code','--','.',':!docs/verification'])
run('final-repo-status',['git','status','--porcelain'])
run('final-mut-status',['git','status','--porcelain'],ROOT/'mut')
run('final-mut-diff',['git','diff','--exit-code','--','.',':!docs/verification'],ROOT/'mut')
run('finding-readme-lines',['git','grep','-n','-F','8.2e-5','--','README.md','README.zh-TW.md'])
rec={'name':'msrv-188-workspace-terminated','cwd':str(REPO/'soneflow'),'argv':['cargo','+1.88.0','check','--offline','--workspace','--all-targets','--locked'],'exit':None,'status':'TERMINATED by acceptance stop condition, not a natural test/check failure','tail':['No complete output was available: the pre-existing runner buffered this command. The enclosing runner was terminated with exit 1; taskkill /PID 31480 /T /F exited 0.']}
with (ROOT/'tmp/commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec)+'\n')
a=json.loads((E/'t13.json').read_text());rows=[(name,s['stationary']['end_to_end']['max_rel_diff']) for name,s in a['signals'].items() if 'stationary' in s];name,value=max(rows,key=lambda x:x[1]);d=decimal.Decimal(str(value));rounded=d.quantize(decimal.Decimal('0.000001'),rounding=decimal.ROUND_HALF_UP)
result={'id':'B1','criterion':'BRIEF section 2.1(c): rounding must be correct; section 2.1(d): four sharpness numbers supported by independent JSON','source_commit':'03ee16cddbeb6ff00334cb4b11566c5cf069cee6','signal':name,'json_pointer':'/signals/'+name+'/stationary/end_to_end/max_rel_diff','actual_max_rel_diff':value,'direct_two_significant_digits':str(rounded),'python_format_2g':format(value,'.2g'),'published_both_languages':'8.2e-5','verdict':'FAIL','explanation':'Nearest two-significant-digit rounding is 8.1e-5. Rounding first to 8.15e-5 and then to two digits would double-round to 8.2e-5; the README does not declare upward rounding. Its conservative magnitude does not satisfy the explicit rounding criterion.','stop_rule':'inputs/reports/plan-excerpt.md section 8: 金絲雀出現未被抓到的非等價突變（D-M 採甲或丙時），或驗收有阻擋項。'}
(E/'finding-B1.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False))
for path,needle in [(ROOT/'BRIEF.md','四捨五入'),(ROOT/'BRIEF.md','任一項不成立'),(ROOT/'inputs/reports/plan-excerpt.md','或驗收有阻擋項')]:
 for i,l in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
  if needle in l:print(str(path.relative_to(ROOT)),i,l)
