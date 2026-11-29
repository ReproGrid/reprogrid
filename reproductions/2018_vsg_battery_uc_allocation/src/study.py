"""Recompute Table I's power management and Figures 7–8's 3% step."""

import numpy as np
from scipy import signal
from scipy.integrate import trapezoid

from model import linear_closed_transfer, simulate


def calculate(cfg,src):
    p=cfg["table_I"]
    event=cfg["original_case"]
    step=event["load_step_pu"]
    time=np.linspace(0,event["duration_s"],4801)
    original=src["source_readback"]
    lin=simulate(p, step, time, False)
    exact=simulate(p, step, time, True)
    tf=linear_closed_transfer(p)
    _,y=signal.step(tf,T=time)
    step_error=float(np.max(abs(y*step-(lin[:,0]-p["f0_hz"])/p["f0_hz"])))
    target_v=p["Udc_v"]
    hc=.5*p["Cdc_f"]*target_v**2/p["Pref_w"]
    expected_final=p["f0_hz"]*(1-step/(p["D"]+1/p["Rd"]))
    battery_roc=np.max(abs(np.diff(lin[:,2])/np.diff(time)))
    composite_roc=np.max(abs(np.diff(lin[:,2]+lin[:,3])/np.diff(time)))
    dcenergy=.5*p["Cdc_f"]*(target_v**2-exact[-1,1]**2)
    exchange=trapezoid(exact[:,3],time)
    steady_ld=step*p["Pref_w"]
    finite=[]
    for a in cfg["assumptions"]["load_step_sweep_pu"]:
        z=simulate(p,a,time,True)
        flin=target_v+(lin[:,1].min()-target_v)*a/step
        finite.append([a,float(flin),float(z[:,1].min())])
    checks={"original_step_condition":step==original["reported_step_pu"],
            "independent_transfer_vs_state_model":step_error<1e-9,
            "registered_capacitor_inertia":abs(hc-p["Hc_s"])<.001 and abs(p["H_s"]/hc-p["Kfv"])<.05,
            "full_cycle_energy_balance":abs(exchange-dcenergy)<.0001,
            "stable_and_final_droop":max(tf.poles.real)<0 and abs(lin[-1,0]-expected_final)<.0003,
            "initial_uc_supplies_step":abs(lin[0,3]-steady_ld)<1e-12}
    return ({"checks":{k:bool(v) for k,v in checks.items()},
            "cap_inertia_s":float(hc),"derived_gain":float(p["H_s"]/hc),
            "linear_nadir_hz":float(lin[:,0].min()),"linear_dc_nadir_v":float(lin[:,1].min()),
            "nonlinear_nadir_hz":float(exact[:,0].min()),"nonlinear_dc_nadir_v":float(exact[:,1].min()),
            "initial_uc_w":float(lin[0,3]),"battery_roc_w_per_s":float(battery_roc),
            "combined_roc_w_per_s":float(composite_roc),"energy_balance_residual_j":float(abs(exchange-dcenergy)),
            "transfer_error_pu":step_error,"source_nadir":{"frequency_hz":original["reported_frequency_min_hz"],"dc_v":original["reported_dc_min_v"]},
            "predicted_15pct_step_pu":float(event["design_dc_headroom_pu"]*target_v/(target_v-lin[:,1].min())*step)},
           {"time": np.column_stack((time,lin[:,:4],exact[:,:4])),"sweep":np.asarray(finite)})
