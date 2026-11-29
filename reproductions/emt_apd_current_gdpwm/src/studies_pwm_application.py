import numpy as np

def apd_state(p,angle,phi):
    w = 2*np.pi*p["f0_Hz"]
    cap = p["Cac_F"]
    L = p["Lc_H"]
    V, I = np.sqrt(2)*np.array([p["ac_V_rms"],p["S_VA"]/p["ac_V_rms"]])
    theta,phase = np.deg2rad([angle,phi])
    ripple = V*I*np.exp(1j*(phase-np.pi/2))-w*p["Lac_H"]*I**2*np.exp(2j*phase)
    cap_phasor = np.sqrt(abs(ripple)*(1/(w*cap)-w*L))*np.exp(1j*(theta+.5*np.angle(ripple)))
    ia = I*np.sin(theta+phase)
    ic = -w*cap*cap_phasor.real
    line_a = V*np.sin(theta)-w*p["Lac_H"]*I*np.cos(theta+phase)
    line_c = (1-w*w*L*cap)*cap_phasor.imag
    references = np.array([line_a,0.,line_c])
    references -= references.mean()
    return references, np.array([ia,-ia-ic,ic]), cap_phasor.imag

def apd_duty(p,reference,currents,mode):
    bottom, top = np.argmin(reference), np.argmax(reference)
    eligible = np.array([bottom,top])
    rank = currents if mode=="gdpwm" else reference
    i = eligible[np.argmax(abs(rank[eligible]))]
    bus = p["dc_V"]
    if mode=="continuous":
        common = -.5*(reference[bottom]+reference[top])
    else:
        common = (.5 if i==top else -.5)*bus-reference[i]
    return .5+(reference+common)/bus

def apd_study(q):
    p=q["frozen_inputs"]
    cap=p["S_VA"]/(2*np.pi*p["f0_Hz"]*p["ac_V_rms"]**2)*1e6
    largest_diff=0.
    metrics,traces={},{}
    T=1/p["fsw_Hz"]
    theta=np.linspace(0,T,1001)
    for phi in p["phase_deg"]:
        for a in p["theta_deg_assumed"]:
            v,I,vc=apd_state(p,a,phi)
            for mode in ("continuous","dpwm1","gdpwm"):
                d=apd_duty(p,v,I,mode)
                actual=v[1:]-v[0]
                largest_diff=max(largest_diff,max(abs(p["dc_V"]*(d[1:]-d[0])-actual)))
                name=f"phi{phi:g}_angle{a:g}_{mode}"
                if np.any(d<-1e-12) or np.any(d>1+1e-12):
                    raise ValueError(f"{name} is overmodulated")
                is_continuous=(d>1e-9)&(d<1-1e-9)
                metrics[name]={"held_currents_A":I,"ac_cap_initial_V":vc,
                               "duty":d,"edge_current_proxy_A":2*abs(I[is_continuous]).sum()}
                gate=(np.abs(2*theta[:,None]/T-1)<d).astype(float)
                gate[:,d>=1-1e-9]=1.
                traces[name]=np.column_stack([theta,p["dc_V"]*gate])
    return {"ac_capacitance_uF":cap,"preserved_line_voltage":largest_diff},metrics,{}, {},traces
