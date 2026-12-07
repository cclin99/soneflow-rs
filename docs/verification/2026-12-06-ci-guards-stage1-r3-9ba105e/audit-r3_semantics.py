from r3_common import *
sys.path.insert(0,str(W/'tmp/astra-r2-yaml-parser'));sys.dont_write_bytecode=True
import yaml
baseline=(S/'.github/workflows/ci.yml').read_text();mutated=baseline.replace('  tools:\n    runs-on: ubuntu-latest\n','  tools:\n    runs-on: ubuntu-latest\n    defaults: {run: {shell: "echo {0}"}}\n',1); doc=yaml.safe_load(mutated);job=doc['jobs']['tools'];steps=[x for x in job['steps'] if 'run' in x and '-m unittest' in x['run']]
result={'parser':'PyYAML '+yaml.__version__,'source':'existing isolated tmp/astra-r2-yaml-parser; no install or dependency change','job_defaults':job['defaults'],'counted_unittest_steps':[{'run':x['run'],'shell_override':x.get('shell')} for x in steps]}
assert len(steps)==2 and all('shell' not in x for x in steps);assert job['defaults']['run']['shell']=='echo {0}'
write('defaults-semantics.json',result);print(json.dumps(result,indent=2))
# Only echo an inert script pathname. Never run the script or its test commands.
probe=W/'tmp/r3-inert.sh';probe.write_text('exit 99\n',encoding='utf-8');run('echo-custom-shell',[r'<GIT_INSTALL>\usr\bin\echo.exe',probe],W)
# Record line-local, source-backed findings and fixed source hashes.
for file,ranges in [('tools/ci_test_lists.py',[(29,65),(99,119),(351,416),(419,456)]),('CONTRIBUTING.md',[(69,79)]),('CHANGELOG.md',[(16,29)])]:
 lines=(R/file).read_text().splitlines();write('source-'+Path(file).name+'.txt','\n'.join(f'{i}: {lines[i-1]}' for lo,hi in ranges for i in range(lo,hi+1))+'\n')
write('candidate-source-sha256.json',{f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in ['tools/ci_test_lists.py','tools/test_ci_test_lists.py','.github/workflows/ci.yml','CONTRIBUTING.md','CHANGELOG.md','Cargo.lock','deny.toml']})
write('source-review-notes.md','B2/B3 old attacks are rejected by shell/argument and key validation. Remaining entrances: JOB_KEYS accepts defaults/env/strategy without complete nested-value validation; defaults checks only following lines starting shell. Inline defaults escapes this loop. Cargo commands have no equivalent to Python MODULE_RULES; --no-run is never rejected. working-directory and strategy values are unrestricted; no additional exploitation matrix was opened after blockers. Existing workflow contains literal-block full-line comments that step_commands intentionally skips, despite broad docstring/contributor wording about no comments.\n')
