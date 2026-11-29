"""Stationary-frame LCL converter plant and sampled PR blocks."""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import expm


@dataclass(frozen=True)
class LCLPlant:
    L1: float
    L2: float
    C: float
    R1: float
    R2: float

    def matrices(self):
        """States per phase [converter current, capacitor voltage, grid current]."""
        A=np.array([[-self.R1/self.L1,-1/self.L1,0.],[1/self.C,0.,-1/self.C],
                    [0.,1/self.L2,-self.R2/self.L2]])
        B=np.array([[1/self.L1,0.],[0.,0.],[0.,-1/self.L2]])
        return A,B


def discrete_hold(A,B,dt):
    n,m=B.shape
    augmented=np.zeros((n+m,n+m),dtype=np.result_type(A,B))
    augmented[:n,:n]=A
    augmented[:n,n:]=B
    propagator=expm(dt*augmented)
    return propagator[:n,:n],propagator[:n,n:]


def pr_filter(f_Hz,cutoff_rad_s,gain,dt):
    w0=2*np.pi*f_Hz
    A=np.array([[0.,1.],[-w0**2,-2*cutoff_rad_s]])
    F,G=discrete_hold(A,np.array([[0.],[1.]]),dt)
    H=np.array([0.,2*cutoff_rad_s*gain])
    return F,G,H
