"""Audit active winding subsets and the original motoring reversal."""
from itertools import combinations

import numpy as np

from model import design_pi,drive,plant,voltage_decode


def sim(cfg,bandwidth,vlimit,connected):
    t=cfg["table_i"]
    b=cfg["test_bench"]
    l,r,w,f,ld=drive(t)
    dt=1/b["sample_hz"]
    ad,bd,back_emf,speed=plant(t,b["constant_speed_rpm"],dt)
    gains=np.array([design_pi(lk,f[k,k]*r[k,k],bandwidth,b["pi_theoretical_overshoot"])
                    for k,lk in enumerate(ld)])
    kp=gains[:,0,None]
    ki=gains[:,1,None]
    n=len(w)
    ks=1.5*t["pole_pairs"]*t["pm_flux_wb"]
    pre,post=(nm/(ks*n) for nm in b["step_torque_nm"])
    pre=float(np.clip(pre,-b["dq_current_limit_a"],b["dq_current_limit_a"]))
    post=float(np.clip(post,-b["dq_current_limit_a"],b["dq_current_limit_a"]))
    ref=np.column_stack([np.zeros(n),np.full(n,post)])
    i=np.column_stack([np.zeros(n),np.full(n,pre)])
    j=np.array([[0,1],[-1,0]])
    proportional_damp=np.diag(np.diag(f@r))
    integral=proportional_damp@i
    rows=[]
    clipped=0
    raw_command_volt=np.r_[0.0,0.0]
    for k in range(round(cfg["assumptions"]["duration_s"]/dt)+1):
        flux=l@i
        flux[:,0]+=t["pm_flux_wb"]
        torque=1.5*t["pole_pairs"]*(flux[:,0]*i[:,1]-flux[:,1]*i[:,0])
        rows.append([k*dt,*i[:,0],*i[:,1],float(sum(torque)),*raw_command_volt])
        forcing=kp*(ref-i)+integral+(f@r-proportional_damp)@i+speed*ld[:,None]*(i@j)
        forcing[:,1]+=speed*t["pm_flux_wb"]
        if connected:
            voltage=voltage_decode(forcing,w)
        else:
            voltage=forcing.copy()
        clipped_v=voltage.copy()
        clipped_v[:,0]=np.clip(voltage[:,0],-vlimit,vlimit)
        cap=np.sqrt(np.maximum(0,vlimit**2-clipped_v[:,0]**2))
        clipped_v[:,1]=np.clip(voltage[:,1],-cap,cap)
        clipped+=int(np.any(abs(clipped_v-voltage)>1e-10))
        satdiff=(f@(clipped_v-voltage)) if connected else clipped_v-voltage
        integral+=dt*(ki*(ref-i)+cfg["assumptions"]["integrator_backcalc_rad_s"]*satdiff)
        voltage_step=clipped_v.T.reshape(2*n)+back_emf
        i=(ad@i.T.reshape(2*n)+bd@voltage_step).reshape(2,n).T
        raw_command_volt=np.array([np.max(np.linalg.norm(voltage,axis=1)),np.max(np.linalg.norm(clipped_v,axis=1))])
    return np.asarray(rows),{"clipped_samples":clipped,"normal_ref_a":post, "target_voltage_v":vlimit}


def calculate(cfg,original):
    t=cfg["table_i"]
    b=cfg["test_bench"]
    maximum=0.0
    inductance_residual=0.0
    for count in range(1,4):
        for active in combinations(range(3),count):
            l,r,w,f,ld=drive(t,list(active))
            x=np.arange(1,count*2+1,dtype=float).reshape(count,2)
            maximum=max(maximum,float(np.max(abs(f@voltage_decode(x,w)-x))),
                        float(np.max(abs(np.linalg.solve(f,x)-voltage_decode(x,w)))))
            inductance_residual=max(inductance_residual,float(np.max(abs(f@l-np.diag(ld)))))
    data={}
    cases={}
    for value in cfg["assumptions"]["pi_bandwidth_sweep_hz"]:
        for scale in cfg["assumptions"]["voltage_scale"]:
            cap=b["dc_v"]*scale/np.sqrt(3)
            row,meta=sim(cfg,value,cap,True)
            key=f"decoupled_{value}_{scale}"
            data[key]=row
            cases[key]={**meta,"final_torque_nm":float(row[-1,7]),
                        "peak_torque_nm":float(max(row[:,7])),
                        "max_q_spread_a":float(np.max(np.ptp(row[:,4:7],axis=1))),
                        "max_abs_d_current_a":float(np.max(abs(row[:,1:4])))}
    plain,_=sim(cfg,b["pi_theoretical_hz"],b["dc_v"]/np.sqrt(3),False)
    data["no_reconstruction"]=plain
    nominal=cases["decoupled_600_1.0"]
    derived=1.5*t["pole_pairs"]*t["pm_flux_wb"]*3*b["dq_current_limit_a"]
    checks={"source_dc_and_timing":b["dc_v"]==original["dc_voltage_v"] and b["sample_hz"]==original["sample_hz"],
            "eq_15_is_inverse_in_every_active_subset":maximum<1e-13,
            "eq_8_effective_inductance_identity":inductance_residual<1e-13,
            "target_12_5nm_is_inside_current_circle":derived>12.5,
            "modular_full_torque_recovery":abs(nominal["final_torque_nm"]-12.5)<0.01,
            "voltage_saturation_acts_in_step":nominal["clipped_samples"]>0,
           }
    return {"checks":checks,"cases":cases,"max_voltage_inverse_error":maximum,
            "inductance_identity_error_h":inductance_residual,"nominal_current_limited_torque_nm":derived,
            "without_decoupling_final_torque_nm":float(plain[-1,7])},data
