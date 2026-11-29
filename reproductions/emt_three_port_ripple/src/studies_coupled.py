import numpy as np

from studies_bridges import linear_event_trace

def auxiliary_branch(p,c,ratio=None,cap=None):
    n = c["n_t"] if ratio is None else ratio
    C = c["Cf"] if cap is None else cap
    t_on=c["D"]/p["fs"]
    Lk,Lm,V=p["Lk"],p["Lm"],p["Vi"]
    i0=c["i_port0"]
    mag=c["i_mag_mean"]-.5*V*t_on/Lm
    initial=[i0,mag,V]
    state=np.array([[0,0,-1/(n*Lk),V/Lk],
                    [0,0,1/(n*Lm),0],
                    [1/(n*C),-1/(n*C),0,0],
                    [0,0,0,0]])
    w=linear_event_trace([0.,1.],[state],initial,1/t_on,lambda x,j:x,480)
    return {"initial":initial,"port_pp_A":np.ptp(w[:,1]),"end_change_A":w[-1,1]-i0,
            "initial_ideal_current_slope_A_s":V*(1-1/n)/Lk},w

def three_port_study(q):
    p=q["frozen_inputs"]
    ref={}; values={}; traces={}; sens={}
    cases=p["cases"][:2]
    first, second = cases
    v_h1=p["Vi"]*(1+first["n_s"]*first["D"])/(1-first["D"])
    v_c2=p["Vi"]*(1+second["n_s"]*second["D"])/(1-second["D"])
    v_h2=v_c2+second["n_s"]*p["Vi"]
    values["gain_values_V"]=[v_h1,v_h2]
    ref["second_stage_intermediate_V_C2"]=v_c2
    values["switch_stress_V"]=[p["Vi"]/(1-c["D"]) for c in cases]
    for c in p["cases"]:
        k=c["id"]; ref[k],traces[k]=auxiliary_branch(p,c)
        if c["n_t"]==1:
            values[k]=ref[k]["port_pp_A"]
            sens[k]={"turns":[{"n_t":n,"ripple_A":auxiliary_branch(p,c,n)[0]["port_pp_A"]} for n in (.98,1.,1.02)],
                     "finite_Cf":[{"relative_C":x,"ripple_A":auxiliary_branch(p,c,cap=x*c["Cf"])[0]["port_pp_A"]}
                                  for x in (.8,1.,1.2)]}
    return values,ref,sens,{},traces
