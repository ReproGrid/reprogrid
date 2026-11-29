from math import gcd

from functools import reduce

import numpy as np

def stage_schedule(p,c,ratio=None):
    n=c["n"]; levels=c["levels"]; a=p["a"] if ratio is None else ratio
    horiz=a/(2*a+2)
    ramp=(.5-horiz)/(len(levels)-2)
    weights=np.r_[horiz,np.full(len(levels)-2,ramp),horiz,np.full(len(levels)-2,ramp)]
    edge=np.r_[0.,np.cumsum(weights)]
    edge[-1]=1.
    ordered=np.array(levels+levels[-2:0:-1])
    upper=(np.arange(n)[None,:]>=n-ordered[:,None]).astype(int)
    lower=(np.arange(n)[None,:]>=n-(n+levels[-1]-ordered[:,None])).astype(int)
    return edge,upper,lower

def rotating_duties(p,c,ratio=None):
    edges,upper,lower=stage_schedule(p,c,ratio)
    d=np.diff(edges)@upper
    n=c["n"]; fs=p["f"]
    mat=np.stack([np.roll(d,k) for k in range(n)])
    wave=np.stack([np.roll(upper,k,axis=1) for k in range(n)]).reshape(-1,n)
    toggles=abs(wave-np.roll(wave,1,axis=0)).sum(axis=0)
    t=((edges[:-1][None,:]+np.arange(n)[:,None])/fs).ravel()
    result=np.column_stack([t,wave])
    return {"duties":mat,"edges_pu":edges,"upper":upper,"lower":lower,
            "rank":int(np.linalg.matrix_rank(mat,tol=1e-9)),"per_cell_switch_rate_Hz":np.mean(toggles)/(2*n)*fs},result

def circulant_study(q):
    p=q["frozen_inputs"]; ref={}; values={}; traces={}; sens={}; rates=[]
    for c in p["cases"]:
        name=c["id"]; row,traces[name]=rotating_duties(p,c);ref[name]=row
        values[name]=row["rank"]
        if c["n"]==6:
            rates.append(row["per_cell_switch_rate_Hz"])
        d=reduce(gcd,c["levels"])
        row["rank_from_common_factor"]=c["n"]-(d-1)
        row["cluster_modulo_groups"]=d
        sens[name]=[{"a":a,"rank":rotating_duties(p,c,a)[0]["rank"]}
                    for a in (1.22,2,4,8,16)]
    values["native_sw_rates"]=rates
    return values,ref,sens,{},traces
