"""Original positive-sequence optimal dynamic voltage support and geometric check."""
import numpy as np
from scipy.optimize import brentq


def pf(vg,z,current):
    offset=z.real*current.imag+z.imag*current.real
    if abs(offset)>vg+1e-10:
        return None
    phase=np.arcsin(np.clip(offset/vg,-1,1))
    V=vg*np.cos(phase)+z.real*current.real-z.imag*current.imag
    return V,phase,V*current.real


def optimal(vg,z,P,I):
    r,x=z.real,z.imag
    ab=abs(z)
    direction=np.conj(z)/ab
    p1=pf(vg,z,I*direction)[2]
    if P>=p1:
        return 'S1',I*direction
    root=np.sqrt(vg*vg+4*r*P)
    i3=(root-vg)/(2*ab)-1j*x*(root+vg)/(2*r*ab)
    if abs(i3)<=I:
        return 'S3',i3

    lo=-np.pi/2
    # If low endpoint is outside the stable branch, start at its bound.
    phi=np.angle(z)
    if r*I>vg:
        lo=brentq(lambda theta:I*(r*np.sin(theta)+x*np.cos(theta))+vg,-np.pi/2,-phi)
    def residual(a):
        return pf(vg,z,I*np.exp(1j*a))[2]-P
    th=lo if abs(residual(lo))<1e-13 else brentq(residual,lo,-phi,xtol=1e-14)
    return 'S2',I*np.exp(1j*th)


def polygon_free(vg,z,P,I):
    """Maximum V via a circle angle interval and active-power feasibility."""
    r,x=z.real,z.imag
    Z2=abs(z)**2
    phi=np.angle(z)
    hi=vg+abs(z)*I

    def required(V):
        a=(V*V+vg*vg-Z2*I*I)/(2*V*vg)
        theta=-min(phi,np.arccos(np.clip(a,0,1)))
        return (r*V*V-r*V*vg*np.cos(theta)+x*V*vg*np.sin(theta))/Z2

    if required(hi)<=P+1e-13:
        return hi
    return brentq(lambda v:required(v)-P,vg,hi,xtol=1e-14)


def droop(vg,z,P,I,k):
    def cmd(v):
        q=-np.clip(k*(1-v),0,I)
        d=min(P/v,np.sqrt(max(I*I-q*q,0)))
        return d+1j*q
    zz=np.linspace(1e-6,vg+abs(z)*I,1201)
    def f(v):
        result=pf(vg,z,cmd(v))
        return np.nan if result is None else v-result[0]
    mesh=np.asarray([f(t) for t in zz])
    ids=np.flatnonzero(np.isfinite(mesh[1:]) & np.isfinite(mesh[:-1]) & (mesh[:-1]*mesh[1:]<=0))
    return [brentq(f,zz[j],zz[j+1]) for j in ids]
