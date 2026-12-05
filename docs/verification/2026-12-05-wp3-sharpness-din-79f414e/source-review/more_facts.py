import os
from pathlib import Path
import json,csv,math,re
root=Path(os.environ['WP3_ACCEPTANCE_ROOT']);out=root/'tmp/evidence';result={}
for run in ['47457599698','47457603297']:
    base=next(p for p in (root/'inputs/bench'/f'run-{run}').iterdir() if p.is_dir())
    supplied=list(csv.DictReader((base/'rounds.csv').open()));computed=list(csv.DictReader((out/f'performance/aarch64/{run}-rounds.csv').open()));index={(int(r['round']),r['arm'],r['bench']):float(r['median_ns']) for r in computed};bad=[]
    for r in supplied:
        key=(int(r['round']),r['side'],r['bench']);expected='old-new' if int(r['round'])%2 else 'new-old'; assert r['order']==expected
        if key not in index or float(r['median_ns'])!=index[key]:bad.append(r)
    assert len(supplied)==len(index)==120 and not bad
    md=(base/'summary.md').read_text();summary=json.loads((out/'performance/aarch64/recomputed.json').read_text())[run]['benches']
    md_bad=[]
    for key,v in summary.items():
        section=md.split('## '+key+'\n',1)[1].split('\n## ',1)[0]
        for arm in ['old','new']:
            a=v[arm];row='| '+arm+' | 30 | '+' | '.join(f'{a[x]/1e6:.3f}' for x in ['mean_ns','sd_ns','median_ns','min_ns','max_ns'])+' |'
            if row not in section:md_bad.append([key,arm])
        for label,field in [('dbar = ','dbar_ns'),('s_d = ','sd_ns'),('SE = ','se_ns'),('dbar + t * SE = ','upper_ns')]:
            if label+f'{v["paired"][field]/1e6:.3f} ms' not in section:md_bad.append([key,field])
    assert not md_bad,md_bad
    result[run]=dict(csv_rows=len(supplied),csv_mismatches=bad,orders=sorted(set(r['order'] for r in supplied)),summary_markdown_mismatches=md_bad,runlog_metadata=[l for l in (base.parent/'run.log').read_text(encoding='utf-8-sig').splitlines() if any(x in l for x in ['rounds: 30','old: 9c0a43b','new: 79f414e','filter: stream_push','CARGO_PROFILE_BENCH_CODEGEN_UNITS'])][:15])
(out/'performance/aarch64/supplied-output-check.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:{a:v for a,v in x.items() if a not in ['summary_markdown_lines','runlog_metadata']} for k,x in result.items()},indent=2))
# CI per-cell presence and count for macOS; preserve full names.
ci=json.loads((out/'source-review/ci-current-summary.json').read_text());mac=ci['test (macos-15)']['rust_tests'];ffi=ci['ffi (macos-15)']['rust_tests']
log=(root/'inputs/ci/run-47454348164-79f414e.log').read_text(encoding='utf-8-sig').splitlines()
py=[]
for l in log:
    if l.startswith('py (macos-15)\t'):
        m=re.search(r'(tests/test_sharpness.py::.*?) PASSED',l)
        if m:py.append(m.group(1))
rows={'7':[x for x in mac if x=='sharpness_from_signal_equals_sharpness_from_loudness_bitwise'],'8':[x for x in mac if '::t6_' in x or x=='stream_sharpness_equals_batch_sharpness_bitwise'],'9':[x for x in mac if '::t7_' in x],'10':[x for x in mac if '::t7b_' in x],'11':[x for x in ffi if x in ['batch_matches_rust_bitwise_on_synthetic_signals','batch_errors_match_rust_codes_without_output_writes','stream_matches_rust_on_signed_synthetic_chunks','stream_matches_batch_tv_bitwise','stream_push_errors_are_atomic','stream_flush_errors_are_atomic']],'12':sorted(set(py))}
(out/'source-review/macos-prereg-cells.json').write_text(json.dumps(rows,indent=2));print('macOS cells:',{k:len(v) for k,v in rows.items()});assert all(rows.values())
