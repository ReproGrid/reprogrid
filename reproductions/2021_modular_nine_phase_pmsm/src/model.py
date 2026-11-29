"""Original flux equations and voltage decoupling of three active stator sets."""
import numpy as np
from scipy.linalg import expm
from scipy.optimize import root
from scipy.signal import step


def drive(t,active=None):
    n=len(t["leak_h"]) if active is None else len(active)
    leak=np.array(t["leak_h"])[active] if active is not None else np.array(t["leak_h"])
    r=np.array(t["r_ohm"])[active] if active is not None else np.array(t["r_ohm"])
    w=t["mag_h"]/leak
    l=np.diag(leak)+t["mag_h"]*np.ones((n,n))
    f=(1+w.sum())*np.eye(n)-np.ones((n,1))*w[None,:]
    ld=(1+w.sum())*leak
    return l,np.diag(r),w,f,ld


def voltage_decode(force,w):
    return (force+w@force)/(1+w.sum())


def plant(t,rpm,dt):
    l,r,w,f,ld=drive(t)
    n=len(w)
    rate=2*np.pi*rpm/60*t["pole_pairs"]
    lr=np.linalg.solve(l,r)
    li=np.linalg.inv(l)
    a=np.block([[-lr,rate*np.eye(n)],[-rate*np.eye(n),-lr]])
    b=np.block([[li,np.zeros_like(li)],[np.zeros_like(li),li]])
    offset=-rate*t["pm_flux_wb"]*np.r_[np.zeros(n),np.ones(n)]
    aug=np.block([[a,b],[np.zeros((2*n,4*n))]])
    ev=expm(aug*dt)
    return ev[:2*n,:2*n],ev[:2*n,2*n:],offset,rate


def design_pi(l,r,bandwidth,overshoot):
    wb=2*np.pi*bandwidth
    r2=r/(l*wb)
    t=np.linspace(0,32,641)
    def error(parameters):
        kp,ki=np.exp(parameters)
        num=[kp,ki]
        den=[1,r2+kp,ki]
        _,y=step((num,den),T=t)
        ac=abs((1j*kp+ki)/(-1+1j*(r2+kp)+ki))
        return [ac-1/np.sqrt(2),max(y)-1-overshoot]

    sol=root(error,np.log([0.5,0.16]),tol=1e-10)
    if np.max(np.abs(error(sol.x)))>1e-7:
        raise RuntimeError(sol.message)
    kp,ki=np.exp(sol.x)
    return kp*l*wb,ki*l*wb**2
