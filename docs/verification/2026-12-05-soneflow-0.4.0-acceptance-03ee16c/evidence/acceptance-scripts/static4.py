import re,statistics,hashlib
s=json.loads((E/'static-audit.json').read_text(encoding='utf-8'))
base_readme=subprocess.check_output(['git','show','v0.3.0:README.md'],cwd=REPO).decode();baseline={'batch_scalar':181.2,'batch_avx2':89.7,'stream_scalar':173.3,'stream_avx2':73.6}
s['tripwire_readme_rounded']={k:{'baseline_ms':b,'new_ms':s['tripwire'][k]['new_ms'],'pct':100*(s['tripwire'][k]['new_ms']/b-1)} for k,b in baseline.items()}
M=ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388';B=ROOT/'inputs/measure/2026-12-01-0.3.0-5487de6'
a=(M/'compare_mosqito.txt').read_text();b=(B/'compare_mosqito.txt').read_text();selector=lambda t:[l for l in t.splitlines() if l.startswith('max abs ')];s['compare_accuracy_lines_equal']=selector(a)==selector(b)
s['python_middle_run']= {'means_seconds':re.findall(r'soneflow Rust binding: mean=(\S+) s',a)[:3],'selected_run':1,'mean_ms':8.042,'sd_ms':0.478,'mosq_mean_s':6.686955,'mosq_sd_s':0.017709,'speed_ratio':831.54,'real_time_soneflow':373.0565,'real_time_mosqito':0.4486}
s['discarded_set2']={str(p.relative_to(M)):json.loads(p.read_text())['median']['point_estimate']/1e6 for p in (M/'discarded_t1_set2').rglob('*.json') if 'median' in json.loads(p.read_text())}
# Only tracked source/document path inventory; never open pre-existing verification reports.
files=subprocess.check_output(['git','ls-files','--','.',':!docs/verification'],cwd=REPO).decode().splitlines();s['tracked_inventory_review']={'count_excluding_old_verification':len(files),'data_private_paths':[f for f in files if f.startswith(('data/','private/'))],'binary_archive_candidates':[f for f in files if pathlib.Path(f).suffix.lower() in ['.zip','.tar','.gz','.exe','.dll','.rlib','.whl','.xlsx','.wav','.png','.pdf']], 'credential_name_candidates':[f for f in files if re.search(r'(?i)(^|/)(\.env|id_rsa|credentials)(\.|$)',f)]}
(E/'static-audit.json').write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({k:s[k] for k in ['tripwire_readme_rounded','compare_accuracy_lines_equal','discarded_set2','tracked_inventory_review']},indent=2))
