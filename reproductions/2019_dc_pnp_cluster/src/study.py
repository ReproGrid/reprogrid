"""Primary PnP and current-reference tracking under the published gains."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from model import exact_equilibrium,matrices


def timeline(c,rload,mode,test):
    f,a=c["figures_5_6"],c["assumptions"]
    load=np.array(a["constant_load_a"])
    ref=np.array([f["i_ref_a"],f["v_ref_v"]],dtype=float)
    dt=a["sample_dt_s"]
    if test==5:
        end=3.5
        schedule=[(t,edges,None) for t,edges in f["fig5_sequences"]]
    else:
        end=5.5
        schedule=[(0,[],None),(.5,[0,1,2,3],None)]+[(t,[0,1,2,3],(i,j)) for t,i,j in f["fig6_steps"]]
    tt,yy=[],[]
    residual=0
    for j,(start,edges,step) in enumerate(schedule):
        rhs,a,b,r,l,on=matrices(c,edges,rload,mode)
        if step:
            ref[0,step[0]]=step[1]
        dc=exact_equilibrium(c,rload,ref,load,b,r,on)[:len(a)]
        residual=max(residual,float(max(abs(rhs(dc,ref,load)))))
        if j==0:
            x=dc.copy()
        if mode=="rl":
            x[20:]*=on
        stop=schedule[j+1][0] if j+1<len(schedule) else end
        count=round((stop-start)/dt)
        transition=expm(a*dt)
        for k in range(count):
            tt.append(start+k*dt)
            yy.append(x.copy())
            x=dc+transition@(x-dc)
    return np.array(tt),np.array(yy),residual


def calculate(c,original):
    cfg=c["figures_5_6"]
    ref=np.array([cfg["i_ref_a"],cfg["v_ref_v"]])
    load=np.array(c["assumptions"]["constant_load_a"])
    traces={}
    cases={}
    balance=0
    for rl in c["assumptions"]["parallel_resistance_ohm"]:
        for scale in c["assumptions"]["line_inductance_scale"]:
            for edges in ([],[0,1],[0,1,2,3]):
                for mode in ("rl","qsl"):
                    rhs,a,b,r,l,on=matrices(c,edges,rl,mode,scale)
                    case_ex=exact_equilibrium(c,rl,ref,load,b,r,on)[:len(a)]
                    balance=max(balance,float(max(abs(rhs(case_ex,ref,load)))))
                    key=f"{rl}_{scale}_{len(edges)}_{mode}"
                    cases[key]=float(max(np.linalg.eigvals(a).real))
    for test in (5,6):
        for kind in ("rl","qsl"):
            tt,yy,r=timeline(c,48,kind,test)
            balance=max(balance,r)
            traces[f"t_{test}_{kind}"]=tt
            traces[f"y_{test}_{kind}"]=yy
    t=traces["t_6_rl"]
    y=traces["y_6_rl"]
    vr=np.array(cfg["v_ref_v"])
    peak=float(np.max(abs(y[t>=1.5,:4]-vr)))
    independent=0
    rhs,a,b,r,l,on=matrices(c,[0,1,2,3],48)
    steady=exact_equilibrium(c,48,ref,load,b,r,on)
    x=steady.copy()
    x[:4]+=[.03,-.02,.01,-.01]
    stop=.08
    direct=solve_ivp(lambda _,z:rhs(z,ref,load),(0,stop),x,rtol=1e-10,atol=1e-11,method="DOP853")
    independent=float(np.linalg.norm(direct.y[:,-1]-(steady+expm(a*stop)@(x-steady)),ord=np.inf))
    vals={"checks":{"ring_edges_and_gain_source":len(c["tables_1_3"]["lines"])==4 and c["tables_1_3"]["kc"][2]==original["kc3"],
         "kcl_and_integral_equilibria":balance<1e-8,
         "rl_and_qsl_stable_at_source_gains":max(cases.values())<0,
         "direct_ode_matches_matrix_exponential":independent<1e-7,
         "final_current_tracks_step_references":bool(np.max(abs(y[-1,4:8]-[2.5,3.5,1.5,5.5]))<.03)},
         "equilibrium_residual":balance,"independent_ode_abs_difference":independent,
         "figure6_current_step_peak_voltage_excursion_v":peak,
         "figure6_final_currents_a":y[-1,4:8].tolist(),"spectral_abscissa_per_s":cases}
    return vals,traces
