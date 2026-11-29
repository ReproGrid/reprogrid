import numpy as np

def resonant(p,case,resistance=None):
    C=1/(1/p["C1"]+1/p["Cc"])
    r=p["R_probe"] if resistance is None else resistance
    a=r/(2*p["Lk"])
    frequency0=1/(2*np.pi*np.sqrt(p["Lk"]*C))
    wd=np.sqrt((2*np.pi*frequency0)**2-a*a)
    t=np.linspace(0,p["times_requested"]/frequency0,2401)
    i=p["Vin"]/(wd*p["Lk"])*np.exp(-a*t)*np.sin(wd*t)
    freq=wd/(2*np.pi)
    return {"Ceq":C,"f_undamped":frequency0,"f_damped":freq,
            "Dcrit_undamped":p["fs"]/(2*frequency0),"Dcrit_damped":p["fs"]/(2*freq)},np.column_stack([t,i])

def inverse_study(q):
    p=q["frozen_inputs"]; row,w=resonant(p,"explicit")
    values={"natural_frequency":(row["f_undamped"],row["f_damped"]),
            "critical_duty":(row["Dcrit_undamped"],row["Dcrit_damped"])}
    sens={"resistance":[{"R_ohm":r,"f_Hz":resonant(p,"explicit",r)[0]["f_damped"]} for r in (.001,.006,.03)],
          "leakage":[{"ratio":x,"f_Hz":resonant({**p,"Lk":p["Lk"]*x},"explicit")[0]["f_damped"]}
                     for x in (.9,1.,1.1)]}
    return values,row,sens,{},{"explicit":w}
