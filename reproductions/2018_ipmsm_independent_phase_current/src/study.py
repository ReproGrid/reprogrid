"""Audit the modulator geometrically and measure asynchronous observation error."""

import numpy as np

from model import (MEASURED, OBSERVATION, ORDERS, STATES, VECTORS, cyclic_commutations,
                   design, direct_solution, reconstruct, sample_timestamps, sector)


def radius(angle, minimum):
    low, high = 0.0, 1.05
    for _ in range(55):
        mid = (low+high)/2
        k, local = sector(mid*np.exp(1j*angle))
        _, _, membership, _ = design(mid*np.exp(1j*angle),minimum)
        dwell = direct_solution(local,minimum,membership)
        if np.min(dwell) >= minimum-2e-13:
            low = mid
        else:
            high = mid
    return low


def calculate(cfg, original):
    pwm = cfg["original_inverter"]
    opts = cfg["assumptions"]
    ts = 1/pwm["pwm_hz"]
    mu = pwm["minimum_us"]*1e-6/ts
    phases = np.linspace(0,2*np.pi,361)
    circle_angles = np.linspace(-np.pi/6,np.pi/6,181)
    swept = np.array([[radius(a,t*1e-6/ts) for a in circle_angles] for t in opts["switching_state_hold_sweep_us"]])
    r_paper = np.sqrt(3)/2*(1-mu)
    coefficient = cfg["author_table_v"]["dc_v"]*2/3
    coverage = {}
    dwell_error, kcl_error, voltage_error, minimum = 0.0, 0.0, 0.0, 1.0
    for a in phases[:-1]:
        for r in np.linspace(0,r_paper,31):
            reference = r * np.exp(1j*a)
            order,t,membership,k = design(reference,mu)
            _,local = sector(reference)
            dwell_error = max(dwell_error,float(np.max(abs(t-direct_solution(local,mu,membership)))))
            voltage_error = max(voltage_error,float(abs(t @ VECTORS[order]-reference)))
            minimum = min(minimum,float(np.min(t)))
            coverage.setdefault(membership,set()).add(k)
    for row,(phase,sign) in zip(STATES,OBSERVATION):
        for current in ([0.4,0.2,-0.6],[-1,2,-1],[0.0,2.0,-2.0]):
            kcl_error = max(kcl_error,abs(row@current-sign*current[phase]))
    commutations = [cyclic_commutations(STATES[list(x)]) for x in ORDERS]
    conventional = cyclic_commutations(np.array([[0,0,0],STATES[0],STATES[1],[1,1,1],
                                                  STATES[1],STATES[0],[0,0,0]]))
    timing = {}
    timestamp_error = 0.0
    per_part = []
    for x in opts["test_local_x"]:
        u = complex(x, opts["test_local_y"])
        order,t,membership,k = design(u,mu)
        samples = sample_timestamps(t,order,membership,k,opts["sample_location_in_active_vector"])
        assert all(t>=mu)
        key = str(membership+1)
        traces = {f:[] for f in opts["timing_test_frequencies_hz"]}
        for f in traces:
            for p in phases[:-1]:
                exact, measured, inferred, common = reconstruct(samples,ts,f,opts["test_current_amplitude_a"],p)
                timestamp_error = max(timestamp_error,exact)
                traces[f].append([*measured,*inferred,*common])
        data = {f:np.array(n) for f,n in traces.items()}
        per_part.append(data)
        timing[key] = {"local_xy":[x, u.imag],
                       "timestamp_us":{str(OBSERVATION[i][0]):v*ts*1e6 for i,v in samples.items()},
                       "frequency_results":{str(f):{"independent_c_rms_at_common_time_a":float(np.sqrt(np.mean((m[:,2]-m[:,8])**2))),
                                                   "inferred_c_rms_at_common_time_a":float(np.sqrt(np.mean((m[:,5]-m[:,8])**2))),
                                                   "mixed_time_kcl_rms_a":float(np.sqrt(np.mean(np.sum(m[:,:3],axis=1)**2)))} for f,m in data.items()}}
    # Each qualifying state measures a different phase for every rotated sector.
    full_rank = all(len({OBSERVATION[(i+k)%6][0] for i in group})==3 for group in MEASURED for k in range(6))
    main_radius = swept[opts["switching_state_hold_sweep_us"].index(pwm["minimum_us"])]
    metrics = {"checks":{
        "source_timing": pwm["pwm_hz"]==original["pwm_hz"] and pwm["minimum_us"]==original["minimum_us"],
        "article_duty_vs_independent_volt_seconds": dwell_error < 1e-13 and voltage_error < 1e-13,
        "minimum_active_vector_inside_circle": bool(minimum >= mu-1e-13),
        "all_six_sectors_and_four_subregions": coverage=={i:set(range(6)) for i in range(4)},
        "analytical_circular_limit": bool(abs(np.min(main_radius)-r_paper) < 1e-11),
        "all_three_phases_measured_independently": bool(full_rank and kcl_error < 1e-14),
        "sample_time_amplitude_decoding": timestamp_error < 1e-13,
        "article_commutations": commutations==original["commutations"] and conventional==6},
        "reduced_circle_pu":float(r_paper),"reduced_circle_v":float(r_paper*coefficient),
        "normal_circle_v":float(np.sqrt(3)/2*coefficient),"reduction_fraction":mu,
        "min_dwell_fraction":minimum,"volt_second_error_pu":voltage_error,
        "independent_dwell_error":dwell_error,"commutations":commutations,"normal_commutations":conventional,
        "timestamps":timing,"sample_time_amplitude_error_a":timestamp_error}
    traces = {"sector_angle_deg":np.rad2deg(circle_angles),"radial_limit":swept,"test_phase_rad":phases[:-1]}
    traces.update({f"timing_part_{i+1}_{f}hz":v for i,p in enumerate(per_part) for f,v in p.items()})
    return metrics,traces
