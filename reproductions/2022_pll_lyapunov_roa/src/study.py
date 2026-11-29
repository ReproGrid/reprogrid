"""Fault clearing, Lyapunov certification, true basin and equal-area comparison."""

from dataclasses import replace
from math import cos, pi, sin

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from model import PLL


def response(pre, fault, duration, horizon, sample, formulation="physical"):
    normal,normal_scale=pre.dimensionless()
    deep,fault_scale=fault.dimensionless()
    # A slip by one revolution suffices for the original basin test.
    def event(_,state):
        return state[0]-normal.sep-2*pi
    event.terminal=True
    event.direction=1
    kwargs=dict(rtol=3e-10,atol=1e-11,max_step=.012,dense_output=True)
    if formulation=="physical":
        apply=solve_ivp(fault.physical,(0,duration),[normal.sep,0],**kwargs)
        clear=apply.y[:,-1]
        end=solve_ivp(pre.physical,(0,horizon),clear,events=event,**kwargs)
        representation=lambda v: v/normal_scale
        time_scale=1.
    else:
        apply=solve_ivp(deep.dynamics,(0,duration*fault_scale/deep.c),[normal.sep,0],**kwargs)
        clear=apply.y[:,-1]*[1.,fault_scale/normal_scale]
        end=solve_ivp(normal.dynamics,(0,horizon*normal_scale/normal.c),clear,events=event,**kwargs)
        representation=lambda v:v
        time_scale=normal_scale/normal.c
    t=np.linspace(0,end.t[-1]/time_scale,round(end.t[-1]/time_scale/sample)+1)
    x=end.sol(time_scale*t)
    x[1]=representation(x[1])
    failed_during_fault=clear[0]>=normal.sep+2*pi
    failed=bool(len(end.t_events[0])) or bool(failed_during_fault)
    return {"stable":not failed,"slip_s":float(end.t_events[0][0]/time_scale) if len(end.t_events[0]) else None,
            "xa_at_clear":[float(clear[0]),float(representation(clear[1]))],"end_angle_rad":float(x[0,-1])},np.column_stack((t+duration,x.T))


def limits(pre,fault):
    norm,scale=pre.dimensionless()
    _,_,level=norm.region()
    f=solve_ivp(fault.physical,(0,0.6),[norm.sep,0],rtol=2e-11,atol=1e-12,dense_output=True,max_step=.002)

    def cert_residual(t):
        d,integrator=f.sol(t)
        return norm.lyapunov(d,integrator/scale)-level

    # Duration is evaluated by the independently integrated continuous state, with
    # the same first completed slip criterion for all cases.
    def stable(t):
        return response(pre,fault,t,3.0,.02)[0]["stable"]

    lo,hi=0.01,0.45
    if not stable(lo) or stable(hi):
        raise RuntimeError("Expected a clearing boundary in the given bracket")
    for _ in range(22):
        mid=(lo+hi)/2
        if stable(mid):
            lo=mid
        else:
            hi=mid
    angle_limit=brentq(lambda t:f.sol(t)[0]-norm.saddle,.012,.45)
    certify=brentq(cert_residual,0,angle_limit)
    return 1000*lo,1000*certify


def separatrix(norm,sign):
    saddle=norm.saddle if sign==1 else norm.saddle-2*pi
    jac=np.array([[-norm.gamma*cos(saddle),1.],[-cos(saddle),norm.h]])
    val,vec=np.linalg.eig(jac)
    vector=vec[:,np.argmin(val)].real
    vector*=(-sign*np.sign(vector[0]))
    state=np.array([saddle,0.])+1e-6*vector
    solve=solve_ivp(norm.dynamics,(0,-58),state,max_step=.03,rtol=2e-10,atol=1e-11)
    return solve.y.T


def calculate(config,pub):
    p=config["published_case"]
    a=config["assumptions"]
    target_x=p["grid_reactance_pu"]*p["active_current_pu"]
    pre=PLL(p["kp_normalized_per_s"],p["ki_normalized_per_s2"],target_x,2*pi*a["grid_hz"],p["prefault_grid_voltage_pu"])
    fault=replace(pre,source=p["fault_grid_voltage_pu"])
    norm,scale=pre.dimensionless()
    left,right,vcrit=norm.region()
    swing_crit=norm.c*norm.potential(norm.saddle)
    rows,traces={},{}
    dual=[]
    for ms,ref in zip(p["durations_ms"],pub["clearing_rows"],strict=True):
        dur=ms*0.001
        m,trace=response(pre,fault,dur,a["fault_clear_horizon_s"],a["sample_s"])
        alt,trace2=response(pre,fault,dur,a["fault_clear_horizon_s"],a["sample_s"],"normalized")
        dual.append(max(abs(np.asarray(m["xa_at_clear"])-alt["xa_at_clear"])))
        delta,x=m["xa_at_clear"]
        v=norm.lyapunov(delta,x)
        eq=norm.swing_energy(delta,x)
        rows[str(ms)]={**m,"V":v,"V_reference":ref["V"],"swing_energy":eq,
                       "lf_certifies":bool(left<=delta<=right and v<vcrit),
                       "equal_area_certifies":bool(eq<swing_crit),
                       "difference_from_table":v-ref["V"]}
        traces[f"post_{ms}_ms"]=trace
    traces["stable_manifold_upper"]=separatrix(norm,1)
    traces["stable_manifold_lower"]=separatrix(norm,-1)
    t=np.linspace(0,.145,301)
    pre_run=solve_ivp(fault.physical,(0,t[-1]),[norm.sep,0],t_eval=t,rtol=2e-11,atol=1e-12,max_step=.002,dense_output=True)
    traces["on_fault"]=np.column_stack((t,pre_run.y[0],pre_run.y[1]/scale))
    cct,lf_t=limits(pre,fault)
    upper=traces["stable_manifold_upper"]
    cut=np.flatnonzero(upper[:,0]<norm.sep)[0]+1
    branch=upper[:cut][::-1]
    saddle_branch=PchipInterpolator(branch[:,0],branch[:,1])
    def gap(t):
        d,i=pre_run.sol(t)
        return i/scale-saddle_branch(d)
    cct_manifold=1000*brentq(gap,.13,.14)
    sensitivity={}
    for x in a["line_x_pu"]:
        pp=replace(pre,injection_reactance=x*p["active_current_pu"])
        ff=replace(fault,injection_reactance=pp.injection_reactance)
        val,cert=limits(pp,ff)
        sensitivity[f"x={x:g}"]={"cct_ms":val,"lf_cert_ms":cert}
    for u in a["fault_levels_pu"]:
        val,cert=limits(pre,replace(fault,source=u))
        sensitivity[f"u={u:g}"]={"cct_ms":val,"lf_cert_ms":cert}
    error=0.0
    h=1e-5
    for d in np.linspace(left+.1,right-.1,41):
        for x in (-1.2,0,.75):
            f=norm.dynamics(0,(d,x))
            num=(norm.lyapunov(d+h*f[0],x+h*f[1])-norm.lyapunov(d-h*f[0],x-h*f[1]))/(2*h)
            error=max(error,abs(num-norm.derivative(d)))
    checks={
        "source_Lyapunov_level":abs(vcrit-pub["Vcrit"])<1e-4,
        "normalization_agrees_across_grid_switch":max(dual)<1e-8,
        "source_trajectory_classifications_match":all(rows[str(r["ms"])]["stable"]==r["stable"] for r in pub["clearing_rows"]),
        "source_sufficient_LF_classifications_match":all(rows[str(r["ms"])]["lf_certifies"]==r["lf_certifies"] for r in pub["clearing_rows"]),
        "equal_area_can_be_optimistic":rows["140"]["equal_area_certifies"] and not rows["140"]["stable"],
        "strict_LF_certificate_is_conservative":lf_t<cct and rows["130"]["stable"] and not rows["130"]["lf_certifies"],
        "positive_voltage_cutoff_and_dissipative_interval":left<norm.sep<right and norm.c>0,
        "analytical_proof_derivative_matches_finite_difference":error<1e-7,
        "Lyapunov_nonincreasing_inside_interval":max(norm.derivative(d) for d in np.linspace(left,right,601))<1e-10,
        "true_clearing_limit_between_last_two_source_durations":130<cct<140,
        "stable_manifold_crossover_matches_timed_replay":abs(cct-cct_manifold)<0.05,
    }
    return {"cases":rows,"nominal":{"gamma":norm.gamma,"h":norm.h,"m":norm.m,"c":norm.c,
                                   "sep":norm.sep,"saddle":norm.saddle,"dissipative_interval":[left,right],
                                   "vcrit":vcrit,"equal_area_saddle_threshold":swing_crit},
            "cct_ms":cct,"stable_manifold_cct_ms":cct_manifold,"sufficient_lf_ms":lf_t,"sensitivity":sensitivity,
            "max_normalization_error":max(dual),"lf_derivative_max_error":error,
            "checks":{k:bool(v) for k,v in checks.items()}},traces
