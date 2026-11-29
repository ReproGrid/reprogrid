"""Recompute the PSC and its PLL-GFM counterpart in the 50 → 49 Hz test."""

import numpy as np

from model import run, stationary_equivalence


def calculate(c,orig):
    p,k,e=c["table_II"],c["controller"],c["grid_case"]
    options=c["assumptions"]
    rr=options["grid_R_pu"]
    rec=[]
    results={}
    traces={}
    for x in options["Xg_pu_sensitivity"]:
        a,ae=run(p,k,e,"psc",x,rr)
        b,be=run(p,k,e,"pll",x,rr)
        er=float(np.sqrt(np.mean((a[:,1]-b[:,1])**2)))
        rec.append([x,er])
        results[str(x)]={"power_rms_disagreement_pu":er,"psc_power_peak":float(a[:,1].max()),
                         "pll_power_peak":float(b[:,1].max()),"maximum_freq_disagreement_hz":float(max(abs(a[:,3]-b[:,3]))),
                         "maximum_controller_current_pu":max(float(a[:,5].max()),float(b[:,5].max())),
                         "equilibrium_residual":max(ae,be)}
        if x==1/e["SCR"]:
            traces["psc"]=a
            traces["pll"]=b
    eq,gain=stationary_equivalence(k,p["I_limit_pu"])
    rp=orig["source_readback"]
    checks={"original_ramp":rp["f_source_hz"]==[e["initial_hz"],e["final_hz"]] and rp["ramp_hz_per_s"]==e["ramp_hz_s"],
            "original_table_pwm_limit":p["I_limit_pu"]==1.5,
            "quasistatic_gain_identity":eq<1e-12 and gain>0,
            "prescribed_pre_ramp_operating_point":max(x["equilibrium_residual"] for x in results.values())<1e-8,
            "finite_weak_grid_trajectories":np.isfinite(traces["pll"]).all() and np.isfinite(traces["psc"]).all(),
            "saturation_respected":max(x["maximum_controller_current_pu"] for x in results.values())<=1.5+1e-12}
    traces["grid_sweep"]=np.array(rec)
    return {"checks":{key:bool(v) for key,v in checks.items()},"grid_cases":results,"quasistatic_residual":eq,
            "minimum_positive_gain_coefficient":gain},traces
