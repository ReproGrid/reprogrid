"""Solve a fixed-sector implementation of (7), (9), (12) and (13) for Figure 4.

Usage: python dispatch14.py --solve 0.4 > sector.json
       python dispatch14.py --audit sector.json

The gain multiplies Pload/10000 S. The original sector direction and solver
tolerances are unpublished. The normalized state coordinates are the half
widths of the requested box. Node 7 has one composite 1 mF capacitor.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
try:
    from network14 import edges, generators, loads, operating
except ImportError:
    from roa14_network import edges, generators, loads, operating


def circuit():
    K = np.zeros((20, 14))
    for row, (left, right) in enumerate(edges):
        K[row, left - 1] = 1
        K[row, right - 1] = -1
    g = np.array(generators) - 1
    l = np.array(loads) - 1
    shunt = np.zeros(14)
    shunt[g] += 10
    shunt[l] += 0.2
    G = 10 * K.T @ K + np.diag(shunt)
    power = np.array([5000 if k in (2, 3, 6) else 10000 for k in loads])
    A = np.block([[-np.eye(20) * .1, -K], [K.T, -np.diag(shunt)]])
    D = np.r_[np.full(20, .0008), np.full(14, .001)]
    widths = np.r_[np.full(20, 30.), np.full(14, 90.)]
    # Transform to z=W^-1 dx and millisecond time. Splitting the known
    # scalar in the uncertainty channels leaves the same scalar multiplier.
    F = (A / D[:, None]) * widths[None, :] / widths[:, None] / 1000
    B = np.eye(34)[:, 20 + l]
    C = B.T
    return F, B, C, G, K, l, g, power


def direction(powers, label):
    if label == 'mixed-bus':
        return np.where(powers == 5000, 4., 1.)
    if label == 'load-power':
        return powers / 10000
    raise ValueError(label)


def solve(beta, feasibility=False, sector='load-power'):
    import cvxpy as cp
    F, B, C, _, _, _, _, powers = circuit()
    h = beta * direction(powers, sector)
    n = len(F)
    # Q = 34 P in normalized coordinates, which reduces solver scaling.
    Q = cp.Variable((n, n), symmetric=True)
    gamma = cp.Variable(n)
    tau = cp.Variable(nonneg=True)
    right = Q @ B + 0.5 * tau * (C.T * h)
    L = cp.bmat([[Q @ F + F.T @ Q + Q / 1000, right],
                 [right.T, -tau * np.eye(len(h))]])
    # A strict interior margin permits a direct post-solve eigenvalue audit.
    margin = 2e-6
    constraints = [Q >> 1e-4 * np.eye(n), cp.diag(gamma) >> Q,
                   cp.sum(gamma) <= n, L << -margin * np.eye(n + len(h))]
    objective = cp.Maximize(cp.lambda_min(Q) if feasibility else cp.log_det(Q))
    task = cp.Problem(objective, constraints)
    try:
        task.solve(solver='CLARABEL', max_iter=110, max_threads=2,
                   tol_gap_abs=1e-6, tol_gap_rel=1e-6, tol_feas=5e-8)
    except cp.error.SolverError:
        task.solve(solver='SCS', eps=2e-6, max_iters=45000)
    if Q.value is None:
        raise ArithmeticError(task.status)
    return dict(beta=beta, direction=sector, h=h.tolist(), Q=Q.value.tolist(), gamma=gamma.value.tolist(),
                tau=float(tau.value), solver_status=task.status, solver=task.solver_stats.solver_name,
                objective='maximize minimum eigenvalue' if feasibility else 'maximize log determinant',
                definition='Q=34P in half-width-normalized coordinates. Time in ms. One composite 1 mF capacitor at each bus.')


def certificates(data):
    F, B, C, _, _, _, _, power = circuit()
    Q, h, t, gamma = (np.asarray(data[k]) for k in ('Q', 'h', 'tau', 'gamma'))
    assert np.max(abs(h - data['beta'] * direction(power, data.get('direction','load-power')))) < 1e-14
    assert np.max(abs(Q - Q.T)) < 1e-11 and t > 0
    right = Q @ B + 0.5 * t * (C.T * h)
    m = np.block([[Q @ F + F.T @ Q + Q / 1000, right],
                  [right.T, -t * np.eye(len(h))]])
    lam_min = float(np.linalg.eigvalsh(Q)[0])
    worst = float(np.linalg.eigvalsh(m)[-1])
    gap = float(np.linalg.eigvalsh(np.diag(gamma) - Q)[0])
    # Add a uniform diagonal cushion to the outer cover then jointly rescale.
    cushion = max(0, -gap) + 1e-8
    factor = 1 / max(1, float(np.sum(gamma + cushion) / len(Q))) / (1 + 1e-9)
    Q_final = Q * factor
    assert lam_min > 1e-6 and worst < -1e-8
    assert np.linalg.eigvalsh(np.diag((gamma + cushion)*factor)-Q_final)[0] > 1e-11
    assert sum((gamma+cushion)*factor) < len(Q)
    delta = 90 * np.sqrt(np.diag(C @ np.linalg.solve(Q_final / 34, C.T)))
    lower = (delta + np.sqrt(delta**2 + 4 * power / h)) / 2
    return dict(minimum_Q_eigenvalue=lam_min, max_block_eigenvalue=worst,
                cover_rescale=factor, load_radii_V=delta.tolist(),
                minimum_equilibrium_load_voltage_V=lower.tolist())


def dispatch(lower):
    _, _, _, Y, K, li, gi, power = circuit()
    low = np.array(lower) / 500
    def split(x):
        return x[:14], x[14:]
    def balance(x):
        v, u = split(x)
        amps = Y @ (500 * v)
        amps[gi] -= 5000 * u
        amps[li] += power / (500 * v[li])
        return amps / 200
    def jac(x):
        v, _ = split(x)
        J = Y.copy()
        J[li, li] -= power / (500 * v[li])**2
        return np.c_[2.5 * J, -25 * np.eye(14)[:,gi]]
    def generation(x):
        v, u = split(x)
        return 25 * u * (u - v[gi])
    def dgen(x):
        v, u = split(x)
        return np.c_[-25*u[:,None]*np.eye(14)[gi], np.diag(25*(2*u-v[gi]))]
    def objective(x):
        # Equivalent positive convex network losses plus total CPL power
        # on the power-balance manifold. Use per-unit cost for conditioning.
        v, u = split(x)
        return np.sum(power)/1e5 + 25*(np.sum((K @ v)**2)+np.sum((u-v[gi])**2)) + .5*np.sum(v[li]**2)
    op=operating()
    x0=np.r_[op['volts'],op['source_commands_V']]/500
    lo=np.full(19,.9);lo[li]=np.maximum(lo[li],low)
    if np.max(lo)>1.1:
        return dict(feasible=False,reason='Certified voltage floor exceeds upper constraint',peak_floor_V=float(500*np.max(lo)))
    result=minimize(objective,x0,method='SLSQP',bounds=list(zip(lo,np.full(19,1.1))),
        constraints=[dict(type='eq',fun=balance,jac=jac),
                     dict(type='ineq',fun=generation,jac=dgen),
                     dict(type='ineq',fun=lambda x:3-generation(x),jac=lambda x:-dgen(x))],
        options=dict(ftol=2e-12,maxiter=350))
    x=result.x;v,u=split(x)
    violation=max(float(np.max(abs(balance(x)))),float(np.max(lo-x)),float(np.max(generation(x)-3)),float(-min(generation(x))))
    feasible=bool(result.success and violation<1e-7)
    if not feasible:return dict(feasible=False,reason=result.message,max_violation_pu=violation)
    assert abs(sum(generation(x))-objective(x))<1e-7
    native=operating(coefficients=u.tolist())
    assert np.max(abs(np.array(native['volts'])-v*500))<1e-6
    return dict(feasible=True,source_commands_pu=u.tolist(),bus_voltages_pu=v.tolist(),source_powers_pu=generation(x).tolist(),
                total_generation_kW=float(np.sum(generation(x))*100),power_balance_error_A=float(np.max(abs(balance(x)))*200),
                peak_violation_pu=violation,objective='Sum of five source powers with equal cost. Local constrained optimum.',
                V13_pu=native['V13_pu'],I23_pu=native['I23_pu'])


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--solve',type=float)
    group.add_argument('--audit',type=Path)
    p.add_argument('--feasibility',action='store_true')
    p.add_argument('--direction',choices=['load-power','mixed-bus'],default='load-power')
    args=p.parse_args()
    if args.solve is not None:
        data=solve(args.solve,args.feasibility,args.direction)
    else:data=json.loads(args.audit.read_text())
    cert=certificates(data)
    data['certificate']=cert
    data['dispatch']=dispatch(cert['minimum_equilibrium_load_voltage_V'])
    print(json.dumps(data,indent=2,allow_nan=False))
