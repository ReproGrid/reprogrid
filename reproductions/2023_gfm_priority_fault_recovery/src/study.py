"""Audit recovery zones, Table III fault durations and independent phase stepping."""

from dataclasses import replace
from math import acos, atan2, hypot, pi

import numpy as np
from scipy.optimize import brentq

from model import TAU, integrate_post, interval_length, sampled_post, source_values, zones


def equilibrium(network,mode):
    a,opposite,b = (network.power(x,1.,mode) for x in (0.,pi,pi/2))
    mean = (a+opposite)/2
    cos_term,sin_term = a-mean,b-mean
    target = (network.pref-mean)/hypot(cos_term,sin_term)
    if abs(target)>=1:
        return None
    peak = atan2(sin_term,cos_term)
    width = acos(target)
    return {"stable_wrapped_rad":(peak-width)%TAU,"unstable_wrapped_rad":(peak+width)%TAU}


def classify(z):
    if interval_length(z["oscillation"])>1e-10:
        return "oscillation"
    if interval_length(z["normal"])>1e-10:
        return "normal"
    return "empty"


def fig4(net,fig_cfg,original,traces):
    scrs = np.linspace(*fig_cfg["scr_range"],fig_cfg["scr_points"])
    phis = np.linspace(*fig_cfg["phi_range_rad"],fig_cfg["phi_points"])

    def variant(scr,phi):
        return replace(net,z=(1/fig_cfg["x_over_r"]+1j)/scr,phi=phi)
    width = np.empty((len(phis),len(scrs)))
    for j,scr in enumerate(scrs):
        for i,phase in enumerate(phis):
            domain = zones(variant(scr,phase))
            kind = classify(domain)
            width[i,j] = {"empty":-2.,"normal":-1.,"oscillation":interval_length(domain["oscillation"])}[kind]
    traces["fig4_map"] = width
    traces["fig4_scr_axis"] = scrs
    traces["fig4_phase_axis"] = phis

    def closest_empty(scr):
        n = variant(scr,0.)
        a,b = n.guard_coefficients()[1]
        return abs(abs(a)-abs(b))-n.limit

    low_scr = brentq(closest_empty,1,2,xtol=1e-11)
    # Width first becomes positive; bracket its onset by the exact disk boundaries.
    lo,hi = 4.,7.
    if classify(zones(variant(lo,0.)))!="normal" or classify(zones(variant(hi,0.)))!="oscillation":
        raise RuntimeError("The d-axis high-SCR oscillation edge was not bracketed.")
    while hi-lo>1e-5:
        mid=(lo+hi)/2
        if classify(zones(variant(mid,0.)))=="oscillation":
            hi=mid
        else:
            lo=mid
    spots=[]
    for z in original["fig4_spots"]:
        domain = zones(variant(z["scr"],z["phi_rad"]))
        spots.append({**z,"calculated_map_class":classify(domain),
                      "calculated_oscillation_length_rad":interval_length(domain["oscillation"])})
    return {"d_axis_empty_set_boundary_scr":low_scr,"d_axis_oscillation_onset_scr":[lo,hi],
            "published_raster_comparison":spots,
            "d_axis_allowable_exit_length_at_scr_3p54_rad":interval_length(zones(variant(3.54,0.))["normal"])}


def calculate(cfg,original):
    networks,zb,pb = source_values(cfg)
    timing = cfg["numerics"]
    sample = cfg["table_i"]["sampling_hz"]
    metrics = {"bases":{"zbase_ohm":zb,"pbase_w":pb,"phase_rms_v":cfg["table_i"]["grid_phase_rms_v"]},
               "sets":{}, "cases":{}, "source_timings":{"1":original["fig12_case1_approx_recovery_s"],
                                                       "7":original["fig18_case7_approx_recovery_s"]}}
    checks,traces = {},{}
    theta = np.linspace(0,TAU,801)
    for key,net in networks.items():
        z = zones(net)
        error = max(np.max(np.abs(net.power(theta,vg,mode)-net.printed_power(theta,vg,mode)))
                    for vg in (0.,1.) for mode in ("normal","limited"))
        coefficients = net.guard_coefficients()
        for i,(a,b) in enumerate(coefficients):
            ref = net.guards(theta)[i]+net.limit
            checks[f"set{key}_guard_{i}_phasor_affine_form"] = np.max(np.abs(abs(a+b*np.exp(-1j*theta))-ref))<1e-11
        checks[f"set{key}_circuit_vs_equations_3_and_4"] = error<1e-11
        checks[f"set{key}_sets_partition_period"] = abs(sum(map(interval_length,z.values()))-TAU)<1e-11
        metrics["sets"][key] = {"r_pu":net.z.real,"x_pu":net.z.imag,"scr":1/net.z.imag,
                                "phi_rad":net.phi,"b_cap_pu":net.bc,"zones":z,
                                "class":classify(z),"oscillation_length_rad":interval_length(z["oscillation"]),
                                "normal_equilibria":equilibrium(net,"normal"),"limited_equilibria":equilibrium(net,"limited")}
        power_n,power_l = (net.power(theta,1.,mode) for mode in ("normal","limited"))
        a,b = net.guards(theta)
        traces[f"power_curves_set_{key}"] = np.column_stack((theta,power_n,power_l,a,b))

    metrics["fig4"] = fig4(networks["1"],cfg["fig4"],original,traces)
    for row in metrics["fig4"]["published_raster_comparison"]:
        key = f"fig4_at_scr_{row['scr']:g}_phi_{row['phi_rad']:g}"
        checks[f"{key}_map_class"] = row["map_class"]==row["calculated_map_class"]
        if row["map_class"]=="oscillation":
            checks[f"{key}_oscillation_width_within_readback_resolution"] = abs(
                row["oscillation_length_rad"]-row["calculated_oscillation_length_rad"])<.07

    for record in cfg["table_iii"]:
        case = str(record["case"])
        net = networks[record["set"]]
        duration = record["fault_s"]
        start,clear,power = net.solve_fault(duration)
        post,trace = integrate_post(net,clear,timing)
        comparator = sampled_post(net,clear,timing,sample)
        checks[f"case{case}_sampled_classification"] = post["outcome"]==comparator["outcome"]
        checks[f"case{case}_sampled_final_angle"] = abs(post["final_angle_rad"]-comparator["end_angle_rad"])<1e-3
        times = np.linspace(0,duration,round(duration/timing["result_dt_s"])+1)
        fault = np.column_stack((times-duration,start+(clear-start)*times/duration,
                                 np.full(times.shape,power),np.ones_like(times)))
        traces[f"case_{case}"] = np.concatenate((fault,trace))
        row = metrics["cases"][case] = {**record,**post,"prefault_rad":start,"clearing_rad":clear,
                                         "fault_power_pu":power,"independent_sampled":comparator}
        reference_outcome = "oscillation_zone" if record["paper_outcome"].startswith("oscillation") else record["paper_outcome"]
        row["reproduces_paper_initial_mode_or_settled_class"] = row["outcome"]==reference_outcome
        row["release_s"] = next((event["time_post_s"] for event in post["events"] if event["event"]=="enter_normal"),None)
    cross = metrics["sets"]["1"]["limited_equilibria"]["unstable_wrapped_rad"]
    one = metrics["cases"]["1"]
    metrics["set1_fault_duration_to_limited_uep_s"] = (
        (cross-one["prefault_rad"])/(networks["1"].kp_angle*(networks["1"].pref-one["fault_power_pu"])))
    metrics["set3_clearance_duration_in_oscillation_zone_s"] = []
    origin,_,fault_power = networks["3"].solve_fault(0.)
    fault_rate = networks["3"].kp_angle*(networks["3"].pref-fault_power)
    for lower,upper in metrics["sets"]["3"]["zones"]["oscillation"]:
        if upper>origin:
            metrics["set3_clearance_duration_in_oscillation_zone_s"].append(
                [(max(lower,origin)-origin)/fault_rate,(upper-origin)/fault_rate])
    metrics["trace_columns"] = ["seconds_from_clearance","unwrapped_angle_rad","power_pu","limited_flag"]
    metrics["checks"] = {key:bool(value) for key,value in checks.items()}
    return metrics,traces
