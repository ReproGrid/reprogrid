"""Reproduce original load stages and cross-check equilibrium, sharing and line dynamics."""
import numpy as np
from scipy.integrate import solve_ivp

from model import equilibrium, initial, laplacian, rhs, sample_resistive


def calculate(cfg, source):
    p, c = cfg["table_II"], cfg["cases"]
    time, resistance, power = c["stage_times_s"], c["fig4_load_resistance_ohm"], c["fig5_load_power_w"]
    tau = cfg["assumptions"]["filter_tau_s"]
    resistive = [sample_resistive(p, time, resistance, t, 0.001) for t in tau]
    cpl = [equilibrium(p, load, True, k > 0) for k, load in enumerate(power)]
    rb_end = np.array([r[[2000, 4001, 6002, 8003], 1] for r in resistive])
    rb_steady = [equilibrium(p, load, False, k > 0)[0] for k, load in enumerate(resistance)]
    original_end = [float(bus) for bus, _ in cpl]
    original_currents = [current.tolist() for _, current in cpl]
    steady_residual = max(np.max(np.abs(rhs(initial(p, load, True, k > 0, .01), p,
                                            load, True, k > 0, .01)))
                          for k, load in enumerate(power))
    initial_t2 = initial(p, resistance[0], False, False, .01)
    independent = solve_ivp(lambda _t, y, *args: rhs(y, *args), (0, .05), initial_t2, args=(p, resistance[1], False, True, .01),
                            method="Radau", rtol=2e-10, atol=1e-11).y[:, -1]
    expm_error = np.max(np.abs(independent-resistive[2][2051, 2:]))
    # In the no-filter tracking limit, the common CPL load equation decouples from x
    # because the graph is balanced. Check its pole against a numerical Jacobian.
    i_sum = power[1]/p["bus_v"]
    common_pole = 4*power[1]/(p["line_l_h"]*i_sum**2)
    y0 = initial(p, power[1], True, True, 0.)
    eye = np.eye(len(y0))*1e-6
    jac = np.column_stack([(rhs(y0+e, p, power[1], True, True, 0.)
                           -rhs(y0-e, p, power[1], True, True, 0.))/(2e-6) for e in eye])
    pole_error = float(np.min(np.abs(np.linalg.eigvals(jac)-common_pole)))
    share_target = p["droop_v_a"][2]/p["droop_v_a"][0]
    realized = cpl[1][1][0]/cpl[1][1][2]
    rgrid = np.unique(np.r_[np.linspace(0, .4, 81), .01])
    errors = 100*((p["droop_v_a"][2]+rgrid)/(p["droop_v_a"][0]+rgrid)/share_target-1)
    cpl_trace = np.column_stack((np.repeat(time, 2)[1:-1], np.repeat(original_end, 2)))
    right_edge = 2001
    model = {"fig4_plateaux_v": rb_steady, "fig5_plateaux_v":original_end,
             "fig5_feeder_current_a":original_currents, "max_steady_ode_residual":float(steady_residual),
             "ratio_i1_i3":float(realized), "ratio_target":share_target,
             "relative_ratio_error_percent":float(100*(realized/share_target-1)),
             "rate_cpl_common_tracking_growth_s_inverse":common_pole,
             "instant_cpl_load_step_4s_v_without_bus_storage":power[2]/i_sum,
             "resistor_step_4s_v_without_bus_storage":float(resistive[2][4002,1]),
             "expm_vs_radau_error":float(expm_error), "cpl_jacobian_pole_error":pole_error,
             "resistor_voltage_50ms_after_secondary_v":[float(r[right_edge+50,1]) for r in resistive],
             "filter_time_constants_s":tau,"max_resistor_stage_end_error_v":float(np.max(np.abs(rb_end-rb_steady))),
             "checks":{"stage_plateaux_fig4":bool(np.max(np.abs(rb_end-rb_steady))<0.02),
                       "stage_plateaux_fig5":bool(steady_residual<1e-7 and abs(original_end[0]-source["source_readback"]["fig5_primary_bus_v_approx"])<0.5),
                       "independent_resistive_ode":bool(expm_error<1e-6),
                       "ring_balance":bool(np.all(laplacian(4,p["edges"]).sum(0)==0)),
                       "cpl_pole_independent":pole_error<1e-4,
                       "finite_feeder_sharing":bool(np.isclose(realized, (2.01/6.01)) and abs(realized-share_target)>1e-4)}}
    return model, {"resistive":np.c_[resistive[0][:,:2], resistive[2][:,1], resistive[2][:,2:5]],
                   "cpl_equilibrium":cpl_trace, "ratios":np.c_[rgrid,errors],
                   "resistive_all_filters":np.c_[resistive[0][:,0],*[r[:,1] for r in resistive]]}
