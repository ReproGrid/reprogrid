"""Recompute the original pole placement and the consecutive-sharing case."""

import numpy as np
from scipy.optimize import linear_sum_assignment

from model import build, polynomial, replay


def calculate(cfg, source):
    p,q=cfg["source"],cfg["study"]
    w=2*np.pi*p["f_hz"]
    r,l=p["grid_r"],p["grid_l"]
    kv=complex(*p["kv"])
    alt=complex(*p["k_alt"])
    n=p["inverters"]
    bias=np.array(q["monitor_bias_peak_v"])
    one=np.array([p["first_on_s"]])
    sequence=p["first_on_s"]+p["interval_s"]*np.arange(n)
    traces={
        "single":replay(p,q,one,kv,0,bias*0),
        "alternate":replay(p,q,one,alt,0,bias*0),
        "shared":replay(p,q,sequence,kv,p["kc"],bias*0),
        "open":replay(p,q,sequence,kv,0,bias),
        "biased":replay(p,q,sequence,kv,p["kc"],bias)}
    A,_,_,_=build(p,1,kv,0,r,l,"design",0,[0])
    matrix=np.linalg.eigvals(A)-1j*w
    exact=np.roots(polynomial(p,kv,r,l))
    residual=abs(matrix[:,None]-exact)
    rows,cols=linear_sum_assignment(residual)
    pole_error=max(residual[rows,cols])
    approx=np.roots(polynomial(p,kv,r,l,exact=False))
    exact_dom=min(exact,key=lambda z: abs(z+1j*w))
    approx_dom=min(approx,key=lambda z: abs(z+1j*w))
    alt_dom=min(np.roots(polynomial(p,alt,r,l,exact=False)),key=lambda z: abs(z+1j*w))
    pole_cloud=[]
    for k in np.linspace(0,.6,17):
        value=kv*(.5+k)
        rex=min(np.roots(polynomial(p,value,r,l)),key=lambda z: abs(z+1j*w))
        rap=min(np.roots(polynomial(p,value,r,l,exact=False)),key=lambda z: abs(z+1j*w))
        pole_cloud.append([rex.real,rex.imag,rap.real,rap.imag])
    traces["pole_candidates"]=np.array(pole_cloud)
    ab=np.exp(2j*np.pi/3)
    rms=np.array(p["grid_abc_rms"])*np.array([1,ab**2,ab])
    vplus=(rms[0]+ab*rms[1]+ab**2*rms[2])/3
    vminus=(rms[0]+ab**2*rms[1]+ab*rms[2])/3
    vgrid=p["experiment_negative_grid_peak_v"]
    znet=r-1j*w*l
    theoretical_i=abs(vgrid/znet)
    sensitivities=[]
    for rs in q["grid_r_scales"]:
        for ls in q["grid_l_scales"]:
            z=r*rs-1j*w*l*ls
            roots=np.roots(polynomial(p,kv,r*rs,l*ls,n))
            sensitivities.append([rs,ls,max(roots.real),abs(vgrid/z)/n])
    Am,_,_,_=build(p,n,kv,p["kc"],r,l,"design",0,np.zeros(n))
    modes=np.linalg.eigvals(Am)
    root_count=int(np.sum(abs(modes+p["kc"])<1e-7))
    ym=traces["shared"][-1]
    one_c=traces["single"][-1]
    open_span=traces["open"][-1,7]
    shared_span=traces["biased"][-1,7]
    checks={"kcl_and_transfer_polynomial_poles_agree":pole_error<1e-8,
              "pcc_zero_and_current_from_kcl":ym[1]<1e-5 and abs(one_c[2]-theoretical_i)<1e-5
                  and max(abs(ym[2:7]-theoretical_i/n))<1e-4,
              "four_sharing_poles_at_minus_kc":root_count==n-1,
              "paper_approx_dominant_poles":abs(approx_dom+2+1j*w)<.11 and abs(alt_dom+1+1j*375.5)<.11,
              "phase_voltage_fortescue_inversion":max(abs(rms-(np.mean(rms)+
                 vplus*np.array([1,ab**2,ab])+vminus*np.array([1,ab,ab**2]))))<1e-12,
              "bias_drifts_in_neutral_mode_without_sharing":open_span>5*shared_span,
              "practical_rl_scan_stable":all(row[2]<0 for row in sensitivities)}
    return {"checks":checks,"exact_approx_alternate_dominant_poles":[[z.real,z.imag] for z in (exact_dom,approx_dom,alt_dom)],
      "pole_error_rad_s":pole_error,"negative_rms_with_120_deg":abs(vminus),"negative_peak_with_120_deg":np.sqrt(2)*abs(vminus),
      "vuf_with_120_deg_percent":100*abs(vminus/vplus),"theoretical_total_current_peak_a":theoretical_i,
      "single_end_current_peak_a":one_c[2],"equal_current_end_peak_a":ym[2:7].tolist(),
      "biased_open_and_closed_max_current_deviation_peak_a":[open_span,shared_span],
      "network_rl_sensitivity":sensitivities},traces
