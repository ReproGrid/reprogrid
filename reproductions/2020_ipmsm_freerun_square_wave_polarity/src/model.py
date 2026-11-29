"""Original injected-vector geometry and the polarity accumulation calculation."""
import numpy as np
from scipy.integrate import solve_ivp


def rotation(phi):
    return np.array([[np.cos(phi),-np.sin(phi)],[np.sin(phi),np.cos(phi)]])


def frozen(p, delta):
    voltage_step = p['HF_V'] / p['sampling_Hz']
    inverse_l = np.diag([1 / p['Ld_H'], 1 / p['Lq_H']])
    return rotation(-delta) @ inverse_l @ rotation(delta) @ np.array([voltage_step, 0.])

def finite_speed(p,delta,Rs,rpm):
    Je=2*np.pi*rpm*p['pole_pairs']/60
    ld,lq=p['Ld_H'],p['Lq_H']
    h=1/p['sampling_Hz']
    A=np.array([[-Rs/ld,Je*lq/ld],[-Je*ld/lq,-Rs/lq]])
    def drive(t,increment):
        volt=p['HF_V']*np.array([np.cos(delta-Je*t),np.sin(delta-Je*t)])
        return A@increment+volt/np.array([ld,lq])
    solved=solve_ivp(drive,(0,h),[0.,0.],rtol=1e-11,atol=2e-13)
    return rotation(-delta+Je*h)@solved.y[:,-1]


