"""Test switching existence from the source equations, without matching plot cycles."""
import numpy as np
from scipy.linalg import expm
from model import affine_eq,model,simulate


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    traces={}
    summary={}
    for key,kp,vg,sign,band,L,start,fixed in [
        ("literal",p["kp"],p["vg"],1,.0,1,None,None),
        ("signed",p["kp"],p["vg"],-1,.0,1,None,None),
        ("hysteretic",p["kp"],p["vg"],-1,.01,1,None,None),
        ("start_normal",p["kp"],p["vg"],-1,.01,1,0,None),
        ("blocked",p["kp"],p["vg"],-1,0,1,None,0),
        ("forced_LVRT",.15,p["vg"],-1,0,1,None,1),
        ("higher_kp",.15,p["vg"],-1,.01,1,None,None)]:
        x0=[.8,0.] if key in {"forced_LVRT","blocked"} else [p["id"],0.]
        y,s,status=simulate(p,q,x0,kp,vg,sign,band,L,start,fixed)
        traces[key]=y
        summary[key]=dict(switches=len(s),event_time_s=s,status=status,voltage_min=min(y[:,3]),
          voltage_max=max(y[:,3]),end_voltage=y[-1,3],peak_current=max(y[:,7]),
          last_two_cycle_period_s=s[-1]-s[-3] if len(s)>=3 else None)
    dynamics={}
    err=[]
    for sign in [-1,1]:
        for kp in [.10,.15]:
            systems,drop,M,K,E,C,u=model(p,kp,p["vg"],sign)
            vals=[]
            for n,(A,b) in enumerate(systems):
                x,eig=affine_eq((A,b))
                vals.append(dict(i=x.tolist(),V=p["vg"]+drop@x,
                                 real=eig.real.tolist(),imag=eig.imag.tolist()))
                next_x=np.array([.92,-.08])
                alpha=A@next_x+b
                r=np.array([p["id"],0]) if n==0 else u+C@next_x
                derivative=np.zeros(2) if n==0 else C@alpha
                err.append(max(abs(M@alpha-K@(r-next_x)-kp*derivative)))
            dynamics[f"{sign}/{kp}"]=vals
    sensitivity=[]
    for band in q["band"]:
        for vgrid in q["v_g"]:
            for L in q["L_multiplier"]:
                y,s,status=simulate(p,q,[p["id"],0.],p["kp"],vgrid,-1,band,L)
                sensitivity.append(dict(hysteresis_pu=band,Vgrid=vgrid,L_factor=L,switches=len(s),status=status,
                           min_V=min(y[:,3]),max_V=max(y[:,3]),end_V=y[-1,3],peak_current=max(y[:,7])))
    X,eig=affine_eq(model(p,p["kp"],p["vg"],-1)[0][0])
    y=traces["blocked"]
    t=y[133,0]
    eq=dynamics["-1/0.1"]
    rx=dynamics["1/0.1"]
    predicted=X+expm(t*model(p,p["kp"],p["vg"],-1)[0][0][0])@(y[0,1:3]-X)
    check={
      "source_current_loop_equations_check_against_matrix":max(err)<1e-14,
      "normal_fixed_mode_time_domain_and_matrix_exponential":max(abs(predicted-y[133,1:3]))<1e-10,
      "signed_subsystem_fixed_points_recover_fig2_readback":abs(eq[1]["i"][1]+.11)<.01 and abs(eq[1]["V"]-.84)<.01,
      "normal_subsystem_fixed_point_below_source_threshold":eq[0]["V"]<p["v_threshold"],
      "positive_paper_q_sign_makes_var_absorption":rx[1]["i"][1]>0 and rx[1]["V"]<rx[0]["V"],
      "equilibrium_independent_of_inner_proportional_gain":np.allclose(eq[1]["i"],dynamics["-1/0.15"][1]["i"]),
      "stable_or_unstable_subsystems_are_determined_by_eigenvalues":eq[0]["real"][0]<0 and eq[1]["real"][0]<0,
    }
    return dict(doi=cfg["doi"],checks=check,equilibria=dynamics,trajectories=summary,sensitivity=sensitivity),traces
