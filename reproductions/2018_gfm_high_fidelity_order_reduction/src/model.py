"""Full dq electromagnetic and both reduced droop models."""
import numpy as np
from scipy.optimize import brentq


def branch(p,l_km,mult=1.5):
    zb = mult*p["base_peak_phase_v"]**2/p["base_three_phase_va"]
    r = (p["coupling_ohm"]+l_km*p["line_ohm_per_km"])/zb
    l = (p["coupling_h"]+l_km*p["line_h_per_km"])/zb
    w = 2*np.pi*p["nominal_hz"]
    return r,l,w*l,w


def matrices(p, length, kp, kq, rating, mult=1.5):
    r,l,x,w = branch(p,length,mult)
    tau = 1/p["filter_rad_s"]
    scale = rating/(p["base_three_phase_va"]/1000)
    mp,nq = kp*w/scale,kq/scale
    fifth = np.array([[0,1,0,0,0],[0,-1/tau,0,-mp/tau,0],[0,0,-1/tau,0,nq/tau],
                      [0,0,1/l,-r/l,w],[1/l,0,0,-w,-r/l]])
    z = complex(r,x)
    g,b = (1/z).real,-(1/z).imag
    gd,bd = (l/z**2).real,-(l/z**2).imag
    def reduced(gp,bp):
        cap = tau-nq*bp
        dotv = np.array([nq*g,-nq*gp,-1-nq*b])/cap
        dotomega = np.array([-mp*b,mp*bp-1,-mp*g])/tau + mp*gp/tau*dotv
        return np.vstack(([0,1,0],dotomega,dotv))
    return fifth,reduced(gd,bd),reduced(0,0)


def exact_characteristic(p, length, kp, kq, rating, s):
    r,l,x,w = branch(p,length)
    tau = 1/p["filter_rad_s"]
    scale = rating/(p["base_three_phase_va"]/1000)
    mp,nq = kp*w/scale,kq/scale
    z = r+l*s
    d = z*z+x*x
    pol = np.array([[s*(1+tau*s)+mp*x/d,mp*z/d],[-nq*z/d,1+tau*s+nq*x/d]])
    return np.linalg.det(pol)


def boundary(p,length,kq,rating,kind,kmax,mult=1.5):
    def right(kp):
        vals = np.linalg.eigvals(matrices(p,length,kp,kq,rating,mult)[kind])
        return max(vals.real)
    grid = np.geomspace(1e-7,kmax,64)
    vals = np.array([right(k) for k in grid])
    if vals[0]>0:
        return 0.
    idx = np.flatnonzero((vals[1:]>0) & (vals[:-1]<0))
    if len(idx):
        j = idx[0]
        return brentq(right,grid[j],grid[j+1])
    return np.nan
