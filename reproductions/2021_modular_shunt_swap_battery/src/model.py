"""Swapped cascaded full bridges and exact switched RL terminal loads."""
import numpy as np
from scipy.linalg import expm
from scipy.signal import lfilter


def bridge_levels(t, reference, p):
    carrier=1-np.abs(2*(p["carrier_Hz"]*t % 1)-1)
    requested=reference/p["cell_V"]
    floor=np.floor(requested)
    level=floor+(requested-floor>carrier)
    level=np.clip(level,-p["modules"],p["modules"]).astype(int)
    rotated=(np.arange(3)+np.floor(t*p["carrier_Hz"]).astype(int)[:,None])%3
    state=(rotated<abs(level[:,None]))*np.sign(level[:,None])
    return state


def routed(t, p, freqs):
    target=p["amplitude_V"]*np.sin(2*np.pi*t[:,None]*np.array(freqs)[None,:])
    terminal=np.stack([bridge_levels(t,target[:,i],p) for i in [0,1]],axis=1)
    swap=(np.floor(t*p["swaps_Hz"]).astype(int)%2)==1
    physical=np.where(swap[:,None,None],terminal[:,::-1,:],terminal)
    recovered=np.where(swap[:,None,None],physical[:,::-1,:],physical)
    return target,physical,recovered,swap


def rl_load(voltage,R,L,dt):
    if L==0:
        current=voltage/R
        return current,dt*np.sum(voltage*current),0.
    A=np.exp(-dt*R/L)
    one_minus=-np.expm1(-dt*R/L)
    running=lfilter([one_minus/R],[1.,-A],voltage)
    start=np.r_[0.,running[:-1]]
    const=voltage/R
    transient=start-const
    tau=L/R
    current_integral=(dt*const+transient*tau*one_minus)
    i2_integral=(dt*const**2+2*const*transient*tau*one_minus+
                 transient**2*tau*(-np.expm1(-2*dt/tau))/2)
    supply=voltage@current_integral
    resistor=R*np.sum(i2_integral)
    stored=.5*L*running[-1]**2
    return start,supply,supply-resistor-stored


def deadtime_transient(p,v_before,v_other,i0,Rsn,Csn,L,dead_us):
    """Hold the two string source voltages over a single short all-off event.

    Two identical RC branches connect the frozen strings to the RL load.
    Their common capacitor voltage evolves with one half of the load current.
    """
    v_mean=(v_before+v_other)/2
    R=p["load_ohm"]
    initial=np.array([i0,(v_other-v_before)/2,1.])
    matrix=np.array([[-(R+Rsn/2)/L,-1/L,v_mean/L],
                     [1/(2*Csn),0.,0.],[0.,0.,0.]])
    stamps=np.linspace(0.,dead_us*1e-6,101)
    x=np.array([expm(matrix*t)@initial for t in stamps])
    vnode=v_mean-x[:,1]-Rsn*x[:,0]/2
    dv=np.column_stack((v_before-vnode,v_other-vnode))
    return np.c_[stamps*1e6,x[:,0],vnode,dv]
