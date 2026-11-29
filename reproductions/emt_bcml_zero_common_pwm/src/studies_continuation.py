from math import acos, exp, pi, sqrt

import numpy as np

def bcml_sequence(case):
    reference = -np.array(case["v1"][1:],dtype=float) + case["sign"]*np.array([case["d3"],case["d2"]])
    base=np.floor(reference)
    sign=1 if sum(reference-base)<=1 else -1
    j,k=(base if sign==1 else base+1).astype(int)
    d3,d2=sign*(reference-[j,k])
    to_abc=lambda a,b: np.array([a+b,-a,-b])
    v1,v2,v3=to_abc(j,k),to_abc(j,k+sign),to_abc(j+sign,k)
    d1=1-d2-d3
    # Sector 1 with v_j>v_k has the clockwise five-section sequence.
    return np.array([v1,v2,v3,v2,v1]), np.array([d1/2,d2/2,d3,d2/2,d1/2])

def triangle_study(q):
    p=q["frozen_inputs"]
    h=(1/p["frequency_Hz"])/p["dt_per_carrier"]
    num=(p["n_level"]-1)//2
    vectors=[(a,b,-a-b) for a in range(-num,num+1) for b in range(-num,num+1) if abs(a+b)<=num]
    out={"zcmv_count":len(vectors)}
    leaves,sensitivity,traces={}, {}, {}
    for case in p["case_table"]:
        name=case["id"]
        vectors,dwells=bcml_sequence(case)
        out[name+"_v1"]=vectors[0].tolist()
        pole = p["v_base"]*vectors
        t=np.arange(p["dt_per_carrier"]*p["periods"]+1)*h
        tau=t*p["frequency_Hz"]%1
        ix=np.minimum(np.searchsorted(np.cumsum(dwells),tau,side="right"),len(dwells)-1)
        R,L=p["phase_R_ohm"],p["phase_L_H"]
        current=np.zeros((len(t),3))
        rho=exp(-R*h/L)
        for k in range(1,len(t)):
            v=pole[ix[k-1]]
            current[k]=rho*current[k-1]+(1-rho)*(v-v.mean())/R
        cm=pole[ix].mean(axis=1)
        traces[name]=np.column_stack((t,pole[ix],cm,current))
        leaves[name]={"states":vectors.tolist(),"dwells":dwells.tolist(),"mean_pole_V":dwells@pole}
        sensitivity[name]={str(f):4*p["v_base"]*f/3 for f in p["cell_voltage_error_cases"]}
        out["nominal_zcmv"]=max(out.get("nominal_zcmv",0.),max(abs(cm)))
    return out, leaves, sensitivity, {}, traces
