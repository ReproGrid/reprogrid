"""Timed fault simulations, steady phasor bounds and model checks."""

from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from model import Controls, Network, baseline_circle, feasible_cross_points, initial_condition


def trajectory(p, network, test, method, sample, fault_ref=None, current_lag=0.0,
               line=False, baseline_fixed=False, integrator="DOP853"):
    active = test["p_reference_pu"]
    apply = test["apply_fault_s"]
    remove = test.get("remove_fault_s",test["end_s"])
    mode = dict(current_lag=current_lag,power_uses_line=line,baseline_fixed_voltage=baseline_fixed)
    normal = Controls(network,p,method,False,active,**mode)
    fault = Controls(network,p,method,True,active if fault_ref is None else fault_ref,**mode)
    initial,current = initial_condition(network,p,active,current_lag,line)
    first = initial.copy()
    if method=="explicit":
        first[5] = p["voltage_reference_pu"]

    def solve(ctrl,t0,t1,x0):
        t = np.linspace(t0,t1,round((t1-t0)/sample)+1)
        s = solve_ivp(ctrl.rhs,(t0,t1),x0,rtol=5e-9,atol=2e-10,method=integrator,
                      t_eval=t,max_step=0.018)
        if not s.success:
            raise RuntimeError(s.message)
        return s.t,s.y.T

    t_on,x_on = solve(fault, apply, remove, first)
    t_prior = np.linspace(apply-0.2,apply,round(.2/sample)+1)[:-1]
    x_prior = np.repeat(initial[None,:],len(t_prior),axis=0)
    sections = [(normal,t_prior,x_prior),(fault,t_on,x_on)]
    if remove<test["end_s"]:
        t_off,x_off = solve(normal,remove,test["end_s"],x_on[-1])
        sections[-1] = fault,t_on[:-1],x_on[:-1]
        sections.append((normal,t_off,x_off))
    rows = []
    for ctrl,times,states in sections:
        for time,state in zip(times,states,strict=True):
            raw,target,lim,i,v,line_current,v_fault,s,p_fb,emulated,form = ctrl.sample(state)
            v_bridge_mag = None
            if current_lag:
                xf = p["filter_x_l_pu"]
                drop = complex(p["filter_r_pu"],xf)*i
                transient = xf/ctrl.omega*(target-i)/current_lag
                v_bridge_mag = abs(v+drop+transient)
            rows.append((time,state[0],state[1],abs(i),abs(v_fault),abs(v),s.real,s.imag,
                         p_fb,state[4],abs(raw),abs(line_current),
                         np.angle(emulated*np.exp(-1j*state[0])),v_bridge_mag or 0.0))
    data = np.asarray(rows)
    fault_slice = (data[:,0]>=apply)&(data[:,0]<remove)
    on = data[fault_slice]
    after_delay = on[on[:,0]>=apply+.08]
    center = x_on[-1,0]
    swing = float(np.max(np.abs(x_on[:,0]-initial[0])))
    final_data = data[-1]
    metrics = {
        "initial_theta_rad":float(initial[0]),
        "prefault_current_pu":abs(current),
        "fault_peak_current_pu":float(on[:,3].max()),
        "fault_late_current_pu_range":[float(after_delay[:,3].min()),float(after_delay[:,3].max())],
        "full_peak_current_pu":float(data[:,3].max()),
        "max_actual_power_under_fault_pu":float(on[:,6].max()),
        "fault_mean_terminal_p_from_80_ms_pu":float(after_delay[:,6].mean()),
        "fault_mean_terminal_q_from_80_ms_pu":float(after_delay[:,7].mean()),
        "late_fault_angle_error_max_rad":float(np.max(np.abs(after_delay[:,12]))),
        "fault_phase_excursion_rad":swing,
        "fault_end_theta_rad":float(center),
        "final_frequency_deviation_pu":float(final_data[2]),
        "final_p_virtual_or_physical_pu":float(final_data[8]),
        "final_physical_p_at_pcc_pu":float(final_data[6]),
        "final_fault_current_pu":float(final_data[3]),
        "final_theta_rad":float(final_data[1]),
        "final_voltage_pu":float(final_data[5]),
        "angle_has slipped_full_turn":bool(swing>=2*pi),
        "locked_at_end": bool(abs(final_data[2])<1e-4 and abs(final_data[8]-fault.pref)<0.002 and swing<2*pi),
        "minimum_fault_point_voltage_pu":float(on[:,4].min()),
        "current_lag_s":current_lag,
        "max_bridge_voltage_when_current_lagged_pu":float(data[:,13].max()) if current_lag else None,
    }
    return metrics,data


def power_geometry(network,p,published):
    e,z = network.terminal(True)
    zv = complex(*p["virtual_impedance_r_x_pu"])
    limit = p["current_limit_pu"]
    vref = p["voltage_reference_pu"]
    angles = np.linspace(-2,8,2401)
    cross_power,physical,ordinary,adaptive,lossless,radial = [],[],[],[],[],[]
    local = p["adaptive_gain"]*complex(1,p["adaptive_x_r"])
    for theta in angles:
        direction = np.exp(1j*theta)
        a = feasible_cross_points(theta,e,z+zv,limit)
        if not a:
            raise AssertionError("Table III fault case has a feasible cross-forming point at every angle")
        i = (a[0]*direction-e)/(z+zv)
        v = e+z*i
        i_ordinary = baseline_circle(vref*direction,e,z,zv,limit)
        numerator = vref*direction-e
        free = abs(numerator/(z+zv))
        mag = brentq(lambda n:n*abs(z+zv+local*(n-limit))-abs(numerator),limit,free) if free>limit else free
        i_adaptive = numerator/(z+zv+local*max(0,mag-limit))
        cross_power.append((vref*direction*i.conjugate()).real)
        physical.append((v*i.conjugate()).real)
        ordinary.append(((e+z*i_ordinary)*i_ordinary.conjugate()).real)
        adaptive.append(((e+z*i_adaptive)*i_adaptive.conjugate()).real)
        lossless.append(vref*abs(e)/(z+zv).imag*np.sin(theta-np.angle(e)))
        radial.append(abs(i))
    current_tracking_error = float(np.max(np.abs(np.asarray(radial)-limit)))
    physical_cap = float(abs(e)*limit+z.real*limit**2)
    max_power = {"cross_forming":float(max(cross_power)),"cross_forming_actual":float(max(physical)),
                 "limiter_admittance":float(max(ordinary)),"adaptive":float(max(adaptive)),
                 "any_limited_direction_physical_bound":physical_cap,"purely_inductive_eq15":float(max(lossless))}
    fig = {name:d["maximum_feedback_pu"] for name,d in published["figure_14c"].items()}
    nodes = np.column_stack((angles,cross_power,physical,ordinary,adaptive,lossless))
    return {"reconstructed_maximum_pu":max_power,"fig14c_readback_maximum_pu":fig,
            "thevenin_capacity_error_pu":current_tracking_error,
            "max_eq15_lossless_pointwise_delta_at_actual_R_pu":
                float(np.max(np.abs(np.asarray(lossless)-np.asarray(cross_power))))}, nodes


def geometric_sensitivity(p,config):
    values = []
    angle_samples = np.linspace(-pi,pi,721)
    limit = p["current_limit_pu"]
    for resistance in config["fault_ground_resistance_ohm"]:
        e,z = Network.build(p,resistance).terminal(True)
        for reactance in config["virtual_reactance_pu"]:
            combined = z + 1j*reactance
            intersections = [feasible_cross_points(t,e,combined,limit) for t in angle_samples]
            poss = [v[0] for v in intersections if v]
            # Implicit positive saturated branch also requires mu <= 1.
            feasible_implicit = sum(v[0]<=p["implicit_gain"]*p["voltage_reference_pu"] for v in intersections if v)
            values.append({
                "ground_ohm":resistance, "virtual_x_pu":reactance,
                "circle_radius_to_thevenin_magnitude":abs(combined)*limit/abs(e),
                "positive_voltage_feasible_fraction":len(poss)/len(angle_samples),
                "implicit_saturated_positive_branch_fraction":feasible_implicit/len(angle_samples),
                "two_positive_branches_count":sum(len(v)==2 for v in intersections),
            })
    return values


def calculate(config,published):
    p = config["published_table_iii"]
    s = config["sensitivity"]
    network = Network.build(p,p["ground_resistance_per_phase_ohm"])
    sample = s["result_grid_s"]
    rows,trajectories = {},{}
    for method in ("unlimited","explicit","implicit"):
        key = f"case1_{method}"
        rows[key],trajectories[key] = trajectory(p,network,config["case_i"],method,sample)
    for method in ("adaptive","limiter_admittance","implicit"):
        for pref in config["case_ii"]["fault_reference_pu"]:
            key = f"case2_{method}_{pref:g}"
            rows[key],trajectories[key] = trajectory(p,network,config["case_ii"],method,sample,pref)
    phase_quality = {}
    for method,curve in published["figure_13_phase"].items():
        raw = trajectories[f"case1_{method}"]
        points = np.asarray(curve)
        points = points[(points[:,0]>raw[0,0])&(points[:,0]<raw[-1,0])]
        gap = np.interp(points[:,0],raw[:,0],raw[:,1])-points[:,1]
        phase_quality[method] = {"rms_rad":float(np.sqrt(np.mean(gap**2))),"max_abs_rad":float(np.max(np.abs(gap)))}
    geom,trajectories["power_geometry"] = power_geometry(network,p,published)
    variants = {}
    for lag in s["case_i_current_loop_lag_s"]:
        variants[f"inner_lag_{lag:g}_s"],_ = trajectory(p,network,config["case_i"],"implicit",sample,current_lag=lag)
    for lag in s["measurement_filter_s"]:
        params = {**p,"lpf_degree_s":lag,"lpf_voltage_s":lag}
        variants[f"both_lpf_{lag:g}_s"],_ = trajectory(params,network,config["case_i"],"implicit",sample)
    variants["line_feedback_case_i"],_ = trajectory(p,network,config["case_i"],"implicit",sample,line=True)
    variants["line_feedback_case_ii_0.35"],_ = trajectory(p,network,config["case_ii"],"implicit",sample,0.35,line=True)
    variants["fixed_voltage_limiter_case_ii_0.35"],_ = trajectory(p,network,config["case_ii"],"limiter_admittance",sample,.35,baseline_fixed=True)
    adaptive_scan = {}
    for threshold in s["adaptive_threshold_pu"]:
        params = {**p,"adaptive_threshold_pu":threshold}
        m,_ = trajectory(params,network,config["case_ii"],"adaptive",sample,.35)
        adaptive_scan[f"{threshold:g}"] = m
    geometric_rows = geometric_sensitivity(p,s)
    nodal_error = float(max(np.max(np.abs(np.array(network.solve(i,fault))-network.solve_by_kcl(i,fault)))
                            for i in (0j,0.2-0.1j,1.0+0.5j) for fault in (False,True)))
    _, alternate = trajectory(p,network,config["case_i"],"implicit",sample,integrator="Radau")
    ref = trajectories["case1_implicit"]
    replay_delta = float(np.max(np.abs(alternate[:,:12]-ref[:,:12])))
    inner_checks = [d for k,d in variants.items() if k.startswith("inner_lag_")]
    e,z=network.terminal(True)
    radial_region = [d for d in geometric_rows if d["ground_ohm"]==p["ground_resistance_per_phase_ohm"]
                     and d["virtual_x_pu"]==p["virtual_impedance_r_x_pu"][1]][0]
    source,bare_z=network.thevenin(True)
    # Independent circuit test of Eq. (15) under its own entirely inductive hypotheses.
    theta=np.linspace(-pi,pi,361)
    pure_e,pure_z_sum=0.17+0j,0.5j
    formula_error=max(abs((np.exp(1j*t)*((feasible_cross_points(t,pure_e,pure_z_sum,p["current_limit_pu"])[0]*
                          np.exp(1j*t)-pure_e)/pure_z_sum).conjugate()).real - 0.34*np.sin(t)) for t in theta)
    checks = {
        "network_reduction_matches_direct_two_node_kcl":nodal_error<2e-12,
        "radau_and_dop853_implicit_waveforms_match":replay_delta<1e-4,
        "fault_ground_resistance_on_110kv_base":abs(network.grounding_resistance-1/60.5)<1e-14,
        "fault_thevenin_angle_jumps_backwards":np.angle(source)<0,
        "original_limit_cross_forming_equilibria_all_angles":radial_region["positive_voltage_feasible_fraction"]==1.0,
        "constant_virtual_impedance_circle_enforces_current":geom["thevenin_capacity_error_pu"]<2e-14,
        "eq15_correct_under_inductive_assumption":formula_error<1e-14,
        "unlimited_exceeds_current_rating":rows["case1_unlimited"]["fault_peak_current_pu"]>p["current_limit_pu"],
        "implicit_and_explicit_reach_current_limit": all(
            abs(rows[f"case1_{b}"]["fault_peak_current_pu"]-p["current_limit_pu"])<1e-10 for b in ("implicit","explicit")),
        "current_tracking_differential_model_respects_reference_bound":
            all(d["fault_peak_current_pu"]<p["current_limit_pu"]+1e-7 for d in inner_checks),
        "physical_active_power_ceiling_below_035":geom["reconstructed_maximum_pu"]["any_limited_direction_physical_bound"]<.35,
        "virtual_power_curve_supports_035":geom["reconstructed_maximum_pu"]["cross_forming"]>.35,
        "six_benchmark_verdicts_agree_with_reference": all(
            rows[f"case2_{name}_{pref:g}"]["locked_at_end"]==published["reported_permanent_fault_synchronism"][f"{pref:.2f}"][label]
            for label,name in (("adaptive","adaptive"),("limiter_admittance","limiter_admittance"),("cross_forming","implicit"))
            for pref in config["case_ii"]["fault_reference_pu"]),
        "cross_forming_virtual_and_physical_power_are_distinct":
            abs(rows["case2_implicit_0.35"]["final_p_virtual_or_physical_pu"]-rows["case2_implicit_0.35"]["final_physical_p_at_pcc_pu"])>.08,
        "cross_forming_finite_bandwidth_approaches_angle_identity":
            rows["case1_implicit"]["late_fault_angle_error_max_rad"]<0.12,
        "geometry_detects_missing_operating_points_in_sensitivity":
            any(d["positive_voltage_feasible_fraction"]<.9 for d in geometric_rows),
    }
    return {"model":rows,"fig13_phase_comparison":phase_quality,"power_geometry":geom,"assumptions":variants,
            "adaptive_threshold_sensitivity":adaptive_scan,"geometry_sensitivity":geometric_rows,
            "network":{"ground_r_pu":network.grounding_resistance,"bare_fault_e_re_im_pu":[source.real,source.imag],
                       "bare_fault_z_re_im_pu":[bare_z.real,bare_z.imag],"fault_terminal_e_re_im_pu":[e.real,e.imag],
                       "fault_terminal_z_re_im_pu":[z.real,z.imag],"nodal_check_max_delta":nodal_error,
                       "active_current_before_fault_pu":rows["case2_implicit_0.35"]["prefault_current_pu"]},
            "independent_replay_max_delta":replay_delta,"lossless_eq15_check_error_pu":formula_error,
            "checks":{k:bool(v) for k,v in checks.items()}},trajectories
