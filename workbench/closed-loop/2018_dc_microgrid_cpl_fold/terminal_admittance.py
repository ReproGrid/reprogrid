"""Independently eliminate load-terminal, source-capacitor and inductor perturbations."""
from fractions import Fraction as Q
import json
def residual(s,b,C):
    # Set source voltage perturbation to 1 V. At 4 V and 2 W, KCL at
    # the CPL is (vLoad-1)-vLoad/8=0. Differentiate i=P/v separately.
    vload=Q(8,7); cable_amps=1-vload
    i=C*s+cable_amps
    return (b*s+1)*i+1
def derive(b,C):
    a0=residual(Q(0),b,C)
    yp=residual(Q(1),b,C);ym=residual(Q(-1),b,C)
    polynomial=[(yp+ym-2*a0)/(2*b),(yp-ym)/(2*b),a0/b]
    return list(map(str,polynomial))
def certificate():
    # At b=10 the printed pencil changes sign between 0 and 1.
    printed=lambda s:2*s*s+(Q(1,5)-Q(1,7))*s+Q(1,10)-Q(1,7)
    assert printed(0)<0<printed(1)
    slow=derive(Q(10),Q(2));assert all(Q(x)>0 for x in slow)
    return dict(proof_protocol='cpl_fold_quadratic_pencil',slow=slow,fast=derive(Q(1,500),Q(1,100)),printed_at_zero=str(printed(0)),printed_at_one=str(printed(1)))
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
