from dataclasses import dataclass

from math import exp, expm1

import numpy as np

from scipy.linalg import expm

GL_X, GL_W = np.polynomial.legendre.leggauss(8)

def intervals(primary_width, secondary_width, secondary_start):
    """Interval endpoints and signed bridge values in units of a period."""
    start1=(.5-primary_width)/2
    events=[0.,1.]
    for start,width in ((start1,primary_width),(secondary_start,secondary_width)):
        events.extend((start+shift+edge)%1 for shift in (0.,.5) for edge in (0.,width))
    edges=np.unique(np.round(events,14))
    mid=(edges[1:]+edges[:-1])/2
    def wave(start,width):
        f=(mid-start+.5e-14)%1.
        return (f<width).astype(float)-((f>=.5)&(f<.5+width)).astype(float)
    return edges,wave(start1,primary_width),wave(secondary_start,secondary_width)

def pulse_specs(gain, shift, consistent=False):
    """Four Table I branches. consistent=True enforces the two phase definitions."""
    r,d=gain,shift
    if not 0<r or not 0<=d<=.25:
        raise ValueError("Nonphysical gain or shift outside the stated operating range.")
    if abs(r-1)<1e-12:
        return 0,.5,.5,d
    if r<1:
        threshold=(1-r)/4
        if d<=threshold+1e-14:
            return 1,2*r*d/(1-r),2*d/(1-r),0.
        ratio=(2*r-1)/(2*r)+(2 if consistent else 1)*(1-r)*d/r
        return 2,ratio,.5,(r+4*d-1)/(4*r)
    threshold=(r-1)/(4*r)
    if d<=threshold+1e-14:
        return 3,2*r*d/(r-1),2*d/(r-1),2*d
    return 4,.5,1-.5*r+2*(r-1)*d,(2-r)*d+.25*(r-1)

def tps_average(v_in,L,fs,gain,d,mode):
    r=gain
    if mode==0:
        return v_in/(L*fs)*d*(1-2*d)
    if mode==1:
        coeff=32*r*d*d/(1-r)
    elif mode==2:
        coeff=(-8*(r*r+1)*d*d+4*(2*r*r-r+1)*d-(r-1)**2)/(r*r)
    elif mode==3:
        coeff=32*d*d/(r-1)
    else:
        coeff=-16*(r*r-2*r+2)*d*d+8*(r*r-2*r+2)*d-(r-1)**2
    return v_in/(8*L*fs)*coeff

def pulse_cycle(spec):
    d1,d2,d3=spec
    if min(d1,d2)<0 or max(d1,d2)>.5+1e-12:
        raise ValueError("Pulse duration is outside the bridge half-cycle.")
    return intervals(d1,d2,(.5-d1)/2+d3)

def r_l_current(initial, dt, differential_v, R, L):
    if R==0:
        return initial+differential_v*dt/L
    return initial+(differential_v/R-initial)*(-np.expm1(-R*dt/L))

def cycle_stats(v_in,v_out,L,R,fs,turns,event):
    """Compute current, stress and DC port currents with explicitly frozen bus voltages."""
    edges,a,b=event
    end=0.
    for j,step in enumerate(np.diff(edges)):
        half=edges[j+1]<=.5+1e-14
        if not half and edges[j]<.5:
            step=.5-edges[j]
            half=True
        if half:
            end=r_l_current(end,step/fs,v_in*a[j]-turns*v_out*b[j],R,L)
        else:
            break
    i=-end/(1+exp(-R/(2*fs*L)))
    strengths=[]
    bridge1=bridge2=i_squared=0.
    for j,step in enumerate(np.diff(edges)):
        diff=v_in*a[j]-turns*v_out*b[j]
        s=r_l_current(i,step/fs*(GL_X+1)/2,diff,R,L)
        area=step/2*np.dot(GL_W,s)
        bridge1+=a[j]*area
        bridge2+=b[j]*turns*area
        i_squared+=step/2*np.dot(GL_W,s**2)
        next_i=r_l_current(i,step/fs,diff,R,L)
        strengths.append((edges[j]/fs,edges[j+1]/fs,a[j],b[j],i,next_i))
        i=next_i
    data=np.asarray(strengths)
    return {"i_input_A":float(bridge1),"i_output_A":float(bridge2),
            "i_rms_A":float(np.sqrt(i_squared)),"i_peak_A":float(np.max(abs(data[:,4:]))),
            "periodic_closure_A":float(i-data[0,4]),
            "loss_W":float(R*i_squared),
            "power_balance_W":float(v_in*bridge1-v_out*bridge2-R*i_squared)},data

@dataclass(frozen=True)
class TwoPortDAB:
    """Electrical state [leakage current A, primary DC V, secondary DC V].

    Gate values are independently specified per bridge in {-1,0,+1}. Positive
    external currents both enter the model. Model currents use the primary
    transformer reference; secondary electrical current is scaled by turns.
    """

    L_H: float
    R_ohm: float
    C1_F: float
    C2_F: float
    turns: float

    def state_space(self, gates, shunt_S=(0.,0.)):
        a,b=gates
        b*=self.turns
        return np.array([[-self.R_ohm/self.L_H,a/self.L_H,-b/self.L_H],
                         [-a/self.C1_F,-shunt_S[0]/self.C1_F,0.],
                         [b/self.C2_F,0.,-shunt_S[1]/self.C2_F]])

    def step(self,state,dt_s,gates,terminal_current_A,shunt_S=(0.,0.)):
        """Apply one exact affine step between switching events."""
        augmented=np.zeros((4,4))
        augmented[:3,:3]=self.state_space(gates,shunt_S)
        augmented[1:3,3]=np.array(terminal_current_A)/[self.C1_F,self.C2_F]
        return (expm(augmented*dt_s)@np.r_[state,1.])[:3]

    def energy_J(self,state):
        current,v1,v2=state
        return .5*(self.L_H*current**2+self.C1_F*v1**2+self.C2_F*v2**2)
