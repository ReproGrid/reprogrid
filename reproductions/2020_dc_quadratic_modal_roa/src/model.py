"""Published decoupled modal equations, with both printed alternatives retained."""
import numpy as np
from scipy.integrate import solve_ivp


def rhs_cartesian(lam, coeff, state):
    x, y = state
    return np.array([lam[0]*x-lam[1]*y,lam[1]*x+lam[0]*y]) + np.asarray(coeff)@np.array([x*x,x*y,y*y])


def convert_paired_coeffs(complex_pairs):
    a,b,c = map(lambda v: complex(*v), complex_pairs)
    z = np.array([a+b+c,2j*(a-c),-a+b-c])
    return np.array([z.real,z.imag])


def complex_rhs(lam, complex_pairs, state):
    z = complex(*state)
    a,b,c = map(lambda v: complex(*v), complex_pairs)
    out = complex(*lam)*z + a*z*z+b*abs(z)**2+c*z.conjugate()**2
    return np.array([out.real,out.imag])


def integrate(rhs, start, duration, bound, method="DOP853"):
    def escaped(_time, state):
        return np.linalg.norm(state)-bound
    escaped.terminal = True
    return solve_ivp(lambda _t,y:rhs(y), (0,duration), start, events=escaped, dense_output=True,
                     max_step=.001, rtol=1e-10, atol=1e-10, method=method)


def trace(sol, points=501):
    time = np.linspace(0, sol.t[-1], points)
    state = sol.sol(time).T
    return np.c_[state,time,np.linalg.norm(state,axis=1)]


def reverse_cycle(rhs):
    backwards = integrate(lambda state:-rhs(state), [12,0], .26, 1200)
    samples = trace(backwards, 5201)
    cross = np.where((samples[:-1,1]>=0) & (samples[1:,1]<0) & (samples[1:,0]>0))[0]
    if len(cross) < 3:
        raise ValueError("Reverse orbit lacks three Poincare crossings")
    crossings = []
    for idx in cross[-3:]:
        a,b = samples[idx:idx+2]
        crossings.append(a[0]+(b[0]-a[0])*(-a[1])/(b[1]-a[1]))
    return samples[cross[-2]:cross[-1]+1,:2], crossings
