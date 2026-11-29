from math import cos, hypot, pi, sqrt

import numpy as np


def tank(p):
    w = 2*pi*p['freq_Hz']
    return w,p['epsilon']/w,1/(p['epsilon']*w)


def linear_channels(p,f):
    w,L,C=tank(p)
    s=2j*np.pi*np.asarray(f)
    z=p['Rg_ohm']+s*p['Lf_H']
    common=z*(1+s*s*L*C)+p['ki']*p['kv']*s*L
    return np.array([s*L*z/common,w*L*z/common])


def state_realization(p):
    w,L,C=tank(p)
    return np.array([[0,-w,-p['ki']/C],[w,0,0],
                     [p['kv']/p['Lf_H'],0,-p['Rg_ohm']/p['Lf_H']]]),np.array([1/C,0,0])


def tddz(x,y,amp,conductance):
    fraction=min(1.,max(0.,(hypot(x,y)/amp-.95)/.10))
    return conductance*(2*fraction-1)*x


def classic(x,phi,sigma):
    if x>phi:
        return sigma*(x-2*phi)
    if x < -phi:
        return sigma*(x+2*phi)
    return -sigma*x


def oscillator(p,eps_sigma,shape,threshold):
    w=2*pi*p['freq_Hz']
    C=p['sigma_S']/(eps_sigma*w)
    if shape=='TDDZ':
        damp=lambda x,y:tddz(x,y,p['Vref_V'],p['sigma_S'])
    else:
        damp=lambda x,y:classic(x,threshold,p['sigma_S'])
    return lambda t,z:(-w*z[1]-damp(*z)/C,w*z[0])


def connected(p,pref,qref,vmin,vg,voltage_limit):
    w,_,C=tank(p)
    ki,kv=p['ki'],p['kv']
    vg_amp=p['Vgrid_peak']
    R,L=p['Rg_ohm'],p['Lf_H']
    vdc=p['Vdc_V']
    def derivative(t,z):
        x,y,i=z
        vc=kv*x
        actual=max(-vdc,min(vdc,vc)) if voltage_limit else vc
        g=tddz(x,y,p['Vref_V'],p['sigma_S'])
        current_ref=(2/kv)*(pref*x+qref*y)/max(x*x+y*y,vmin*vmin)
        return np.array([-w*y+(ki*(current_ref-i)-g)/C,w*x,
                         (actual-vg*vg_amp*cos(w*t)-R*i)/L])
    return derivative


def sampled_run(fun,t,z,delta):
    output=np.empty((len(t),len(z)))
    previous=None
    for n,point in enumerate(t):
        if previous is not None:
            k1=fun(previous,z)
            k2=fun(previous+delta/2,z+delta*k1/2)
            k3=fun(previous+delta/2,z+delta*k2/2)
            k4=fun(point,z+delta*k3)
            z=z+delta*(k1+2*k2+2*k3+k4)/6
        output[n]=z
        previous=point
    return output
