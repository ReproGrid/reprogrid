import numpy as np

from studies_bridges import linear_event_trace

def three_dc(p,c):
    d=c["uc"]/c["hi"]; d2=p["Vbat"]/c["uc"]
    fs=1/p["Ts"]
    edges=np.unique([0.,d,d2,1.])
    starts=(edges[:-1]+edges[1:])/2
    stage1=(starts<d)*c["hi"]
    stage2=(starts<d2).astype(float)
    mats=[np.array([[0,0,-1/p["L1"],v/p["L1"]],[0,0,s/p["L2"],-p["Vbat"]/p["L2"]],
                    [1/p["Cuc"],-s/p["Cuc"],0,0],[0,0,0,0]]) for v,s in zip(stage1,stage2)]
    delta1=(c["hi"]-c["uc"])*d*p["Ts"]/p["L1"]
    delta2=(c["uc"]-p["Vbat"])*d2*p["Ts"]/p["L2"]
    initial=[p["I1"]-delta1/2,p["I2"]-delta2/2,c["uc"]]
    t=linear_event_trace(edges,mats,initial,fs,lambda x,j:[*x,stage1[j],stage2[j]*x[2]])
    return {"d1":d,"d2":d2,"initial":initial,"ripple":np.ptp(t[:,1:3],axis=0),
            "target_ripple":[delta1,delta2]},t

def three_study(q):
    p=q["frozen_inputs"]; values={}; refs={}; traces={}
    for c in p["cases"]:
        name=c["id"]
        refs[name],traces[name]=three_dc(p,c)
        values[name]=[c["hi"],0]
        values[name+"_ripple"]=(refs[name]["target_ripple"],refs[name]["ripple"])
    sens={c["id"]:[{"L1_scale":s,"ripple_A":three_dc({**p,"L1":p["L1"]*s},c)[0]["ripple"]}
                    for s in (.8,1.,1.2)] for c in p["cases"]}
    return values,refs,sens,{},traces
