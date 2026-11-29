"""Compute the Fig. 12 fixed BESS-charge step with physical feeder losses."""
import numpy as np
from model import induction_electrical,ports


def calculate(cfg,pub):
    a,t,f=(cfg[k] for k in ("assumptions","table_ii","fig12"))
    m=t["power_droop_rad_per_s_per_w"]
    no_loss=m*f["load_step_w"]/2/(2*np.pi)
    cases={}
    balance=0
    eqerr=0
    main_end=[]
    for p in a["baseline_pcc_load_w"]:
        for qp in a["q_to_p"]:
            for rs in a["r_scale"]:
                s,i,v,k,e=ports(cfg,p,p*qp,rs)
                s1,i1,v1,k1,e1=ports(cfg,p+f["load_step_w"],(p+f["load_step_w"])*qp,rs)
                balance=max(balance,k,k1)
                eqerr=max(eqerr,e,e1)
                shift=(s1-s).real[:2]
                fn=float(m*np.mean(shift)/(2*np.pi))
                cases[f"{p}_{qp}_{rs}"]={"each_source_delta_w":shift.tolist(),"frequency_drop_hz":fn,
                    "pcc_voltages_v":[float(v),float(v1)],"dfig_before_and_after_w":[float(s[0].real),float(s1[0].real)],
                    "line_loss_w":[float(k0) for k0 in (np.sum(s.real)-p,np.sum(s1.real)-p-f["load_step_w"])]}
                if (p,qp,rs)==(a["main_load_w"],0,1):
                    main_end=[s[0].real,s1[0].real]
    h=1e-5
    pos=ports(cfg,a["main_load_w"],0,1,h)[0]
    neg=ports(cfg,a["main_load_w"],0,1,-h)[0]
    gain=((pos[0]-pos[1])-(neg[0]-neg[1])).real/(2*h)
    eig_err=0
    poles=[]
    for speed in a["rotor_speed_rad_s"]:
        x,y=induction_electrical(t,speed)
        poles.append([[float(q.real),float(q.imag)] for q in x])
        eig_err=max(eig_err,float(max(min(abs(q-y)) for q in x)))
    dp=np.linspace(0,3000,61)
    sweep=np.array([[float(m*(ports(cfg,a["main_load_w"]+x,0,rs)[0][0].real-
                           ports(cfg,a["main_load_w"],0,rs)[0][0].real)/(2*np.pi)) for x in dp]
                      for rs in a["r_scale"]])
    result={"checks":{"source_shared_step_and_droop":f["load_step_w"]==pub["step_w"] and round(no_loss,3)==pub["freq_text"],
          "nonlinear_complex_power_conservation":balance<1e-7 and eqerr<1e-7,
          "lossless_feeders_match_droop_calculation":bool(np.max(abs(sweep[0]-m*dp/2/(2*np.pi)))<1e-9),
          "rotating_flux_and_current_eigenvalue_agreement":eig_err<1e-9,
          "nonzero_line_r_changes_frequency_shift":bool(sweep[-1,-1]>sweep[0,-1])},
          "linear_no_loss_frequency_drop_hz":no_loss,"charging_cases":cases,"max_balance_error_va":balance,
          "differential_angle_eigenvalue_per_s":float(-m*gain),"open_electrical_dfig_poles":poles,
          "independent_eigenvalue_cross_check":eig_err,"main_before_after_dfig_power_w":[float(x) for x in main_end]}
    return result,{"step_w":dp,"loss_sweep_hz":sweep}


