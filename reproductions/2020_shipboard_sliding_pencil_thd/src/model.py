"""Sliding matrix pencil, row and column interleaving, and original-sample LS."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def interpolate(x):
    y=np.empty(2*len(x)-1,dtype=x.dtype)
    y[0::2]=x
    y[1::2]=(x[:-1]+x[1:])/2
    return y


def signal_case(cfg,snr):
    p=cfg["source_case"]
    a=cfg["assumptions"]
    dt=p["dt_s"]
    t=np.arange(round(p["comparison_horizon_s"]/dt)+1)*dt
    f_0,f_1=p["fundamental_hz"]
    delta=np.maximum(t-p["frequency_switch_s"],0)
    theta=2*np.pi*(f_0*t+(f_1-f_0)*delta)
    phase=2*np.pi*np.arange(1,9)*.177
    harmonics=np.cos(2*np.pi*t[:,None]*np.array(p["others_hz"])+phase)@np.asarray(a["amplitudes_rel"])
    post=t>=p["amplitude_switch_s"]
    profile=np.where(post,a["fundamental_amplitude_after"],1.)
    scale=np.where(post,a["harmonic_amplitude_after"],1.)
    clean=profile*np.cos(theta)+scale*harmonics
    noise=np.random.default_rng(a["seed"]).normal(0,(1/np.sqrt(2))*10**(-snr/20),len(t))
    true_twd=100*np.linalg.norm(a["amplitudes_rel"])*scale/profile
    return t,clean,clean+noise,f_0+(f_1-f_0)*(delta>0),true_twd


def modes(data,dt,known_poles,columns):
    a=sliding_window_view(data,columns+1)
    _,_,vh=np.linalg.svd(a,full_matrices=False)
    vv=vh[:known_poles].T
    roots=np.linalg.eigvals(np.linalg.pinv(vv[:-1])@vv[1:])
    f=np.angle(roots)/(2*np.pi*dt)
    positive=np.where((f>0)&(abs(roots)>0))[0]
    idx=positive[np.argsort(f[positive])]
    return f[idx],roots[idx]


def coefficients(signal,dt,f):
    t=dt*np.arange(len(signal))
    phases=2*np.pi*t[:,None]*f
    sincos=np.c_[np.cos(phases),np.sin(phases)]
    reim=np.linalg.lstsq(sincos,signal,rcond=1e-10)[0].reshape(2,-1)
    return np.linalg.norm(reim,axis=0)


def estimates(seg,dt,n,enhanced):
    factor=2 if enhanced else 1
    samples=interpolate(seg) if enhanced else seg
    n_points=(len(seg)//2)*factor
    f,_=modes(samples,dt/factor,2*n*factor,n_points)
    f=f[(f>=20)&(f<.5/dt)]
    if not len(f):
        return np.nan,np.nan
    amp=coefficients(seg,dt,f)
    fundamental=np.flatnonzero((f>=45)&(f<=80))
    if not len(fundamental):
        return np.nan,np.nan
    k=fundamental[np.argmax(amp[fundamental])]
    nonfund=np.delete(amp,k)
    return f[k],(100*np.linalg.norm(nonfund)/max(amp[k],1e-15))


def fft_twd(seg,dt):
    freq=np.fft.rfftfreq(len(seg),dt)
    amp=abs(np.fft.rfft(seg))
    k=np.argmin(np.abs(freq-60))
    return 100*np.linalg.norm(np.delete(amp[1:],k-1))/max(amp[k],1e-15)
