"""Negative-sequence KVL and original OVUA solution (Guo, Pal and Jabr)."""

import numpy as np
from scipy.optimize import brentq, minimize


def grid_impedance(scr, ratio):
    return (ratio+1j)/(scr*np.hypot(1,ratio))


def dq_solution(id_, iq, vg, z):
    y = z.real*iq+z.imag*id_
    return np.sqrt(np.maximum(vg**2-y**2,0))+z.real*id_-z.imag*iq, y


def optimal(vg, z, cap, limit):
    need = vg/abs(z)
    if limit >= need:
        return 'O1', 0j, -vg/z
    best = -z.conjugate()/abs(z)*limit
    v, _ = dq_solution(best.real,best.imag,vg,z)
    if cap >= -v*best.real:
        theta, dq_current = 0., best
        stage = 'O2'
    else:
        def active_constraint(angle):
            I = limit*np.exp(1j*angle)
            v, _ = dq_solution(I.real,I.imag,vg,z)
            return v*I.real+cap
        angle = brentq(active_constraint,np.pi/2,np.angle(best),xtol=1e-14)
        dq_current = limit*np.exp(1j*angle)
        v, y = dq_solution(dq_current.real,dq_current.imag,vg,z)
        theta = np.arcsin(y/vg)
        stage = 'O3'
    return stage, v*np.exp(1j*theta), dq_current*np.exp(1j*theta)


def independent_minimum(vg, z, absorption, imax):
    """Minimize directly over rectangular PCC voltage under complete physical constraints."""
    def current(V):
        return (complex(*V)-vg)/z

    def inequalities(V):
        I = current(V)
        return [imax**2-abs(I)**2, (complex(*V)*I.conjugate()).real+absorption]

    full = np.array([vg,0.])
    starts = [full, np.array([0.,0.])] + [
        full + .7*imax*np.array([x.real,x.imag])
        for x in (z*np.exp(1j*ang) for ang in np.arange(8)*np.pi/4)
    ]
    candidates = []
    for init in starts:
        sol = minimize(lambda V: V@V, init, jac=lambda V: 2*V, method='SLSQP',
                       constraints={'type':'ineq','fun':inequalities},
                       options={'ftol':1e-13,'maxiter':100})
        if min(inequalities(sol.x)) >= -1e-8:
            candidates.append(abs(complex(*sol.x)))
    return min(candidates)


def abc(pos, neg, w, t):
    axis = np.exp(2j*np.pi*np.arange(3)/3)
    return np.real(np.exp(1j*w*np.asarray(t))[...,None]*(pos*axis.conj()+np.asarray(neg)[...,None]*axis))
