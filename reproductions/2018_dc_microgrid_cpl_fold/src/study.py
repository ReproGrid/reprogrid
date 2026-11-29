"""DC source/load equilibrium fold, gain ranges, and the original load step."""

import numpy as np
from scipy.optimize import brentq

from model import (LoadFlowLimit,admittance,fold,high_solution,independent_steady,partition,
                   polynomial_poles,schur,small_signal)


def dynamic(cfg,y,n,k,c,ref,p1,p2,b,dt):
    time=cfg["published_cases_5_to_7"]["case_6_and_7_power_step_s"]
    end=cfg["assumptions"]["cpl_step_time_end_s"]
    us0=high_solution(schur(y,n,k),ref*schur(y,n,k).sum(axis=1),p1)
    v=independent_steady(y,n,k,p1,ref,us0)
    x=np.r_[(ref-v[:n])/k,v[:n]]
    ss,sl,ll=partition(y,n)

    def rhs(z,p):
        i,u=z[:n],z[n:]
        load=high_solution(ll,-sl.T@u,p)
        return np.r_[(ref-k*i-u)/(b*k),(i-ss@u-sl@load)/c],load

    times=np.linspace(0,end,round(end/dt)+1)
    rows=[]
    collapse=None
    for i,t in enumerate(times):
        p=p1 if t<time-dt/2 else p2
        try:
            k1,load=rhs(x,p)
            rows.append([t,*load])
            if i==len(times)-1:
                break
            k2=rhs(x+dt*k1/2,p)[0]
            k3=rhs(x+dt*k2/2,p)[0]
            k4=rhs(x+dt*k3,p)[0]
            x+=dt*(k1+2*k2+2*k3+k4)/6
        except LoadFlowLimit:
            collapse=float(t)
            break
    return np.asarray(rows),collapse


def calculate(cfg,original):
    t=cfg["table_i"]
    d=cfg["table_ii"]
    a=cfg["assumptions"]
    s=cfg["published_cases_5_to_7"]
    y=admittance(cfg)
    n=t["sources"]
    k=t["virtual_r_ohm"]
    c=np.array(t["converter_c_f"])
    red=schur(y,n,k)
    low=np.array(d["powers_low_w"])
    high=np.array(d["powers_high_w"])
    folds={}
    cases={}
    max_eq=0.0
    max_shift=0.0
    for name,p,guess,refs in (("low",low,89.63,d["case_ref_volt"][:2]),("high",high,135.5,d["case_ref_volt"][2:])):
        u,f,res=fold(red,p,guess)
        spectrum,vectors=np.linalg.eigh(red-np.diag(p/u**2))
        null_vector=vectors[:,0]*np.sign(np.sum(vectors[:,0]))
        folds[name]={"minimum_reference_v":f,"fold_weakest_voltage_v":float(np.min(u)),"constraint_residual":res,
                     "smallest_eigenvalue_at_fold":float(spectrum[0]),
                     "null_vector_min":float(np.min(null_vector)),
                     "null_vector_voltage_coefficient":float(null_vector@red.sum(axis=1))}
        for ref in refs:
            try:
                us=high_solution(red,ref*red.sum(axis=1),p)
            except LoadFlowLimit:
                cases[str(ref)]={"high_branch":False}
                continue
            full=independent_steady(y,n,k,p,ref,us)
            max_eq=max(max_eq,float(np.max(abs(full[n:]-us))))
            cases[str(ref)]={"high_branch":True,"load_voltages_v":list(us)}
            a0=np.array(original["table_ii_comparison_v"][str(ref)])
            max_shift=max(max_shift,float(np.max(abs(a0-us))))
    stability={}
    traces={}
    for case,p,ref in (("5",low,s["case_5_ref_v"]),("6",low,d["case_ref_volt"][0])):
        v=high_solution(red,ref*red.sum(axis=1),p)
        def values(b):
            return small_signal(y,n,k,c,b,v,p)
        bounds=values(0.001)[1]
        e=float(np.min(np.linalg.eigvalsh(bounds)))
        b0=min(-np.min(c)/e,-1/(k*e))
        bcrit=brentq(lambda b:np.max(np.linalg.eigvals(values(b)[0]).real),b0/3,b0*10)
        j,_,cm,damped,physical,printed=values(s[f"case_{case}_b"])
        roots=np.linalg.eigvals(j)
        expected=polynomial_poles(cm,damped,physical)
        literal=polynomial_poles(cm,damped,printed)
        stability[case]={"certificate_b0":float(b0),"numerical_hopf_b":float(bcrit),
                         "j_vs_quadratic_max_per_s":float(max(np.min(abs(expected-z)) for z in roots)),
                         "j_vs_literal_equation_42_max_per_s":float(max(np.min(abs(literal-z)) for z in roots)),
                         "largest_real_per_s":float(np.max(roots.real))}
        bgrid=np.linspace(b0/3,bcrit*1.5,85)
        traces[f"b_case_{case}"]=bgrid
        traces[f"eigmax_case_{case}"]=np.array([np.max(np.linalg.eigvals(values(b)[0]).real) for b in bgrid])
    sensitivity={}
    for value in a["r_multiplier_sensitivity"]:
        network=schur(y/value,n,k)
        sensitivity[str(value)]={name:fold(network,p,guess)[1] for name,p,guess in [("low",low,89.6),("high",high,135.5)]}
    dt=a["fixed_dt_s"]
    p1=np.array(s["case_6_and_7_before_w"])
    transient={}
    for case,ref,b in (("6",d["case_ref_volt"][0],s["case_6_b"]),("7",d["case_ref_volt"][1],s["case_7_b"])):
        rows,stop=dynamic(cfg,y,n,k,c,ref,p1,low,b,dt)
        fine,fine_stop=dynamic(cfg,y,n,k,c,ref,p1,low,b,dt/a["multistep_refine"])
        traces[f"step_case_{case}"]=rows
        transient[case]={"first_lost_load_flow_s":stop,"refined_loss_time_s":fine_stop,
                         "terminal_min_load_v":float(np.min(fine[-1,1:]))}
    result={"checks":{
        "nodal_laplacian_row_sums":bool(np.max(abs(y.sum(axis=1)))<1e-14),
        "published_rounded_schur_complement":bool(np.max(abs(red-np.array(original["published_y1_rounded"])))<5e-4),
        "four_original_existence_classes":[r["high_branch"] for r in cases.values()]==[True,False,True,False],
        "fold_is_positive_convex_infeasibility_certificate":all(v["null_vector_min"]>0 and
                        abs(v["smallest_eigenvalue_at_fold"])<1e-8 and v["null_vector_voltage_coefficient"]>0
                        for v in folds.values()),
        "two_full_network_equilibria_vs_reduced":max_eq<1e-6,
        "reference_voltages_vs_printed_points":max_shift<0.06,
        "two_independent_characteristic_methods":all(v["j_vs_quadratic_max_per_s"]<1e-8 for v in stability.values()),
        "b_bounds_and_actual_root_boundary":all(0<v["certificate_b0"]<v["numerical_hopf_b"] for v in stability.values()),
        "original_post_step_classes":transient["6"]["first_lost_load_flow_s"] is None and
            transient["7"]["first_lost_load_flow_s"] is not None,
        "refinement_repeats_loss_time":abs(transient["7"]["first_lost_load_flow_s"]-
                                          transient["7"]["refined_loss_time_s"])<0.0003,
        },
        "folds":folds,"cases":cases,"transients":transient,"exact_vs_published_max_v":max_shift,
        "stability":stability,"line_resistance_fold_sensitivity":sensitivity}
    return result,traces
