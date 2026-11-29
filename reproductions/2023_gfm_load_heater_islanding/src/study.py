"""Reproduce the minimal wind/AC-grid/GFM-L experiments in Fig. 7–9."""
import numpy as np
from model import dynamics,ports


def calculate(c,p):
    t,a=c["case_1"],c["assumptions"]
    pref=t["initial_load_pu"]
    pin=t["wind_mppt_pu"]
    k=t["droop_fraction_f"]*t["frequency_hz"]
    bench=t["reported_underfreq_load_pu"]
    flow={}
    trace={}
    err=0
    dynamic_metrics={}
    for d in a["input_underfrequency_step_hz"]:
        for pm in a["max_heater_power_pu"]:
            for kind in "abcd":
                con,island,sync=ports(t,kind,d,pm)
                flow[f"{kind}_{d}_{pm}"]={"connected_power_wind_load_export_pu":con,
                    "island_power_wind_load_imbalance_pu":island,"island_fixed_point_supported":sync}
            for td in a["dc_energy_time_s"]:
                ts,y=dynamics(t,a,td,pm,d)
                dynamic_metrics[f"{d}_{pm}_{td}"]={"min_voltage_pu":float(min(y[:,0])),"max_voltage_pu":float(max(y[:,0])),
                   "trace_end_s":float(ts[-1]),"under_voltage_stop":bool(ts[-1]<5.19)}
                if td==.04 and d==.3 and pm==1:
                    _,z=dynamics(t,a,td,pm,d,"voltage")
                    err=float(np.max(abs(y-z)))
                if td==.04 and d==a["main_input_drop_hz"]:
                    trace[str(pm)]=y
                    trace[f"clock_{pm}"]=ts
    heater={}
    for r in a["heater_r_pu"]:
        heater[str(r)]=[float(np.sqrt(r*x)) for x in (pref,bench,pin)]
    # Positive consumed power raises the load's free-running droop frequency.
    f_island=t["frequency_hz"]+k*(pin-pref)
    main=trace["1"]
    return {"checks":{"source_power_and_opening":t["wind_mppt_pu"]==p["wind_mppt_pu"] and t["grid_open_s"]==p["island_s"],
        "voltage_and_energy_states_agree":err<1e-7,
        "gfm_heater_can_match_available_wind":bool(abs(main[-1,1]-pin)<1e-5),
        "insufficient_heater_rating_blocks_equilibrium":not flow["d_0.3_0.75"]["island_fixed_point_supported"],
        "heater_square_law_source_benchmark":bool(np.max(abs(np.square(heater["1"])-[pref,bench,pin]))<1e-12)},
        "independent_energy_voltage_equation_error":err,"heater_voltage_sensitivity_pu":heater,"connected_and_island_cases":flow,"dynamic_dc_parameters":dynamic_metrics,
        "required_grid_drop_for_benchmark_hz":(pref-bench)*k,"primary_only_island_frequency_hz":f_island,
        "main_settled_p_consumed_pu":float(main[-1,1])},trace
