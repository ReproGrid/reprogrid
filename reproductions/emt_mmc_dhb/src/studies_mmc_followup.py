import numpy as np

DHB_SIGNS = (1, -1)

DHB_SPREADS = (0, 2)

def dhb_state_metrics(p, current, spread, tau):
    """Closed-form time-in-state and differential probe of Fig. 1(b)."""
    tau = np.asarray(tau)
    ts = 1 / p["fc_Hz"]
    gates = np.column_stack((tau < .5, (tau >= .25) & (tau < .75)))
    dwell = np.column_stack((np.clip(tau, 0, .5), np.clip(tau - .25, 0, .5))) * ts
    v = p["Vcell_V"] + spread * np.array([1, -1]) + current / p["C_F"] * dwell
    sensor = v[:, 0] - (1 - gates[:, 1]) * v[:, 1]
    return v, sensor, gates

def dhb_study(q):
    p = q["frozen_inputs"]
    if tuple(p["probe_spread_V"]) != DHB_SPREADS:
        raise ValueError("Probe filenames must match the frozen spreads")
    tau = np.arange(1000) / 1000
    states, slopes, sensor_equation, sensor_nodes = [], [], [], []
    traces = {}
    for direction, sign in zip(("charge", "discharge"), DHB_SIGNS):
        for spread in DHB_SPREADS:
            current = sign * p["probe_arm_A"]
            name = f"probe_{direction}_{spread}"
            v, sensor, gates = dhb_state_metrics(p, current, spread, tau)
            traces[name] = np.column_stack((tau / p["fc_Hz"], v, sensor, gates))
            center = np.asarray(p["state_midpoints"])
            vc, equation, state = dhb_state_metrics(p, current, spread, center)
            # Independently reconstruct the node potentials from the switched stack.
            # Take the bottom negative terminal as zero and add cell 2 if inserted.
            pos2 = vc[:, 1]
            neg1 = np.where(state[:, 1], pos2, 0)
            pos1 = neg1 + vc[:, 0]
            sensor_equation.extend(equation.tolist())
            sensor_nodes.extend((pos1 - pos2).tolist())
            v0, _, _ = dhb_state_metrics(p, current, spread, center - .01)
            v1, _, _ = dhb_state_metrics(p, current, spread, center + .01)
            states.extend((state * current / p["C_F"]).ravel().tolist())
            slopes.extend(((v1-v0) * p["fc_Hz"]/.02).ravel().tolist())
    vals = {
        "TableV_voltage_Eq1": p["Vdc_V"] / (2 * p["N_pairs_per_arm"]),
        "TableII_sensor": (sensor_equation, sensor_nodes),
        "TableI_states": (states, slopes),
        "TableIII_gate_state": (np.array([1, 0]) < .5).astype(int),
    }
    sensitivity = {
        "sensor_skew_if_cell1_inserted_for_half_carrier_V": [
            p["probe_arm_A"] / (p["C_F"] * c * 2 * p["fc_Hz"]) for c in (.95, 1, 1.05)
        ],
        "capacitance_scale": [.95, 1, 1.05],
    }
    return vals, {"sampling_uses_carrier_peak_for_s2_0": True}, sensitivity, {}, traces
