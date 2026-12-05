import os
"""Independent T13 cross-check. No import from the comparison tool; synthetic signals only."""
from pathlib import Path
import numpy as np, json, contextlib,io,sys,importlib.metadata
import mosqito.sq_metrics as mq
import soneflow as sf
root=Path(os.environ['WP3_ACCEPTANCE_ROOT']); reference=json.loads((root/'tmp/evidence/t13.json').read_text());results={}
def compare(a,b,na,nb,offset):
    a,b,na,nb=[np.atleast_1d(v).astype(np.float64)[offset:] for v in (a,b,na,nb)]
    assert a.shape==b.shape==na.shape==nb.shape
    mask=(na>=.1)&(nb>=.1)&(b!=0); ix=np.where(mask)[0];d=np.abs(a[ix]-b[ix]);r=d/np.abs(b[ix])
    return dict(total_points=len(a),valid_points=len(ix),classification_mismatch=int(np.count_nonzero((na>=.1)!=(nb>=.1))),max_abs_diff=float(d.max()),max_rel_diff=float(r.max()),violations=int(np.count_nonzero(d> .001*np.abs(b[ix])+.0001)),max_abs_index=int(ix[d.argmax()]+offset),max_rel_index=int(ix[r.argmax()]+offset))
for name in ['pulse_1k_70','sine_1k_60']:
    below_floor_check=None
    if name.startswith('pulse'):
        t=np.arange(480)/48000.;x=np.zeros(48000);x[24000:24480]=np.sqrt(2)*2e-5*10**(70/20)*np.sin(2*np.pi*1000*t)
        with contextlib.redirect_stdout(io.StringIO()):
            b=mq.sharpness_din_tv(x.copy(),48000,weighting='din',field_type='free',skip=0)[0];nb=mq.loudness_zwtv(x.copy(),48000,'free')[0]
        a=sf.sharpness_din_tv(x,48000.,'free',nl_init='mosqito_tail')[0];loud=sf.loudness_zwtv(x,48000.,'free',nl_init='mosqito_tail');na=loud[0]
        actual_formula=sf.sharpness_din_from_loudness(na,loud[1])
        with contextlib.redirect_stdout(io.StringIO()), np.errstate(all='ignore'):
            ref_formula=mq.sharpness_din_from_loudness(na.copy(),loud[1].copy(),weighting='din')
        below=na<.1
        assert np.all(actual_formula[below].view(np.uint64)==0)
        assert np.all(np.asarray(ref_formula)[below].view(np.uint64)==0)
        below_floor_check=dict(points=int(np.count_nonzero(below)),both_positive_zero_bits=True)
        got=compare(a,b,na,nb,100);want=reference['signals'][name]['time_varying']['mosqito_tail']['trimmed']
    else:
        t=np.arange(48000)/48000.;x=np.sqrt(2)*2e-5*10**(60/20)*np.sin(2*np.pi*1000*t)
        with contextlib.redirect_stdout(io.StringIO()):
            b=mq.sharpness_din_st(x.copy(),48000,weighting='din',field_type='free');nb=mq.loudness_zwst(x.copy(),48000,field_type='free')[0]
        a=sf.sharpness_din_st(x,48000.,'free');na=sf.loudness_zwst(x,48000.,'free')[0]
        got=compare(a,b,na,nb,0);want=reference['signals'][name]['stationary']['end_to_end']
    differences={k:[v,want[k]] for k,v in got.items() if v!=want[k]};assert not differences,differences
    results[name]=dict(independent=got,tool_matches_exactly=True,below_floor_formula_check=below_floor_check)
# The product returns the preregistered positive-zero bit pattern at/below the floor.
zero_checks=[]
for n in [0.,-0.,np.nextafter(.1,0)]:
    s=sf.sharpness_din_from_loudness(n,np.ones(240));bits=int(np.float64(s).view(np.uint64));assert bits==0;zero_checks.append(dict(n=n,s_bits=bits))
result=dict(versions={k:importlib.metadata.version(k) for k in ['mosqito','numpy','scipy','soneflow']},signals=results,positive_zero_checks=zero_checks)
(root/'tmp/evidence/t13-independent.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
