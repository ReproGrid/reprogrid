"""Original power-measurement VSG without an inner dual-loop regulator."""

import numpy as np
from scipy.optimize import root


def power(voltage, current):
    return 1.5 * voltage * current.conjugate()


def linear_system(cfg, rg, lg, lv, cutoff):
    p = cfg["table_I"]
    r, ell, w = p["rf_ohm"] + rg, p["lf_h"] + lg + lv, p["omega_rad_s"]
    vg = p["grid_rms_v"] * np.sqrt(2 / 3)

    def steady(z):
        v = z[1] * np.exp(1j * z[0])
        s = power(v, (v - vg)/(r + 1j*w*ell))
        return np.array([s.real-p["p_w"], s.imag-p["q_var"]])

    sol = root(steady, [.2, 1.15*vg], tol=1e-11)
    angle, amplitude = sol.x
    v = amplitude * np.exp(1j*angle)
    current = (v - vg)/(r + 1j*w*ell)
    op = np.array([current.real, current.imag, p["p_w"], p["q_var"], angle, 0, amplitude])
    A = np.zeros((7, 7))
    A[:2, :2] = [[-r/ell, w], [-w, -r/ell]]
    wrt_control = np.array([[(-v.imag), v.real/amplitude], [v.real, v.imag/amplitude]])
    i_to_pq = 1.5 * np.array([[v.real, v.imag], [v.imag, -v.real]])
    v_to_pq = 1.5 * np.array([[current.real, current.imag], [-current.imag, current.real]])
    A[:2, 4::2] = wrt_control / ell
    A[2:4, :2] = cutoff * i_to_pq
    A[2:4, 2:4] = -cutoff*np.eye(2)
    A[2:4, 4::2] = cutoff*v_to_pq @ wrt_control
    A[4, 5] = 1
    A[5, 2] = -1/(p["jp"]*w)
    A[5, 5] = -p["dp"]/(p["jp"]*w)
    A[6, 3] = -1/p["jq"]

    def rhs(x):
        i = complex(*x[:2])
        out = x[6]*np.exp(1j*x[4])
        di = (out-vg-(r+1j*w*ell)*i)/ell
        s = power(out, i)
        return np.array([di.real,di.imag,cutoff*(s.real-x[2]),cutoff*(s.imag-x[3]),
                         x[5],(p["p_w"]-x[2]-p["dp"]*x[5])/(p["jp"]*w),(p["q_var"]-x[3])/p["jq"]])

    eps = 1e-6*np.maximum(abs(op), 1)
    d = eps * np.eye(len(op))
    numerical = np.column_stack([(rhs(op+di)-rhs(op-di))/(2*hi) for di,hi in zip(d,eps)])
    err = np.max(abs(A-numerical))/np.max(abs(A))
    return A, op, float(np.max(abs(steady(sol.x)))), float(err)


def return_ratio(A, p, w):
    # Treat delta and E as exogenous to the four-state network + power LPF block.
    s = 1j*w
    driven = np.linalg.solve(s[:,None,None]*np.eye(4)-A[:4,:4], np.broadcast_to(A[:4,4::2],(len(s),4,2)))
    G = driven[:, 2:]
    domega = p["jp"]*p["omega_rad_s"]*s + p["dp"]
    swing = s*domega + G[:,0,0]
    volt = p["jq"]*s + G[:,1,1]
    return G[:,0,1]*G[:,1,0]/(swing*volt)


def critical_ratio(w, ratio, bracket):
    good = (w >= bracket[0]) & (w <= bracket[1])
    ids = np.flatnonzero(good[:-1] & good[1:] & (ratio.imag[:-1]*ratio.imag[1:] <= 0))
    crossings = []
    for i in ids:
        t = -ratio[i].imag/(ratio[i+1].imag-ratio[i].imag)
        x = (1-t)*ratio[i].real+t*ratio[i+1].real
        if x > 0:
            crossings.append([float(w[i]+t*(w[i+1]-w[i])), float(20*np.log10(x))])
    return crossings
