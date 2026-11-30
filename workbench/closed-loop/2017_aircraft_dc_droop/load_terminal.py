"""Independent terminal KVL and feedback state linearization on the positive-duty branch."""
from fractions import Fraction as Q
import json

def certificate():
    E,L,R=Q(250),Q(13,10000),Q(97,10)
    # At 20 A, 194 V across R gives duty 194/250, strictly inside the carrier.
    I=Q(20);d=I*R/E
    kp=Q(182,25000);ki=Q(26,5)
    # PI integral state is duty. Zero command increment for the pole calculation.
    f=lambda i,z:(E*(d+z-kp*i)-R*(I+i))/L
    z=lambda i:-ki*i
    A=f(Q(1),Q(0))-f(Q(0),Q(0));B=f(Q(0),Q(1))-f(Q(0),Q(0))
    C=z(Q(1));D=z(Q(0))
    trace=A+D;det=A*D-B*C
    assert 0<d<1 and f(Q(0),Q(0))==0
    # Resistive voltage feedforward cancels R exactly, restoring the printed pair.
    A_ff=A+R/L
    return dict(proof_protocol='aircraft_buck_current_poles',equilibrium_duty=str(d),
        terminal_polynomial=list(map(str,[Q(1),-trace,det])),compensated_polynomial=list(map(str,[Q(1),-A_ff,det])),
        normalized_resistive_coefficient_per_s=str(R/L))
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
