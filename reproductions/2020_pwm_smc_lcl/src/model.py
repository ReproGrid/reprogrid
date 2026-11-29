"""Independent three-phase PWM and sampled-control model for the LCL test."""
import numpy as np
from scipy.optimize import brentq
from scipy.signal import place_poles

from lcl import LCLPlant, discrete_hold, pr_filter


def triangle(cycles):
    return 1 - 4*np.abs(np.remainder(cycles,1.)-.5)


def lcl_plant(p,L1=None,C=None,Lg=0.):
    return LCLPlant(p["L1_H"] if L1 is None else L1,p["L2_H"]+Lg,
                    p["C_F"] if C is None else C,p["r1_ohm"],p["r2_ohm"])


def lcl_loop_matrix(p,kp,L1=None,C=None,Lg=0.,cutoff=None):
    A,B=lcl_plant(p,L1,C,Lg).matrices()
    Ts=p["T_s"]
    F,G=discrete_hold(A,B,Ts)
    fc=p["PR_cutoff_rad_s_assumed"] if cutoff is None else cutoff
    Pr,Pb,Pc=pr_filter(p["grid_f_Hz"],fc,p["kr"],Ts)
    current_measure=np.array([[0.,0.,1.]])
    return np.block([[F,np.zeros((3,2)),G[:,0,None]],
                     [-Pb@current_measure,Pr,np.zeros((2,1))],
                     [-np.array([[p["rd1"],p["rd2"],kp]]),Pc[None,:],np.zeros((1,1))]])


def lcl_time(p,switched=False,observer=False):
    A,B=lcl_plant(p).matrices()
    Ts=p["T_s"]
    steps=round(p["time_end_s"]/Ts)
    t=np.arange(steps+1)*Ts
    theta=2*np.pi*p["grid_f_Hz"]*t[:,None]-np.arange(3)*2*np.pi/3
    Vg=np.sqrt(2)*p["grid_rms_V"]
    w=2*np.pi*p["grid_f_Hz"]
    Iref=np.where(t<p["time_start_step_s"],p["current_peak_A"][0],p["current_peak_A"][1])
    z=np.exp(1j*theta)
    vgrid=(Vg*z).imag
    r2,L2,C,r1,L1=(p[k] for k in ("r2_ohm","L2_H","C_F","r1_ohm","L1_H"))
    vr=Vg+(r2+1j*w*L2)*Iref
    ir=Iref+1j*w*C*vr
    v_request=(vr+(r1+1j*w*L1)*ir)[:,None]*z
    xs=np.stack([(ir[:,None]*z).imag,(vr[:,None]*z).imag,(Iref[:,None]*z).imag],axis=1)
    sub=p["carrier_substeps"] if switched else 1
    df=Ts/sub
    E,H=discrete_hold(A,B,df)
    y=np.zeros((2,3))
    Pr,Pb,Pc=pr_filter(p["grid_f_Hz"],p["PR_cutoff_rad_s_assumed"],p["kr"],Ts)
    fac=np.array([p["rd1"],p["rd2"],p["kp"]])
    gating=.5*(1+triangle((np.arange(sub)+.5)/sub))
    observer_A=np.eye(3)+Ts*A
    observer_B=Ts*B
    L_obs=place_poles(observer_A.T,np.array([[0.],[0.],[1.]]),[.25,.3,.35]).gain_matrix.T
    initial=xs[0].copy()
    estimate=initial.copy()
    held=v_request[0].imag
    log=np.empty((steps,8))
    subsamples=np.empty((steps*min(sub,8),4))
    for k in range(steps):
        innovation=initial[2]-estimate[2]
        use=estimate if observer else initial
        e=xs[k]-use
        u=v_request[k].imag+fac@e+Pc@y
        y=Pr@y+Pb@e[2][None,:]
        V=p["Vdc_V"]
        common=(held.max()+held.min())/2
        d=np.clip(.5+(held-common)/V,0.,1.)
        for j,c in enumerate(gating):
            pole=V*(d>c) if switched else held
            volt=pole-pole.mean()
            vg=Vg*np.sin(theta[k]+w*(j+.5)*df)
            initial=E@initial+H@np.vstack((volt,vg))
            if j%max(1,sub//8)==0:
                zz=k*min(sub,8)+j//max(1,sub//8)
                subsamples[zz]=[t[k]+(j+1)*df,*initial[:,0]]
        if observer:
            estimate=observer_A@estimate+observer_B@np.vstack((held,vgrid[k]))
            estimate+=L_obs@innovation[None,:]
        log[k]=[t[k+1],*initial[:,0],*xs[k,:,0],held[0]]
        held=u
    return log,subsamples


def amplitude(t,x,hz,span):
    s=(t>=span[0])&(t<span[1])
    T=np.c_[np.sin(2*np.pi*hz*t[s]),np.cos(2*np.pi*hz*t[s]),np.ones(s.sum())]
    b=np.linalg.lstsq(T,x[s],rcond=None)[0]
    return float(np.linalg.norm(b[:2]))


def lcl_study(q):
    p=q["frozen_inputs"]
    def rho(kp,**kwargs):
        return float(max(abs(np.linalg.eigvals(lcl_loop_matrix(p,kp,**kwargs)))))
    kcrit=brentq(lambda kp:rho(kp)-1,10.,30.)
    shift1,shift2,C=.0016,.0012+.0019,6e-6
    resonance=np.sqrt((shift1+shift2)/(shift1*shift2*C))/(2*np.pi)
    phase,pts=lcl_time(p,switched=True)
    averaged,_=lcl_time(p)
    estimated,_=lcl_time(p,observer=True)
    source_time_trace=[amplitude(phase[:,0],phase[:,3],p["grid_f_Hz"],span) for span in ((.06,.1),(.16,.2))]
    metrics={"resonance_in_fig15_case_Hz":resonance,"critical_kp_floating":kcrit,"amplitude_before_after_A":source_time_trace}
    sensitivity={}
    for var in ("L1","C","Lg"):
        for z in np.linspace(*p[var+"_range_H"],7) if var!="C" else np.linspace(*p["C_range_F"],7):
            sensitivity[var+"_"+str(z)]=rho(p["kp"],**{var:z})
    for cutoff in (2.,10.,30.,60.):
        sensitivity[f"pr_cutoff_rad_s_{cutoff:g}"]=rho(p["kp"],cutoff=cutoff)
    k_scan=np.linspace(1.,16.,61)
    sweep=np.c_[k_scan,[rho(k) for k in k_scan]]
    debug={"nominal_exact_zoh_pole_radius":rho(p["kp"]),
           "nominal_observer_late_current_rms_difference_A":float(np.sqrt(np.mean((estimated[-250:,3]-averaged[-250:,3])**2)))}
    return metrics,debug,sensitivity,{},{"switched":phase,"samples":pts,"averaged":averaged,"observer":estimated,"gain":sweep}
