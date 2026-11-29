"""Energy criterion and two-terminal BTBC capacitor transient."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def charge_threshold(C,vref,p,t):
    return np.sqrt(max(vref*vref-2*t*p/C,0.0))


def charging(C,R,Pi,Pj,t,Vi,Vj):
    if R==0.0:
        if Vi != Vj:
            raise ValueError('Ideal DC short requires equal terminal voltages.')
        voltage=np.sqrt(Vi**2+(Pi+Pj)*t/C)
        return voltage,voltage,np.zeros_like(t)

    def rhs(time,x):
        vi,vj,_=x
        i=(vi-vj)/R
        return [(Pi/vi-i)/C,(Pj/vj+i)/C,i*i*R]

    result=solve_ivp(rhs,[0,t[-1]],[Vi,Vj,0],t_eval=t,method='Radau',rtol=1e-10,atol=1e-10)
    if not result.success:
        raise RuntimeError(result.message)
    return result.y


def numerical_threshold(C,R,Pi,Pj,deadline,vref):
    t=np.array([0,deadline])
    def f(initial):
        _,vj,_=charging(C,R,Pi,Pj,t,initial,initial)
        return vj[-1]-vref
    return brentq(f,max(20,.85*vref),1.1*vref,xtol=1e-9)


def energy_residual(C,Pi,Pj,t,vi,vj,heat):
    energy=.5*C*(vi**2+vj**2)
    return max(abs(energy-energy[0]+heat-(Pi+Pj)*t))
