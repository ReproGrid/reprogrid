from dataclasses import dataclass

import numpy as np

from scipy.linalg import expm

def triangle(cycles):
    return 1 - 4*np.abs(np.remainder(cycles,1.)-.5)

def pwm_duties(n, angle_rad, modulation, centered=False):
    angles=np.asarray(angle_rad)[...,None]-np.arange(n)*(2*np.pi/n)
    ref=modulation*np.cos(angles)
    if centered:
        ref-=.5*(ref.max(axis=-1,keepdims=True)+ref.min(axis=-1,keepdims=True))
    return .5+ref

@dataclass(frozen=True)
class FloatingStarVSI:
    """DC bus capacitor and n-switch bridge feeding a floating star RL load.

    State is [dc-source inductor current, capacitor voltage, outgoing phase
    currents]. The common-mode voltage is removed from all load branches.
    """
    n: int
    source_R: float
    source_L: float
    capacitance: float
    cap_ESR: float
    phase_R: float
    phase_L: float

    def bus_voltage(self, state, gates):
        return state[1]+self.cap_ESR*(state[0]-np.asarray(gates)@state[2:])

    def step_matrix(self, gates, dt):
        q=np.asarray(gates,dtype=float)
        differential=(q-q.mean())/self.phase_L
        vp=np.r_[self.cap_ESR,1.,-self.cap_ESR*q]
        A=np.zeros((self.n+3,self.n+3))
        A[0,:-1]=-vp/self.source_L
        A[0,0]-=self.source_R/self.source_L
        A[0,-1]=1/self.source_L
        A[1,:-1]=np.r_[1.,0.,-q]/self.capacitance
        A[2:-1,:-1]=differential[:,None]*vp[None,:]
        A[2:-1,2:-1]-=np.eye(self.n)*self.phase_R/self.phase_L
        return expm(A*dt)
