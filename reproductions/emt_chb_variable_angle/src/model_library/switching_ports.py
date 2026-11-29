import numpy as np

def triangle(cycles):
    return 1 - 4*np.abs(np.remainder(cycles,1.)-.5)

def chb_angles(harmonic_coefficients):
    """Eq. (18) solution, returning electrical angles and a feasibility mask."""
    h=np.asarray(harmonic_coefficients,dtype=float)
    v1,v2,v3=h.T
    equidistant=np.broadcast_to(np.array([0,2*np.pi/3,4*np.pi/3]),h.shape).copy()
    denominator=2*v1*v2
    cos2=np.divide(v3**2-v2**2-v1**2,denominator,out=np.zeros_like(v1),
                   where=np.abs(denominator)>1e-16)
    valid=(np.abs(cos2)<=1+1e-13)&(np.abs(v3)>1e-8)&(np.abs(denominator)>1e-16)
    p2=np.arccos(np.clip(cos2[valid],-1,1))
    z3=-(v1[valid]+v2[valid]*np.exp(1j*p2))/v3[valid]
    equidistant[valid,1]=p2
    equidistant[valid,2]=np.mod(np.angle(z3),2*np.pi)
    return equidistant,valid

def chb_gate_voltage(reference, carrier, sources, offset=0.):
    """Unipolar dual-leg comparator; offset permits a carrier-timing probe."""
    q1=reference>=carrier+offset
    q2=-reference>=carrier+offset
    return (q1.astype(int)-q2.astype(int))*sources
