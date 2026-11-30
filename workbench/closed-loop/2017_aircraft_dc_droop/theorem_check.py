"""Exact characteristic polynomial of the Fig. 4/5 current regulator."""
from fractions import Fraction as Q
import json

def polynomial(r):
    L=Q(13,10000);v=Q(250);omega=Q(1000);zeta=Q(7,10)
    kp=2*zeta*omega*L/v;ki=omega**2*L/v
    physical=[Q(1),(r+v*kp)/L,v*ki/L]
    printed=[Q(1),v*kp/L,v*ki/L]
    def discr(a):return a[1]**2-4*a[0]*a[2]
    return dict(R_ohm=str(r),L_H=str(L),bus_V=str(v),target_rad_s=str(omega),target_zeta=str(zeta),
                kp=str(kp),ki=str(ki),physical_poly=list(map(str,physical)),printed_poly=list(map(str,printed)),
                physical_discriminant=str(discr(physical)),printed_discriminant=str(discr(printed)),
                true_damping=str(physical[1]/(2*omega)))
def certificate():
    nominal=polynomial(Q(97,10))
    assert Q(nominal['physical_discriminant'])>0>Q(nominal['printed_discriminant'])
    zero=polynomial(Q(0))
    assert zero['physical_poly']==zero['printed_poly']
    return dict(proof_protocol='aircraft_buck_current_poles',nominal=nominal,zero_resistance=zero,
                sweep=[polynomial(Q(r,10)) for r in (1,3,6,9,12,60,80,97,105)],
                condition='The resistor terminal voltage follows its measured load current. Omitting that dependence or adding exact resistor-voltage feedforward changes the plant. The example specializes the design rule; controller gains were not published for the bench.')
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
