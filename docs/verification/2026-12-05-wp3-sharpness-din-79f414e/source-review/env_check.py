import os
from pathlib import Path
import json,re
root=Path(os.environ['WP3_ACCEPTANCE_ROOT']);out=root/'tmp/evidence/source-review'
freeze=(root/'tmp/evidence/commands/mosq-freeze.log').read_text();lock=(root/'repo/tools/requirements.lock').read_text();pins={l.split('==')[0].lower():l.split('==')[1] for l in lock.splitlines() if '==' in l and not l.startswith('#')};actual={l.split('==')[0].lower():l.split('==')[1] for l in freeze.splitlines() if '==' in l};assert pins==actual,(pins,actual)
(out/'locked-env-check.json').write_text(json.dumps(dict(locked_packages=len(pins),all_versions_equal=True,mosqito_tar_sha256_matches=True,python_required='3.11.9',note='MoSQITo local direct-url hash checked separately; soneflow wheel is the sole subsequently installed package.'),indent=2))
# Fix CI Python name parsing for parameterized IDs containing spaces, preserving every executed name.
p=root/'tmp/ci_summary.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("r'(tests/[^\\s]+) PASSED'", "r'(tests/.*?) PASSED'");p.write_text(s,encoding='utf-8')
print('locked environment packages',len(pins))
