from run import *
import re
ls=(ROOT/'tmp/astra/arm-disassembly.txt').read_text().splitlines();starts=[i for i,l in enumerate(ls) if re.match(r'^[0-9a-f]+ <',l)]+[len(ls)]
for a,b in zip(starts,starts[1:]):
 name=ls[a]
 if any(t in name for t in ['::push_impl::','::nonlinear::nl_band::<','::temporal::temporal>']) or ('slopes_into_d0' in name and any('mrs' in x and 'FPCR' in x for x in ls[a:b])):
  ins=[(a+i+1,re.sub(r' <.*','',x)) for i,x in enumerate(ls[a:b]) if re.search(r'\t(?:mrs|msr|f[a-z]+)\b',x)]
  print(name[:180]);print('\n'.join(f'{i}: {x}' for i,x in ins[:16]));print('FP instruction count',sum(bool(re.search(r'\tf[a-z]+\b',x)) for _,x in ins))
# Compact copied excerpt instruction targets, preserving complete symbols at header lines.
p=OUT/'disassembly/ordering-excerpts.txt';rows=p.read_text().splitlines();p.write_text('\n'.join(re.sub(r' <.*','',x) if '\t' in x and 'R_AARCH64' not in x else x for x in rows)+'\n')
