import numpy as np

from scipy.optimize import minimize_scalar

def ring_parts(p,mode):
    if mode=="HV":
        n=p["n"]
        return {"rs":p["Rth"]/n**2,"ls":p["Llk"]/n**2,
                "cb":n*n*(p["CinH"]+p["CH"])+p["CL"]+(n-1)**2*p["CHL"]/4,
                "r":p["Rh"]/n**2,"l":p["Lh"]/n**2,
                "rf":p["Rtf"]*p["Rfh"]/(n*n*(p["Rtf"]+p["Rfh"]))}
    return {"rs":p["Rth"]/p["n"]**2,"ls":p["Llk"]/p["n"]**2,
            "cb":p["CinL"],"r":p["Rl"],"l":p["Ll"],"rf":p["Rfl"]}

def tank_impedance(b,f):
    s=2j*np.pi*np.asarray(f)
    return b["rs"]+s*b["ls"]+1/(1/b["rf"]+1/(b["r"]+s*b["l"])+s*b["cb"])

def ring_study(q):
    p=q["frozen_inputs"]; params={m:ring_parts(p,m) for m in ("HV","LV")}
    bounds={"hv_peak_Hz":("HV",True,(1e6,4e6)),"hv_valley_Hz":("HV",False,(4e6,9e6)),
            "lv_peak_Hz":("LV",True,(13e6,25e6))}
    def probe(b,peak,interval):
        return minimize_scalar(lambda f:(-1 if peak else 1)*abs(tank_impedance(b,f)),
                               method="bounded",bounds=interval).x
    figures={k:probe(params[m],peak,region) for k,(m,peak,region) in bounds.items()}
    results={"ports":params}; traces={}
    freq=np.geomspace(1e4,4e7,500)
    for m,b in params.items():
        Z=tank_impedance(b,freq)
        traces[m]=np.column_stack([freq,abs(Z),np.angle(Z,deg=True)])
    for c in p["cases"]:
        z=tank_impedance(params[c["mode"]],c["f"])
        results[c["id"]]={"Z_re_im":[z.real,z.imag],"magn_ohm":abs(z)}
    sens={key:[{"C_scale":scale,"marker_Hz":probe({**params[m],"cb":params[m]["cb"]*scale},peak,region)}
               for scale in (.8,1.,1.2)] for key,(m,peak,region) in bounds.items()}
    return figures,results,sens,{},traces
