import numpy as np

from scipy.linalg import expm

def discrete_hold(A,B,dt):
    n,m=B.shape
    augmented=np.zeros((n+m,n+m),dtype=np.result_type(A,B))
    augmented[:n,:n]=A
    augmented[:n,n:]=B
    propagator=expm(dt*augmented)
    return propagator[:n,:n],propagator[:n,n:]
