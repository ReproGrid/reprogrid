import numpy as np

from scipy.linalg import expm

def exact_affine(A,B,u,h,x):
    """Propagate a linear circuit under a constant terminal voltage."""
    n=len(A)
    D=np.zeros((n+1,n+1))
    D[:n,:n]=A
    D[:n,n]=B*u
    return (expm(h*D)@np.r_[x,1.])[:n]
