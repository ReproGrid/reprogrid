"""Fit a common dispatch shift and a G3/G4 differential to the Figure 5 marker."""
import json
import numpy as np
from scipy.optimize import root
try:
    from network14 import dispatch, operating
except ImportError:
    from roa14_network import dispatch, operating


def fit(target):
    def commands(ab):
        u=np.array(dispatch)+ab[0]
        u[2]+=ab[1]
        u[3]-=ab[1]
        return u
    def residual(ab):
        op=operating(coefficients=commands(ab))
        return np.array([op['V13_pu'],op['I23_pu']])-target
    solution=root(residual,[0.,0.],tol=1e-11)
    u=commands(solution.x)
    assert np.max(abs(residual(solution.x)))<1e-10
    assert max(abs(u-dispatch))<.005 and max(u)<=1.1
    return dict(source_commands_pu=u.tolist(),rounding_intervals_pu=[.005]*5,
                projected_marker_pu=target,projected_fitted_pu=(residual(solution.x)+target).tolist(),
                common_shift_pu=float(solution.x[0]),G3_G4_differential_pu=float(solution.x[1]),
                interpretation='Two marker coordinates determine only two combinations of five commands. This sensitivity uses the figure itself.')
if __name__=='__main__':
    from pathlib import Path
    data=json.loads((Path(__file__).parent/'comparisons.json').read_bytes())
    print(json.dumps(fit(data['figure5']['center_pu']),indent=2))
