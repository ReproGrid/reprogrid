"""Run the four fault cases and independent network and equilibrium checks."""

import numpy as np
from scipy.integrate import solve_ivp

from model import gains, independent_powers, network, powers, rhs


METHODS = ("dVOC1", "dVOC2", "PVOC")


def integrate(method, start, end, state, net, command, gain, numerical):
    def ode(_, y):
        return rhs(y, net, command, gain, method)

    def floor(_, y):
        return y[1] - numerical["floor_u_pu"]

    floor.terminal = True
    floor.direction = -1
    lv = []
    if method == "PVOC":
        def target(_, y):
            return y[1] - 1

        target.terminal = True
        target.direction = -np.sign(state[1] - 1)
        lv.append(target)

    def locked(t0, y0):
        def phase_ode(_, y):
            return [rhs((y[0], 1), net, command, gain, method)[0], 0]

        return solve_ivp(phase_ode, (t0, end), (y0[0], 1), method="DOP853",
                         dense_output=True, rtol=numerical["solver_rtol"], atol=numerical["solver_atol"])

    if method == "PVOC" and state[1] == 1:
        solutions = [locked(start, state)]
    else:
        solutions = [solve_ivp(ode, (start, end), state, method="DOP853", dense_output=True,
                               rtol=numerical["solver_rtol"], atol=numerical["solver_atol"],
                               events=[floor, *lv], max_step=0.05)]
        reached = solutions[0].t[-1]
        if lv and len(solutions[0].t_events[1]) and reached < end:
            solutions.append(locked(reached, solutions[0].y[:, -1]))
    if not all(piece.success for piece in solutions):
        raise RuntimeError("Integration did not converge.")
    trace = []
    for piece in solutions:
        t0, tf = piece.t[[0, -1]]
        points = np.linspace(t0, tf, max(2, round((tf - t0) / numerical["sample_dt_s"]) + 1))
        trace.append(np.column_stack([points, piece.sol(points).T]))
    return solutions[-1].y[:, -1], np.vstack(trace)


def fault_run(cfg, fault, speed, method, units, qref=0.0, cf=0.0):
    opts = cfg["assumptions"]
    test = cfg["section_iv"]
    stages = ("healthy", "open", "healthy") if fault == "ocf" else ("healthy", "short", "open")
    insert, remove = test[f"{fault}_switch_s"]
    segment_edges = (-opts["precondition_s"], insert, remove, remove + opts["postfault_s"])
    gain = gains(cfg, speed, units)
    command = (test["p_ref_pu"], qref)
    first = network(cfg, "healthy", cf)
    state = [np.arcsin(command[0] / first[0]), opts["reference_initial_u_pu"]]
    rows = []
    collapsed = None
    end_fault = None
    end_rate = None
    for start, stop, stage in zip(segment_edges, segment_edges[1:], stages):
        net = network(cfg, stage, cf)
        state, trace = integrate(method, start, stop, state, net, command, gain, opts)
        p, q = powers(trace[:, 1], trace[:, 2], net)
        if trace[-1, 0] < stop:
            collapsed = float(trace[-1, 0])
        rows.append(np.column_stack((trace, p, q)))
        if stop == remove and collapsed is None:
            end_fault = [float(v) for v in state]
        end_rate = rhs(state, net, command, gain, method)
        if collapsed is not None:
            break
    data = np.vstack(rows)
    data = data[data[:, 0] >= 0]
    excursion = data[:, 2] if data.size else np.array([state[1]])
    return data, {"collapse_time_s":collapsed,"end_fault_u_pu":None if end_fault is None else end_fault[1],
                  "end_fault_delta_rad":None if end_fault is None else end_fault[0],
                  "min_u_pu":float(np.min(excursion)), "max_u_pu":float(np.max(excursion)),
                  "terminal_frequency_error_rad_s":float(end_rate[0]),
                  "locked_at_end":bool(collapsed is None and np.linalg.norm(end_rate, ord=np.inf) < 0.02)}


def calculate(cfg, original):
    table = cfg["table_i"]
    opts = cfg["assumptions"]
    p_ref = cfg["section_iv"]["p_ref_pu"]
    traces, cases, sensitivity = {}, {}, {}
    caps = {stage: float(network(cfg, stage)[0]) for stage in ("healthy", "open", "short")}
    gain = gains(cfg, "slow", "SI")
    eqs = {}
    for stage in ("healthy", "open"):
        net = network(cfg, stage)
        phase = np.arcsin(p_ref / net[0])
        alternate = np.pi - phase
        state_increment = rhs((alternate, 1), net, (p_ref, 0), gain, "PVOC")
        _, numeric = integrate("PVOC", 0, 2, [alternate, 1], net, (p_ref, 0), gain, opts)
        eqs[stage] = {"desired_rad":float(phase),"alternate_rad":float(alternate),
                      "phase_slope_per_s":float(-gain[0]*net[0]*np.cos(alternate)),
                      "rhs_abs_max":float(np.max(np.abs(state_increment))),
                      "angle_drift_rad_2s":float(abs(numeric[-1,1]-alternate))}
    kcl_error = max(float(np.max(np.abs(np.subtract(powers(d,u,net), independent_powers(d,u,net)))))
                    for stage in caps for cf in opts["filter_cap_test_f"]
                    for net in (network(cfg,stage,cf),)
                    for d in np.linspace(-np.pi,np.pi,17) for u in (0.25,0.8,1,1.25))
    for interpretation in opts["gate_gain_interpretations"]:
        for fault in ("ocf", "scf"):
            for speed in ("fast", "slow"):
                for method in METHODS:
                    key = f"{interpretation}_{fault}_{speed}_{method}"
                    traces[key], cases[key] = fault_run(cfg, fault, speed, method, interpretation)
    for cf in opts["filter_cap_test_f"]:
        for qref in opts["reactive_command_test_pu"]:
            for method in METHODS:
                key = f"{cf}_{qref}_{method}"
                _, sensitivity[key] = fault_run(cfg,"scf","slow",method,"SI",qref,cf)
    pv = [case for key,case in cases.items() if key.endswith("PVOC")]
    literal = [case for key,case in cases.items() if key.startswith("SI_")]
    agreement = {
        units: {
            stage: [cases[f"{units}_{stage}_{method}"]["locked_at_end"] for method in original["algorithm_order"]]
            for stage in original["figures_6_to_9_end_synchronism"]
        }
        for units in opts["gate_gain_interpretations"]
    }
    checks = {
        "source_original_switching_frequency": table["switching_hz"] == original["switching_hz"],
        "kcl_vs_closed_form": bool(kcl_error < 5e-14),
        "open_fault_transfer_headroom": caps["open"] > p_ref,
        "short_fault_transfer_at_u_ref_insufficient": caps["short"] < p_ref,
        "pvoc_voltage_invariant_after_preconditioning": all(abs(x["min_u_pu"]-1)<1e-10 and abs(x["max_u_pu"]-1)<1e-10 for x in pv),
        "alternate_equilibrium_exists": all(x["rhs_abs_max"]<1e-12 and x["phase_slope_per_s"]>0 for x in eqs.values()),
        "alternate_equilibrium_integration": all(x["angle_drift_rad_2s"]<1e-6 for x in eqs.values()),
        "all_four_published_analytical_cases_evaluated": len(literal) == 12,
        "source_classification_in_literal_si": agreement["SI"] == original["figures_6_to_9_end_synchronism"],
    }
    return {"checks":checks,"cases":cases,"capacitor_reactive_sensitivity":sensitivity,
            "at_target_transfer_limit_pu":caps,"alternate_equilibria":eqs,"max_kcl_power_error_pu":kcl_error,
            "fault_recovery_classification":agreement,
            "gain_examples":{"SI_slow":list(gain),"pu_slow":list(gains(cfg,"slow","per_unit"))}}, traces
