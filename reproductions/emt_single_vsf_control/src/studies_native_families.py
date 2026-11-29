import numpy as np

def flying_cap_states(p,c):
    bits=c["bits"]; names=["P","N","H","L","Pole"]
    branches=[("P","H"),("H","Pole"),("Pole","L"),("L","N")]
    connect=[("P","N",p["Vg"]),("H","L",p["Vs"])]+[
        (a,b,0.) for (a,b),on in zip(branches,bits) if on]
    coords=np.array([[int(k==a)-int(k==b) for k in names] for a,b,_ in connect]+[[0,1,0,0,0]])
    val=np.linalg.lstsq(coords,[x[2] for x in connect]+[0.],rcond=None)[0][-1]
    slope=(val-p["load_probe_V"])/p["L"]
    return val,slope

def vsf_study(q):
    p=q["frozen_inputs"]; values={}; facts={}; traces={}; sens={}
    for c in p["cases"]:
        k=c["id"]
        val,slope=flying_cap_states(p,c)
        values[k]=[val,slope*1e-6]
        facts[k]={"transfer_slope_A_per_us":slope*1e-6,"nominal_pole_V":val}
        t=np.linspace(0,p["probe_s"],301)
        traces[k]=np.column_stack([t,p["i0_A"]+t*slope,np.full(len(t),val)])
    om=2*np.pi*p["fline"]
    t=np.linspace(0.,1/p["fline"],801)
    def envelope(C):
        return np.sqrt(p["Vs"]**2+np.sin(2*om*t)*p["Pac"]/(om*C))
    V=envelope(p["C"])
    values["capacitor_envelope_V"]=[V.min(),V.max()]
    traces["energy"]=np.column_stack([t,V])
    sens["buffer_capacitance"]=[{"C_F":C,"V_min":envelope(C).min(),"V_max":envelope(C).max()}
                               for C in (72e-6,90e-6,108e-6)]
    return values,facts,sens,{},traces
