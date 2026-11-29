"""Conventional and harmonic-state-space DMD using the paper's data models."""
import numpy as np
from scipy.linalg import eigvals, svd


def exact_signal(config):
    fs = config['sample_hz']
    t = np.arange(round(config['duration_s']*fs))/fs
    terms = np.asarray(config['modes'])
    signal = (terms[:,0]*np.exp(t[:,None]*terms[:,1])*np.cos(2*np.pi*t[:,None]*terms[:,2])).sum(axis=1)
    return t,signal


def reduced(X,Y):
    u,s,vh = svd(X,full_matrices=False,check_finite=False)
    tol = s[0]*max(X.shape)*np.finfo(float).eps
    rank = np.count_nonzero(s>tol)
    U, S, Vh = u[:,:rank],s[:rank],vh[:rank]
    P = (Y @ Vh.conj().T) / S
    return U, U.conj().T @ P, P, rank


def conventional(signal, sample_hz, delay_rows):
    w = np.lib.stride_tricks.sliding_window_view(signal,delay_rows+1)
    X,Y = w[:,:-1].T.copy(),w[:,1:].T.copy()
    _,M,_,rank = reduced(X,Y)
    eig = sample_hz*np.log(eigvals(M))
    return eig, X.shape, rank


def snapshots(signal, fs, f0, c):
    p = round(fs/f0)
    windows = signal.reshape(-1,p)
    k = np.arange(-c,c+1)
    coeffs = 2/p*np.fft.fft(windows,axis=1)[:,k%p].T
    return k,coeffs


def harmonic_dmd(signal, fs, f0, c, cutoff, *, variant='published'):
    k, coeff = snapshots(signal,fs,f0,c)
    coeff[abs(coeff)<cutoff] = 0
    N = 2j*np.pi*f0*k
    T = 1/f0
    X = T*(coeff[:,1:]+coeff[:,:-1])
    Y = 2*(coeff[:,1:]-coeff[:,:-1])+N[:,None]*X
    U,M,P,rank = reduced(X,Y)
    active = np.any(abs(coeff)>0,axis=1)
    if variant=='literal_transpose':
        A = U @ (U.T @ P) @ U.T
    elif variant=='unprojected':
        A = P @ U.conj().T
    else:
        A = U @ M @ U.conj().T
    # The omitted exact diagonal block contains only unexcited harmonics.
    F = (A-np.diag(N))[np.ix_(active,active)]
    eig = eigvals(F)
    return 2*eig.real+1j*eig.imag, X.shape, rank, int(active.sum())


def closest(mode_set, true_modes):
    near = [mode_set[np.argmin(abs(mode_set-target))] for target in true_modes]
    return np.asarray(near)


def corrected_frequency_identity(sigma, f, f0):
    """One independent two-harmonic block for a single integer harmonic."""
    w = 2j*np.pi*f
    growth = f0*2*np.tanh(sigma/(2*f0))
    F = np.array([[growth/2-w, growth/2],[growth/2,growth/2+w]],dtype=complex)
    vals = eigvals(F)
    m = vals[np.argmax(vals.imag)]
    return 2*m.real+1j*m.imag
