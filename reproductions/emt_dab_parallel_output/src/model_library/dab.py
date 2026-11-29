from math import exp, expm1

import numpy as np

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
