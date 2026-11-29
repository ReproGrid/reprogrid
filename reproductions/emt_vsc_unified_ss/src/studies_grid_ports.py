import numpy as np

from scipy.linalg import expm

from scipy.signal import cont2discrete, find_peaks

def lcl_ab(L1,L2,C,R1=0.,R2=0.,Rc=0.):
    """Stationary-frame [inverter current, capacitor voltage, grid current]."""
    A=np.array([[-(R1+Rc)/L1,-1/L1,Rc/L1],
                [1/C,0,-1/C],
                [Rc/L2,1/L2,-(R2+Rc)/L2]])
    return A,np.array([1/L1,0,0.])

def unified_study(q):
    p=q["frozen_inputs"]
    a,b=lcl_ab(p["L1"],p["L2"],p["C"],p["R1"],p["R2"],p["Rc"])
    w=2*np.pi*p["f1"]
    lam=np.linalg.eigvals(a)
    i=np.argsort(lam.imag)
    lam=lam[i]
    rotating=np.linalg.eigvals(a+1j*w*np.eye(a.shape[0]))
    rotating=rotating[np.argsort(rotating.imag)]
    f0=lam[-1].imag/(2*np.pi)
    A=np.zeros((4,4)); A[:3,:3]=a; A[:3,-1]=b*p["step_V"]
    dt=10e-6; update=expm(A*dt)
    samples=round(p["duration"]/dt)
    states=np.zeros((samples+1,4));states[0,-1]=1.
    for j in range(samples):
        states[j+1]=update@states[j]
    tc=np.arange(samples+1)*dt
    segment=states[:,2]
    # The grid current contains the RL integrator. Its derivative isolates the LCL mode.
    slope=np.diff(segment)/dt
    peaks=find_peaks(slope, prominence=.02*float(np.ptp(slope)))[0]
    freq=1/np.mean(np.diff(tc[peaks]))
    y=np.diff(states[:,1])
    regression=np.column_stack([y[k:k+len(y)-3] for k in range(3)])
    c=np.linalg.lstsq(regression,y[3:],rcond=None)[0]
    discretized=np.roots([1.,-c[2],-c[1],-c[0]])
    fit_hz=max(np.angle(discretized[np.abs(discretized.imag)>1e-6]))/(2*np.pi*dt)
    values={"modal_shift_Hz":np.mean((rotating.imag-lam.imag)/(2*np.pi)),
           "filter_mode_Hz":(f0,fit_hz)}
    info={"reference_mode_Hz":f0,"time_domain_mode_sampled_Hz":freq,"recurrence_fit_Hz":fit_hz,
          "passive_eigenvalues":[lam.real.tolist(),lam.imag.tolist()],
          "rotating_modes_Hz":rotating.imag/(2*np.pi)}
    sens={"Cg":[{"scale":x,"f_Hz":max(np.linalg.eigvals(lcl_ab(p["L1"],p["L2"],p["C"]*x)[0]).imag)/(2*np.pi)}
                 for x in [.9,1.,1.1]]}
    return values,info,sens,{},{"open_port":np.column_stack([tc,*states[:,:3].T])}
