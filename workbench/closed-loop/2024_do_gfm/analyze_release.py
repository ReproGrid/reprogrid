"""DO-GFM, Fig. 9. Python 3, NumPy, SciPy. Run in the extracted release.
Pass a directory exported by node replay.cjs --trace-project lossless.peproj.json
--trace-out FILES to recompute the two source-window averages from measured abc.
"""
from pathlib import Path
import sys,json
from math import pi,sqrt
import numpy as np
from scipy.optimize import root
here=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())
P=read(here/'protocol.json')
def equilibrium(f):
    # Steady state in the actual grid frame. The nominal-frame observer's
    # complex state rotates at (f/50-1), including during the final plateau.
    def residual(x):
        i=complex(*x[:2]);v=complex(*x[2:])
        e=v/abs(v)*(.2*(.5-(v*i.conjugate()).real)+(1-1j)*(1-abs(v)))
        L=.15
        plant=v+e-1-1j*f/50*L*i
        obs=e-1j*(f/50-1)*(v+(1-1j)*L*i)
        return [plant.real,plant.imag,obs.real,obs.imag]
    sol=root(residual,[.5,.02,1,.075],tol=1e-12)
    assert max(abs(np.array(residual(sol.x))))<1e-10
    return sol.x.tolist()
def measured(p):
    t=read(p);x=np.array(t['rows'])
    sample=lambda n:x[:,t['names'].index(n+'.y')+1]
    power=sum(sample('V'+a)*sample('I'+a) for a in 'ABC')/(sqrt(3)*400*18)
    window=(x[:,0]>=1.2-1e-10)&(x[:,0]<=1.3+1e-10)
    assert window.sum()>=1000
    return float(power[window].mean())
def analyze(files=None):
    a,b=equilibrium(50),equilibrium(49)
    check=P['comparison'];limits=P['internal'];target=check['reference_pu']
    y=read(here/'lossless.receipt.json')
    vals=[y[pre+'metrics']['P_final_pu'] for pre in ('','half_')]
    if files:
        values=[measured(Path(files)/(p+'.json')) for p in ['original','half']]
        assert np.allclose(vals,values,rtol=0,atol=1e-10)
    assert abs(vals[0]-vals[1])<limits['max_original_half_pu']
    assert all(abs(y[k]['P_before_pu']-.5)<limits['initial_error_pu'] for k in ['metrics','half_metrics'])
    assert all(abs(r-b[0])<limits['nominal_vs_continuous_pu'] for r in vals)
    assert all(abs(r-target)<=check['retained_tighter_tolerance_pu'] for r in vals)
    return dict(initial_grid_frame_i_v=a,final_grid_frame_i_v=b,reference_pu=target,
        main_pu=vals[0],half_pu=vals[1],signed_errors_pu=[r-target for r in vals],
        grid_difference_pu=abs(vals[1]-vals[0]),historical_limit_pu=.025,
        original_limit_pu=.03,one_paper_target=True,full_paper=False,hardware=False)
if __name__=='__main__':print(json.dumps(analyze(*sys.argv[1:]),indent=2))
