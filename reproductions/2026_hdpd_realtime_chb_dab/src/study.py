import numpy as np

from model import learn,ports,simulation,transition


def calculate(cfg, source):
    table, author, cases = cfg["table_III"], cfg["author_repo"], cfg["cases"]
    keys = source['documented_trigger_codes']
    rng = np.random.default_rng(cases["train_seed"])
    learned_error = []
    # Reserve the same independent holdout draw before training each local model.
    rng.normal(size=(24,6))
    for i, key in enumerate(keys):
        old,new = (ports(table,author["switch_r_ohm"],k) for k in divmod(int(key),8))
        t = transition(old,new,author["mat_dt_s"])
        l = learn(old,new,author["mat_dt_s"],rng)
        learned_error.append(np.max(np.abs(t-l)))
    dt = cases["fpga_dt_s"]
    phase, vac = cases["phase_periods"], table["vac_v"]
    reference = simulation(table,author,cases,dt,phase,vac,"global")
    coupled = simulation(table,author,cases,dt,phase,vac,"coupled")
    lag = simulation(table,author,cases,dt,phase,vac,"lag")
    state_error = float(np.max(np.abs(reference-coupled)))
    step_errors = [[dt,float(np.sqrt(np.mean((lag[:,-1]-reference[:,-1])**2)))]]
    for step in [2*dt,4*dt,8*dt]:
        g = simulation(table,author,cases,step,phase,vac,"global")
        local = simulation(table,author,cases,step,phase,vac,"lag")
        step_errors.append([step,float(np.sqrt(np.mean((local[:,-1]-g[:,-1])**2)))])
    sensitivity = []
    for ph in cases["phase_sensitivity_periods"]:
        for amp in [vac,vac*np.sqrt(2)]:
            trace = simulation(table,author,cases,4*dt,ph,amp,"global")
            sensitivity.append({"vac_peak":float(amp),"phase_periods":ph,"dc_end_v":float(trace[-1,-1])})
    data = {"switch_pair_count":len(keys), "transition_shape":[*t.shape,len(keys)],
            "tr_regression_max_coefficient_error":float(max(learned_error)),
            "coupled_vs_monolithic_max_state_error":state_error,"lag_dc_bus_rms_by_dt":step_errors,
            "lag_vs_coupled_max_v_at_250_ns":float(np.max(np.abs(lag[:,-1]-coupled[:,-1]))),
            "operating_point_sensitivity":sensitivity,
            "checks":{"learned_from_physical_training_data":bool(max(learned_error)<1e-9),
                      "coupled_emt_matches_monolithic":state_error<1e-6,
                      "measured_lag_convergence":bool(np.all(np.diff(np.asarray(step_errors)[:,1])>0))}}
    return data, {"time":np.c_[coupled[:,0],coupled[:,-1],reference[:,-1],lag[:,-1],
                                 coupled[:,-2],reference[:,-2],coupled[:,[1,3,5]]],"step_error":np.asarray(step_errors)}
