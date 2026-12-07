from pathlib import Path
import json,re,hashlib
W=Path('<WORK_DIR>');R=W/'repo';E=R/'docs/verification/2026-12-06-ci-guards-stage1-r4-6beda5e'
p=E/'ci-summary.json';a=json.loads(p.read_text());prev=json.loads((W/'inputs/ci/run-47662371535-9ba105e.jobs.json').read_text());old={(j['name'],s['name'],s['conclusion']) for j in prev['jobs'] for s in j['steps'] if s['conclusion']!='success'};now={(s['job'],s['step'],s['conclusion']) for s in a['non_success_steps']};a['non_success_steps_identical_to_r3_in_order']=a.pop('non_success_steps_identical_to_r3');a['non_success_steps_identical_to_r3_as_set']=old==now;a['new_non_success_steps']=sorted(now-old);a['removed_non_success_steps']=sorted(old-now);p.write_text(json.dumps(a,indent=2)+'\n');print(a['new_non_success_steps'],a['removed_non_success_steps'])
lines=[]
for n,line in enumerate((W/'inputs/ci/run-47666744080-6beda5e.log').open(encoding='utf-8'),1):
 if line.startswith('tools\t') and any(x in line for x in ['host: x86_64-unknown-linux-gnu','Successfully set up CPython','rustc 1.100.1']):lines.append(f'{n}: {line}')
 if line.startswith('test (ubuntu-latest)\tRun cargo test --lib\t') and ('##[group]' in line or 'Finished' in line):lines.append(f'{n}: {line}')
(E/'mixed-ci-prerequisites.txt').write_text(''.join(lines),encoding='utf-8')
(E/'inspection-audit.md').write_text('''# Inspection and warning audit
- All 19 job conclusions are success. Non-success steps are 21 pre-existing platform/feature conditional skips; sorted job/step/conclusion sets match round 3 (job completion ordering differs). Workflow diff from 0608a70 is empty, so no new exemption was added.
- Tools main unittest group: 296 tests, OK; exactly 62 test_ci_test_lists cases are named; separate list_tests group: 10 tests, OK. No unittest skip count is present. The word skipped in test method/class names is test coverage of skipped handling, not evidence those cases were skipped.
- Both MSRV 1.88.0 jobs show both prescribed cargo checks Finished. Current CI logs are supplied exports, not live API refresh; full source input hashes are recorded.
- arch/contracts annotation input has a .json suffix but is two labeled job blocks, not standalone JSON. The first parser attempt exited 1; recovery parses each bracketed array and binds job IDs 146136885504 and 146137456761 to CI metadata. Both arrays are empty. The original supplied text is retained in ci-annotations.txt.
- Buffer() DEP0005 warnings in arch/contracts remain. They are not Node.js 20 action-runtime deprecation warnings. No requested Node.js 20 warning was found. Existing composite-action skipped branches do not add workflow exemptions.
- cargo-deny 0.20.2 reports a duplicate syn warning, but advisories, bans, licenses and sources all report ok, exit 0. Configuration and Cargo.lock are unchanged.
- PyYAML availability returned 1 (not installed); no package installed. The mutation uses the existing YAML literal-block form, shell tokens checked by shlex, TOML config parsed by tomllib. No claim of a full YAML-parser or mutated Actions validation is made.
- Newly ran only the explicitly authorized unit test file and gate, mutation gate checks, the isolated Python runner behavior demonstration, cargo deny, and git/read-only metadata commands. No local cargo test/check, pytest, ISO material checker, or data-reading test/tool executed.
''',encoding='utf-8')
print('tools gate test cases',len(re.findall(r'\(tools\.test_ci_test_lists\.',(E/'ci-tools-excerpts.txt').read_text())))
