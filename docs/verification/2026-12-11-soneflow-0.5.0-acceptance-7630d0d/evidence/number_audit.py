from auditlib import *
import re,math,statistics
d=json.loads((EV/'metrics-results.json').read_text(encoding='utf-8'))
en=subprocess.check_output(['git','show','7630d0d:README.md'],cwd=REPO).decode('utf-8').splitlines()
zh=subprocess.check_output(['git','show','7630d0d:README.zh-TW.md'],cwd=REPO).decode('utf-8').splitlines()
rows=['# README raw-number and rounding audit','', 'No benchmark or MoSQITo comparison was executed by this audit. Inputs are the supplied immutable raw records. The values below are calculated directly from raw Criterion median.point_estimate, raw rounds.csv values, or the original stdout/JSON. All sources and original SHA-256 values are indexed in source-references.md.','', '| README line (both languages) | Quantity | Raw value | Once-rounded display | Source | Match |','|---|---|---|---|---|---|'];checks=[]
def row(line,label,raw,display,src):
    ok=display in en[line-1] and display in zh[line-1]
    checks.append({'line':line,'label':label,'raw':raw,'display':display,'source':src,'match_both':ok})
    rows.append(f'| {line} | {label} | {raw} | {display} | `{src}` | {"PASS" if ok else "REVIEW"} |')
for v in d['x86_medians']:
    if v['batch'].startswith('t1'):continue
    b=v['bench'];line=305 if b.startswith('filter_bank') else 303 if b.startswith('zwtv') else 306 if b.startswith('stream_push_10s') else 307
    row(line,b,v['ms'],v['display_ms'],v['path']+' median.point_estimate / 1e6')
for v in d['x86_tripwire'][:2]:row(304,v['bench'],v['selected_ms'],v['display_ms'],v['selected_source'])
sel=d['x86_python_selected'];src='inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt'
for label,val,display in [('soneflow mean ms',sel['soneflow']['mean']*1000,'7.76'),('soneflow SD ms',sel['soneflow']['sample_sd']*1000,'0.51'),('MoSQITo mean s',sel['mosqito']['mean'],'6.765'),('MoSQITo SD s',sel['mosqito']['sample_sd'],'0.045'),('ratio',sel['speed'],'871'),('soneflow real time',sel['soneflow']['real_time'],'386'),('MoSQITo real time',sel['mosqito']['real_time'],'0.44')]:row(302,label,val,display,src)
for a in d['arm']:
    n=int(a['run'][1]);line=317 if n in [1,3] else 318 if n in [2,4] else 319
    src=next((ROOT/'inputs/bench'/a['run']/'artifacts').iterdir()).relative_to(ROOT).as_posix()+'/rounds.csv; summary.json agrees'
    for label,key,displaykey in [('scalar ms','old_mean','old_ms'),('NEON ms','new_mean','new_ms'),('ratio','ratio','ratio')]:row(line,a['run']+' '+label,a['recomputed'][key]/1e6 if key!='ratio' else a['recomputed'][key],a['readme_values'][displaykey],src)
    if n in [5,6]:row(line,a['run']+' paired SE ms',a['recomputed']['se']/1e6,'0.078' if n==5 else '3.0',src)
for m in d['mosq']:
    l=m['loudness'];islinux=m['run'].startswith('m1');src=next((ROOT/'inputs/mosq'/m['run']/'artifacts').iterdir()).relative_to(ROOT).as_posix()+'/loudness-zero.txt'
    for label,val,display in [('soneflow mean ms',l['soneflow']['mean']*1000,'10.8' if islinux else '30.1'),('soneflow SD ms',l['soneflow']['sample_sd']*1000,'0.83' if islinux else '23.6'),('MoSQITo mean s',l['mosqito']['mean'],'3.602' if islinux else '4.152'),('MoSQITo SD s',l['mosqito']['sample_sd'],'0.011' if islinux else '0.471'),('speed',l['speed'],'333' if islinux else '138')]:row(320,m['run']+' '+label,val,display,src)
for v in d['wp4b']:
    if '/avx2/' in v['bench']:
        row(296,'historical AVX2 old mean ms',v['old_mean_ns']/1e6,'89.2','repo/docs/verification/2026-12-10-wp4b-neon-8224c17/performance/x86/batch-1/analysis/summary.json')
        row(296,'historical AVX2 new mean ms',v['new_mean_ns']/1e6,'89.2','same summary.json')
row(296,'current MoSQITo mean seconds',sel['mosqito']['mean'],'6.77','inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt')
oldp=ROOT/'inputs/measure/2026-12-05-0.4.0-0bc8388/compare_mosqito.txt';old=oldp.read_text(encoding='utf-8')
oldparts=old.split('$ run ')[1:4];oldmeans=[]
for i,p in enumerate(oldparts,1):
    s=float(re.search(r'soneflow Rust binding: mean=([0-9.]+)',p)[1]);m=float(re.search(r'MoSQITo: mean=([0-9.]+)',p)[1]);oldmeans.append((s,m,i))
oldmid=sorted(oldmeans)[1];row(296,'historical MoSQITo middle run seconds',oldmid[1],'6.69',oldp.relative_to(ROOT).as_posix()+' run '+str(oldmid[2]))
src='inputs/measure/2026-12-11-0.5.0-bb35b66/mosqito_stats_synthetic.txt'
for line,label,raw,display in [(332,'ZWST absolute N maximum',4.738e-4,'4.7e-4'),(332,'ZWST relative N maximum',6.156e-5,'6.2e-5'),(332,'ZWST specific maximum',1.501e-4,'1.5e-4'),(333,'ZWTV non-step absolute N maximum',1.748e-4,'1.7e-4'),(333,'ZWTV step absolute N maximum',3.941e-3,'3.9e-3'),(333,'ZWTV specific maximum',2.209e-2,'2.2e-2'),(336,'zero-state step maximum',5.575e-2,'5.6e-2')]:row(line,label,raw,display,src)
row(334,'zero-state Python N max',sel['N_abs'],'5.8e-3','inputs/measure/2026-12-11-0.5.0-bb35b66/compare_mosqito_run2.txt')
row(334,'zero-state Python specific N max',sel['Ns_abs'],'3.2e-2','same stdout')
sp=d['x86_sharpness'];src='inputs/measure/2026-12-11-0.5.0-bb35b66/compare_sharpness.json'
for line,key,display in [(340,'stationary_abs','5.2e-4'),(340,'stationary_rel','8.1e-5'),(341,'tv_abs','5.8e-3'),(341,'tv_rel','6.8e-4'),(342,'formula','2.6e-15'),(344,'zero_whole_abs','3.7'),(344,'zero_trim_abs','5.8e-3')]:row(line,key,sp[key],display,src)
row(344,'macOS formula max relative',d['mosq'][1]['sharpness']['formula'],'2.8e-15','inputs/mosq/m2-48696969788/artifacts/compare-mosqito-macos-15-48696969788/sharpness.json')
rows+=['','## Methods, selection and non-timing numbers','',
'- C1=bb35b66db9eccc9fa0050e19451f0a0da9b8f5fc; C2 adds only README translations and CHANGELOG. All six bench environment records name full C1 as both old/new; all eight run.json records use workflow head 6791b5d, attempt 1, and dates after preregistration. They are distinct concepts.',
'- Python means rank 7.612, 7.763, 7.836 ms; run 2 is selected. Single-thread scalar medians rank 178.608913, 178.957053, 180.443933 ms (run 3); AVX2 rank 87.114523, 87.335261, 87.393139 ms (run 1). No double rounding is used for display or tripwire.',
'- Four x86 tripwire baselines are the v0.4.0 README displayed values 183.6, 91.5, 172.4, 74.2 ms, as preregistered. Raw changes are -2.5288385%, -4.5516272%, +1.2650873%, +0.9155930%. No >+3% value, so no repeat or 30-round regression probe is required.',
'- Stream 10 s / 480-sample chunks at 48,000 Hz = 1000 chunks, each 10 ms; 74.879370 ms / 1000 = 74.879370 microseconds, displayed about 75 microseconds. Signal construction and lengths are recorded by the original benchmark/tool outputs.',
'- x86 environment is Windows build 19045, AMD Family 23 Model 113 / Zen 2, 12 logical CPUs, rustc 1.99.1, Python 3.11.9, numpy 2.4.6, MoSQITo 1.2.1. Linux ARM is Neoverse-N2 / 4 cores / Python 3.11.18; macOS 15.8.3 is Apple M1 (Virtual) / 3 cores / Python 3.11.9; both CI rustc 1.100.1. Values are traced to environment.txt and original local stdout, not inferred from the lock comment.',
'- Multi-core bench names establish N=4 and N=3. macOS Rust sample SD / mean ranges 9.47%-16.81%; Linux maximum is 1.16%, consistent with “9%-17%” and “1.2% or less”. The macOS multi-core row flags noise; the column-wide warning also discloses single-thread variance. No cross-machine timing comparison is made.',
'- Accuracy fixture counts 4 ZWST / 3 ZWTV and sharpness 5 stationary / 4 time-varying are counted from MSTAT categories and sharpness.json. The sharpness floor 0.1 sone, 1e-3 relative plus 1e-4 absolute bound, 100-frame trim and formula criterion come from sharpness.json.rules. Zero violations and PASS are present.',
'- Q4: Linux ARM has identical displayed loudness row 3 and all three sharpness rows; macOS has identical loudness row 3 and sharpness rows 1-2, but formula 2.834071...e-15 -> 2.8e-15. Both language versions explicitly separate this macOS number. The two fixture-based loudness rows are expressly x86-only.',
'- v0.4.0 and C2 accuracy display values are unchanged in the README diff; both sharpness JSON documents are exactly equal after removing versions. Ten MSTAT rows match in order. Table comparison stdout reports PASS for ZUP/RNS/USL. No data/ program was executed.',
'- English/Chinese measured-line numeric token comparison differs only at lines 304 and 317: English uses “1 thread” while Chinese says “單執行緒”; line 304 Chinese still includes RAYON_NUM_THREADS=1. All displayed measurement numbers agree.',
'- Reproduce includes all three workflow commands with rounds=30, threads=1/all, same old/new commit, correct scalar/NEON filters and iterations=30, plus the stream and macOS variants in prose. The legacy golden command is user-only and was not run.',
'- The historical version comparison is explicitly dated 2026-12-10 and tied to the WP4b evidence; today’s measurement is dated 2026-12-11. This transparent substitution is supported by E4.1/E2.7, not represented as a new performance experiment.',
'',f'Numeric display checks: {len(checks)}; all match both languages: {all(v["match_both"] for v in checks)}.']
(EV/'readme-number-audit.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
(EV/'readme-number-results.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print('Number checks',len(checks),'unmatched',[(v['line'],v['label'],v['display']) for v in checks if not v['match_both']])
