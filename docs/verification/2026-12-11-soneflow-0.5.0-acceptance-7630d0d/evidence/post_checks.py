from auditlib import *
import re,collections
results={}
for suffix in ['default','internals']:
    def names(label):
        txt=(EV/(label+'.txt')).read_text(encoding='utf-8')
        return sorted(re.sub(r' \(line \d+\): test$',': test',l).replace('\\','/') for l in txt.splitlines() if l.endswith(': test'))
    base=names('doc-list-base-'+suffix);new=names('doc-list-c2-'+suffix)
    results['doctest-'+suffix]={'base_count':len(base),'c2_count':len(new),'same_collection':base==new,'base_only':sorted(set(base)-set(new)),'c2_only':sorted(set(new)-set(base)),'names':new}
    assert base==new and len(new)==29
    files=list(EV.glob('objdump-'+suffix+'-*.txt'));assert files
    values=[]
    for f in files:
        lines=f.read_text(encoding='utf-8').splitlines();active=False;block=[]
        for i,line in enumerate(lines,1):
            if re.match(r'^[0-9a-f]+ <.*>:$',line):
                active='init_mp1_table_rn' in line
            if active:block.append((i,line))
        relocs=[(i,l) for i,l in block if re.search(r'IMAGE_REL_AMD64_REL32\s+pow(?:$|[+-])',l)]
        values.append({'raw_log':f.name,'pow_relocation_count':len(relocs),'line_numbers':[i for i,l in relocs]})
        (EV/('pow-excerpt-'+suffix+'.txt')).write_text('\n'.join(f'{i}: {l}' for i,l in block)+'\n',encoding='utf-8')
        assert len(relocs)==20,(f.name,len(relocs))
    results['pow-'+suffix]=values
initial=json.loads((ROOT/'tmp/initial-integrity.json').read_text(encoding='utf-8'))
manifest=ROOT/'inputs/INPUTS-MANIFEST.sha256';wrong=[];listed=set()
for line in manifest.read_text(encoding='utf-8-sig').splitlines():
    digest,rel=line.split('  ',1);p=ROOT/'inputs'/rel;listed.add(p.resolve())
    if sha(p)!=digest:wrong.append(rel)
unlisted=[p.relative_to(ROOT/'inputs').as_posix() for p in (ROOT/'inputs').rglob('*') if p.is_file() and p.resolve() not in listed and p!=manifest]
final={'manifest_sha256':sha(manifest),'files':len(listed),'mismatches':wrong,'unlisted':unlisted,'brief_sha256':sha(ROOT/'ACCEPTANCE-BRIEF.md')}
assert final==initial
results['initial_integrity']=initial;results['final_integrity']=final;results['inputs_and_brief_unchanged']=True
for label,args in [('final-head',['rev-parse','HEAD']),('final-source-index',['ls-files','-s']),('final-tracked-status',['status','--porcelain=v1','--untracked-files=no']),('final-tracked-diff',['diff','--exit-code','HEAD','--','.']),('final-status',['status','--porcelain=v1'])]:git(label,*args)
results['source_index_unchanged']=(EV/'initial-source-index.txt').read_bytes()==(EV/'final-source-index.txt').read_bytes()
results['tracked_worktree_clean']=(EV/'final-tracked-status.txt').read_text(encoding='utf-8').strip()==''
results['head_unchanged']=(EV/'final-head.txt').read_text().strip()=='7630d0d701446c6da8072a751f61ab2b94890299'
assert all(results[k] for k in ['source_index_unchanged','tracked_worktree_clean','head_unchanged'])
ledger=[json.loads(x) for x in (ROOT/'tmp/command-ledger.jsonl').read_text(encoding='utf-8').splitlines()]
labels=['integration-default','integration-internals','ffi-test','tools-unittest','list-tests-unittest','doc_pairs','ci_test_lists','gen_tables','gen_sharpness_weights','public-api-doc','public-api-check','cbindgen-regenerate','cbindgen-compare','pow-build-default','pow-build-internals']
results['required_final_exits']={label:next(e['exit_code'] for e in reversed(ledger) if e['id']==label) for label in labels}
assert all(v==0 for v in results['required_final_exits'].values())
results['local_counts']={}
for label in ['hash-debug','hash-release','python-hashes','lib-default','lib-internals','doc-default','doc-internals','example-cli','integration-default','integration-internals','ffi-test','tools-unittest','list-tests-unittest']:
    txt=(EV/(label+'.txt')).read_text(encoding='utf-8')
    results['local_counts'][label]=[l for l in txt.splitlines() if re.search(r'test result:|passed in|passed,|Ran \d+ tests|^OK',l)]
(EV/'post-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in results.items() if not k.startswith('doctest')},ensure_ascii=False,indent=2))
