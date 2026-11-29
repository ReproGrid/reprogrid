import numpy as np

def sliced_voltages(p, theta, vdc):
    grid = np.sqrt(2)*p["grid_rms_V"]*np.sin(theta)
    vdc = np.broadcast_to(vdc,4)
    low_to_high = vdc[::-1]
    thresholds = np.r_[0,np.cumsum(low_to_high)[:-1]]
    drops = np.clip(abs(grid[:,None])-thresholds,0,low_to_high)
    return np.sign(grid[:,None])*drops[:,::-1]

def power_partition(p, vdc):
    theta = np.linspace(0,2*np.pi,20001)
    phases = sliced_voltages(p,theta,vdc)
    phase_peak = np.sqrt(2)*p["rated_W"]/p["grid_rms_V"]
    current = phase_peak*np.sin(theta)
    real = np.trapezoid(phases*current[:,None],theta,axis=0)/(2*np.pi)
    return real/real.sum(),np.column_stack([theta/(2*np.pi*p["line_Hz"]),phases,current])

def module_mismatch_study(q):
    p = q["frozen_inputs"]
    reference, data = power_partition(p,p["cell_V"])
    incident = np.asarray(p["irradiation_cases"])
    programmed = incident/incident.sum(axis=1,keepdims=True)
    limits = np.cumsum(np.sort(reference)[::-1])[:-1]
    margin = limits[None,:] - np.cumsum(np.sort(programmed,axis=1)[:,::-1],axis=1)[:,:-1]
    sensitivity = {
        "cell_voltage_scale": [{"scale":scale, "limits_in_cell_order":power_partition(p,p["cell_V"]*scale)[0]}
                               for scale in p["voltage_sensitivity"]]
    }
    return {"Fig5_active_shares":reference,"TableII_normalized_sources":programmed.ravel()}, {
        "upper_limits_for_largest_k":limits,
        "case_margin_for_largest_k":margin,
        "ideal_nominal_unity_pf_feasible":(np.min(margin,axis=1)>=0).tolist(),
    }, sensitivity, {}, {"nominal":data}
