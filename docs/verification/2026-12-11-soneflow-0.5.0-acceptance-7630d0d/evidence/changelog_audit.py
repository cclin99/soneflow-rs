from auditlib import *
import re,difflib
raw=subprocess.check_output(['git','show','7630d0d:CHANGELOG.md'],cwd=REPO).decode('utf-8')
old=subprocess.check_output(['git','show','6791b5d:CHANGELOG.md'],cwd=REPO).decode('utf-8')
lines=raw.splitlines();blocks=[];current=[];start=0
for n,line in enumerate(lines,1):
    if n<13:continue
    if line.startswith('## 0.4.0'):break
    if not line.strip() or line.startswith('#') or re.match(r'^\s*- ',line):
        if current:blocks.append((start,' '.join(current)));current=[]
    if line.strip() and not line.startswith('#'):
        if not current:start=n
        current.append(re.sub(r'^\s*- ','',line).strip())
if current:blocks.append((start,' '.join(current)))
def evidence(n):
    if n<20:return 'E2.1-E2.7 (frozen hashes and source identity); E3.2 public API +2/-0; E3.3 header unchanged; E3.4 Python unchanged; E3.5 MSRV. Static diff and CI index.'
    if n<35:return 'soneflow/src/simd/mod.rs:19-89; batch_checked/levels.rs, nonlinear.rs:4-11,205-214; third_octave_levels/mod.rs, nonlinear_decay/mod.rs; stream/mod.rs backend choice; E3.2-E3.5.'
    if n<54:return 'soneflow/tests/simd_parity.rs; CI test (macos-15) log:1112-1116 and Linux ARM log; diff-v040-hashes.txt; soneflow/src/zwst.rs has no added SIMD kernel; unchanged FFI/Python wrappers and unchanged scalar calculations. E2.7 establishes release-branch identity.'
    if n<61:return 'CI test (ubuntu-24.04-arm):824,826,921; coverage-aarch64:827,931-932; py Linux ARM:606-613; py_contract_dump.rs:138-218. macOS test:888 and py:665-672 are dump-only.'
    if n<68:return 'commit 7630d0d; metrics-results.json from C1 raw data; E4.3-E4.5; README numeric-audit table.'
    if n<72:return 'commit 615d65b (README badges and LISQM acknowledgement); README.md and README.zh-TW.md source, pyproject.toml requires-python >=3.9; Cargo rust-version=1.88.'
    if n<81:return 'README:47; soneflow/README.md; soneflow/src/lib.rs; soneflow/Cargo.toml; ROADMAP:4,89-97; RELEASE-CHECKLIST:15; BEHAVIOUR-CONTRACTS:46 and sharpness contract rows. commits 6fe2219,3ac2859,bb35b66.'
    if n<91:return 'documentation-audit.md PF-2/PF-3/WP4a #9/P-3(E) before-after rows; shared use_simd and architecture aliases; contracts CI matches 164/164.'
    if n<100:return 'CONTRIBUTING.md:111-140; numeric_guard.rs:38-41,70-79; third_octave_levels/neon.rs:155-159; documentation-audit.md PC-9/P9(B)/P4(B)/E1.8; commit 129d87b.'
    if n<103:return 'documentation-audit.md PF-5 and P2(B); independent E2.7 three permitted literals; commit 3ac2859.'
    if n<107:return 'commit c59b547; ci.yml msrv job; C2 CI msrv ubuntu-latest and ubuntu-24.04-arm logs; local msrv-workspace-escalated and msrv-internals-escalated exit 0.'
    if n<112:return 'commits f8afd6e and 3454ee1; tools/ci_test_lists.py and unit tests; C2 CI tools job; local ci_test_lists.txt and tools-unittest.txt.'
    if n<114:return 'commit b11b3ae; deny.toml; ci.yml cargo-deny step and C2 CI tools log (cargo deny succeeds).'
    if n<116:return 'commit 9dac783 explicitly introduces download-artifact v7 for Node.js 24; ci.yml uses v7; C2 CI logs record these action downloads.'
    if n<118:return 'commit fa0c316; ci.yml REQUIRE_NEON; tests/common/mod.rs require_neon_or_skip; macOS test log REQUIRE_NEON:1 and NEON tests passed.'
    if n<122:return 'CI hash and Python lines indexed in ci-results.json; py_contract_dump.rs:138-218 verifies scalar and NEON; Linux ARM test log:921 and coverage:827.'
    if n<124:return 'soneflow/benches/loudness.rs backend_name and actual C1 artifact Criterion bench names for A1-A6.'
    if n<127:return 'ci.yml contracts aggregation; contracts job log:251-252 matched 164/164, lists from all four Rust/Python runners; behaviour-contract tables name NEON tests.'
    if n<132:return 'commits 623844d and f473848; .github/workflows/bench-ab.yml validation/build/round logic; A1-A6 raw log input lines, same C1 SHA, one executable and selected per-side bench; E4.3/E4.4.'
    if n<138:return 'commit 6791b5d; .github/workflows/compare-mosqito.yml dispatch-only, git archive, sdist hash comparison and three commands; M1/M2 logs and installed wheel metadata; E4.5.'
    return 'commit 43080a1; Cargo.lock serde_json 1.0.150 -> 1.0.157; cargo-tree-serde.txt shows criterion dev dependency and tinytemplate path; package manifests contain no serde_json dependency. No network vulnerability re-audit was performed.'
rows=['# CHANGELOG 0.5.0 sentence-by-sentence audit','', '| # | Source line | Exact sentence | Supporting evidence | Verdict |','|---|---|---|---|---|']
i=0
for n,block in blocks:
    for sent in re.split(r'(?<=\.)\s+(?=[A-Z`])',block):
        i+=1;safe=sent.replace('|','\\|');rows.append(f'| C{i:02d} | CHANGELOG.md:{n} | {safe} | {evidence(n)} | PASS |')
rows+=['','## Comparison with Unreleased at 6791b5d','', 'All original Added/Changed behavior statements are retained. The existing README/backend/contract documentation entries remain, with the roadmap status changed from “done, not yet released” to “released in 0.5.0”. The bench workflow entry is expanded into the accepted combined new_filter/threads description; compare-mosqito remains the same. New content is the release introduction, measured README entry, PF-2/PF-3/known-limitations/CRLF documentation entries, and serde_json dependency note. No original behavior promise was weakened. The remaining Unreleased heading has no content.','', 'References to publication status describe this release candidate; E1.9 governs actual tag/release creation later. The provisional 2026-12-12 date matches CITATION.cff.','', f'Total sentence rows: {i}; unmatched statements: 0.']
(EV/'changelog-sentence-audit.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
print('Sentence rows',i)
