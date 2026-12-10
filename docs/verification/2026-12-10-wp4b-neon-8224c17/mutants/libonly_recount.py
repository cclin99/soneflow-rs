import json,re,sys,glob,os
base=sys.argv[1]
run_re=re.compile(r'^\s+Running `[^`]*/out/([A-Za-z0-9_]+)-[0-9a-f]{16}`')
res_re=re.compile(r'^test result: (ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored')
fail_re=re.compile(r'^test (\S+) \.\.\. FAILED')
summ={}
rows=[]
for sh in sorted(glob.glob(os.path.join(base,'mutants-shard-*'))):
    oc=json.load(open(os.path.join(sh,'mutants.out','outcomes.json'),encoding='utf-8'))
    for o in oc['outcomes']:
        sc=o['scenario']
        if sc=='Baseline' or 'Mutant' not in sc: continue
        s=o['summary']; summ[s]=summ.get(s,0)+1
        if s!='CaughtMutant': continue
        lines=open(os.path.join(sh,'mutants.out',o['log_path']),encoding='utf-8',errors='replace').read().splitlines()
        # only the test phase (after the second '*** ' cargo test command)
        idx=[i for i,l in enumerate(lines) if l.startswith('*** ') and 'cargo test ' in l and '--no-run' not in l]
        lines=lines[idx[0]:] if idx else []
        cur=None; bins={}; libfail=[]
        for l in lines:
            m=run_re.match(l)
            if m: cur=m.group(1); continue
            m=fail_re.match(l)
            if m and cur=='soneflow': libfail.append(m.group(1))
            m=res_re.match(l)
            if m and cur: bins[cur]=(m.group(1),int(m.group(2)),int(m.group(3)))
        lib=bins.get('soneflow'); integ={k:v for k,v in bins.items() if k!='soneflow'}
        rows.append(dict(m=sc['Mutant']['name'],lib=lib,integ_bins=len(integ),
            integ_fail=sum(v[2] for v in integ.values()),integ_pass=sum(v[1] for v in integ.values()),
            hash_gate=integ.get('hash_gate'),libfail=sorted(set(libfail))))
print('outcome counts',summ)
lo=[r for r in rows if r['lib'] and r['lib'][2]>0 and r['integ_fail']==0]
print('caught',len(rows),'lib-only',len(lo),'caught by integration',sum(1 for r in rows if r['integ_fail']>0))
print('lib failed per mutant min/max/sum',min(r['lib'][2] for r in lo),max(r['lib'][2] for r in lo),sum(r['lib'][2] for r in lo))
print('integ bins per mutant',sorted(set(r['integ_bins'] for r in lo)),'integ passed per mutant',sorted(set(r['integ_pass'] for r in lo)))
print('hash_gate per mutant',sorted(set(str(r['hash_gate']) for r in lo)))
names=sorted(set(n for r in lo for n in r['libfail']))
print('distinct catching lib tests',len(names))
json.dump(dict(lo=lo,names=names),open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
