"""Replicate all three letter cases and compare an independent energy boundary."""
import numpy as np
from model import Circuit


def calculate(c,p):
    a,o,g=(c[k] for k in ("appendix","fig_2","assumptions"))
    cases={}
    traces={}
    power_err=0
    time_err=0
    sensitivity={}
    for k,(i,pm,s) in enumerate(zip(o["i_pu"],o["pm_pu"],o["sg_base_pu"])):
        name="ABC"[k]
        run=Circuit(a,i,pm,s)
        cct,d0,limit,mapa,uep=run.clearing()
        dd=np.linspace(0,mapa-1e-8,401)
        for fault in (False,True):
            power_err=max(power_err,float(max(abs(run.pu(x,fault)-run.nodal(x,fault)) for x in dd[::10])))
        traces.update({f"delta_{name}":dd,f"pre_{name}":run.pu(dd,False),f"fault_{name}":run.pu(dd,True)})
        cases[name]={"time_s":cct,"published_time_s":p["cct_s"][k],"power_angle_start_rad":d0,
            "boundary_rad":limit,"mapa_rad":mapa,"boundary_uep":uep}
        zero=Circuit(a,i,pm,s,0)
        time_err=max(time_err,abs(zero.undamped_equal_area()-zero.clearing()[0]))
        for fac in g["damping_scales"]:
            sensitivity[f"{name}_D_{fac}"]=Circuit(a,i,pm,s,fac).clearing()[0]
        for u in g["sag_pu"]:
            sensitivity[f"{name}_sag_{u}"]=Circuit(a,i,pm,s,1,u).clearing()[0]
    return {"checks":{"source_three_cases":len(cases)==len(p["cct_s"]),
          "direct_nodal_power_matches_analytical_power":power_err<1e-10,
          "zero_damping_equal_area_verifies_time_integration":time_err<1e-5,
          "three_case_boundary_types_match":[x["boundary_uep"] for x in cases.values()]==[True,False,False]},
        "source_cases":cases,"cct_sensitivity_s":sensitivity,"independent_undamped_time_difference_s":time_err,
        "independent_nodal_power_error":power_err},traces
