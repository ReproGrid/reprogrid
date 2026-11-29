import numpy as np

from studies_bridges import linear_event_trace

def series_term(p,c,tau=None):
    f=p["fs"] if tau is None else tau
    V=p["n"]*c["vin"]
    Vo=c["Vo"]
    h=Vo/(2 if c["half_bridge"] else 1)
    i0=0.
    vc0=-c["P"]/(4*p["Cr"]*f*V)
    im0=-V/(4*f*p["Lm"])
    matrices=[np.array([[0.,-1/p["Lr"],(V-h)*sgn/p["Lr"]],
                        [1/p["Cr"],0.,0.],[0.,0.,0.]]) for sgn in (1,-1)]
    w=linear_event_trace([0,.5,1],matrices,[i0,vc0],f,
        lambda x,i:[x[0],x[1],V*(-1)**i,h*(-1)**i],360)
    m=w[:,0]<.5/f
    power=f*V*(2*np.trapezoid(w[m,1],w[m,0])+2*(.5/f-w[m,0][-1])*(w[m,1][-1]+w[360,1])/2)
    return {"primary_link_ac_V":c["vin"],"rectifier_ac_V":h,"i0_A":i0,"vc0_V":vc0,"im0_A":im0,
            "approx_input_W":power,"resonant_A_pk":np.max(abs(w[:,1]))},w

def series_study(q):
    p=q["frozen_inputs"]; refs={}; traces={}; sens={}
    values={"frequency_Hz":1/(2*np.pi*np.sqrt(p["Lr"]*p["Cr"]))}
    for c in p["cases"]:
        cid=c["id"]
        refs[cid],traces[cid]=series_term(p,c)
        values[cid]=refs[cid]["approx_input_W"]
        sens[cid]=[{"Lr_scale":s,"computed_power_W":series_term({**p,"Lr":p["Lr"]*s},c)[0]["approx_input_W"]}
                   for s in (.95,1.,1.05)]
    return values,refs,sens,{},traces
