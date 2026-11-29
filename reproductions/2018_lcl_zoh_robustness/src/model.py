"""LCL grid-current and PCC paths, in parametric and sampled form."""

import numpy as np
from numpy.polynomial import Polynomial
from scipy.linalg import expm


Z = Polynomial([0,1])


def resonance(filter_, lg):
    l1, l2, c = (filter_[x] for x in ("l1_h","l2_h","c_f"))
    return np.sqrt((l1+l2+lg)/(l1*(l2+lg)*c))


def transfer_data(filter_,lg):
    w = resonance(filter_,lg)
    ts = 1/filter_["sampling_hz"]
    l_total = filter_["l1_h"]+filter_["l2_h"]+lg
    cosine = np.cos(w*ts)
    pair = Z**2-2*cosine*Z+1
    current = ((ts/l_total)*pair-np.sin(w*ts)/(w*l_total)*(Z-1)**2)
    pcc = (lg/l_total)*(Z+1)*(1-cosine)
    return current,pcc,pair


def polynomial(filter_,lg,gain,ff,ticks=1,ki=0.0,f0=50.0):
    current,pcc,pair = transfer_data(filter_,lg)
    feedback = (Z-1)*(Z**ticks*pair-ff*pcc)
    if ki == 0:
        return feedback+gain*current
    ts = 1/filter_["sampling_hz"]
    angle = 2*np.pi*f0*ts
    resonant_den = Z**2-2*np.cos(angle)*Z+1
    pr = gain*resonant_den + ki*np.sin(angle)/(4*np.pi*f0)*(Z**2-1)
    return feedback*resonant_den+pr*current


def p_only_limit(filter_,lg):
    ts = 1/filter_["sampling_hz"]
    w = resonance(filter_,lg)
    cosine = np.cos(w*ts)
    l_sum = filter_["l1_h"]+filter_["l2_h"]+lg
    return w*l_sum*(1-2*cosine)/(np.sin(w*ts)+w*ts*(1-2*cosine))


def independent_sampled(filter_,lg,gain,ff,ticks=1):
    """Exact ZOH from three circuit states, plus digital delay register."""
    l1, l2, c = (filter_[x] for x in ("l1_h","l2_h","c_f"))
    lp = l2+lg
    a = np.array([[0,-1/l1,0],[1/c,0,-1/c],[0,1/lp,0]])
    b = np.array([1/l1,0,0])
    augmented = np.zeros((4,4))
    augmented[:3,:3] = a
    augmented[:3,3] = b
    step = expm(augmented/filter_["sampling_hz"])
    g = np.zeros((3+ticks,3+ticks))
    g[:3,:4] = step[:3]
    g[3:-1,4:] = np.eye(ticks-1)
    g[-1,:3] = [0,ff*lg/lp,-gain]
    return g


def jury_cubic(poly):
    a3,a2,a1,a0 = poly.coef
    b2 = a3*a3-a0*a0
    b0 = a3*a1-a0*a2
    return bool(abs(a3)<a0 and poly(1)>0 and poly(-1)<0 and abs(b2)>abs(b0))
