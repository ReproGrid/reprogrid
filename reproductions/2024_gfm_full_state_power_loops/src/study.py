"""Use the 7 controls reported in Table III without parameter adjustment."""
import numpy as np
from scipy.sparse.linalg import expm_multiply
from model import gramian,linearization,power


def calculate(c,p):
    t,o,a=(c[k] for k in ("table_i","tables_iii_v","assumptions"))
    tab=c["table_ii"]
    error=0
    jacerr=0
    checks=[]
    cases={}
    trace={}
    ts=np.linspace(0,4,801)
    for k,((r,x),gain) in enumerate(zip(o["line_r_x_pu"],o["gains"])):
        a0,b0,pq,z=linearization(t,r,x)
        w=2*np.pi*t["frequency_hz"]
        zeta,settle=tab["damping"][k],tab["settling_s"][k]
        wn=4/(zeta*settle)
        target=np.r_[np.roots([1,2*wn*zeta,wn*wn]),tab["third_root_per_s"]]
        a_cl=a0-b0@np.array(gain)
        vals=np.linalg.eigvals(a_cl)
        p_a,p_b=gramian(a0,b0,.08)
        error=max(error,float(np.max(abs(p_a-p_b))))
        eps=1e-6
        dc=lambda zz:power(zz[1],zz[0],r,x,t["grid_v_pu"])
        grad=np.array([(dc(z+e)-dc(z-e))/(2*eps) for e in np.eye(2)*eps])
        jacerr=max(jacerr,float(np.max(abs(pq-np.vstack([grad.real,grad.imag])))))
        source_target=float(max(min(abs(e-vals)) for e in target))
        checks.append(source_target)
        ref=t["dp"]*a["power_step_pu"]
        y=expm_multiply(a_cl,np.array([-ref,0,0]),start=0,stop=ts[-1],num=len(ts))
        waveform=t["p0"]+(y[:,0]+ref-y[:,2]/w)/t["dp"]
        trace[str(k+1)]=waveform
        perturbed=[]
        for rs in a["extra_series_r_pu"]:
            for mul in a["line_x_multipliers"]:
                q,j,_,_=linearization(t,r+rs,x*mul)
                perturbed.append(float(max(np.linalg.eigvals(q-j@np.array(gain)).real)))
        cases[str(k+1)]={"operating_point":z.tolist(),"pq_jacobian":pq.tolist(),"gramian_det":float(np.linalg.det(p_a)),
                         "poles_per_s":[[float(x.real),float(x.imag)] for x in vals],"max_error_vs_table2_poles":source_target,
                         "worst_pole_after_line_change":max(perturbed),"power_step_overshoot_fraction":float(max(waveform-1)/.5)}
    trace["t"]=ts
    return {"checks":{"source_reference_and_table_size":t["sn_w"]==p["rated_w"] and len(cases)==7,
          "gramian_quadrature_matches_symbolic_primitive":error<1e-8,
          "analytical_power_jacobian_matches_phasor":jacerr<1e-7,
          "published_gains_place_dominant_modes":max(checks)<.15},
          "source_cases":cases,"independent_gram_error":error,"independent_jacobian_error":jacerr,
          "max_formula_pole_placement_error":max(checks)},trace
