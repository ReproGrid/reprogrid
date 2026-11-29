import numpy as np

def blocking_bias_trace(p,c):
    """Exact LC series current and both capacitor voltages between switch events."""
    n,V1,L,f = (p[k] for k in ("turns","Vh_V","L_H","fsw_Hz"))
    V2=c["output_pu"]*V1/n
    bias=V2/2 if c["secondary_clamp"] else 0.
    d=c["delay_pu"]
    reflected=n*(V2-bias)
    at_zero=-(V1-reflected+4*d*reflected)/(4*f*L)
    beta=1/p["Cbp_F"]+n*n/p["Cbs_F"]
    resonant=np.sqrt(beta/L)
    q=-n*bias
    i=at_zero
    parts=[]
    for k in range(p["cycles"]):
        edges=k+np.array([0.,d,.5,.5+d,1.])
        primary=[V1,V1,-V1,-V1]
        raw=[-V2+2*bias,V2,V2,-V2+2*bias]
        for a,b,Vh, Vl in zip(edges[:-1],edges[1:],primary,raw):
            duration=(b-a)/f
            local=np.linspace(0.,duration,801)
            t=a/f+local
            forcing=Vh-n*Vl
            cs,si=np.cos(resonant*local),np.sin(resonant*local)
            branch_i=cs*i+si*(forcing-q)/(L*resonant)
            qv=forcing+(q-forcing)*cs+si*i*beta/resonant
            sec_bias=bias-n*(qv+n*bias)/(beta*p["Cbs_F"])
            vt=Vl-sec_bias
            parts.append(np.column_stack([t, np.full_like(t,Vl), sec_bias, vt, branch_i])[:-1])
            i,q=branch_i[-1],qv[-1]
    return np.vstack(parts)

def blocking_bias_study(protocol):
    p=protocol["frozen_inputs"]
    traces={c["id"]:blocking_bias_trace(p,c) for c in p["cases"]}
    ref=next(c for c in p["cases"] if c["id"]=="double_bias_shift0.025")
    v=p["Vh_V"]*ref["output_pu"]/p["turns"]
    diffs=[float(np.max(abs(traces["unit_SPS_shift"+d][:,4]-traces["double_bias_shift"+d][:,4])))
           for d in ("0.025","0.15")]
    metrics={c["id"]:{"cap_model_expected_dc_V":c["output_pu"]*p["Vh_V"]/(2*p["turns"]) if c["secondary_clamp"] else 0.,
        "pk_i_A":max(abs(traces[c["id"]][:,4]))} for c in p["cases"]}
    return {"secondary_block_bias_2pu":v/2,"matched_transformer_voltage_peak":v/2,
            "matched_link_wave_difference":max(diffs)},metrics,{}, {},traces
