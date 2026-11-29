import ctypes
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.interpolate import RegularGridInterpolator


def resistance(p,T):
    return p['field_R_20C_ohm']*(1+p['copper_alpha_per_C']*(T-20))


def lossless(p,d,T):
    ratio=np.sqrt(p['secondary_L_H']/p['primary_L_H'])
    I=8/np.pi**2*ratio*p['Vdc_V']/resistance(p,T)*np.sin(np.pi*d/2)
    return np.asarray([I,I*I*resistance(p,T)/p['Vdc_V']])


class PhysicalExciter:
    def __init__(self):
        self.directory=tempfile.TemporaryDirectory(prefix='brushless-switches-')
        location=Path(self.directory.name)/'exciter.so'
        source=Path(__file__).with_name('hf_exciter.cpp')
        subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC',str(source),'-o',str(location)],check=True)
        library=ctypes.CDLL(str(location))
        self.evaluate=library.evaluate
        array=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
        self.evaluate.argtypes=[array,ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.c_int,array]
        self.evaluate.restype=None

    def run(self,p,d,T,C,points,settle,measured,bridge_pair_R=0.):
        q=np.array([p['Vdc_V'],p['fs_Hz'],p['primary_R_ohm']+bridge_pair_R,p['secondary_R_ohm'],
                    p['primary_L_H'],p['secondary_L_H'],p['mutual_H'],p['diode_threshold_V'],p['diode_R_ohm'],
                    C,p['field_L_H'],resistance(p,T)],dtype=np.float64)
        out=np.zeros(8)
        self.evaluate(q,d,points,settle,measured,out)
        return out


def mapping(Taxis,Daxis,grid):
    return RegularGridInterpolator((Taxis,Daxis),grid,bounds_error=True)


def duty_at(t,p,s):
    before=s['nominal_ramp_s']
    tt=np.array([0,.5-before,.5,2.5-before,2.5,4.5-before,4.5,6.5-before,6.5,8])
    dd=np.array([0,0,p['max_duty'],p['max_duty'],.5,.5,p['max_duty'],p['max_duty'],.5,.5])
    return np.interp(t,tt,dd)


def observe(p,s,mapped,T0,gain,Hz):
    dt=1/Hz
    t=dt*np.arange(round(8/dt)+1)
    duty=duty_at(t,p,s)
    taps=np.ones(p['moving_average_samples'])/p['moving_average_samples']
    delayed_duty=np.clip(np.convolve(duty,taps)[:len(duty)],0,p['max_duty'])
    exact_curr=0.; T=T0
    smooth_field=0.; smooth_dc=0.
    T_hat=s['initial_T_hat_C']
    measured=np.zeros(len(t))
    accum=0.
    data=np.empty((len(t),8))
    for j,(now,d,ds) in enumerate(zip(t,duty,delayed_duty)):
        current,end_dc=mapped([[T,d]])[0,:2]
        rf=resistance(p,T)
        tau=p['field_L_H']/rf
        dot_i=(current-exact_curr)/tau
        loss=max(0.,end_dc*p['Vdc_V']-current*current*rf)
        instantaneous=(exact_curr*rf*current+loss)/p['Vdc_V']
        measured[j]=instantaneous
        accum+=instantaneous-(measured[j-len(taps)] if j>=len(taps) else 0.)
        mean=accum/len(taps)
        ref_if,ref_idc=mapped([[T_hat,ds]])[0,:2]
        data[j]=[now,d,T,T_hat,exact_curr,smooth_field,mean,smooth_dc]
        exact_curr+=dt*dot_i
        T+=dt*rf*exact_curr**2/p['thermal_C_J_K']
        smooth_field+=dt*(ref_if-smooth_field)*s['field_shape_per_s']
        smooth_dc+=dt*(ref_idc-smooth_dc)*s['dc_shape_per_s']
        if now>=.5:
            T_hat=np.clip(T_hat+dt*gain*(mean-smooth_dc),20,200)
    return data
