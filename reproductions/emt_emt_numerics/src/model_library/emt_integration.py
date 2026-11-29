from math import sqrt

import numpy as np

from scipy.linalg import expm

GAMMA=2-sqrt(2)

ETA=(1+sqrt(2))/2

def exact_affine(A,B,u,h,x):
    """Propagate a linear circuit under a constant terminal voltage."""
    n=len(A)
    D=np.zeros((n+1,n+1))
    D[:n,:n]=A
    D[:n,n]=B*u
    return (expm(h*D)@np.r_[x,1.])[:n]

def linear_step(A,forcing,x,dt,method="TR-BDF2"):
    """Advance x'=A x+forcing(t) with known forcing samples at a switch-free step."""
    I=np.eye(len(A))
    if method=="BE":
        return np.linalg.solve(I-dt*A,x+dt*forcing(dt))
    if method=="TR":
        return np.linalg.solve(I-dt*A/2,x+dt/2*(A@x+forcing(0)+forcing(dt)))
    if method!="TR-BDF2":
        raise ValueError("Unknown companion integration rule: "+method)
    g=dt*GAMMA/2
    K=I-g*A
    middle=np.linalg.solve(K,x+g*(A@x+forcing(0)+forcing(dt*GAMMA)))
    return np.linalg.solve(K,(1-ETA)*x+ETA*middle+g*forcing(dt))
