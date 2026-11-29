from math import atan2, hypot, pi, sin

import numpy as np

MODES = ("DiPWM", "IndiPWM", "I_IndiPWM", "I_IndiPWM_SFR")

def harmonic_metrics(t, v, frequency, interval):
    chosen = (t >= interval[0] - 1e-12) & (t < interval[1] - 1e-12)
    phase = 2 * pi * frequency * t[chosen]
    y = v[chosen]
    orders = np.arange(1, 51)
    spectrum = np.empty(50)
    for j, h in enumerate(orders):
        a = np.column_stack((np.cos(h*phase), np.sin(h*phase), np.ones_like(phase)))
        co, si, _ = np.linalg.lstsq(a, y, rcond=None)[0]
        spectrum[j] = hypot(co, si)
    percent = 100 * spectrum / spectrum[0]
    w = percent / orders
    return np.array([np.linalg.norm(percent[1:]), np.linalg.norm(w[1:]),
                     np.linalg.norm(w[1:20]), np.linalg.norm(percent[29:50])])

def gates(tau, duties, mode):
    """Normalized cycle coordinate and the interval comparisons of Figs. 5, 8."""
    a, b = duties
    delta = .5 * (a + b - 1)
    if mode == "I_IndiPWM_SFR":
        A, B = a - delta, b - delta
        mid = 1 - .5 * max(A, B) - max(delta, 0)
        span = ((1 - delta, 1.) if delta > 0 else (.5, .5 - delta))
        shared = span[0] <= tau < span[1]
        return tuple((mid - x/2 <= tau < mid + x/2) ^ shared for x in (A, B))
    tri = abs(2*tau - 1)
    shared = False
    if mode == "I_IndiPWM":
        first = max(a, b) if delta > 0 else min(a, b)
        shared = (tri < first) ^ (tri < first - delta)
        a, b = a - delta, b - delta
    return (tri < a) ^ shared, (tri < b) ^ shared

def bench(p, mode, Lload=None, zero=False):
    n, C, Larm, Rarm = p["N"], p["C_F"], p["Larm_H"], p["Rarm_ohm"]
    Vdc, Rload = p["Vdc_V"], p["Rload_ohm"]
    Lload = p["Lload_H"] if Lload is None else Lload
    dt, fs = p["dt_s"], p["fc_Hz"]
    w, Vac = 2*pi*p["f_Hz"], .5*p["M"]*Vdc
    per_carrier = round(1/(fs*dt))
    assert abs(per_carrier*dt*fs - 1) < 1e-10
    l_o = Lload + Larm/2
    r_o = Rload + Rarm/2
    i_peak = Vac/hypot(r_o, w*l_o)
    io = 0. if zero else -i_peak*sin(atan2(w*l_o, r_o))
    ic = 0. if zero else i_peak**2*r_o/(2*Vdc)
    caps = [np.full(n, Vdc/n), np.full(n,Vdc/n)]
    d_c, d_o, h_C = 4*Larm/dt, 2*l_o/dt, dt/(2*C)
    rows = []
    changes = 0
    prev_sets = ((), ())

    def sample(t, internal, io, ic):
        port = Rload*io + Lload/l_o*(internal - r_o*io)
        return (t, port, internal, io, ic, np.mean(caps[0]), np.mean(caps[1]))

    steps = round(p["duration_s"]/dt)
    for k in range(steps):
        t = k*dt
        if k % per_carrier == 0:
            observed = [Vdc/n, Vdc/n] if mode == "DiPWM" else [np.mean(a) for a in caps]
            ref = Vac*sin(w*t)
            counts = np.clip(np.array([Vdc/2-ref,Vdc/2+ref])/observed, 0., n)
            base = counts.astype(int)
            duties = counts - base
            currents = [ic + io/2, ic - io/2]
            order = [np.argsort(values if i_y >= 0 else -values, kind="stable")
                     for values, i_y in zip(caps, currents, strict=True)]
            choices = [tuple(order[j][:base[j]+g] for g in (0, 1)) for j in range(2)]
        pwm = gates(((k % per_carrier)+.5)/per_carrier, duties, mode)
        U, L = [choices[j][int(pwm[j])] for j in range(2)]
        selected = tuple(tuple(sorted(a)) for a in (U,L))
        if t >= p["analysis_window_s"][0]:
            changes += sum(len(set(old)^set(new)) for old,new in zip(prev_sets,selected,strict=True))
        prev_sets = selected
        iu, il = ic + io/2, ic - io/2
        vu, vl = float(sum(caps[0][U])), float(sum(caps[1][L]))
        diff = (vl-vu)/2
        if not rows:
            rows.append(sample(0., diff, io, ic))
        zu, zl = h_C*len(U), h_C*len(L)
        hu, hl = vu+zu*iu, vl+zl*il
        ru, rl = Rarm+zu, Rarm+zl
        a, b, d = d_c+ru+rl, (ru-rl)/2, d_o+Rload+(ru+rl)/4
        rhs_c = Vdc-hu-hl+d_c*ic+(Vdc-vu-vl-2*Rarm*ic)
        rhs_o = (hl-hu)/2+d_o*io+diff-r_o*io
        det = a*d-b*b
        ic, io = (d*rhs_c-b*rhs_o)/det, (a*rhs_o-b*rhs_c)/det
        caps[0][U] += h_C*(iu+ic+io/2)
        caps[1][L] += h_C*(il+ic-io/2)
        if (k+1) % p["stride"] == 0:
            internal = (float(sum(caps[1][L]))-float(sum(caps[0][U])))/2
            rows.append(sample((k+1)*dt, internal, io, ic))
    elapsed = p["duration_s"]-p["analysis_window_s"][0]
    return np.asarray(rows), changes/(2*n*elapsed)

def indirect_pwm_study(q):
    p = q["frozen_inputs"]
    cases = {m: (m, None, False) for m in MODES}
    cases.update({"I_IndiPWM_SFR_zero_init": ("I_IndiPWM_SFR", None, True),
                  "IndiPWM_L13mH": ("IndiPWM", 1.3*p["Lload_H"], False)})
    values, traces, diagnostics, sensitivity = {}, {}, {}, {}
    for name, (mode, load, zero) in cases.items():
        a, transitions = bench(p, mode, load, zero)
        stats = {k: harmonic_metrics(a[:,0], a[:,j], p["f_Hz"], p["analysis_window_s"]).tolist()
                 for j,k in ((1,"physical_V"),(2,"arm_difference_V"),(3,"phase_current_A"))}
        stats["cell_state_transitions_per_SM_s"] = transitions
        diagnostics[name] = stats
        traces[name] = a
        if name in MODES:
            values[name+"_TableIII"] = stats["physical_V"]
        else:
            sensitivity[name] = stats
        if name in ("I_IndiPWM_SFR", "IndiPWM_L13mH"):
            values[name+"_current_THD50"] = stats["phase_current_A"][0]
    # Duty and switching counts use held carrier samples only for this identity fixture.
    times = (np.arange(20000)+.5)/20000
    errors = {}
    for m in MODES:
        for pair in ((.8,.5),(.4,.1),(.1,.4),(.5,.8)):
            measured = np.asarray([gates(float(t),pair,m) for t in times]).mean(axis=0)
            errors[m+str(pair)] = float(np.max(np.abs(measured-pair)))
    diagnostics["held_carrier_duty_max_absolute_error"] = max(errors.values())
    return values, diagnostics, sensitivity, {}, traces
