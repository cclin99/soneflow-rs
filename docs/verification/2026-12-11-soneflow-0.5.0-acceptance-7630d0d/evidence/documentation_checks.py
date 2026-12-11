from auditlib import *
import re,difflib,collections
cache={};refs={}
def blob(rev,path):
    key=rev+':'+path
    if key not in cache:
        args=['git','show',key];raw=subprocess.check_output(args,cwd=REPO)
        cache[key]=raw.decode('utf-8');refs[key]=hashlib.sha256(raw).hexdigest()
        with (ROOT/'tmp/command-ledger.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'id':'documentation-blob','cwd':str(REPO),'argv':args,'exit_code':0,'tail':['SHA256='+refs[key]]})+'\n')
    return cache[key]
def esc(s):return s.replace('|','\\|').replace('\n','<br>')
def mapped(path,start,end=None):
    aa=blob('6791b5d',path).splitlines();bb=blob('7630d0d',path).splitlines();end=end or start
    indices=[]
    for tag,a0,a1,b0,b1 in difflib.SequenceMatcher(None,aa,bb,autojunk=False).get_opcodes():
        if a0<end and a1>=start:
            if tag=='equal':indices.extend(range(b0+max(start-1-a0,0),b0+min(end-a0,a1-a0)))
            else:indices.extend(range(b0,b1))
        if tag=='insert' and start-1<=a0<=end:indices.extend(range(b0,b1))
    indices=sorted(set(indices))
    return '\n'.join(f'{i+1}: {aa[i]}' for i in range(start-1,end)), '\n'.join(f'{i+1}: {bb[i]}' for i in indices)
locations=[
('PF-1','soneflow/src/core/sharpness.rs',16,16,'The common sharpness operation order applies to scalar, AVX2 and NEON; hash/contract tests cover NEON.'),
('PF-5/1','soneflow/src/zwtv/batch_checked/nl_unit.rs',2,2,'aarch64 nonlinear.rs:9 aliases neon::nonlinear; four lanes per group.'),
('PF-5/2','soneflow/src/zwtv/batch_checked/nl_unit.rs',14,14,'NlGroupJob and neon.rs use four-band groups.'),
('PF-5/3','soneflow/src/zwtv/batch_checked/nl_unit.rs',171,171,'Hook lane count is 4 for either SIMD implementation.'),
('PF-5/4','soneflow/src/zwtv/batch_checked/nl_unit.rs',83,84,'Stage qualification uses architecture-specific floating-point environments.'),
('PF-5/5','soneflow/src/zwtv/batch_checked/nl_unit.rs',124,124,'R fallback handles unqualified environment on both architectures.'),
('PF-5/6','soneflow/src/zwtv/batch_checked/shared.rs',11,11,'StageCtx.qualified is set from caller qualification.'),
('PF-5/7','soneflow/src/zwtv/stream/denormal.rs',3,3,'Drop restores MXCSR or FPCR/FPSR, lines 36-74.'),
('PF-2 EN','docs/ROADMAP.md',65,65,'Shared use_simd/cfg aliases match batch/stream source.'),
('PF-2 ZH','docs/ROADMAP.zh-TW.md',65,65,'Semantically equivalent to English.'),
('PF-3 EN','docs/BEHAVIOUR-CONTRACTS.md',46,46,'Explicit tolerance and test-signal qualification, rather than universal bitwise claim.'),
('PF-3 ZH','docs/BEHAVIOUR-CONTRACTS.zh-TW.md',46,46,'Semantically equivalent to English; same test references.'),
('WP4a #9 code','soneflow/src/numeric_guard.rs',348,348,'Integer-only to_bits/bit mask/wrapping_add affects neither status register.'),
('WP4a #9 EN','docs/BEHAVIOUR-CONTRACTS.md',38,38,'MXCSR promise explicitly scoped to x86-64; following FPCR/FPSR row unchanged.'),
('WP4a #9 ZH','docs/BEHAVIOUR-CONTRACTS.zh-TW.md',38,38,'Semantically equivalent to English.'),
('P-3(E) EN','docs/RELEASE-CHECKLIST.md',16,16,'Freeze Python constants from automatic set, as Python lacks force_scalar.'),
('P-3(E) ZH','docs/RELEASE-CHECKLIST.zh-TW.md',16,16,'Semantically equivalent to English.'),
('P-3(E) CI','.github/workflows/ci.yml',117,120,'Comment now includes both tests and [auto]/[scalar]; parsed workflow unchanged.'),
('P-5(E)','soneflow/tests/py_contract_dump.rs',120,120,'Ignore reason names smoke and sharpness; test remains ignored.'),
('P2(B)/1','soneflow/src/zwtv/batch_checked/tests.rs',1200,1200,'Only avx2 -> simd within message literal.'),
('P2(B)/2','soneflow/src/zwtv/batch_checked/tests.rs',1203,1203,'Only avx2 -> simd within message literal.'),
('PC-9 x86','soneflow/src/numeric_guard.rs',38,40,'Fixed positive finite upper; no assertion; product callers use CORE_MAX or f64::MAX.'),
('PC-9 ARM','soneflow/src/numeric_guard.rs',69,74,'Requirement and product-call qualification explicit; no executable doctest.'),
('PC-9 wrapper','soneflow/src/zwtv/third_octave_levels/neon.rs',155,156,'Same bound contract on F64x4 wrapper; product callers satisfy it.')]
rows=['# Documentation audit / 文件逐項對照','', 'Git object text is used throughout, so worktree CRLF does not affect comparisons. Specifications: inputs/parking-lot-r2-excerpt.md and inputs/plan-excerpt.md; implementation report was not used as proof.','', '## E1.6 and E1.7 locations','', '| Requirement | File | Before at 6791b5d | After at C2 | Assessment |','|---|---|---|---|---|']
for label,path,a,b,why in locations:
    old,new=mapped(path,a,b);rows.append(f'| {label} | `{path}` | {esc(old)} | {esc(new)} | PASS: {why} |')
rows+=['','P9(B) and P4(B): CONTRIBUTING.md:111-127 were added. Third-architecture compile success is deliberately not claimed: simd/mod.rs:73-89 and stream/denormal.rs:76-84 provide fallbacks, while fp_environment.rs:59-60,123-124,178 and stream/env_tests.rs:30 plus cfg-gated consumers show the stated test limitations. This is a narrower, source-supported disclosure than the parking-lot wording. Both patterns already exist at v0.4.0. No third-architecture build was run.','', 'PC-9: product callers are nonlinear_decay/avx2.rs:107,187,194; nonlinear_decay/neon.rs:97,177,185; third_octave_levels/avx2.rs:37 and neon.rs:228. The bounds are CORE_MAX=1e306 or f64::MAX; both positive and finite. The test helper numeric_guard/test_env.rs accepts arbitrary bounds, so “every caller in the product code” is the precise scope. No assertion or executable doctest was added.','', 'E1.8: CONTRIBUTING.md:134-140 explains LF configuration, Git Bash redirection and no CR characters. cbindgen.toml and the header are unchanged from the branch start; the header is also unchanged from v0.4.0. Local regeneration is independently byte-compared.','', '## Every 0.4.0 occurrence at C2','', '| Source | Text | Classification |','|---|---|---|']
grep=(EV/'grep-v040.txt').read_text(encoding='utf-8')
historical=False
for line in grep.splitlines():
    _,path,ln,text_=line.split(':',3);n=int(ln)
    if path=='CHANGELOG.md' and n>=145:
        if not historical:rows.append('| CHANGELOG.md:145 onward | Historical 0.4.0 release section, including lines 219, 221, 223 | History; no missed bump |');historical=True
        continue
    kind='Comparison with 0.4.0; no missed bump' if path.startswith('README') or (path=='CHANGELOG.md') else 'History; no missed bump'
    rows.append(f'| `{path}:{n}` | {esc(text_)} | {kind} |')
rows+=['','## E1.4, E1.5, E1.10 static checks','', '| Check | Result and evidence |','|---|---|',
'| ROADMAP both languages | PASS: current state/scope/execution order use 0.5.0; NEON released; Added-after-that names 0.4.0. Line 15 is byte-identical to 6791b5d. |',
'| RELEASE-CHECKLIST both languages | PASS: measured-results step names 0.5.0; Python refreeze explicitly [auto]. |',
'| Pair metadata | ROADMAP, RELEASE-CHECKLIST, BEHAVIOUR-CONTRACTS both languages: synced 2026-12-11; doc_pairs tool verifies pair metadata and references. |',
'| README draft language | Neither reviewed phrase remains. Measured-results title/date and line 47 include aarch64. Annex subsection has no changed lines in diff-v040-readme.txt; its body is not substantively reviewed. |',
'| SOP prerequisites | GOLDEN-REGEN-SOP.md names setup_env.sh, gen_golden.py, golden_manifest.py, golden.sha256, requirements.lock and the named local-only tests; tracked path existence confirmed only. Lock pins Python 3.11.9, numpy 2.4.6, scipy 1.17.1, matplotlib 3.11.0, pyuff 2.5.6, maturin 1.14.1 and MoSQITo tarball 1.2.1 SHA256. Externally supplied ISO material and tarball are prerequisites, intentionally not present or inspected here. No SOP command executed. |',
'| Platform claims | simd/mod.rs:19-89 implements AVX2+FMA/NEON runtime selection and force_scalar. batch_checked/levels.rs and nonlinear.rs alias the corresponding kernels; stream/mod.rs retains the selected backend. numeric_guard.rs:360-373 reads MXCSR/FPCR rounding; batch_guard.rs:25-30 maps NonRn to UnsupportedRounding; stream/mod.rs:383-397 maps quality calls to UnsupportedRoundingMode, Unknown to UnsupportedEnvironment. The unknown case is for architectures other than x86_64/aarch64. Listed tolerance tests, not all possible signals, support BEHAVIOUR-CONTRACTS:46. |',
'| Third-party/security/community | Only CITATION version/date differ from v0.4.0; THIRD_PARTY_NOTICES, SECURITY and community template files have no changed stale-version claims. The date 2026-12-12 is provisional under the accepted release plan. |',
'| New files and machine paths | git diff --name-status inventoried all added paths, with docs/verification names-only; no data/private/local credentials. The 76 changed/new non-verification files passed strict redaction check individually. Existing verification additions are covered by CI tools log line 1069 clean, not recursively inspected locally. |']
# Compare all numeric tokens in the parallel measured-results lines as multisets.
en=blob('7630d0d','README.md').splitlines();zh=blob('7630d0d','README.zh-TW.md').splitlines()
numeric=[]
pat=r'(?<![A-Za-z0-9])\d+(?:\.\d+)*(?:e[+-]?\d+)?'
for i in list(range(294,324))+list(range(328,345)):
    a=collections.Counter(re.findall(pat,en[i-1]));b=collections.Counter(re.findall(pat,zh[i-1]))
    if a or b:numeric.append({'line':i,'equal':a==b,'en':dict(a),'zh':dict(b)})
roadmap15={p:blob('6791b5d',p).splitlines()[14]==blob('7630d0d',p).splitlines()[14] for p in ['docs/ROADMAP.md','docs/ROADMAP.zh-TW.md']}
git('diff-static-community','diff','v0.4.0','7630d0d','--','THIRD_PARTY_NOTICES.md','CITATION.cff','SECURITY.md','.github/ISSUE_TEMPLATE','.github/PULL_REQUEST_TEMPLATE.md')
git('diff-cbindgen-unchanged','diff','6791b5d','7630d0d','--','soneflow-ffi/cbindgen.toml','soneflow-ffi/include/soneflow.h')
git('release-history','log','--oneline','v0.4.0..7630d0d','--','.github/workflows/ci.yml','Cargo.lock')
git('source-capability-grep','grep','-n','-E','neon_available|use_neon|UnsupportedRounding|UnsupportedEnvironment|rounding_bits|lanes_valid\\(','7630d0d','--','soneflow/src/simd','soneflow/src/numeric_guard.rs','soneflow/src/batch_guard.rs','soneflow/src/zwtv/nonlinear_decay','soneflow/src/zwtv/third_octave_levels','soneflow/src/zwtv/stream/mod.rs')
git('new-file-names-all','diff','--name-status','--diff-filter=A','v0.4.0','7630d0d')
paths=['tools/setup_env.sh','tools/gen_golden.py','tools/golden_manifest.py','tools/golden.sha256','tools/requirements.lock','soneflow/tests/golden_core.rs','soneflow/tests/golden_dsp.rs','soneflow/tests/golden_zwst.rs','soneflow/tests/golden_zwtv.rs','soneflow/tests/stream_golden.rs','soneflow/tests/annexb.rs']
git('sop-paths-only','ls-tree','-r','--name-only','7630d0d','--',*paths)
for p in ['soneflow/tests/fp_environment.rs','soneflow/src/zwtv/stream/env_tests.rs']:
    git('third-arch-history-'+pathlib.Path(p).stem,'diff','v0.4.0','7630d0d','--',p)
(EV/'documentation-audit.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
(EV/'documentation-results.json').write_text(json.dumps({'parallel_numeric_tokens':numeric,'roadmap_line15_unchanged':roadmap15,'blob_sha256':refs},indent=2,ensure_ascii=False),encoding='utf-8')
print('ROADMAP15',roadmap15);print('Bilingual numeric mismatches',[(d['line'],d['en'],d['zh']) for d in numeric if not d['equal']]);print('Location table rows',len(locations))
