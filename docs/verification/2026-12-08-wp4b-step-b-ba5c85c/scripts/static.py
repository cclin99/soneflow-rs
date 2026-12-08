from verify import *
import re
run('unittest-all',['python','-m','unittest','discover','-s','tools','-p','test_*.py','-v'])
run('contract-refs',['python','-c',"import sys,re; sys.path.insert(0,'tools'); import contract_tests as c; from pathlib import Path; en=c.references(Path('docs/BEHAVIOUR-CONTRACTS.md').read_text(encoding='utf-8')); zh=c.references(Path('docs/BEHAVIOUR-CONTRACTS.zh-TW.md').read_text(encoding='utf-8')); assert en==zh; missing=[p+'::'+n for p,n in en if not re.search(r'(?:fn|def)\\s+'+re.escape(n)+r'\\s*\\(',Path(p).read_text(encoding='utf-8'))]; assert not missing,missing; print('refs equal and source names present:',len(en)); print('Source existence only; ARM CI collection is pending')"])
run('baseline-worktree',['git','worktree','add',str(ROOT/'tmp/base'),'65b0edd'])
run('fast-path-base',['git','grep','-n','fast_path_backends(','65b0edd','--','soneflow/src'])
run('fast-path-head',['git','grep','-n','fast_path_backends(','ba5c85c','--','soneflow/src'])
run('force-scalar-search',['git','grep','-n','set_force_scalar(','--','soneflow/src'])
run('simd-state',['git','show','ba5c85c:soneflow/src/simd/mod.rs'])
run('fallback-dispatch',['git','grep','-n','-E','let _ = use_simd|use_avx2\\(|pub.struct.StreamFrame|enum TolKernel','--','soneflow/src/zwtv/batch_checked/levels.rs','soneflow/src/zwtv/batch_checked/nonlinear.rs','soneflow/src/zwtv/stream/mod.rs','soneflow/src/zwtv/stream/frame.rs','soneflow/src/zwtv/stream/tol_stage.rs'])
inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'inputs').glob('*.md')}
(OUT/'input-sha256.json').write_text(json.dumps(inputs,indent=2),encoding='utf-8')
