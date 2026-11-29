"""Recompute gain-dependent poles and the source low/high-speed load tests."""

import numpy as np
from scipy.optimize import linear_sum_assignment

from model import reduced, replay, torque_constant


def calculate(cfg, source):
    p,q=cfg["pub"],cfg["study"]
    traces, scans, independent, locus={},[],[],[]
    for rpm in [*q["rpm"],p["rated_rpm"]/2]:
        speed=rpm*2*np.pi*p["p"]/60
        for load in (0,p["rated_torque"]):
            for gain in [p["CCL_P"],*np.geomspace(.0001,500,140)]:
                roots,states=reduced(p,q["friction"],speed,load,gain)
                pair=abs(roots[:,None]-states)
                i,j=linear_sum_assignment(pair)
                independent.append(max(pair[i,j]))
                locus.extend(roots)
    z=np.array(locus)
    traces["locus"]=np.column_stack([z.real,z.imag])
    for rpm in q["rpm"]:
        for bm,V,bias,use,label in [
            (q["friction"],q["vdc"],0,True,"low" if rpm==450 else "high"),
            (q["friction"],q["vdc"],0,False,"cold"),
            *[(x,q["vdc"],0,True,"") for x in q["friction_scan"] if x!=q["friction"]],
            *[(q["friction"],x,0,True,"lowdc" if rpm==4500 and x==400 else "") for x in q["vdc_scan"] if x!=q["vdc"]],
            *[(q["friction"],q["vdc"],x,True,"") for x in q["angle_bias_deg"] if x]]:
            t,m=replay(p,q,rpm,bm,V,np.deg2rad(bias),use)
            if label and (label!="cold" or rpm==450):
                traces[label]=t
            scans.append({"rpm":rpm,"B":bm,"Vdc":V,"angle_bias_deg":bias,"CCL":use,**m})
    main=[s for s in scans if s["B"]==q["friction"] and s["Vdc"]==q["vdc"] and s["angle_bias_deg"]==0 and s["CCL"]]
    kt=torque_constant(p)
    limits=[((p["rated_torque"]+q["friction"]*v*np.pi/30)/kt) for v in q["rpm"]]
    checks={"eq26_polynomial_and_state_space_poles":max(independent)<1e-8,
            "rated_torque_current_is_within_nameplate_in_nominal_case":all(a<p["rated_rms_A"]*np.sqrt(2) for a in limits),
            "original_rated_load_restores_low_and_high_speed":all(abs(s["loaded_rpm_median"]-s["rpm"])<3 for s in main),
            "ccl_retains_near_zero_d_current":all(abs(s["loaded_d_median_a"])<.3 for s in main),
            "steady_torque_reconstructed_from_rated_parameters":max(abs(s["loaded_q_median_a"]-i) for s,i in zip(main,limits))<.15,
            "finite_replay_and_limit_sensitivity":all(np.isfinite(r["peak_rpm_error"]) for r in scans)}
    return {"checks":checks,"eq26_pole_match":max(independent),"torque_constant_nm_a":kt,
            "nominal":main,"cases":scans,"required_loaded_q_a":limits},traces
