"""Two-tone describing functions and the original 5 kW positive-sequence model."""

import numpy as np
from scipy.optimize import root


def f(y):
    x=np.clip(y,-1,1)
    return 2/np.pi*(np.arcsin(x)+x*np.sqrt(np.maximum(0,1-x*x)))


def g(y):
    x=np.clip(y,-1,1)
    return np.where(abs(y)<=1,2/np.pi*(x*np.arcsin(x)+np.sqrt(np.maximum(0,1-x*x))),abs(y))


def biased_clip(bias,amplitude):
    plus=(1+bias)/amplitude
    minus=(1-bias)/amplitude
    return amplitude/2*(g(plus)-g(minus)),(f(plus)+f(minus))/2


def two_tone_gains(main,perturbation,cosine):
    if main+perturbation<=1:
        return 1.0,1.0
    dc,pert_gain=biased_clip(main*cosine,perturbation)
    return float(2*np.mean(dc*cosine)/main),float(np.mean(pert_gain))


def circular_small_angle_gains(main,perturbation):
    if main+perturbation<=1:
        return 1.0,1.0
    dc,pert_gain=biased_clip(main,perturbation)
    return float(dc/main),float(0.5*(1+pert_gain))


def exact_circular(main,perturbation, phase):
    carrier=main+perturbation*np.exp(1j*phase)
    output=carrier/np.maximum(1,abs(carrier))
    return float(np.mean(output).real/main),float(np.mean(output*np.exp(-1j*phase)).real/perturbation)


def independent_torus_pwm(main,perturbation,phase):
    a=np.cos(phase)
    output=np.clip(main*a[:,None]+perturbation*a[None,:],-1,1)
    return float(2*np.mean(a[:,None]*output)/main),float(2*np.mean(a[None,:]*output)/perturbation)


def paths(hz,t,delay=None):
    s=2j*np.pi*hz
    shifted=s-2j*np.pi*t["frequency_hz"]
    plant=s*t["inductor_h"]
    v=t["pcc_phase_peak_v"]
    gain=t["pwm_gain"]*t["vdc_v"]
    hc=t["current_p"]+t["current_i"]/shifted
    pll=v*(t["pll_p"]+t["pll_i"]/shifted)/shifted
    u=hc-1j*t["k_decouple"]
    kf=1/gain
    voltage=kf+0.5*pll/(1+pll)*hc*t["phase_peak_current_a"]/v
    period_us=t["delay_us"] if delay is None else delay
    pwm=gain*np.exp(-s*period_us*1e-6)
    m_constant=np.hypot(v,2*np.pi*t["frequency_hz"]*t["inductor_h"]*t["phase_peak_current_a"])/gain
    return plant,u,voltage,pwm,float(m_constant)


def response(branch,saturation):
    plant,u,voltage,pwm,_=branch
    den=plant+pwm*u*saturation
    return den/(1-pwm*voltage*saturation),(voltage*plant+u)/den


def consistent_point(branch,perturbation_v,method,gain_func,use_printed):
    const=branch[-1]
    zp,h=response(branch,1)
    if perturbation_v==0:
        return zp,const,0.0,1.0,1.0,0.0

    def residual(log_amplitude):
        main,pert=np.exp(log_amplitude)
        n1,np_=gain_func(main,pert)
        z,h=response(branch,np_)
        fundamental_gain=np_ if use_printed else n1
        return (main*fundamental_gain-const,pert-abs(h)*perturbation_v)

    guess=np.log([const,abs(h)*perturbation_v])
    sol=root(residual,guess,tol=3e-10)
    if np.linalg.norm(residual(sol.x),ord=np.inf)>1e-7:
        raise RuntimeError(f"No harmonic balance solution for {method}: {residual(sol.x)}")
    main,pert=np.exp(sol.x)
    n1,np_=gain_func(main,pert)
    impedance,_=response(branch,np_)
    return impedance,float(main),float(pert),n1,np_,float(main*n1-const)
