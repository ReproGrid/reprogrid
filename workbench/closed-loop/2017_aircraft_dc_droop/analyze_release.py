"""Continuous current-step solutions, static two-source sharing and duty feasibility."""
from pathlib import Path
import json
import numpy as np
from scipy.signal import residue

def step(t,V,L,R,kp,ki,I0,step_A,feedforward=False):
    # Laplace transform of the current increment for a unit change of command.
    den=[L,V*kp+(0 if feedforward else R),V*ki,0]
    amp,pole,poly=residue([V*kp,V*ki],den)
    assert not len(poly) and len(set(pole))==len(pole)
    tt=np.maximum(np.asarray(t)-.01,0)
    response=sum(a*np.exp(p*tt) for a,p in zip(amp,pole)).real
    return I0+(step_A-I0)*response
def source_equilibrium(p,R,ref=270,k=.515):
    candidate=(ref+np.sqrt(ref*ref-4*k*p))/2
    min_bus=np.sqrt(p*R)
    if candidate>=min_bus:
        v=candidate;d=min_bus/v
    else:
        v=ref/(1+k/R);d=1
    return dict(bus_V=float(v),duty=float(d),load_W=float((d*v)**2/R),unlimited_root_V=float(candidate),
                minimum_bus_for_command_V=float(min_bus))
def metrics(x,t,y):
    c=x['conditions']
    actual=step(t,c['v'],c['L'],c['R'],c['kp'],c['ki'],20,c['step'],False)
    printed=step(t,c['v'],c['L'],c['R'],c['kp'],c['ki'],20,c['step'],True)
    keep=(t>=.01)&(t<.035)
    return {'physical_rmse_A':float(np.sqrt(np.mean((actual[keep]-y[keep])**2))),
            'printed_rmse_A':float(np.sqrt(np.mean((printed[keep]-y[keep])**2)))}
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--trace',type=Path,help='Optional replay-exported JSON waveform')
    parser.add_argument('--receipt',type=Path)
    args=parser.parse_args()
    if args.trace:
        if not args.receipt:parser.error('--trace requires --receipt')
        trace=json.loads(args.trace.read_bytes());r=np.asarray(trace['rows'])
        names=trace.get('signals',trace.get('names'))
        print(json.dumps(metrics(json.loads(args.receipt.read_bytes())['observations'],r[:,0],r[:,names.index('IL.y')+1]),indent=2))
    else:
        print(json.dumps({str(w):source_equilibrium(w,9.7) for w in range(3000,7001,1000)},indent=2))
