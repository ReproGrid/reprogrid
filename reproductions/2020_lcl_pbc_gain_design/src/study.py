import numpy as np
from scipy.optimize import brentq
from scipy.signal import step

from model import expanded_eq12,sampled,source_loops


def calculate(cfg,source):
    p,c=cfg["table_I"],cfg["cases"]
    t=np.linspace(0,.06,5001)
    loops=source_loops(p)
    traces=[step((n.coef[::-1],d.coef[::-1]),T=t)[1] for n,d in loops]
    timings=[]
    for y in traces:
        timings.append([float(t[np.flatnonzero(np.abs(y-1)>tol)[-1]+1]*1000)
                        for tol in cfg["assumptions"]["step_band"]])
    cfg_l=(p["l1_h"],p["lt_h"],p["c_f"])
    coeffs=expanded_eq12(p,*cfg_l,p["damping_gain"][0])
    difference=float(max(np.max(abs(v-u.coef)) for v,u in zip(coeffs,loops[-1])))
    right=lambda r1:max(source_loops(p,r1=r1)[-1][1].roots().real)
    critical=float(brentq(right,6,26))
    r1grid=np.linspace(1,17,180)
    sweep=[]
    roots=[]
    for n,key in enumerate(["l1_h_range","lt_h_range","c_f_range"]):
        for v in np.linspace(*c[key],71):
            physical=list(cfg_l)
            physical[n]=v
            a=source_loops(p,*physical)[-1][1].roots()
            b=sampled(p,*physical,1)
            nod=sampled(p,*physical,0)
            roots.extend(b)
            sweep.append([n,v,max(abs(np.exp(a/p["f_sw_hz"]))),max(abs(b)),max(abs(nod))])
    d=np.asarray(sweep)
    backward_radius=[float(max(abs(sampled(p,p["l1_h"],v,p["c_f"],1,backward_difference=True)))) for v in np.linspace(*c["lt_h_range"],71)]
    count_unstable=sum(d[:,3]>=1)
    l1,lt=c["combined_l1_lt_h"]
    nominal_res=float(np.sqrt((cfg_l[0]+cfg_l[1])/np.prod(cfg_l))/(2*np.pi))
    adverse_res=float(np.sqrt((l1+lt)/(l1*lt*p["c_f"]))/(2*np.pi))
    a=np.linspace(0,2*np.pi,361)
    src=source["source_readback"]
    result = {"pole_resonance_hz":nominal_res,"source_resonance_hz":src["nominal_res_hz"],
              "near_fs_div6_resonance_hz":adverse_res,"r1_continuous_stability_boundary":critical,
              "settling_time_2_and_5_pct_ms":timings,"step_overshoot_pct":[float(100*(max(x)-1)) for x in traces],
              "max_delay_approx_pole_radius":float(d[:,2].max()),"max_exact_sampled_pole_radius":float(d[:,3].max()),
              "grid_L_backward_diff_one_sample_worst_radius":max(backward_radius),
              "one_sample_unstable_sweep_count":int(count_unstable),"exact_no_extra_delay_worst_radius":float(d[:,4].max()),
              "expanded_vs_block_coefficient_error":difference,
              "combined_grid_case_radii_exact":[float(max(abs(sampled(p,l1,lt,p["c_f"],lag)))) for lag in [0,1]],
              "checks":{"block_polynomial_vs_compact_eq12":difference<1e-12,
                        "nominal_resonance":abs(nominal_res-src["nominal_res_hz"])<4,
                        "gain_boundary":abs(critical-src["r1_upper_reported"])<.35,
                        "source_step_time_bands":all(x[1]<=y<=x[0]*1.1 for x,y in zip(timings,[src["gc3_settle_ms"],src["gc2_settle_ms"]])),
                        "finite_physical_sample_map":bool(np.isfinite(roots).all())}}
    ro=np.asarray(roots)
    return result,{"step":np.c_[t,*traces],"r1":np.c_[r1grid,[right(q) for q in r1grid]],"unit":np.c_[np.cos(a),np.sin(a)],
                   "sampled":np.c_[ro.real,ro.imag],"lt":np.c_[d[d[:,0]==1,1:],backward_radius]}
