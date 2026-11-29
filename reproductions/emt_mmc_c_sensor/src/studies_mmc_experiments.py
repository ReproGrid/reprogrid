import numpy as np

from scipy.integrate import cumulative_trapezoid, solve_ivp

def monitor_arm(p,power):
    P=power*p["rated_W"]
    amplitude=P/(np.sqrt(6)*p["vac_ll"])
    offset=P/(3*p["Vdc"])
    depth=2*np.sqrt(2/3)*p["vac_ll"]/p["Vdc"]
    return {"I_dc_A":offset,"I_ac_A":amplitude,"depth":depth}

def capacitance_from_samples(t, volts, i_arm, p, power, instant_gates=None):
    a=monitor_arm(p,power)
    z=2*np.pi*p["f"]*t
    u=.5-.5*a["depth"]*np.cos(z)
    I=i_arm[:,None]*(u[:,None] if instant_gates is None else instant_gates)
    trig=np.column_stack([np.cos(z),np.sin(z)])
    coeff_v=trig.T@volts
    coeff_i=trig.T@I
    return 1e3*np.linalg.norm(coeff_i,axis=0)/(2*np.pi*p["f"]*np.linalg.norm(coeff_v,axis=0))

def synthesized_caps(p,c,step=None):
    dt=p["dt"]/2 if step is None else step
    nsteps=round(p["NT"]/p["f"]/dt)
    t=np.linspace(0,p["NT"]/p["f"],nsteps+1)
    arm=monitor_arm(p,c["power"])
    x=2*np.pi*p["f"]*t
    i=arm["I_dc_A"]+arm["I_ac_A"]*np.cos(x)
    duty=.5-.5*arm["depth"]*np.cos(x)
    carrier=np.abs(2*((p["fc"]*t[:,None]+np.arange(p["N"])/p["N"])%1)-1)
    on=duty[:,None]>carrier
    dv=cumulative_trapezoid(i[:,None]*on,t,axis=0,initial=0)/p["C"]
    return t,i,p["Vdc"]/p["N"]+dv,on

def monitor_study(q):
    p=q["frozen_inputs"]
    values={}; facts={}; traces={}; sensitivity={}
    for c in p["cases"]:
        name=c["id"]
        t, i, v, on=synthesized_caps(p,c)
        sample=np.arange(round(p["NT"]/(p["f"]*p["Ts"])))*p["Ts"]
        idx=np.rint(sample/(t[1]-t[0])).astype(int)
        vs=v[idx]; ins=i[idx]
        metrics=capacitance_from_samples(sample,vs,ins,p,c["power"])
        facts[name]={**monitor_arm(p,c["power"]),"C_est_mF":metrics,
                     "true_gates_instead_of_duty_mF":capacitance_from_samples(sample,vs,ins,p,c["power"],on[idx]),
                     "window_end_voltage_drift_V":v[-1]-v[0]}
        values[name] = metrics
        values[name+"_true"] = metrics
        rng=np.random.default_rng(21)
        trials=[]
        for snr in (30,40,50):
            factor=10**(-snr/20)
            for j in range(12):
                noisy_vs=vs+rng.normal(size=vs.shape)*factor*np.sqrt(np.mean(vs**2,axis=0))
                noisy_i=ins+rng.normal(size=ins.shape)*factor*np.sqrt(np.mean(ins**2))
                result=capacitance_from_samples(sample,noisy_vs,noisy_i,p,c["power"])
                trials.append({"snr_dB":snr,"trial":j,"C_mF":result})
        sensitivity[name]={"sensor_noise":trials,
            "sample_phase_offset":[{"shift_fraction":d,
                "C_mF":capacitance_from_samples(sample+d*p["Ts"],
                     np.column_stack([np.interp(sample+d*p["Ts"],t,v[:,j]) for j in range(p["N"])]),
                     np.interp(sample+d*p["Ts"],t,i),p,c["power"])} for d in (0.,.25,.5,.75)]}
        m=t<=1/p["f"]+1e-12
        traces[name]=np.column_stack([t[m],i[m],v[m]])[::4]
    return {k:values[k] for k in ("p08","p02_true","p10_true")},facts,sensitivity,{},traces
