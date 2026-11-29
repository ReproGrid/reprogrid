import numpy as np

from scipy.signal import lfilter

from model_library.switching_ports import chb_angles, chb_gate_voltage, triangle

def chb_time_trace(p,balanced=False,variable=True,sampled=False,carrier_delta_s=0.):
    kind="balance" if balanced else "unbalance"
    V=np.array(p[kind+"_V"])
    modulation=np.array(p[kind+"_m"])
    fs,w=p["pwm_Hz"],2*np.pi*p["fundamental_Hz"]
    dt=p["dt_s"]
    t=np.arange(round(p["time_end_s"]/dt))*dt
    sample=np.floor(t*fs+1e-12).astype(int)
    t_control=np.arange(sample[-1]+1)/fs
    ref=np.sin(w*t_control)[:,None]*modulation
    h=2*V*np.sin(np.pi*ref)/np.pi
    phi,avail=chb_angles(h)
    if not variable:
        phi[:]=[0,2*np.pi/3,4*np.pi/3]
    estimate=np.max(abs(np.sum(h[avail]*np.exp(1j*phi[avail]),axis=1)))
    reference=ref[sample] if sampled else np.sin(w*t)[:,None]*modulation
    skew=(fs*carrier_delta_s)*np.array([0.,1.,-1.])
    carrier=triangle(t[:,None]*fs+phi[sample]/(4*np.pi)+skew)
    volt=chb_gate_voltage(reference,carrier,V)
    v=volt.sum(axis=1)
    R,L=p["load_R_ohm_assumed"],p["load_L_H_assumed"]
    a=np.exp(-dt*R/L)
    current=lfilter([(1-a)/R],[1,-a],v)
    traces=np.c_[t,v,current,volt,np.rad2deg(phi[sample,1:])/2]
    freq=np.fft.rfftfreq(len(v),dt)
    ampl=2*abs(np.fft.rfft(v))/len(v)
    k1=np.argmin(abs(freq-p["fundamental_Hz"]))
    norm=100*ampl/ampl[k1]
    ref_limits=p["sidebands_Hz"]
    take=(freq>=ref_limits[0])&(freq<=ref_limits[1])
    indices=np.arange(2,max(p["thd_orders"])+1)*k1
    harmonic=norm[indices]
    thd=[float(np.linalg.norm(harmonic[:k-1])) for k in p["thd_orders"]]
    metrics={"max_in_band_pct":float(np.max(norm[take])),
          "max_in_band_Hz":float(freq[np.flatnonzero(take)[np.argmax(norm[take])]]),
          "ampl_2khz_pct":float(norm[np.argmin(abs(freq-2000))]),"predicted_h1_frozen_V":float(estimate),
          "thd_pct":thd,"peak_load_current_A":float(np.max(abs(current))),
          "phase_fallback_count":int(np.sum(~avail)),"control_sample_count":len(avail)}
    return traces,np.c_[freq[freq<=7000],ampl[freq<=7000],norm[freq<=7000]],metrics

def chb_study(q):
    p=q["frozen_inputs"]
    traces={}
    details={}
    for label,balanced,variable in (("balanced",True,True),("fixed",False,False),("variable",False,True)):
        traces[label],traces[label+"_fft"],details[label]=chb_time_trace(p,balanced,variable)
    compare={"balanced_half_angles_deg":np.mean(traces["balanced"][:,6:],axis=0),
             "frozen_phase_residual":details["variable"]["predicted_h1_frozen_V"],
             "fixed_peak_sideband_pct":details["fixed"]["max_in_band_pct"],
             "variable_peak_sideband_pct":details["variable"]["max_in_band_pct"],
             "thd_variable_pct":details["variable"]["thd_pct"]}
    sensitivity={"sample_held_reference":chb_time_trace(p,sampled=True)[2]}
    for dt in (.5e-6,2e-6,5e-6):
        sensitivity[f"cell_clock_skew_{dt:g}_s"]=chb_time_trace(p,carrier_delta_s=dt)[2]
    return compare,details,sensitivity,{},traces
