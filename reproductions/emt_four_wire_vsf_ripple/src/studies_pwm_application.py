import numpy as np

def four_wire_envelope(p,phase,mode,t):
    m=p["m_phase"][phase]
    u=2*np.pi*p["f0_Hz"]*np.asarray(t)-2*np.pi*phase/3
    physical_freq=p["fsw_Hz"]
    if mode=="variable":
        δ=min(2*m*m/(1-2*m*m),1-p["floor_Hz"]/p["fsw_Hz"])
        physical_freq=physical_freq*(1-δ*np.cos(2*u))
    return p["Vdc_V"]/(2*p["L_H"]*physical_freq)*(.5-2*m*m*np.cos(u)**2)

def four_wire_study(q):
    p=q["frozen_inputs"]
    t=np.linspace(0,1/p["f0_Hz"],4001)
    traces = {mode:np.column_stack([t]+[four_wire_envelope(p,j,mode,t) for j in range(3)])
              for mode in ("fixed","variable")}
    span=np.ptp(traces["variable"][:,1:],axis=0)
    vals={"normalized_baseline_max":max(traces["fixed"][:,1])*(2*p["L_H"]*p["fsw_Hz"])/p["Vdc_V"],
          "optimal_ripple_nonlimited_range":max(span[:2])}
    return vals,{"variable_ripple_spans_A":span}, {}, {},traces
