"""Single converter SR/SSR equations and independent state realization."""
import numpy as np
from numpy.polynomial import Polynomial


def physical(cfg,scr,xr,rf,filter_included=True):
    t=cfg["table_iv"]
    w=2*np.pi*t["grid_hz"]
    react=1/scr
    fil=w*t["lf_h"]/t["zbase_ohm"] if filter_included else 0
    r=react/xr+rf
    x=react+fil
    return w,r,x,x/w


def state(cfg,scr,xr,rf,droop,lp,rv,hp,filter_included=True):
    w,r,x,l=physical(cfg,scr,xr,rf,filter_included)
    e,vg=cfg["assumptions"]["nominal_magnitudes_pu"]
    kp=w*droop
    j=np.array([[0,-1],[1,0]])
    n=3+bool(lp)+2*bool(rv)
    def rhs(z,pref):
        i=z[:2]
        theta=z[2]
        measured=vg*i[0]
        lp_diff=[]
        if lp:
            measured=z[3]
            lp_diff=[2*np.pi*lp*(vg*i[0]-measured)]
        ihp=0
        vr_diff=[]
        if rv:
            lp_current=z[-2:]
            ihp=rv*(i-lp_current)
            vr_diff=2*np.pi*hp*(i-lp_current)
        di=(np.array([0,e])*theta-r*i-x*(j@i)-ihp)/l
        return np.r_[di,kp*(pref-measured),lp_diff,vr_diff]
    mat=np.column_stack([rhs(v,0) for v in np.eye(n)])
    return mat,rhs(np.zeros(n),1)


def characteristic(cfg,scr,xr,rf,droop,lp,rv,hp,with_filter=True):
    w,r,x,l=physical(cfg,scr,xr,rf,with_filter)
    e,vg=cfg["assumptions"]["nominal_magnitudes_pu"]
    s=Polynomial([0,w])
    h=s+2*np.pi*hp if rv else Polynomial([1])
    g=(l*s+r)*h+rv*s
    k=w*droop*vg*e*x
    p=s*(g*g+x*x*h*h)
    if lp:
        wcut=2*np.pi*lp
        p=p*(s+wcut)+k*wcut*h*h
    else:
        p=p+k*h*h
    return p.roots()*w


def low_frequency_roots(cfg,scr,xr,rf):
    w,r,x,l=physical(cfg,scr,xr,rf)
    f=cfg["figures_7_10"]
    k=w*f["kp_lpf_pu"]/x
    wc=2*np.pi*f["lpf_hz"]
    return np.roots([1,wc,k*wc])
