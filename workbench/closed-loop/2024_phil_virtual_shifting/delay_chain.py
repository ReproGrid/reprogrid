"""Independent large-mode proof from the delayed current balance of two physical R-L branches."""
from fractions import Fraction as Q
import json

def certificate():
    from math import log,pi
    h=Q(1,100000);a=Q(9,10);r=Q(628,3124)
    # Substitute exp(-h*s)=-u. Only the coefficient of current derivative
    # survives division by s in the large-mode limit.
    def leading(u): return r-a*u**13+(1-a)*u**20
    lo,hi=Q(0),Q(1)
    assert leading(lo)>0>leading(hi)
    for _ in range(48):
        m=(lo+hi)/2
        if leading(m)>0:lo=m
        else:hi=m
    assert 0<lo<hi<Q(99,100)
    radius=100
    # Along each circle, |B''| is at most the following bound because
    # exp(-h*Re(s)) stays below 1.  -log(u)>1-u ensures Re(center)>100.
    assert (1-hi)/h>radius
    pp=a*(13*h)**2+(1-a)*(20*h)**2
    dp=h*(13*a*lo**13-20*(1-a)*hi**20)
    lower=radius*dp-radius**2*pp/2
    assert lower>0
    # For centers with |Im(center)| >= 3*pi/h (>9/h), compare the full
    # determinant to s times the pure derivative determinant on the circle.
    # The coefficient of the resistive perturbation uses pi<22/7.
    pi_up=Q(22,7)
    perturb=r*Q(16)*pi_up/Q('.0628')+Q(80)*pi_up/Q('.3124')
    assert (9/h-radius)*lower>perturb
    return dict(proof_protocol='phil_virtual_shift_characteristic',amplifier_units=13,total_delay_units=20,delay_unit_s=float(h),
      negative_real_delay_root=[-float(hi),-float(lo)],real_part_of_centers_per_s=[-log(float(hi))/float(h),-log(float(lo))/float(h)],
      first_certified_center_frequency_Hz=3/(2*float(h)),circle_radius_per_s=radius,lower_abs_delay_pencil=float(lower),
      lower_abs_derivative_part=float((9/h-radius)*lower),upper_abs_resistive_part=float(perturb),
      infinitely_many_RHP_pairs=True,finite_pair_proved_separately=True)
if __name__=='__main__':print(json.dumps(certificate(),indent=2))
