"""Continuous and sampled second-order SOIFO with a frozen electrical center."""

from dataclasses import dataclass
from math import pi

import numpy as np
from scipy.signal import cont2discrete, lfilter


METHODS = ("integrator","lpf","soifo","second_order")


@dataclass(frozen=True)
class Observer:
    w: float
    wc: float
    k: float
    k1: float
    k2: float
    ts: float

    def continuous_transfer(self,s,method):
        x = s/self.w
        if method=="integrator":
            return 1/s
        if method=="lpf":
            return 1/(s+self.wc)
        if method=="soifo":
            return self.k/(self.w*(x*x+self.k*x+1))
        product = self.k1*self.k2
        return product*x/(self.w*(x**4+self.k2*x**3+(2+product)*x*x+self.k2*x+1))

    def physical_state(self,method):
        if method=="integrator":
            return np.array([[0.]]),np.array([[1.]]),np.array([[1.]])
        if method=="lpf":
            return np.array([[-self.wc]]),np.array([[1.]]),np.array([[1.]])
        if method=="soifo":
            return self.w*np.array([[-self.k,-1.],[1.,0.]]),self.w*np.array([[self.k],[0.]]),np.array([[0.,1/self.w]])
        a = self.w*np.array([[0.,-1.,-self.k1,0.],[1.,0.,0.,0.],[self.k2,0.,-self.k2,-1.],[0.,0.,1.,0.]])
        b = self.w*np.array([[self.k1],[0.],[0.],[0.]])
        return a,b,np.array([[0.,0.,0.,1/self.w]])

    def second_order_coefficients(self,channel="flux"):
        """Eqs. (24)–(25); coefficient order is ascending z^-1."""
        h = self.w*self.ts
        u = 2*self.k1*self.k2*h*h
        v = 8*self.k2*h
        w = 4*(2+self.k1*self.k2)*h*h
        x = 2*self.k2*h**3
        y = h**4
        den = 16+v+w+x+y
        a = np.array([den,-64-2*v+2*x+4*y,96-2*w+6*y,-64+2*v-2*x+4*y,16-v+w-x+y])/den
        if channel=="d":
            b = (2*u/den)*np.array([1.,0.,-2.,0.,1.])
        else:
            b = (u*self.ts/den)*np.array([1.,2.,0.,-2.,-1.])
        return b,a

    def sampled(self,emf,method,precision=np.float64):
        """Tustin realization of the physical states at fixed center."""
        dtype = np.complex64 if precision==np.float32 else np.complex128
        a,b,c = self.physical_state(method)
        az,bz,cz,dz,_ = cont2discrete((a,b,c,[[0.]]),self.ts,method="bilinear")
        az,bz,cz,dz = (v.astype(precision) for v in (az,bz[:,0],cz[0],dz[0,0]))
        vec = np.zeros(len(az),dtype=dtype)
        result = np.zeros(len(emf),dtype=dtype)
        for i,u in enumerate(np.asarray(emf,dtype=dtype)):
            result[i] = cz@vec+dz*u
            vec = az@vec+bz*u
        return result

    def direct_sampled(self,emf,precision=np.float64):
        b,a = self.second_order_coefficients()
        value = np.complex64 if precision==np.float32 else np.complex128
        return lfilter(b.astype(precision),a.astype(precision),np.asarray(emf,dtype=value))


def setup(source,omega):
    return Observer(omega,source["lpf_cutoff_rad_s"],source["sogi_k"],source["second_k1"],source["second_k2"],
                    1/source["observer_sampling_hz"])


def operating_signals(config,rpm,load_torque,case):
    motor = config["table_ii"]
    extra = config["assumption_values"]
    source = config["source_conditions"]
    w = (rpm/60)*(2*pi)*motor["pole_pairs"]
    ts = 1/source["observer_sampling_hz"]
    time = np.arange(round(config["numerics"]["waveform_s"]/ts))*ts
    theta = w*time
    position = np.exp(1j*theta)
    flux = motor["psi_f_wb"]*position
    iq = load_torque/(1.5*motor["pole_pairs"]*motor["psi_f_wb"])
    current = 1j*iq*position
    derivative = 1j*w*current
    motor_emf = 1j*w*flux
    voltage = motor["rs_ohm"]*current+motor["ld_h"]*derivative+motor_emf
    resistance = motor["rs_ohm"]
    assumed_derivative = derivative
    if case=="offset_harmonic_and_resistance":
        resistance *= 1+extra["resistance_error_fraction"]
        voltage += complex(*extra["dc_voltage_offsets_v"])
        for order,amp in extra["harmonic_order_relative_emf"]:
            voltage += 1j*w*motor["psi_f_wb"]*amp*np.exp(1j*order*theta)
    elif case=="difference_derivative":
        assumed_derivative = (1-np.exp(-1j*w*ts))*current/ts
    estimated_emf = voltage-resistance*current-motor["ld_h"]*assumed_derivative
    return w,time,flux,estimated_emf
