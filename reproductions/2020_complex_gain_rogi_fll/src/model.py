import numpy as np


def cartesian(x,input_voltage,k,imag,lam):
    v=complex(*x[:2])
    error=input_voltage-v
    rate=1j*x[2]*v+complex(k,imag)*error
    dw=lam*(v.conjugate()*input_voltage).imag/abs(v)**2
    return np.array([rate.real,rate.imag,dw])


def polar(x,v_amp,v_phase,k,imag,lam):
    amp,phase,speed=x
    err=v_phase-phase
    d=v_amp*np.cos(err)-amp
    q=v_amp*np.sin(err)
    return np.array([k*d-imag*q,speed+(k*q+imag*d)/amp,lam*q/amp])


def equations(k,imag,lam):
    return np.array([[-k,imag,0],[-imag,-k,1],[0,-lam,0]]),np.array([[k,-imag],[imag,k],[0,lam]])


def fll_filter(freq,p,kprime):
    return complex(p['k'],kprime)/(2j*np.pi*(freq-p['base_Hz'])+complex(p['k'],kprime))

