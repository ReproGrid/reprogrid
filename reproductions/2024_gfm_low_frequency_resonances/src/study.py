"""Reproduce original SR and SSR mode mechanisms plus virtual resistance."""
import numpy as np
from scipy.signal import StateSpace,lsim
from model import characteristic,low_frequency_roots,state


def serialize(x):
    return [[float(z.real),float(z.imag)] for z in x]


def calculate(c,p):
    t,f,a=(c[k] for k in ("table_iv","figures_7_10","assumptions"))
    cases={}
    err=0
    modes=[("direct",.05,0,0,0),("lpf",f["kp_lpf_pu"],f["lpf_hz"],0,0)]
    modes+=[(f"vr_{k}_{hp}",k,0,f["ra_pu"],hp) for k in f["kp_vr_pu"] for hp in f["vr_cutoff_hz"]]
    tt=np.linspace(0,.8,801)
    traces={"t_s":tt}
    for scr in a["scr_sweep"]:
        for xr in a["grid_x_r_ratio"]:
            for rf in a["filter_r_pu"]:
                for name,k,lp,rv,hp in modes:
                    am,bm=state(c,scr,xr,rf,k,lp,rv,hp)
                    x=np.linalg.eigvals(am)
                    z=characteristic(c,scr,xr,rf,k,lp,rv,hp)
                    err=max(err,float(max(min(abs(xx-z)) for xx in x)))
                    y=x[np.argmax(x.real)]
                    cases[f"{scr}_{xr}_{rf}_{name}"]={"poles":serialize(x),
                        "most_positive_pole_per_s":float(y.real),"freq_hz":float(abs(y.imag)/(2*np.pi))}
                    if scr==20 and xr==10 and rf==0 and name in ("direct","lpf","vr_0.03_7.5","vr_0.2_7.5"):
                        out=np.eye(len(am))[0]
                        _,y,_=lsim(StateSpace(am,bm[:,None],out[None,:],[[0]]),a["step_pu"]*np.ones(len(tt)),tt)
                        traces[name]=y
    ap=low_frequency_roots(c,20,10,0)
    ap_f=float(max(abs(ap.imag))/(2*np.pi))
    wo=float(max(abs(characteristic(c,20,10,0,.05,5,0,0,False).imag))/(2*np.pi))
    metric={"checks":{"original_scr_and_filters":f["scr"]==p["fig7_scr"] and t["lf_h"]==p["lf_h"],
        "inverter_current_equations_match_characteristic":err<1e-7,
        "reduced_eq4_matches_fig7_frequency_order":abs(ap_f-p["fig7_mode_hz"])<2,
        "low_pass_changes_synchronous_mode_damping":
           cases["20_10_0_lpf"]["most_positive_pole_per_s"]<cases["20_10_0_direct"]["most_positive_pole_per_s"]},
        "geometry_and_control_cases":cases,"closed_loop_match_error":err,
        "figure7_reduced_lpf_mode_hz":ap_f,
        "without_filter_full_electromagnetic_poles":serialize(characteristic(c,20,10,0,.05,5,0,0,False)),
        "without_filter_highest_mode_hz":wo}
    return metric,traces
