from dataclasses import dataclass

import numpy as np

@dataclass(frozen=True)
class StackedBuck:
    upper_V: float
    lower_V: float
    L1: float
    C1: float
    L2: float
    C2: float
    R_load: float

    def filter_matrix(self):
        """State is [iL1, vC1, iL2, vC2]."""
        return np.array([[0.,-1/self.L1,0.,0.],
                         [1/self.C1,0.,-1/self.C1,0.],
                         [0.,1/self.L2,0.,-1/self.L2],
                         [0.,0.,1/self.C2,-1/(self.R_load*self.C2)]])

    def duty_and_rails(self, requested_voltage):
        """Return the high-carrier duty, lower and upper switch-node voltages."""
        ref=float(np.clip(requested_voltage,0.,self.upper_V))
        lo,hi=(0.,self.lower_V) if ref<self.lower_V else (self.lower_V,self.upper_V)
        return (ref-lo)/(hi-lo),lo,hi
