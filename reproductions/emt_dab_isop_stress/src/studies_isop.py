import numpy as np

from scipy.linalg import expm

def isop_parameters(p):
    return (
        np.asarray(p["L_H"]), np.asarray(p["R_ohm"]), np.asarray(p["Cin_F"]),
        np.asarray(p["turns_N"]), sum(p["Cout_F"]), p["Rload_ohm_assumed"],
    )

def gate_states(position, shift):
    return np.where(position % 1 < .5, 1., -1.), np.where((position-shift) % 1 < .5, 1., -1.)

def isop_state_space(p, gp, gs):
    L, R, Cin, n, Cout, Rload = isop_parameters(p)
    a, b = np.broadcast_to(gp, 3), gs*n
    a_c = a / Cin
    win = a_c / np.sum(1/Cin)
    A = np.zeros((7, 7))
    A[:3,:3] = np.diag(-R/L)
    A[:3,3:6] = np.diag(a/L)
    A[:3,6] = -b/L
    A[3:6,:3] = (win[None,:] - np.diag(a)) / Cin[:,None]
    A[6,:3] = b/Cout
    A[6,6] = -1/(Rload*Cout)
    return A, win

def isop_exact_cycle(p, shift, voltage):
    period = 1/p["fs_Hz"]
    edges = np.array([0, shift, .5, .5+shift, 1.])
    state_modes = [isop_state_space(p,*gate_states((a+b)/2,shift)) for a,b in zip(edges,edges[1:])]
    total = np.eye(7)
    for (A,_), width in zip(state_modes,np.diff(edges)):
        total = expm(A*width*period) @ total
    constraints = np.eye(7)-total
    constraints[5,:] = 0
    constraints[5,3:6] = 1
    rhs = np.zeros(7)
    rhs[5] = voltage
    initial = np.linalg.solve(constraints,rhs)
    x = initial.copy()
    rows = [[0, *x, np.dot(state_modes[0][1],x[:3])]]
    for (A, win), a, b in zip(state_modes,edges[:-1],edges[1:]):
        ts = np.linspace(a*period,b*period,201)[1:]
        update = expm(A*(b-a)*period/len(ts))
        for t in ts:
            x = update @ x
            rows.append([t, *x, np.dot(win,x[:3])])
    return initial, np.asarray(rows)

def isop_backward_euler(p, shift, voltage, initial):
    L,R,C,n,Co,Ro = isop_parameters(p)
    fs = p["fs_Hz"]
    count = p["steps_per_period"]
    h = 1/(fs*count)
    g = C/h
    beta = Co/h+1/Ro
    s = np.sum(1/g)
    states = np.asarray(initial).copy()
    rows = [[0,*states,0]]
    max_residual = max_direct_error = max_increase = 0.
    min_eig = np.inf
    storage_scales = np.r_[L,C,Co]
    for k in range(count):
        gp,gs = gate_states((k+.5)/count, shift)
        a = np.full(3,gp)
        b = gs*n
        am = a/g
        d = L/h+R
        old_i,old_v,old_o = states[:3],states[3:6],states[6]
        dv = voltage-np.sum(old_v)
        K = np.diag(d+a*am)-np.outer(am,am)/s+np.outer(b,b)/beta
        rhs = L/h*old_i+a*old_v+am/s*dv-b/beta*Co/h*old_o
        amps = np.linalg.solve(K,rhs)
        input_current = (dv+np.dot(am,amps))/s
        vin = old_v+(input_current-a*amps)/g
        vout = (Co/h*old_o+np.dot(b,amps))/beta
        updated = np.r_[amps,vin,vout]

        # Full unsimplified step solves for currents, input capacitors, output
        # capacitor and the common series current in one 8-by-8 matrix.
        direct = np.zeros((8,8))
        direct[:3,:3] = np.diag(d)
        direct[:3,3:6] = -np.diag(a)
        direct[:3,6] = b
        direct[3:6,:3] = np.diag(a)
        direct[3:6,3:6] = np.diag(g)
        direct[3:6,7] = -1
        direct[6,:3] = -b
        direct[6,6] = beta
        direct[7,3:6] = 1
        raw = np.linalg.solve(direct,np.r_[L/h*old_i,g*old_v,Co/h*old_o,voltage])
        max_direct_error = max(max_direct_error,np.max(abs(raw-np.r_[updated,input_current])))
        min_eig = min(min_eig,np.linalg.eigvalsh(K)[0])

        increment = np.dot(storage_scales, (updated**2-states**2))/2
        db = np.dot(storage_scales,(updated-states)**2)/2
        loss = h*(np.dot(R,amps**2)+vout*vout/Ro)
        max_residual = max(max_residual,abs(increment+db+loss-h*voltage*input_current))
        max_increase = max(max_increase,increment)
        states = updated
        rows.append([h*(k+1),*states,input_current])
    return np.asarray(rows), {
        "Eq31_energy_error_J": max_residual, "direct_equation_max_error_A_or_V": max_direct_error,
        "min_reduced_eigenvalue": min_eig, "max_positive_energy_increment_J": max_increase,
    }

def operating_metrics(raw):
    t = raw[:,0]
    return {
        "sum_input_V": np.sum(raw[:,4:7],axis=1),
        "mean_input_V": np.trapezoid(raw[:,4:7], t, axis=0)/(t[-1]-t[0]),
        "mean_output_V": np.trapezoid(raw[:,7], t)/(t[-1]-t[0]),
        "peak_currents_A": np.max(abs(raw[:,1:4]),axis=0),
    }

def isop_study(q):
    p = q["frozen_inputs"]
    voltage = p["input_V"]
    shift = p["shift_cycles"]
    init, exact = isop_exact_cycle(p,shift,voltage)
    be, constraints = isop_backward_euler(p,shift,voltage,init)
    zero, zero_constraints = isop_backward_euler(p,shift,0,np.r_[np.zeros(6),24])
    observed = operating_metrics(exact)
    scans = []
    for delay in p["shift_sensitivity_cycles"]:
        _, cycle = isop_exact_cycle(p,delay,voltage)
        met = operating_metrics(cycle)
        scans.append({"phase_cycles":delay,"mean_output_V":met["mean_output_V"],"peak_currents_A":met["peak_currents_A"]})
    V = operating_metrics(be)["sum_input_V"]
    return {
        "Eq1_input_series": np.max(abs(V-voltage)), "Eq31_discrete_energy": constraints["Eq31_energy_error_J"],
        "Eq31_zero_input_nonincrease": zero_constraints["max_positive_energy_increment_J"],
    }, {
        "initial": init, "native_target_mean_input_V": observed["mean_input_V"],
        "native_target_mean_output_V": observed["mean_output_V"],
        "native_target_peak_currents_A": observed["peak_currents_A"],
        "exact_current_closure_A": np.max(abs(exact[-1,1:4]-exact[0,1:4])),
        "discrete_step_checks": constraints, "zero_input_discrete_checks": zero_constraints,
    }, {"sps_plot_timing_uncertainty": scans}, {}, {"exact_sps": exact, "fixed_BE": be, "zero_input_BE": zero}
