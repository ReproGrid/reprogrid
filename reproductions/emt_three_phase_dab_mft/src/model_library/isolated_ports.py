from dataclasses import dataclass

import numpy as np

from scipy.linalg import block_diag,expm

YY_PAIR=np.array([[1.,0.],[-1.,-1.],[0.,1.]])

YY_WINDINGS=block_diag(YY_PAIR,YY_PAIR,YY_PAIR)

@dataclass(frozen=True)
class ThreePhaseYYTransformer:
    """YY transformer with six loop currents and a user-supplied magnetic Jacobian.

    Magnetic model returns dΦ/dθ for three physical limb fluxes versus two
    independent summed MMFs. The leakage array is 6 windings × 4 electrical
    loop currents. The loss winding series resistance can be supplied per limb.
    """
    turns: tuple
    resistances: tuple
    leakage: np.ndarray

    def electrical_resistance(self):
        return YY_WINDINGS.T@np.diag(np.repeat(self.resistances,3))@YY_WINDINGS

    def mmf_map(self):
        return np.kron(np.asarray(self.turns),np.eye(2))

    def inductance(self,flux_jacobian):
        mag=np.vstack([np.eye(3)*turn for turn in self.turns])
        electrical=np.zeros((9,6))
        electrical[:6,:4]=self.leakage
        return YY_WINDINGS.T@(electrical+mag@flux_jacobian@self.mmf_map())

    def terminal_forcing(self,primary_pole,secondary_pole):
        return YY_WINDINGS.T@np.r_[primary_pole,secondary_pole,0.,0.,0.]

    def derivatives(self,loop_A,primary_pole,secondary_pole,magnetic_jacobian):
        mmf=self.mmf_map()@loop_A
        return np.linalg.solve(self.inductance(magnetic_jacobian(mmf)),
                               self.terminal_forcing(primary_pole,secondary_pole)-self.electrical_resistance()@loop_A)
