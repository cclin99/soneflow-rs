import json, re, sys, subprocess
from pathlib import Path
from collections import Counter
from verify import ROOT, REPO, OUT

def write(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def lists():
    results={}
    for label in ['lib-default','lib-internals','integration-default','integration-internals']:
        def read(which):
            text=(OUT/'logs'/f'list-{which}-{label}.txt').read_text(encoding='utf-8')
            return sorted(re.findall(r'^(.+): (?:test|benchmark)$',text,re.M))
        before,after=read('base'),read('head')
        results[label]=dict(baseline_count=len(before),head_count=len(after),removed=list((Counter(before)-Counter(after)).elements()),added=list((Counter(after)-Counter(before)).elements()),baseline=before,head=after)
        assert not results[label]['removed']
    write('test-list-comparison.json',results)
    print('test lists:',[(k,v['baseline_count'],v['head_count'],len(v['removed']),len(v['added'])) for k,v in results.items()])

def numeric():
    b2=(ROOT/'inputs/IMPLEMENTATION-REPORT-B2.md').read_text(encoding='utf-8')
    results={}
    for name,pattern,num in [('simd-parity',r'^(?:batch n(?:_specific)?|stream n) (?:bursts|onset): .+$',6),('stream-specific',r'^stream n_specific (?:bursts|onset): .+$',2)]:
        expected=re.findall(pattern,b2,re.M)
        actual=re.findall(pattern,(OUT/'logs'/f'{name}.txt').read_text(encoding='utf-8'),re.M)
        assert len(actual)==len(expected)==num
        results[name]=dict(expected=expected,actual=actual,exact_lines_equal=sorted(expected)==sorted(actual),order_equal=expected==actual)
        assert results[name]['exact_lines_equal']
    pattern=r'^(?:sharpness )?hash gate: asserted .+$'
    base=re.findall(pattern,(OUT/'logs/hash-gate-base.txt').read_text(encoding='utf-8'),re.M)
    head=re.findall(pattern,(OUT/'logs/hash-gate.txt').read_text(encoding='utf-8'),re.M)
    assert len(base)==len(head)==2 and base==head
    results['hash-gate']=dict(baseline=base,head=head,exact_lines_equal=True)
    write('numerical-comparison.json',results)
    print('numerical output: 6 parity + 2 specific + 2 asserted hash lines identical')

def riscv():
    results={}
    def parse(which,feature):
        txt=(OUT/'logs'/f'riscv-{which}-{feature}-all.txt').read_text(encoding='utf-8')
        result=[]
        for m in re.finditer(r'^error(?:\[([^]]+)\])?: (.+)\n',txt,re.M):
            msg=m.group(2)
            if msg.startswith('could not compile '):continue
            rest=txt[m.end():]
            loc=re.search(r'^\s*--> (.+):(\d+):(\d+)\s*$',rest,re.M)
            assert loc,(which,feature,msg)
            result.append(dict(code=m.group(1),file=loc.group(1).replace('\\','/'),line=int(loc.group(2)),column=int(loc.group(3)),message=msg))
        return sorted(result,key=lambda x:(x['file'],x['line'],x['column'],x['message']))
    for feat in ['default','internals']:
        base,head=parse('base',feat),parse('head',feat)
        assert len(base)==len(head)==14
        assert base==head
        results[feat]=dict(baseline=base,head=head,exact_diagnostic_set_equal=True,count=14)
    write('riscv-diagnostic-comparison.json',results)
    print('riscv: 14 full diagnostics identical per feature')

def metrics():
    sys.path.insert(0,str(REPO/'tools'))
    from arch_check import code_lines
    from rust_source import TestClassifier
    before=json.loads((OUT/'fnmetrics-base.json').read_text())
    after=json.loads((OUT/'fnmetrics-head.json').read_text())
    bp=[x for x in before if not x['test']];ap=[x for x in after if not x['test']]
    names={(x['file'],x['name']) for x in bp}
    new=[x for x in ap if (x['file'],x['name']) not in names]
    renames={'validate_simd_slice':'validate_avx2_slice','simd_advance_emit':'avx2_advance_emit','simd_advance':'avx2_advance','run_simd_fast_block':'run_avx2_fast_block','advance_simd':'advance_avx2'}
    moved=[];implemented=[]
    for x in new:
        old_name=renames.get(x['name'])
        matches=[b for b in bp if b['file']==x['file'] and b['name']==old_name] if old_name else []
        if x['file']=='soneflow/src/zwtv/simd_common.rs' and x['name']=='merge_fault':
            matches=[b for b in bp if b['file']=='soneflow/src/zwtv/third_octave_levels/avx2.rs' and b['name']=='merge_fault']
        if matches:moved.append(dict(before=matches[0],after=x))
        else:implemented.append(x)
    critical=[]
    for file,name in [('zwtv/stream/tol_stage.rs','advance_sample_checked'),('zwtv/batch_checked/nonlinear.rs','nonlinear_with_backend'),('zwtv/batch_checked/levels.rs','levels_with_backend')]:
        b=[x for x in bp if x['file']=='soneflow/src/'+file and x['name']==name]
        a=[x for x in ap if x['file']=='soneflow/src/'+file and x['name']==name]
        assert len(b)==len(a)==1
        critical.append(dict(file=file,name=name,before=b[0],after=a[0]))
    files=subprocess.check_output(['git','diff','--name-only','639f7cd','99720bf','--','*.rs'],cwd=REPO,text=True).splitlines()
    counts=[]
    baseclass=TestClassifier(ROOT/'tmp/base/soneflow/src');headclass=TestClassifier(REPO/'soneflow/src')
    for file in files:
        old=ROOT/'tmp/base'/file;current=REPO/file
        oldtext=old.read_text(encoding='utf-8') if old.exists() else ''
        # Preserve the report's lexical code_lines convention; whole test-module
        # classifications are additionally listed to avoid calling test code product.
        counts.append(dict(file=file,code_lines_before=code_lines(oldtext),code_lines_after=code_lines(current.read_text(encoding='utf-8')),whole_file_test=headclass.is_test(current,1),product_functions_before=sum(x['file']==file for x in bp),product_functions_after=sum(x['file']==file for x in ap)))
    result=dict(product_total_before=len(bp),product_total_after=len(ap),product_per_crate={c:dict(before=sum(x['file'].startswith(c+'/') for x in bp),after=sum(x['file'].startswith(c+'/') for x in ap)) for c in ['soneflow','soneflow-ffi','soneflow-py']},new_functions=new,new_function_identity='file + function name; renamed/moved functions are included',moved_or_renamed=moved,new_implementation_functions=implemented,new_max_cc=max(x['cc'] for x in implemented),new_max_ploc=max(x['ploc'] for x in implemented),critical=critical,changed_files=counts,product_violations=[x for x in ap if x['cc']>15 or x['ploc']>80])
    assert not result['product_violations']
    assert all(x['code_lines_after']<=550 for x in counts)
    write('metrics-comparison.json',result)
    print('metrics:',len(bp),len(ap),'new max CC/ploc',result['new_max_cc'],result['new_max_ploc'])
    print('critical:',[(x['name'],x['after']['cc'],x['after']['ploc']) for x in critical])

if __name__=='__main__':
    for item in sys.argv[1:] or ['lists','numeric','riscv','metrics']:globals()[item]()
