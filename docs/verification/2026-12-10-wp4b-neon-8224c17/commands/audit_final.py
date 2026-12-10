import pathlib,json,re,hashlib,ast,subprocess,csv
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'repo/docs/verification/2026-12-10-wp4b-neon-8224c17';I=R/'inputs';C=I/'ci/g-ci-48550249333';H=json.loads((D/'source-hashes.json').read_text());e=[]
def read(p):
 b=p.read_bytes();H[p.relative_to(R).as_posix()]=hashlib.sha256(b).hexdigest();return b.decode('utf-8-sig')
def save(n,x):(D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
jobs={name:(C/f'job-{num}.log') for num,name in (l.split('\t') for l in read(C/'jobs.tsv').splitlines())};logs={k:read(v) for k,v in jobs.items()}
def check(gate,job,pat):
 hits=[{'line':n,'text':l} for n,l in enumerate(logs[job].splitlines(),1) if re.search(pat,l)];assert hits,(gate,job,pat);e.append({'gate':gate,'job':job,'source':jobs[job].relative_to(R).as_posix(),'pattern':pat,'hits':hits})
arms=['test (ubuntu-24.04-arm)','test (macos-15)'];alltests=arms+['test (ubuntu-latest)','test (windows-latest)']
patterns={'E1.1':['filter_bank_neon_matches_scalar','filter_bank_simd_hash_is_the_same_on_linux_x86_64_and_aarch64'],'E1.2':['nl_loudness_neon_matches_scalar'],'E1.3':['stream_simd_matches_scalar_end_to_end','batch_simd_matches_scalar_end_to_end','stream_simd_specific_loudness_matches_scalar_end_to_end'],'E1.4':['neon_dispatch_follows_detection_and_force_scalar','automatic_dispatch_is_the_detected_simd_backend'],'E1.5':['automatic_batch_backend_runs_simd_units','scalar_batch_backend_runs_no_simd_unit','automatic_stream_backend_runs_simd_fast_blocks','scalar_stream_backend_runs_no_simd_fast_block'],'E1.7':['c4_negative_subnormal_with_daz_is_rejected_in_each_lane','c4_integer_predicate_matches_scalar_and_preserves_full_mxcsr','c4_tw_prestate_fault_cannot_be_hidden_by_overwrite'],'E1.8':['order5_batch_simd_lane_isolation_tol_and_nl'],'E1.9':['flushing_worker_takes_every_batch_fast_path_bit_exactly','flush_to_zero_caller_takes_the_stream_fast_path_bit_exactly','order3_dual_buffer_alignment_coeffs_swap_cold_reset_and_env_dispatch','push_and_flush_restore_fpcr_and_fpsr'],'E1.10':['sharpness_from_signal_equals_sharpness_from_loudness_bitwise','stream_sharpness_equals_batch_sharpness_bitwise']}
for gate,names in patterns.items():
 for job in arms:
  for name in names:check(gate,job,re.escape(name)+r' \.\.\. ok')
for job in arms+['coverage-aarch64']:check('E1.6',job,r'REQUIRE_NEON: 1')
renames=json.loads((D/'tests-lists/renamed-test-bodies.json').read_text())
for job in alltests+['arch','coverage-aarch64']:
 for row in renames[:10]:check('E1.13',job,re.escape(row['new'])+r' \.\.\. ok')
for platform in ['ubuntu-24.04-arm','macos-15']:
 for name in ['zwtv_happy_path_matches_rust_api_bitwise','zwst_happy_path_matches_rust_api_bitwise','stream_matches_rust_stream_bitwise','batch_matches_rust_bitwise_on_synthetic_signals','stream_matches_batch_tv_bitwise']:
  check('E1.14','ffi ('+platform+')',name+r' \.\.\. ok')
for job in ['test (ubuntu-24.04-arm)','coverage-aarch64']:
 check('E3.3/E4.4',job,r'hash gate: asserted .*neon');check('E3.4',job,r'py_contract_hashes_scalar_and_neon_on_linux_aarch64 \.\.\. ok');check('E3.4',job,r'HASH_GATE_DUMP_ONLY: 0')
for job in ['test (ubuntu-latest)','arch']:check('E3.2',job,r'hash gate: asserted .*avx2')
for job in alltests:check('E4.1',job,r'public_api.py --check')
for gate,job,pat in [('E4.2','semver','release-type patch'),('E4.3','ffi (ubuntu-latest)','cbindgen'),('E4.5','contracts','contract'),('E4.6','arch','fnmetrics.py --check'),('E4.6','arch','arch_check.py --crap'),('E4.6','tools','ci_test_lists.py --check'),('E4.8','tools','doc_pairs.py --check'),('E4.8','tools','redact_paths.py --check --strict docs')]:check(gate,job,pat)
# Parse Python dictionaries as syntax only: no importing or executing pytest.
const={};rust=read(R/'repo/soneflow/tests/py_contract_dump.rs')
for ref in ['943c6f5','8224c17']:
 for file,key,kind in [('test_smoke.py','N_HASHES','N'),('test_sharpness.py','S_HASHES','S')]:
  txt=read(D/f'commands/{ref}-{file}.txt');node=next(n for n in ast.parse(txt).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in n.targets));val=ast.literal_eval(node.value)[('linux','aarch64')];label=('SCALAR' if ref=='943c6f5' else 'NEON')+'_'+kind;m=re.search(r'const '+label+r':.*?=\s*\((.*?)\);',rust,re.S);got=tuple(int(x.replace('_',''),16) for x in re.findall(r'0x[0-9a-fA-F_]+',m[1]));assert val==got;const[label]=[f'0x{x:016x}' for x in val]
for value in const['NEON_N']+const['NEON_S']:check('E3.4/E4.4','py (ubuntu-24.04-arm)',value)
save('hash-constants.json',const)
# Historical evidence is supporting evidence only; final CI checks above are current.
history=[]
for folder in ['2026-12-08-wp4b-step-b-ba5c85c','2026-12-08-wp4b-step-b-r2-46071f7','2026-12-08-wp4b-step-b-r3-0a67bd5','2026-12-09-wp4b-step-c-99720bf','2026-12-09-wp4b-step-d-7fc9834','2026-12-09-wp4b-step-e-16425cc','2026-12-10-wp4b-step-f-deedc3d']:
 p=D.parent/folder/'report.md';txt=read(p);history.append({'path':p.relative_to(R).as_posix(),'sha256':H[p.relative_to(R).as_posix()],'excerpts':[{'line':n,'text':l} for n,l in enumerate(txt.splitlines(),1) if re.search('E[134]\\.|PASS|FAIL|CC|ploc',l)]})
save('historical-reports.json',history)
for p in [I/'prereg.md',I/'plan-wp4b.md',I/'plan-stage-g.md',I/'user-local-report.md',R/'ASTRA-BRIEF-G.md']:read(p)
trial=I/'e22/e22-trial-47840603993';rows=list(csv.DictReader(read(trial/'bench-ab-macos-15-47840603993/rounds.csv').splitlines()));assert {x['order'] for x in rows}=={'old-new','new-old'};assert 'dbar by order' in read(trial/'bench-ab-macos-15-47840603993/summary.md');assert 'new executable: the old one' in read(trial/'workflow.log')
for p in (I/'e31').glob('*/ci.log'):read(p)
save('gate-current-evidence.json',e);save('source-hashes.json',H)
print('Current gate evidence groups:',len(e),'; Rust/Python old/new constants equal; historical reports hashed; E2.2 both orders confirmed.')
