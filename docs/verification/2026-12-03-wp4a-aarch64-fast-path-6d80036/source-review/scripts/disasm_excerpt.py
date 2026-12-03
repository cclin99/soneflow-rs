from run import *
import re
ls=(ROOT/'tmp/astra/arm-disassembly.txt').read_text().splitlines();blocks=[]
for i,l in enumerate(ls):
 if re.match(r'^[0-9a-f]+ <',l):blocks.append(i)
blocks.append(len(ls));out=[]
for a,b in zip(blocks,blocks[1:]):
 block=ls[a:b];name=block[0]
 direct=any(t in name for t in ['::push_impl::','::levels_scalar_cold_replay>','::push_cold_replay_with_env_restore>','::nonlinear::nl_band::<','::temporal::temporal>'])
 other=any(t in name for t in ['slopes_into_d0','levels_with_backend']) and any('mrs' in x and 'FPCR' in x for x in block)
 if direct or other:
  selected={0}
  for i,l in enumerate(block):
   if re.search(r'\b(?:mrs|msr)\b',l):selected.update(range(max(0,i-5),min(len(block),i+15)))
   if 'R_AARCH64' in l and any(t in l for t in ['advance_block_spec','levels_scalar_fast','levels_scalar_checked','push_checked_range','nl_coeffs','calc_slopes_into','exp','pow','ln','temporal_checked_loop']):selected.update(range(max(0,i-2),min(len(block),i+2)))
  for i in sorted(selected):out.append(f'{a+i+1}: {block[i]}')
  out.append('')
(OUT/'disassembly/ordering-excerpts.txt').write_text('\n'.join(out))
print('\n'.join(out))
