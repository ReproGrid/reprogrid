"""Identify a sampled duty-to-C1 response from the two opposite switched step experiments."""
from pathlib import Path
import json
import sys
import numpy as np

def identify(positive,negative,grid):
    a,b=[row[grid] for row in (positive,negative)]
    ca,cb=a['conditions'],b['conditions']
    assert ca['step']==-cb['step'] and ca['step']>0
    raw=(np.array(a['period_mean_c1_V'])-np.array(b['period_mean_c1_V']))/(ca['step']-cb['step'])
    start=round(ca['event']*30000);assert np.max(abs(raw[:start]))<1e-7
    # A discrete LTI system's impulse response is the difference of consecutive
    # samples of its step response. The carrier-period average defines the output.
    impulse=np.diff(np.r_[0.,raw[start:]])
    f=np.unique(np.r_[10,100,1000,10000,np.geomspace(10,12000,260),np.arange(50,1001,1)])
    weights=np.exp(-2j*np.pi/30000*f[:,None]*np.arange(len(impulse)))
    h=weights@impulse;db=20*np.log10(abs(h))
    def at(hz):return float(db[np.flatnonzero(f==hz)[0]])
    sel=(f>=50)&(f<=1000)
    return dict(frequency_Hz=f.tolist(),magnitude_dB=db.tolist(),dc_gain_V_per_duty=float(sum(impulse)),
        scanned_peak_50_to_1000_Hz=float(f[sel][np.argmax(db[sel])]),absolute_gain_10_Hz_dB=at(10),
        relative_gain_dB={str(k):at(k)-at(10) for k in (100,1000,10000)},tail_delta_V_per_duty=float(max(abs(impulse[-20:]))))
def audit(folder):
    results={}
    for p in sorted(Path(folder).glob('small-plus-*/receipt.json')):
        q=p.parent.with_name(p.parent.name.replace('small-plus','small-minus'))/'receipt.json'
        if not q.is_file() or '-coupled-' not in str(p.parent.name): continue
        up,dn=[json.loads(f.read_bytes()) for f in (p,q)]
        results[p.parent.name]={grid:identify(up,dn,grid) for grid in ('observations','halfStep')}
    return results
if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)))
