"""Reconstruct Table II, then compare the four-port quadratic to a current-state Jacobian."""
from pathlib import Path
import json
import numpy as np
from scipy.linalg import eigvals
from scipy.optimize import linear_sum_assignment, root

def analyze(cfg):
    t=cfg['table_i']
    conductance=np.zeros((10,10))
    for i,j,resistance in t['resistive_edges']:
        incidence=np.zeros(10)
        incidence[i-1],incidence[j-1]=1,-1
        conductance+=np.outer(incidence,incidence)/resistance
    eye=np.eye(4)
    C=np.diag(t['converter_c_f'])
    K=t['virtual_r_ohm']
    result={}
    for ref,powers in [(89.64,cfg['table_ii']['powers_low_w']),(135.51,cfg['table_ii']['powers_high_w'])]:
        p=np.asarray(powers)
        # Each virtual conductance terminates its physical node at the reference.
        G=conductance.copy()
        G[:4,:4]+=eye/K
        src=np.r_[np.full(4,ref/K),np.zeros(6)]
        def residual(volts,level):
            return G@volts-src+np.r_[np.zeros(4),level*p/volts[4:]]
        volts=np.full(10,ref)
        for level in np.linspace(0.02,1,50):
            volts=root(residual,volts,args=(level,),tol=1e-12).x
            assert np.max(abs(residual(volts,level)))<1e-8 and min(volts)>0
        Y=conductance.copy()
        Y[4:,4:]-=np.diag(p/volts[4:]**2)
        Yeq=Y[:4,:4]-Y[:4,4:]@np.linalg.solve(Y[4:,4:],Y[4:,:4])
        b=.001
        J=np.block([[-eye/b,-eye/(b*K)],[np.linalg.solve(C,eye),-np.linalg.solve(C,Yeq)]])
        zeros=np.zeros_like(C)
        lin=C/b+Yeq
        eig=eigvals(J)
        def compare(const):
            poles=eigvals(np.block([[zeros,eye],[-np.linalg.solve(C,const),-np.linalg.solve(C,lin)]]))
            distance=abs(eig[:,None]-poles[None,:])
            rows,cols=linear_sum_assignment(distance)
            return {'matched_max_error_per_s':float(max(distance[rows,cols])),
                    'rightmost_per_s':float(max(np.real(poles)))}
        result[str(ref)]={'volts':volts.tolist(),'max_kcl_error_A':float(max(abs(residual(volts,1)))),
                         'jacobian_rightmost_per_s':float(max(eig.real)),
                         'eliminated':compare((Yeq+eye/K)/b),'printed':compare(Yeq+eye/(b*K))}
    return result
if __name__=='__main__':
    print(json.dumps(analyze(json.loads((Path(__file__).parent/'protocol.json').read_bytes())),indent=2))
