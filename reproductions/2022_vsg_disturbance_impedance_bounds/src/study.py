"""Check Fig. 11 current thresholds and the Fig. 13 clearance-state boundary."""

import numpy as np
from scipy.optimize import brentq

from model import energy_margin, equilibria, exact_current, magnitude_angle, swing


def z_boundary(e,u,phi,target,inertia,state):
    limit=3*u*(e-u*np.sin(phi))/target
    upper=limit*(1-1e-9)
    def margin(z):
        return energy_margin(e,u,z,phi,target,inertia,state)
    if margin(.01)*margin(upper)>0:
        return None
    return float(brentq(margin,.01,upper,xtol=1e-12))


def calculate(cfg,source):
    p,t=cfg["table_I"],cfg["case_study"]
    e,u,target=p["emf_rms_v"],p["voltage_phase_rms_v"],p["p_w"]
    w0=2*np.pi*p["base_hz"]
    inertia=p["J"]*w0
    zr,zx=np.asarray(p["steady_z_pu"])*3*u*u/target
    z0=np.hypot(zr,zx)
    angle0=equilibria(e,u,z0,magnitude_angle(zr/zx),target)[0]
    tables, traces, max_i_error={},{},0.
    for group in ("fig11",):
        terminal=t[group]["terminal_pu"]*u
        phi=magnitude_angle(t[group]["ratio_r_x"])
        tables[group]={}
        for angle,label in ((0,"zero_phase_reference"),(angle0,"steady_swing")):
            rows=[]
            for z in t[group]["z_ohm"]:
                i,phase,phasor=exact_current(e,terminal,z,phi,angle)
                max_i_error=max(max_i_error,abs(i-phase),abs(i-phasor))
                rows.append({"impedance_ohm":z,"peak_current_a":i,
                             "meets_current_limit":bool(i<=p["current_ceiling_peak_a"])})
            tables[group][label]=rows
    dcases={"undamped":0.,"numeric_D15":15.,"numeric_D45":45.,
            "SI_from_15_pu":15*target/w0,"SI_from_45_pu":45*target/w0}
    error_diss=0.
    for key,uf,state,duration in (("fig12",t["fig12"]["terminal_pu"]*u,[angle0,0.],cfg["assumptions"]["type_I_frozen_sag_duration_s"]),
                                  ("fig13",t["fig13"]["post_terminal_pu"]*u,t["fig13"]["clearing_state"],5)):
        phi=magnitude_angle(t[key]["ratio_r_x"])
        table=[]
        for k,z in enumerate(t[key]["z_ohm"]):
            row={"z_ohm":z,"has_equilibrium":equilibria(e,uf,z,phi,target) is not None,
                 "energy_margin_j":energy_margin(e,uf,z,phi,target,inertia,state),"simulations":{}}
            for label,D in dcases.items():
                data,crossed,dissipation_residual=swing(e,uf,z,phi,target,inertia,D,state,duration)
                error_diss=max(error_diss,dissipation_residual)
                traces[f"{key}_{k}_{label}"]=data
                row["simulations"][label]={"crossed_right_bound":crossed,"integration_time_s":float(data[-1,0]),
                                           "max_delta_rad":float(data[:,1].max())}
            table.append(row)
        tables[key]=table
    phi=magnitude_angle(t["fig13"]["ratio_r_x"])
    z_limit=z_boundary(e,u,phi,target,inertia,t["fig13"]["clearing_state"])
    q_sens={str(v):z_boundary(e,u*v,phi,target,inertia,t["fig13"]["clearing_state"])
            for v in cfg["assumptions"]["restored_pcc_voltage_sweep_pu"]}
    checks={"current_waveform_phasor_consistency":max_i_error<1e-6,
            "independent_swing_energy_dissipation":error_diss<.001,
            "type_II_margin_brackets_boundary":tables["fig13"][0]["energy_margin_j"]>0>tables["fig13"][1]["energy_margin_j"],
            "stable_side_of_type_II_analytical_boundary":not tables["fig13"][0]["simulations"]["undamped"]["crossed_right_bound"]
                                                      and tables["fig13"][1]["simulations"]["undamped"]["crossed_right_bound"],
            "exact_published_clearance_state_and_virtual_impedances":source["fig13_clearing_state"]==t["fig13"]["clearing_state"] and
                source["fig11_z_abs_ohm"]==t["fig11"]["z_ohm"]}
    return {"checks":{k:bool(v) for k,v in checks.items()},"source_cases":tables,"fig13_critical_z_ohm":z_limit,
            "current_peak_crosscheck_a":max_i_error,"max_dissipation_residual_j":float(error_diss),
            "pre_fault_delta_rad":float(angle0),"fig13_restored_pcc_sensitivity_ohm":q_sens},traces
