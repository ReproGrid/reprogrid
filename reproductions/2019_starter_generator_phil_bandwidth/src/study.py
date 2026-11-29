"""Fig. 11 benchmark, emulator bandwidth and delay sensitivity."""

import numpy as np
from scipy.optimize import brentq

from model import independently_solved,loops,reduced_emulator


def crossover(f,h):
    mag=np.log(abs(h))
    k=np.flatnonzero((mag[:-1]>=0)&(mag[1:]<0))[0]
    u=-mag[k]/(mag[k+1]-mag[k])
    hz=np.exp((1-u)*np.log(f[k])+u*np.log(f[k+1]))
    phase=np.unwrap(np.angle(h))
    margin=180+np.rad2deg((1-u)*phase[k]+u*phase[k+1])
    return float(hz),float(margin)


def calculate(cfg,original):
    source=cfg["sections_iii_iv"]
    f=np.geomspace(5,8500,3001)
    s=2j*np.pi*f
    hertz=source["figure_11_emulator_hz"]+[source["hardware_design_emulator_hz"]]
    ref=loops(s,cfg,hertz[0])[1]
    base_hz,base_pm=crossover(f,ref)
    curves={"frequency_hz":f,"physical_loop":ref}
    cases={}
    discrepancies=[]
    for value in hertz:
        outer,_,internal=loops(s,cfg,value)
        cross,pm=crossover(f,outer)
        inner_hz,inner_pm=crossover(f,internal)
        exact,approx=reduced_emulator(s,cfg,value)
        qm=np.argmin(abs(f-source["cut_design_bandwidth_hz"]))
        discrepancies.extend(abs(outer[i]-independently_solved(s[i],cfg,value)) for i in range(0,len(s),73))
        cases[str(value)]={"cut_crossover_hz":cross,"cut_pm_deg":pm,"emulator_inner_crossover_hz":inner_hz,
                           "emulator_inner_pm_deg":inner_pm,"reduced_current_ratio_at_cut_db":float(20*np.log10(abs(approx[qm]/exact[qm]))),
                           "reduced_current_phase_error_at_cut_deg":float(np.angle(approx[qm]/exact[qm],deg=True))}
        curves[f"emulated_{value}"]=outer
    delay={}
    for add in cfg["assumptions"]["extra_emulator_transport_us"]:
        outer,_,inner=loops(s,cfg,source["hardware_design_emulator_hz"],add*1e-6)
        f1,pm1=crossover(f,outer)
        f2,pm2=crossover(f,inner)
        delay[str(add)]={"cut":[f1,pm1],"emulator":[f2,pm2]}
    tf=source["current_filter_us"]*1e-6
    dt=1.5/cfg["table_i"]["isge_switch_hz"]
    omega=brentq(lambda w:w*dt+np.arctan(w*tf)-np.pi/2,1,500000)
    inner_limit=float(omega*np.hypot(1,omega*tf)/(2*np.pi))
    checks={
        "source_table_switching":cfg["table_i"]["cut_switch_hz"]==original["cut_hz"] and
                                 cfg["table_i"]["isge_switch_hz"]==original["isge_hz"],
        "block_equations_match_eq_8":bool(max(discrepancies)<1e-12),
        "physical_current_design_near_declared":abs(base_hz-350)<1,
        "original_emulator_adjustment_improves_bandwidth":abs(cases["1100"]["cut_crossover_hz"]-base_hz)<
                                                          abs(cases["350"]["cut_crossover_hz"]-base_hz),
        "original_emulator_adjustment_improves_phase_margin":abs(cases["1100"]["cut_pm_deg"]-base_pm)<
                                                             abs(cases["350"]["cut_pm_deg"]-base_pm),
        "inner_delay_margin_is_finite":1100<inner_limit<5000 and delay["100"]["emulator"][1]<delay["0"]["emulator"][1],
    }
    return {"checks":checks,"cases":cases,"machine_crossover_hz":base_hz,"machine_phase_margin_deg":base_pm,
            "max_independent_loop_error":float(max(discrepancies)),"added_delay_sensitivity":delay,
            "inner_emulator_max_design_hz":inner_limit},curves
