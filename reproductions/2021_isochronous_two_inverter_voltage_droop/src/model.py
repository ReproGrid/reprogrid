"""Fundamental-frequency two-inverter network and source voltage-power droop."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root


def impedance(V,S,pf):
    return V**2/S * (pf+1j*np.sqrt(1-pf**2))


def network(E,branch,virtual,load):
    real_r=np.array(branch)
    r=real_r+virtual
    v=np.sum(E/r)/(1/load+np.sum(1/r))
    i=(E-v)/r
    v_out=v+real_r*i
    return v,i,v_out*np.conj(i),v_out


def nodal(E,branch,virtual,load):
    r=np.array(branch)+virtual
    K=np.array([[r[0],0,1],[0,r[1],1],[1,1,-1/load]],dtype=complex)
    return np.linalg.solve(K,[E[0],E[1],0.])


def equilibrium(p,ref,branch,virtual,load,coefficient,clock_us=0.):
    phase=np.exp(2j*np.pi*p["f"]*1e-6*np.array([0.,clock_us]))
    def get(P):
        return (p["V"]-coefficient*(P-ref))*phase
    def residual(P):
        return network(get(P),branch,virtual,load)[2].real-P
    fit=root(residual,ref,tol=1e-10)
    if np.linalg.norm(residual(fit.x))>1e-8:
        raise ArithmeticError(residual(fit.x))
    E=get(fit.x)
    return E,network(E,branch,virtual,load)


def step_load(p,ref,branch,virtual,source,target,n):
    E0,net=equilibrium(p,ref,branch,virtual,source,n)
    t=np.linspace(0,1.5,901)
    def rhs(_,P):
        E=p["V"]-n*(P-ref)
        return 2*np.pi*p["cutoff_Hz"]*(network(E,branch,virtual,target)[2].real-P)
    o=solve_ivp(rhs,(0,t[-1]),net[2].real,t_eval=t,rtol=1e-10,atol=1e-11,max_step=.012)
    trace=[]
    for time,P in zip(t,o.y.T):
        E=p["V"]-n*(P-ref)
        v,i,sp,_=network(E,branch,virtual,target)
        trace.append([time,abs(v),*sp.real,*sp.imag,*abs(i)])
    return np.array(trace)
