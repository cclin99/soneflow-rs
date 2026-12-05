s=json.loads((E/'scope-ci-summary.json').read_text(encoding='utf-8'));obs=s['ci']['observations'];checks={}
for plat in ['ubuntu-latest','ubuntu-24.04-arm']:
 lines=[o['text'] for o in obs if o['job']=='test ('+plat+')'];pylines=[o['text'] for o in obs if o['job']=='py ('+plat+')']
 checks[plat]={'rust_loudness':any('hash gate: asserted' in t and 'sharpness hash' not in t for t in lines),'rust_sharpness':any('sharpness hash gate: asserted' in t for t in lines),'python_zero':any('py-contract zero:' in t and '(asserted on' in t for t in pylines),'python_tail':any('py-contract mosqito_tail:' in t and '(asserted on' in t for t in pylines),'python_sharpness':any('py-contract sharpness:' in t and '(asserted on' in t for t in pylines)}
 assert all(checks[plat].values())
sem=[o for o in obs if o['job']=='semver'];assert any('v0.3.0 -> v0.4.0 (assume patch change)' in o['text'] for o in sem)
s['verified_platform_assertions']=checks;s['semver_summary']=[o for o in sem if any(t in o['text'] for t in ['Checking soneflow','Checked [','Summary'])]
(E/'scope-ci-summary.json').write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({'assertions':checks,'semver':s['semver_summary']},indent=2))
run('sharpness-synthetic-spec',['git','grep','-n','-E',r'250|4000|8000|60|80|TRIM_FRAMES|N_FLOOR','--','tools/compare_sharpness_mosqito.py',':!docs/verification'])
