from math import acos, exp, pi, sqrt

import numpy as np

def sensor_scales(p, factor):
    RH, RL, V = p["RH_ohm"],p["RL_ohm"],p["SM_test_V"]
    return (RH*(RH+RL)/(2*RH+RL)*p["CH_F"]*factor, RL/(RH+RL)*V,
            RL/(2*RH+RL)*V, V*(RH+RL)/(2*RH+RL))

def sensor_charge(p, factor):
    tau,step,_,_=sensor_scales(p,factor)
    T=p["Ts_s"]
    v=0.
    means=[]
    traces=[]
    for k,d in enumerate(p["duty_sequence"]):
        integral=0.
        start=k*T
        for j,(span,jump) in enumerate(((d*T/2,-step),((1-d)*T,step),(d*T/2,0.))):
            if factor:
                for dt in np.linspace(0,span,51,endpoint=False):
                    traces.append((start+dt,v*exp(-dt/tau)))
                decay=exp(-span/tau)
                integral+=v*tau*(1-decay)
                v=v*decay+jump
            else:
                traces.extend(((start,0.),(start+span/2,0.)))
            start+=span
        means.append(integral/T)
    return np.asarray(means),np.asarray(traces)

def sm_sensor_study(q):
    p=q["frozen_inputs"]
    T=p["Ts_s"]
    tau,step,_,_=sensor_scales(p,1.)
    alpha=p["SM_test_V"]*p["RL_ohm"]/p["RH_ohm"]
    dd=np.diff(p["duty_sequence"],prepend=p["duty_sequence"][0])
    curves={}
    sensitivity={}
    for k in p["CH_scale"]:
        y,tr=sensor_charge(p,k)
        label="CH_"+str(k)
        curves[label]=tr
        sensitivity[label]={"cycle_mean_V":y,"approx_minus_exact_V":alpha*dd-y}
    return {
        "lumped_tau_us":tau*1e6, "lumped_alpha_V":step, "average_alpha_V":p["avg_alpha_V"],
    }, {
        "duty_delta":dd,"reduced_cycle_noise_V":p["avg_alpha_V"]*dd,
        "Eq7_approx_cycle_noise_V":alpha*dd,
        "native_compare_cycle_indices":list(range(2,len(dd))),
    },sensitivity,{},curves
