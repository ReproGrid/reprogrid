from math import pi, sqrt

import numpy as np

MODES = {"full_bridge": 1, "doubler": 2, "quadrupler": 4}

def multiplier_study(q):
    p = q["frozen_inputs"]
    secondary = p["Vin_V"]/p["turn_primary_over_secondary"]
    values = {"series_resonance_kHz":1/(2*pi*sqrt(p["Lr_H"]*p["Cr_F"]))/1000}
    t = np.linspace(0, p["stop_s"], 401)
    traces, checks = {}, {}
    for mode, factor in MODES.items():
        # For the open, doubler and quadrupler connections, the ideal
        # rectifier stacks 1, 2 and 4 secondary peaks respectively.
        V = factor*secondary
        R = V**2/p["rated_W"]
        values[mode+"_normalized_gain"] = V*p["turn_primary_over_secondary"]/p["Vin_V"]
        traces[mode] = np.column_stack([t, np.full_like(t,V),np.full_like(t,R),np.full_like(t,secondary)])
        checks[mode] = {"ideal_rated_equivalent_R_ohm":R, "ideal_dc_voltage_V":V}
    sensitivity = {
        "series_resonance_kHz_for_Cr_factor": {
            str(k):1/(2*pi*sqrt(p["Lr_H"]*p["Cr_F"]*k))/1000 for k in (.9,1,1.1)
        },
    }
    return values, checks, sensitivity, {}, traces
