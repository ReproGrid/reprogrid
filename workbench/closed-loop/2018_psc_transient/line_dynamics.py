"""Reduced equilibrium and stability sensitivity with actual lossless line states."""
from fractions import Fraction as Q
from math import isqrt
import json


def certify(x, label):
    # Positive pre-disturbance root at P_ref = Vcon = Vgrid = 1 pu.
    rad=1-x*x
    scale=10**9
    m=isqrt(rad.numerator*scale**2//rad.denominator)
    lo,hi=Q(m,scale),Q(m+1,scale)
    assert 0<lo<hi<1
    # Use the conservative elementary bound 3 < pi < 22/7.
    k=Q(93,10)
    kl,ku=k/(100*Q(22,7)),k/300
    iq=((lo-1)/x,(hi-1)/x)
    b=(ku*iq[0],kl*iq[1]);d=(kl*lo/x,ku*hi/x)
    assert b[0]>-2 and b[1]<0<d[0]
    # In time omega*t, a=1, c=1, b<0, d>0. (bc-ad)/b>0.
    routh=[1,-1,1,1]
    i2=2*(1-lo)/(x*x)
    assert i2<Q(18,10)**2
    return dict(name=label,source_X_pu=str(x),equilibrium_sin=str(x),cos_enclosure=[str(lo),str(hi)],
                initial_current_squared_upper_pu=str(i2),normalized_characteristic=['1','b','1','d'],
                b_interval=[str(z) for z in b],d_interval=[str(z) for z in d],
                routh_signs=routh,RHP_poles=2,
                root_type='For nonnegative s, s[(s+b/2)^2+1-b^2/4]+d is positive. Consequently the two right-half-plane poles are a conjugate pair.',
                reduced_angle_eigenvalue_interval_s_inverse=[str(-k*hi/x),str(-k*lo/x)])
def run():
    return dict(circuit='Perfect PCC tracking, exactly lossless physical equivalent line, instantaneous measured three-phase terminal power and the original 9.3 rad/s per pu PSC gain. The source algebraic reactance reduces the order from three to one.',
                cases=[certify(Q(89,200),'I before opening'),certify(Q(87,100),'I after opening'),
                       certify(Q(4,5)+Q(15,100)*Q(8,10)/(Q(15,100)+Q(8,10)),'II before the shunt'),
                       certify(Q(95,100),'II after opening')])
if __name__=='__main__':print(json.dumps(run(),indent=2))
