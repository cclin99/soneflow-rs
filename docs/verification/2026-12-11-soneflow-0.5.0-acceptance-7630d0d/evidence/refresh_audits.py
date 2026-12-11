from auditlib import *
for name in ['static_checks','metrics_checks','documentation_checks','changelog_audit','number_audit']:
    run(name+'-final',[PY,'-B',ROOT/'tmp'/f'{name}.py'],ROOT)
