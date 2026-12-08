from verify import *
run('safety-and-callsite-audit',['python',str(ROOT/'tmp/audit.py')])
run('changed-contract-path-check',['python','tools/redact_paths.py','--check','--strict','docs/BEHAVIOUR-CONTRACTS.md','docs/BEHAVIOUR-CONTRACTS.zh-TW.md'])
