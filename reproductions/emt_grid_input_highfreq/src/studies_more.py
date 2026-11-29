import numpy as np

from scipy.special import jv,j0

def admittance_loop(f,p,mode,point):
    s=2j*np.pi*np.asarray(f)
    Ts=1/p["fs_Hz"]
    wc=2*np.pi*p["fc_Hz"]
    L=p["L_H"]
    kp=wc*L
    kr=.1*wc*kp
    gc=kp+kr*s/(s**2+(2*np.pi*p["f1_Hz"])**2)
    if mode=="cos":
        gain=np.cos(s.imag*Ts*(point-.5))
    elif mode=="sinc":
        gain=np.sinc(np.asarray(f)*Ts)
    elif mode=="bessel":
        gain=j0(s.imag*Ts*point/2)
    else:
        gain=1.
    return np.exp(-1.5*s*Ts)*gain*gc/(s*L)

def highfreq_input(f,p,mode,point,nside):
    f=np.asarray(f)
    base=admittance_loop(f,p,mode,point)
    # Avoid exact multiples of sampling frequency; document the boundary probe.
    if np.any(np.remainder(f,p["fs_Hz"])==0):
        raise ValueError("Use a one-sided probe near a sampling frequency harmonic.")
    side=np.arange(-nside,nside+1)*p["fs_Hz"]
    all_loop=admittance_loop(f[...,None]-side,p,mode,point)
    Tsum=np.sum(all_loop,axis=-1)
    Gl=1/(2j*np.pi*f*p["L_H"])
    return Gl/(1+base/(1+Tsum-base))

def hf_study(q):
    p=q["frozen_inputs"]
    fs=p["fs_Hz"]
    Ts=1/fs
    f=np.asarray(p["frequencies_Hz"])
    s=2j*np.pi*f
    cos=[]; exact=[]; jb=[]; integration=[]
    for d in p["dc_duty"]:
        exact.extend(abs(.5*(np.exp(-s*Ts*d)+np.exp(-s*Ts*(1-d)))))
        cos.extend(abs(np.cos(s.imag*Ts*(d-.5))))
    theta=np.arange(2048)*2*np.pi/2048
    for d in p["upkpk"]:
        jb.extend(abs(j0(s.imag*Ts*d/2)))
        integration.extend(abs(np.mean(np.cos(s.imag[:,None]*Ts*d*np.sin(theta)/2),axis=1)))
    rank=[]
    for ft in f:
        F=ft+np.arange(-12,13)*fs
        T=admittance_loop(F,p,"cos",.85)
        a=np.eye(len(T))+T[:,None]*np.ones((1,len(T)))
        e=np.zeros(len(T),dtype=complex)
        e[12]=1/(2j*np.pi*ft*p["L_H"])
        x=np.linalg.solve(a,e)
        rank.append(abs(x[12]))
    cmp={"dc_modulator_exp_vs_cos":(exact,cos),"sac_Bessel_vs_fundamental_quadrature":(jb,integration),
         "series_vs_independent_rank_one_solution":(abs(highfreq_input(f,p,"cos",.85,12)),rank),
         "figure5_midpoint_magnitude_dBS":20*np.log10(abs(highfreq_input(np.array([10000.,20000.,39999.999]),p,"cos",.5,p["N_side"])))}
    x=np.geomspace(6100,80000,321)
    x=x[np.remainder(x,fs) != 0]
    traces={}
    for name,kind,param,K in (("low_N","cos",.5,0),("mid","cos",.5,500),("dc85","cos",.85,500),
                              ("ac08","bessel",.8,500),("ac04","bessel",.4,500),("zoh","sinc",.5,500)):
        y=highfreq_input(x,p,kind,param,K)
        traces[name]=np.c_[x,20*np.log10(abs(y)),np.rad2deg(np.angle(y)),y.real,y.imag]
    sensitivity={}
    for N in (2,12,50,100,250,500):
        y=highfreq_input(f,p,"bessel",.8,N)
        sensitivity[str(N)]={"amplitude_dBS":20*np.log10(abs(y)),"phase_deg":np.rad2deg(np.angle(y))}
    for fc in (3000.,4000.,5000.):
        y=highfreq_input(f,{**p,"fc_Hz":fc},"cos",.85,500)
        sensitivity[f"crossover_{fc:g}_Hz"]={"amplitude_dBS":20*np.log10(abs(y)),"phase_deg":np.rad2deg(np.angle(y))}
    diag={"max_linear_gain_difference_J0_vs_ZOH_at_upkpk_1":float(np.max(abs(j0(s.imag*Ts/2)-np.sinc(f*Ts)))),
              "sampling_frequency_Hz":fs,"paper_sideband_frequency_excluded_40k_left_offset_Hz":.001}
    return cmp,diag,sensitivity,{},traces
