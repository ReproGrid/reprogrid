import numpy as np

from scipy.integrate import solve_ivp

def qz_state(p,c,current_scale=1.):
    Vin=p["Vin"]; d=p["D"]; R=p["Vrms"]**2/p["Pload"]; L=p["L_q"]; vf=p["forward_V_assumed"]
    Vdc=Vin/(1-2*d)
    V1=d*Vdc/2; V2=(1-d)*Vdc/2
    io=Vdc/2/R
    il0=p["Pload"]/Vin*current_scale
    drive=np.array([int(c["pair"][0]==1),int(c["pair"][1]==-1)])
    def rhs(t,x):
        ii,iu,il,vu,vm,vn,vl,ix,vc,iy=x
        drawn=drive*ix
        d_inductor=np.array([(Vin-vm-vn-2*vf)/(2*L),(-vu-vf)/L,(-vl-vf)/L])
        d_caps=np.array([(iu-drawn[0])/p["C1"],(ii-drawn[0])/p["C2"],
                         (ii-drawn[1])/p["C2"],(il-drawn[1])/p["C1"]])
        vout=drive@[vu+vm+vf,vl+vn+vf]
        d_filter=np.array([(vout-vc)/p["Linv"],(ix-iy)/p["Cfilter"],(vc-R*iy)/p["Lg"]])
        return np.r_[d_inductor,d_caps,d_filter]
    initial=[il0,il0,il0,V1,V2,V2,V1,io,Vdc/2,io]
    t=np.linspace(0,1/p["fs"],401)
    iv=solve_ivp(rhs,(0,t[-1]),initial,t_eval=t,rtol=1e-10,atol=1e-12)
    previous,current=iv.y[:,20],iv.y[:,40]
    derived=p["C2"]*(current[4:6]-previous[4:6])/(t[40]-t[20])
    paper=iv.y[0,30]-drive*iv.y[7,30]
    return ({"source_currents_A":paper,"computed_currents_A":derived,"initial":initial,"Vdc":Vdc},
            np.column_stack([t,iv.y.T]))

def qz_study(q):
    p=q["frozen_inputs"]; facts={}; traces={}; sens={}; values={}
    for c in p["cases"]:
        name=c["id"]; facts[name],traces[name]=qz_state(p,c)
        row=facts[name];values[name]=(row["source_currents_A"],row["computed_currents_A"])
        sens[name]=[{"input_I_scale":x,"caps_current_A":qz_state(p,c,x)[0]["computed_currents_A"]} for x in (.8,1.,1.2)]
    balance=np.mean([v["computed_currents_A"] for v in facts.values()],axis=0)
    values["balanced_vector_average"]=balance[0]-balance[1]
    return values,facts,sens,{},traces
