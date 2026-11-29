"""Independent polynomial-eigenvalue cross-check of the two frequency-controlled LLC output ports.

Each variable satisfies one of the printed electrical, control, or cable relations.
The generalized state pencil is formed before eliminating either terminal current.
"""
import cmath
import json
import math
import numpy as np
from scipy.linalg import eigvals

scale=100000.


def port(m,kv=2):
    lr,lm,cr,cable_r,cable_l=[(22.9e-6,105.8e-6,25.9e-9,.010,1.2e-6),(23.1e-6,105.7e-6,27.4e-9,.012,1.4e-6)][m]
    n=5
    cf=60e-6
    total_current=125/7
    bus=56-total_current/(1/.51+1/.512)
    current=(56-bus)/(.5+cable_r)
    v=56-.5*current
    resistance=v/current
    f0=1/(2*math.pi*math.sqrt(lr*cr))
    q=math.pi**2/(8*n*n*resistance)*math.sqrt(lr/cr)
    gamma=lr/lm
    def voltage(f):
        x=f/f0
        return (270/n)/cmath.sqrt((1+gamma-gamma/x**2)**2+q*q*(x-1/x)**2)
    lo,hi=f0,2*f0
    for _ in range(60):
        mid=(lo+hi)/2
        if voltage(mid).real>v:lo=mid
        else:hi=mid
    fop=(lo+hi)/2
    # Complex-step differentiation of the static Eq. (1), in V/Hz at fixed load.
    g=voltage(fop+1e-3j).imag/1e-3
    factor=math.pi**2/(8*n*n)
    zden=[1,0,factor*lr*cf*scale**2]
    gpden=[1,factor*lr*scale/resistance,zden[-1]]
    den_h=np.polynomial.polynomial.polymul([1,scale/157e3],[1,scale/93e3])
    den_d=np.polynomial.polynomial.polymul([1,scale/113e3],[1,scale/31e3])
    Cn=-kv*np.array([750e4,105*scale,.00547*scale**2])/scale
    Cd=np.array([0,scale,2.3e-6*scale**2,2.6e-12*scale**3])/scale
    # Unknowns in each port are Vterminal, Iout, frequency command, sensed voltage, droop voltage, and unloaded-port drop.
    block=np.zeros((4,6,6))
    def set_block(i,j,p):
        block[:len(p),i,j]=p
    set_block(0,0,gpden);set_block(0,2,[-g]);set_block(0,5,gpden)
    set_block(1,5,zden);set_block(1,1,[0,-factor*lr*scale])
    set_block(2,3,den_h);set_block(2,0,[-1])
    set_block(3,4,den_d);set_block(3,1,[-.5])
    set_block(4,2,Cd);set_block(4,3,Cn);set_block(4,4,Cn)
    set_block(5,0,[1]);set_block(5,1,[-cable_r,-scale*cable_l])
    return block,dict(current_A=current,terminal_V=v,frequency_Hz=fop,static_control_gain_V_per_Hz=g)


def spectrum(coeff):
    _,n,_=coeff.shape
    eye=np.eye(n)
    zeros=np.zeros_like(eye)
    # The singular descriptor deliberately retains the algebraic variables.
    A=np.block([[zeros,eye,zeros],[zeros,zeros,eye],[-coeff[0],-coeff[1],-coeff[2]]])
    B=np.block([[eye,zeros,zeros],[zeros,eye,zeros],[zeros,zeros,coeff[3]]])
    ab=eigvals(A,B,homogeneous_eigvals=True)
    finite=abs(ab[1])>1e-10*(abs(ab[0])+abs(ab[1]))
    values=scale*ab[0,finite]/ab[1,finite]
    rhp=values[values.real>1e-4]
    return dict(finite_modes=int(len(values)),rhp_roots=int(len(rhp)),rightmost_per_s=float(max(values.real)),
                unstable_modes_per_s=sorted([[float(q.real),float(q.imag)] for q in rhp]))


def run():
    ports=[port(j) for j in (0,1)]
    coupled=np.zeros((4,13,13))
    for j,(p,_) in enumerate(ports):
        start=6*j
        coupled[:,start:start+6,start:start+6]=p
        coupled[0,start+5,-1]=-1
        coupled[0,-1,start+1]=1
    result=dict(proof_protocol='llc_local_impedance_roots',individual=[spectrum(p) for p,_ in ports],
                coupled=spectrum(coupled),operating_points=[x for _,x in ports],
                description='Local zeros clamp bus voltage. The interconnected pencil solves for the common bus voltage with I1+I2=0. Uses the accepted manuscript equations, Table I, half rated current, κv=2 and Le=Lr.')
    assert [g['rhp_roots'] for g in result['individual']]==[2,2] and result['coupled']['rhp_roots']==0
    return result

if __name__=='__main__':print(json.dumps(run(),indent=2))
