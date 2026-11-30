"""Source Figure 4 branch currents and the equilibrium at the published dispatch."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import root
edges=[[1,2],[1,5],[2,3],[2,4],[2,5],[3,4],[4,5],[4,7],[4,9],[5,6],[6,11],[6,12],[6,13],[7,8],[7,9],[9,10],[9,14],[10,11],[12,13],[13,14]]
generators=[1,8,2,3,6]
loads=[2,3,4,5,6,9,10,11,12,13,14]
dispatch=[1.07,1.06,1.06,1.05,1.10]
def operating(order=None,coefficients=None,shunt=5,light=5000):
    order=generators if order is None else order
    u=500*np.asarray(dispatch if coefficients is None else coefficients)
    branch=np.zeros((len(edges),14))
    for j,(a,b) in enumerate(edges):branch[j,a-1]=1;branch[j,b-1]=-1
    gp=np.asarray(order)-1;lp=np.asarray(loads)-1
    power=np.array([light if b in [2,3,6] else 10000 for b in loads])
    def balance(v):
        actual=branch.T @ ((branch @ v)/.1)
        actual[gp]+=(v[gp]-u)/.1
        actual[lp]+=v[lp]/shunt+power/v[lp]
        return actual
    sol=root(balance,np.full(14,500.),tol=1e-12)
    assert max(abs(balance(sol.x)))<1e-8 and min(sol.x)>300
    line=branch @ sol.x/.1
    return dict(order=order,source_commands_V=u.tolist(),volts=sol.x.tolist(),line_currents_A=line.tolist(),source_current_A=((u-sol.x[gp])/.1).tolist(),
                V13_pu=sol.x[12]/500,I23_pu=line[edges.index([2,3])]/200,
                max_KCL_A=float(max(abs(balance(sol.x)))))
if __name__=='__main__':
    print(json.dumps({k:operating(order) for k,order in [('as_numbered',generators),('bus_order',sorted(generators))]},indent=2))
