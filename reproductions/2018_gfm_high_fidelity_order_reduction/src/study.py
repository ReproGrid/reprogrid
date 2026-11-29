import numpy as np
from scipy.sparse.linalg import expm_multiply

from model import boundary,branch,exact_characteristic,matrices


def calculate(cfg, source):
    p,c,d = cfg["table_I"],cfg["cases"],cfg["assumptions"]
    length = d["three_model_comparison_km"]
    baserating = p["base_three_phase_va"]/1000
    kmax = c["sweep_kp_max"]
    q = np.linspace(.0001,c["sweep_kq_max"],91)
    def curve(l,r,model):
        return [boundary(p,l,kq,r,model,kmax) for kq in q]
    three = np.column_stack([q,*[curve(length,baserating,kind) for kind in range(3)]])
    distance = np.column_stack([q,*[curve(l,baserating,0) for l in c["distances_km"]]])
    ratings = np.column_stack([q,*[curve(d["comparison_rating_case_line_km"],r,0) for r in c["ratings_kva"]]])
    target_q=c["check_kq"][0]
    lim = [boundary(p,length,target_q,baserating,kind,kmax) for kind in range(3)]
    if np.isnan(lim[2]):
        gain_test = 1.16*lim[0]
    else:
        gain_test = (2*lim[0]+lim[2])/3
    mats = matrices(p,length,gain_test,target_q,baserating)
    roots = np.linalg.eigvals(mats[0])
    dominant = roots[np.argmax(roots.real)]
    char_error = abs(exact_characteristic(p,length,gain_test,target_q,baserating,dominant))
    ranks = [float(max(np.linalg.eigvals(m).real)) for m in mats]
    t = np.linspace(0,.45,401)
    runs = [expm_multiply(m,np.r_[1e-4,0.,0.,np.zeros(m.shape[0]-3)],start=t[0],stop=t[-1],num=len(t))
            for m in mats]
    r,l,x,w = branch(p,length)
    g,b = (1/complex(r,x)).real,x/(r*r+x*x)
    tau=1/p["filter_rad_s"]
    threshold_printed=(1+target_q*b)**2/(w*target_q*tau*g)
    threshold_correct=threshold_printed/g
    coefficient = lambda k:1/(k*w)-target_q*tau*g*g/(1+target_q*b)**2
    base_sweep = [[m,boundary(p,length,target_q,baserating,0,kmax,m)] for m in d["impedance_base_coefficients"]]
    r1,l1,_,_ = branch(p,1.)
    val = lambda v: float(v) if np.isfinite(v) else None
    ms = 1e3*l1/r1
    err_hf = abs(lim[1]-lim[0])/lim[0]
    data = {"comparison_line_km":length,"selected_kq":target_q,"kp_boundaries":[val(x) for x in lim],
            "high_fidelity_relative_boundary_error":float(err_hf),
            "length_case_kp_boundaries":[[ll,val(boundary(p,ll,target_q,baserating,0,kmax))] for ll in c["distances_km"]],
            "rating_case_kp_boundaries":[[rr,val(boundary(p,d["comparison_rating_case_line_km"],target_q,rr,0,kmax))] for rr in c["ratings_kva"]],
            "three_model_test_kp":float(gain_test),"three_model_rightmost_test_s_inverse":ranks,
            "physical_dq_schur_residual":float(char_error),"td_unreported_base_scaling_sensitivity":base_sweep,
            "empirical_line_time_1km_ms":ms,"eq17_printed_kp":threshold_printed,"eq16_zero_damping_kp":threshold_correct,
            "eq16_damping_when_eq17_equality":coefficient(threshold_printed),
            "checks":{"physical_complex_schur_agreement":bool(char_error<1e-8),
                       "neglected_network_dynamics_change_stability":bool(ranks[0]>0>ranks[2]),
                       "high_fidelity_improves_bound":bool(err_hf<.3 and (np.isnan(lim[2]) or abs(lim[2]-lim[0])>abs(lim[1]-lim[0]))),
                       "published_1km_time_scale":abs(ms-source["source_readback"]["electromagnetic_time_at_1km_ms_approx"])<.1,
                       "algebraic_threshold_independent":bool(abs(coefficient(threshold_correct))<1e-12 and abs(coefficient(threshold_printed))>.1)}}
    return data,{"three":three,"distance":distance,"ratings":ratings,"time":np.c_[t,*[run[:,1] for run in runs]]}
