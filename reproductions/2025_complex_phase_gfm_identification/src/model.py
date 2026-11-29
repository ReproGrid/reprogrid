"""Independent discrete-time implementation of the complex-phase normal form."""
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
from scipy.optimize import minimize
from scipy.signal import dlsim

ROOT = Path(__file__).resolve().parents[1]


def load_original():
    root = ROOT/'data'
    manifest = json.loads((root/'manifest.json').read_text())
    for filename, expected in manifest['files'].items():
        if sha256((root/filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Data checksum mismatch for {filename}.')
    return root, json.loads((root/'models.json').read_text()), manifest

def read_case(root, case):
    with np.load(root/(case['name']+'.npz'), allow_pickle=False) as archive:
        t,d,q,id_,iq,p,qref,nu,dp,dq = archive['signals'].T
    v = d + 1j*q
    S = v*np.conj(id_+1j*iq)
    u = np.column_stack([nu, dp, dq])
    integral_inputs = np.column_stack([abs(v)**2-1, S.real-p, S.imag-qref])
    input_error = np.max(abs(u-integral_inputs))
    sample_error = np.max(abs(np.diff(t)-(t[1]-t[0])))
    return t, v, u, input_error, sample_error


def matrices(p, n):
    p = np.asarray(p)
    D = p[:6].reshape(3, 2).T
    B = p[6:6+3*n].reshape(n, 3)
    A = p[6+3*n:6+3*n+n*n].reshape(n, n)
    C = p[-2*n:].reshape(2, n)
    return A, B, C, D


def accumulated_frequency(eta, dt):
    return np.r_[0j, dt*np.cumsum(eta[1:])]


def split_dynamics(u, dt, matrices):
    A, B, C, D = matrices
    n = len(A)
    x = np.zeros((len(u), n))
    slope = np.empty((len(u), 2, n))
    basis = np.eye(n)
    for k in range(len(u)):
        slope[k] = C @ basis
        if k < len(u)-1:
            x[k+1] = A @ x[k] + B @ u[k]
            basis = A @ basis
    eta = x @ C.T + u @ D.T
    base = accumulated_frequency(eta[:,0]+1j*eta[:,1], dt)
    H = np.vstack([np.zeros((1,n)), dt*np.cumsum(slope[1:,0]+1j*slope[1:,1], axis=0)])
    return base, H


def initialize(base, H, v, end):
    """Only infer x[0]; A, B, C, D stay exactly as deposited."""
    U, singular, Vh = np.linalg.svd(np.vstack([H[:end].real,H[:end].imag]), full_matrices=False)
    active = singular > singular[0]*1e-10
    scale = Vh[active].T / singular[active]
    directions = H[:end] @ scale
    observed = np.log(abs(v[:end]/v[0])) + 1j*np.unwrap(np.angle(v[:end]/v[0]))
    err = observed-base[:end]
    x = U[:,active].T @ np.r_[err.real,err.imag]
    initial = v[0]*np.exp(base[:end])

    def loss(z):
        z = directions @ z
        pred = initial*np.exp(np.clip(z.real,-80,80)+1j*z.imag)
        diff = pred-v[:end]
        length = np.sqrt(abs(diff)**2+1e-20)
        grad = np.real((diff.conj()/length*pred) @ directions)
        return length.mean(), grad/len(diff)

    fit = minimize(loss, x, jac=True, method='L-BFGS-B', options={'maxiter':1000,'gtol':1e-13,'ftol':1e-15})
    optimum = fit.x if loss(fit.x)[0] <= loss(x)[0] else x
    return scale @ optimum


def independent_prediction(system, u, dt, x, v0):
    _, output, _ = dlsim((*system, dt), u, x0=x)
    eta = output[:,0] + 1j*output[:,1]
    return v0*np.exp(accumulated_frequency(eta, dt))


def errors(v, predicted, begin=0):
    v = v[begin:]
    e = predicted[begin:]-v
    sse = np.sum(abs(e)**2)
    ed, eq = np.sum(e.real**2), np.sum(e.imag**2)
    sd, sq = np.sum((v.real-v.real.mean())**2), np.sum((v.imag-v.imag.mean())**2)
    return {'RMSE_pu': np.sqrt(sse/len(v)), 'max_error_pu': np.max(abs(e)),
            'R2_d':1-ed/sd, 'R2_q':1-eq/sq, 'R2_dq':1-sse/(sd+sq)}
