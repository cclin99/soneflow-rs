import json,re,sys,glob,os
base,missed,pred=sys.argv[1:4]
want=[l.strip() for l in open(missed,encoding='utf-8') if l.strip()]
P={}
for l in open(pred,encoding='utf-8'):
    m=re.match(r'\| (\d+) \| `([^`]+)` (.+?) \| (T[^|]+?) \|',l)
    if m: P[m.group(2)+' '+m.group(3)]=re.findall(r'T\d',m.group(4))
T={'T1':'out_of_range_tol_filter_fault','T2':'out_of_range_tol_level_overflow','T3':'out_of_range_tol_fast_path','T4':'nl_entry_fallback_fault','T5':'nl_checked_frame_fault','T6':'nl_mosqito_tail_valid_seed','T7':'nl_unvalidated_valid_core','T8':'nl_unvalidated_core_rejects','T9':'nl_unqualified_caller_keeps'}
fail_re=re.compile(r'^test (\S+) \.\.\. FAILED')
res={}
for oc in glob.glob(os.path.join(base,'**','outcomes.json'),recursive=True):
    d=json.load(open(oc,encoding='utf-8')); root=os.path.dirname(oc)
    for o in d['outcomes']:
        sc=o['scenario']
        if not isinstance(sc,dict): 
            if sc=='Baseline': print('baseline',o['summary'],os.path.relpath(oc,base))
            continue
        n=sc['Mutant']['name']; fails=[]
        lp=os.path.join(root,o['log_path'])
        if os.path.exists(lp):
            fails=[m.group(1) for l in open(lp,encoding='utf-8',errors='replace') for m in [fail_re.match(l)] if m]
        res[n]=(o['summary'],fails)
print('outcomes',len(res),{s:sum(1 for v in res.values() if v[0]==s) for s in set(v[0] for v in res.values())})
print('set equal to the 26:',set(res)==set(want),'missing',set(want)-set(res),'extra',set(res)-set(want))
bad=0
for n in want:
    s,f=res.get(n,('ABSENT',[]))
    loc=n.replace('soneflow/src/zwtv/','').split(': ')[0]
    rep=n.rsplit(' with ',1)[1].split(' in ')[0].strip()
    cands=[k for k in P if k.split(' ',1)[0]==loc]
    key=None
    for k in cands:
        r=k.split(' ',1)[1]
        last=re.findall(r'`([^`]+)`',r)
        tail=r.split('-> ')[-1].strip().strip('`').split(' ')[0].strip('`')
        if (last and last[-1].replace('\\|','|')==rep) or tail.replace('\\|','|')==rep: key=k
    exp=P.get(key,[])
    hit=[t for t in exp if any(T[t] in x for x in f)]
    ok = s=='CaughtMutant' and len(hit)>0
    bad+= not ok
    print(('OK ' if ok else 'XX ')+s, n.replace('soneflow/src/zwtv/',''),'| pred',exp,'| failed',[x.split('::')[-1] for x in f])
print('mismatches',bad)
