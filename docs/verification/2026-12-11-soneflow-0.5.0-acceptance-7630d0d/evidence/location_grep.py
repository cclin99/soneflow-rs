from auditlib import *
import re
lines=(EV/'documentation-audit.md').read_text(encoding='utf-8').splitlines()
count=0
for line in lines:
    if not line.startswith('| ') or not re.match(r'\| (?:PF-|WP4a|P-|P2|PC-)',line):continue
    # Escaped Markdown table pipes are content, not column boundaries.
    parts=re.split(r'(?<!\\)\|',line)
    label,path,before,after=parts[1:5];path=path.strip().strip('`')
    for rev,cell in [('6791b5d',before),('7630d0d',after)]:
        patterns=[re.sub(r'^\s*\d+: ','',x).replace('\\|','|') for x in cell.strip().split('<br>')]
        run('location-grep-'+str(count),['git','grep','-n','-F',*[a for p in patterns for a in ['-e',p]],rev,'--',path],show=False)
        count+=1
print('Before/after git grep calls:',count)
