"""Source equilibria and independently verified hybrid PCC model."""

import numpy as np

from model import circuit, initial, island_steady, replay, rhs, state_data


def calculate(cfg,source):
    p,q=cfg["source"],cfg["study"]
    t={}
    work=[]
    for R,dt,ph,name in [(0,0,0,"base"),(.00025,0,0,""),(.001,0,0,""),
            (0,.02,0,""),(0,.1,0,"late"),(0,0,5,""),(0,0,10,"mismatch")]:
        trace,met=replay(p,q,R,dt,ph)
        if name:
            t[name]=trace
        work.append({"R_extra":R,"status_delay_s":dt,"phase_error_deg":ph,**met})
    network=circuit(p,0)
    v,w,zl,R,L=network
    xi=initial(p,network)
    on_eq=max(abs(rhs(p,xi,network,True,v,True)))
    wn,ev,il,res=island_steady(p,network)
    zs=R[0]+1j*(w+wn)*L[0]
    netload=zl.real+1j*(w+wn)*zl.imag/w
    independ=np.linalg.solve(np.array([[zs+netload,netload],[netload,zs+netload]]),[ev,ev])
    p_kW=1.5*ev*np.conj(independ[0])/1000
    pert=np.r_[[.05,.02],[-1,1],[392,391],[0,0],[20,30,24],[15,2,-5]]
    vp,s,cur,di=state_data(p,pert,network,True,v)
    load_res=(zl.imag/w)*(sum(di)+1j*w*sum(cur))-(vp-zl.real*sum(cur))
    checks={"original_on_grid_zero_export_equilibrium":on_eq<1e-7,
            "off_grid_phasor_formula_matches_independent_two_branch_solve":max(abs(independ-il/2))<1e-9 and res<1e-8,
            "elimination_preserves_differential_load_KVL":abs(load_res)<1e-9,
            "nominal_island_shared_active_power_matches_steady_solution":abs(work[0]["island_median_source_kw"]-p_kW.real)<2,
            "reduced_load_current_continuity_diagnostic":work[0]["current_before_after_peak_a"][0]>100 and
                work[0]["current_before_after_peak_a"][1]<1e-10,
            "flexible_switch_cases_finite":all(np.isfinite(a).all() for a in t.values())}
    return {"checks":checks,"on_equilibrium_max_derivative":on_eq,"island_frequency_hz":(w+wn)/(2*np.pi),
            "island_steady_source_s_kva":[p_kW.real,p_kW.imag],"island_steady_pcc_ll_v":abs(il*netload)*np.sqrt(1.5),
            "load_kvl_residual_v":abs(load_res),"sensitivity":work},t
