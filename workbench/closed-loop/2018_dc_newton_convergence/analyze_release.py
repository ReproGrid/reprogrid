"""Reduced Newton iterations and an independent full feeder current-balance solve."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq, root

def simulate(lines,slack=1.,scale=1.):
    n=max(row[1] for row in lines)
    Y=np.zeros((n,n))
    injection=np.zeros(n)
    gains=np.zeros(n)
    for a,b,r,p,k in lines:
        a-=1;b-=1
        Y[a,a]+=1/r;Y[b,b]+=1/r;Y[a,b]-=1/r;Y[b,a]-=1/r
        injection[b]=p*scale;gains[b]=1/k if k else 0
    active=np.flatnonzero(gains)
    def reduced(kept):
        passive=np.setdiff1d(np.arange(n),kept)
        Ya=Y[np.ix_(kept,passive)]
        return Y[np.ix_(kept,kept)]-Ya @ np.linalg.solve(Y[np.ix_(passive,passive)],Ya.T)
    def steps(A,p,c,fixed=False):
        v=np.ones(len(p))
        residuals=[]
        initial_J=np.diag(-p)-A
        for i in range(10):
            residual=p/v-c-A @ v
            residuals.append(float(np.linalg.norm(residual,np.inf)))
            J=initial_J if fixed else np.diag(-p/v**2)-A
            v-=np.linalg.solve(J,residual)
        return v,residuals
    def full(wanted,fixed_master):
        def F(v):
            balance=np.zeros(n)
            for b1,b2,r,_,_ in lines:
                i=(v[b1-1]-v[b2-1])/r
                balance[b1-1]+=i;balance[b2-1]-=i
            balance[active]-=wanted(v[active])/v[active]
            if fixed_master:balance[0]=v[0]-slack
            return balance
        sol=root(F,np.ones(n),tol=1e-12).x
        assert max(abs(F(sol)))<1e-8
        return sol
    master=reduced(np.r_[0,active]);A=master[1:,1:];off=master[1:,0]*slack
    vm,r1=steps(A,injection[active],off);_,r2=steps(A,injection[active],off,True)
    m=full(lambda v:injection[active],True)
    Ys=reduced(active);C=gains[active];target=injection[active]+C*vm
    vi,r3=steps(Ys,target,C);_,r4=steps(Ys,target,C,True)
    isl=full(lambda v:injection[active]-C*(v-vm),False)
    assert max(abs(vm-m[active]))<1e-10 and max(abs(vi-isl[active]))<1e-10
    norm=lambda x:float(np.linalg.norm(x,np.inf))
    J=Ys+np.diag(target)
    return dict(master=m.tolist(),island=isl.tolist(),active=(active+1).tolist(),
                residuals={'master':r1,'master_frozen':r2,'island':r3,'island_frozen':r4},
                rho=norm(np.linalg.inv(A)),mu=norm(A @ np.ones(len(active))+off),alpha=norm(injection),
                gamma_printed=norm(J),gamma_inverse=norm(np.linalg.inv(J)))
def paper_bounds(parameters):
    alpha,rho,mu=[parameters['paper_master_'+key] for key in ('alpha','rho','mu')]
    def h(a,r=rho):return a*r**2*(1-a*r)*(a+mu)/(1-2*a*r-mu*r)**3
    bound=brentq(lambda x:h(x)-.25,0,(1-mu*rho)/(2*rho)-1e-5)
    pmax=parameters['paper_pmax']
    equivalent_rho=brentq(lambda r:h(pmax,r)-.25,1e-8,1/(2*pmax+mu)-1e-6)
    return {'h_from_printed_parameters':h(alpha),'Pmax_from_Eq8':bound,'h_at_printed_Pmax':h(pmax),
            'rho_required_for_reported_Pmax_at_reported_mu':equivalent_rho}
if __name__=='__main__':
    cfg=json.loads((Path(__file__).parent/'protocol.json').read_bytes())
    print(json.dumps(dict(network=simulate(cfg['table_I']),using_table_II=paper_bounds(cfg['table_II'])),indent=2))
