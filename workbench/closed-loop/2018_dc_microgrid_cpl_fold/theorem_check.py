"""Exact current-state versus printed quadratic on a physical high-voltage CPL equilibrium."""
from fractions import Fraction as Q
import json
def once(b,c):
    # A 5 V reference, 1 ohm virtual droop, 1 ohm cable, and 2 W load.
    # High solution is at 4 V (source capacitor at 9/2 V).
    u=Q(4);p=Q(2);k=Q(1);r=Q(1);i=p/u;vs=u+r*i
    assert vs+k*i==5 and 5**2>4*(r+k)*p
    gd=-p/u**2
    y=1/r-1/r**2/(1/r+gd)
    J=[[-1/b,-1/(b*k)],[1/c,-y/c]]
    det=J[0][0]*J[1][1]-J[0][1]*J[1][0]
    physical=[c,-c*(J[0][0]+J[1][1]),c*det]
    printed=[c,c/b+y,y+1/(b*k)]
    assert physical[:2]==printed[:2] and physical[2]==(y+1/k)/b
    return dict(b_s=str(b),C_F=str(c),high_load_V=str(u),source_V=str(vs),power_W=str(p),incremental_admittance_S=str(y),
      physical_coefficients=list(map(str,physical)),printed_coefficients=list(map(str,printed)),
      physical_RHP_roots=0 if min(physical)>0 else None,printed_RHP_roots=1 if printed[-1]<0 else 0 if min(printed)>0 else None)
def certificate():
    fast=once(Q(1,500),Q(1,100));slow=once(Q(10),Q(2))
    assert fast['physical_coefficients'][2]!=fast['printed_coefficients'][2]
    assert slow['physical_RHP_roots']==0 and slow['printed_RHP_roots']==1
    return dict(proof_protocol='cpl_fold_quadratic_pencil',fast=fast,slow=slow,scope='The equivalence of the characteristic polynomials, not necessity of Theorem 3 or invalidity of every sufficient bound.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
