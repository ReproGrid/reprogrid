import numpy as np

def hb_harmonics(p,c):
    a,b = p["ripple_coeffs"]
    m = c["mhat"]
    if c["mode"]!="raw":
        return np.array([m/2,0,0])
    return np.array([m/2+a/2+m*b/4,b/2+m*a/4,m*b/4])

def hb_ripple_study(q):
    p=q["frozen_inputs"]
    w=2*np.pi*p["f0_Hz"]
    t=np.linspace(0,p["duration_s"],3001)
    a,b=p["ripple_coeffs"]
    traces,metrics={},{}
    for c in p["cases"]:
        basic=.5*(1+c["mhat"]*np.cos(w*t))
        V=np.ones_like(t) if c["mode"]=="flat" else 1+a*np.cos(w*t)+b*np.cos(2*w*t)
        duty=basic/V if c["mode"]=="ratio" else basic
        VL=duty*V-p["load_pu"]
        coeff=hb_harmonics(p,c)
        dc=c["mhat"]*a/4 if c["mode"]=="raw" else 0.
        current=(np.sin(w*t[:,None]*np.arange(1,4))@(coeff/np.arange(1,4))+dc*w*t)/p["X_base_pu"]
        traces[c["id"]]=np.column_stack([t,V,duty,VL,current])
        metrics[c["id"]]={"voltage_harmonic_peaks_pu":coeff,"current_harmonic_peaks_pu":coeff/(p["X_base_pu"]*np.arange(1,4)),
                           "uncompensated_dc_pu":dc,"duty_limits":[float(min(duty)),float(max(duty))]}
    values={"feedforward_2f_3f_VL":hb_harmonics(p,p["cases"][2])[1:],
            "flat_fundamental":hb_harmonics(p,p["cases"][0])[0]}
    return values,metrics,{}, {},traces
