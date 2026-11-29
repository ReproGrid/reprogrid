from dataclasses import dataclass

import numpy as np

from scipy.optimize import brentq

A120=np.exp(2j*np.pi/3)

FORTESCUE=np.array([[1,1,1],[1,A120**2,A120],[1,A120,A120**2]])

@dataclass(frozen=True)
class SingleCageMachine:
    """SI electrical constants. Flux states are complex stationary space vectors."""
    Rs: float
    Rr: float
    Lls: float
    Llr: float
    Lm: float
    omega: float

    def terminal_admittance(self,slip):
        slip=np.asarray([slip,2-slip])
        z_m=1j*self.omega*self.Lm
        z_r=self.Rr/slip+1j*self.omega*self.Llr
        z=self.Rs+1j*self.omega*self.Lls+(1/z_m+1/z_r)**-1
        return np.r_[0.,1/z]

    def power_at_slip(self,phase_voltages,slip):
        seq=np.linalg.solve(FORTESCUE,phase_voltages)
        cur=self.terminal_admittance(slip)*seq
        return 3*np.vdot(cur,seq),cur

    def slip_for_input(self,phase_voltages,target_W):
        return brentq(lambda s:self.power_at_slip(phase_voltages,s)[0].real-target_W,1e-8,.06)

    def flux_matrix(self,slip):
        L=np.array([[self.Lls+self.Lm,self.Lm],[self.Lm,self.Llr+self.Lm]])
        C=np.linalg.inv(L)
        A=-np.diag([self.Rs,self.Rr])@C+np.diag([0,1j*(1-slip)*self.omega])
        return A,C

    def flux_harmonics(self,phase_voltages,slip):
        """Return positive-frequency and negative-frequency stationary flux coefficients."""
        _,pos,neg=np.linalg.solve(FORTESCUE,phase_voltages)
        A,_=self.flux_matrix(slip)
        return np.stack([np.linalg.solve(1j*sign*self.omega*np.eye(2)-A,np.array([np.sqrt(2)*v,0]))
                         for sign,v in ((1,pos),(-1,neg.conjugate()))])
