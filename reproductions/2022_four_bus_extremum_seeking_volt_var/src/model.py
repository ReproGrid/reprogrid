import numpy as np
from scipy.optimize import root


def carson_line(p):
    xy = np.array(p['phase_wire_geometry_ft'])
    distance = np.linalg.norm(xy[:, None] - xy[None, :], axis=2)
    np.fill_diagonal(distance, p['wire_GMR_ft'])
    primitive = (np.diag(p['wire_R_ohm_mile']) + .0953
                 + .12134j * (np.log(1 / distance) + 7.93402))
    abc = primitive[:3, :3] - np.outer(primitive[:3, 3], primitive[3, :3]) / primitive[3, 3]
    seq = np.exp(-2j * np.pi / 3 * np.arange(3))
    return abc, np.vdot(seq, abc @ seq) / 3


def impedance(p, z_ohm_mile):
    vl, vr = np.array(p['line_bases_kV'])
    tx = complex(*p['transformer_z_pu'])
    scale = p['base_MVA'] / np.array([vl, vr])**2
    z = z_ohm_mile * np.array(p['line_lengths_ft']) / 5280 * scale
    return np.array([z[0], tx, z[1]])


def power_draw(v, base, blend):
    return base * ((1 - blend) + blend * .5 * (abs(v) + abs(v)**2))


def sweep(z, src, spv, sload, blend):
    v = np.full(3, src, dtype=complex)
    for _ in range(75):
        i = np.r_[0, ((power_draw(v[1:], sload, blend) - spv) / v[1:]).conj()]
        branches = np.cumsum(i[::-1])[::-1]
        new_v = src - np.cumsum(z * branches)
        if np.max(abs(new_v - v)) < 2e-12:
            return np.r_[src, new_v], branches
        v = new_v
    raise ArithmeticError('Backward/forward power flow did not converge')


def nodal(z, src, spv, sload, blend):
    def residual(x):
        v = np.r_[src, x[:3] + 1j*x[3:]]
        i = -np.diff(v) / z
        delta = i - np.r_[i[1:], 0]
        draw = v[1:] * delta.conj() - np.r_[0, power_draw(v[2:], sload, blend) - spv]
        return np.r_[draw.real, draw.imag]

    sol = root(residual, np.r_[np.full(3, src), np.zeros(3)], tol=1e-11)
    if np.max(abs(residual(sol.x))) > 1e-9:
        raise ArithmeticError('Direct nodal power flow did not converge')
    v = np.r_[src, sol.x[:3] + 1j*sol.x[3:]]
    return v, -np.diff(v) / z


def dispatch(v, r, q0, capacity, db, endpoints):
    l, h = r - db / 2, r + db / 2
    left = np.clip((l - v) / (l - endpoints[0]), 0, 1)
    right = np.clip((v - h) / (endpoints[1] - h), 0, 1)
    return q0 + left * (capacity - q0) - right * (capacity + q0)


def penalty(voltage, band):
    lo, hi = band
    return np.maximum(lo - voltage, 0) + np.maximum(voltage - hi, 0)


def profiles(p, n):
    # Fixed rated operating states and separately identified generation intervals.
    profile = [
        (0, 1.0, [0., 0.], False), (96, .85, [.90, .85], False),
        (192, .85, [.20, .20], False), (216, .85, [.90, .85], False),
        (320, .55, [1., 1.], True), (448, 1.0, [.20, 0.], False),
        (512, .75, [.65, .65], False)]
    pv = np.empty((n, 2))
    load = np.empty((n, 2), complex)
    for k, (start, factor, gen, rev) in enumerate(profile):
        end = profile[k + 1][0] if k + 1 < len(profile) else n
        qload = [p['load_Mvar'][0], p['reverse_bus4_load_Mvar'] if rev else p['load_Mvar'][1]]
        load[start:end] = factor * (np.array(p['load_MW']) + 1j*np.array(qload)) / p['base_MVA']
        pv[start:end] = np.array(p['PV_MW']) * gen / p['base_MVA']
    return pv, load


def run_control(p, c, z, pv, load, enabled, blend=0):
    n = len(pv)
    q, q0, r = np.zeros(2), np.zeros(2), np.ones(2)
    eta, leaky_mean, error = np.zeros(2), np.zeros(2), np.zeros(2)
    outer, elapsed = p['outer_steps'], 0
    alpha = np.exp(-c['washout_per_step'])
    trace = np.zeros((n, 8))
    max_balance, min_margin = 0., np.inf
    for k in range(n):
        cap = np.sqrt((np.array(p['PV_MVA']) / p['base_MVA'])**2 - pv[k]**2)
        q = np.clip(q, -cap, cap)
        vv, ii = sweep(z, c['base_v_pu'], pv[k] + 1j*q, load[k], blend)
        v = abs(vv[2:])
        loss = (z.real * abs(ii)**2).sum()
        sp = pv[k] + 1j*q
        balance = vv[0] * ii[0].conj() - (power_draw(vv[2:], load[k], blend) - sp).sum()
        max_balance = max(max_balance, abs(balance - (z*abs(ii)**2).sum()))
        sense = vv[2:] * ii[1:].conj()
        condition = 1 - 2 * (z[1:].real * sense.real + z[1:].imag * sense.imag)/v**2
        min_margin = min(min_margin, min(condition))
        trace[k] = [k*p['inner_s']/3600, *v, *(q*p['base_MVA']), *r, loss*p['base_MVA']*1e3]
        ref = r
        if enabled:
            perturb = c['dither_amplitude_pu'] * np.sin(2*np.pi*k/c['dither_period_steps'])
            ref = np.clip(r + perturb, *p['Vref_bounds_pu'])
            objective = abs(ii[1:])**2 + c['V_penalty'] * penalty(v, p['I2_voltage_penalty_range_pu'])
            if k == 0:
                leaky_mean = objective
            eta = objective - leaky_mean
            leaky_mean = alpha * leaky_mean + (1 - alpha) * objective
            r = np.clip(r - c['ES_gain_per_step'] * perturb * eta, *p['Vref_bounds_pu'])
            error += v - ref
            elapsed += 1
            if elapsed == outer:
                new_q0 = np.clip(q0 - c['Q_SSE_gain_per_pu'] * error, -cap, cap)
                large = max(abs(new_q0 - q0)) >= c['Q_large_pu']
                outer = p['fast_outer_steps'] if large else p['outer_steps']
                q0, error, elapsed = new_q0, np.zeros(2), 0
        target = dispatch(v, ref, q0, cap, c['droop_deadband_pu'], p['droop_endpoints_pu'])
        mu = c['filter_mu'] if enabled else 1.
        q = (1 - mu) * q + mu * target
    return trace, max_balance, min_margin
