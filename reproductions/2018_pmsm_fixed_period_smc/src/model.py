"""Three-wire PMSM phases and a sampled edge predictor."""

from math import pi
import numpy as np


def neutral_voltage(inductance,leg,emf,resistance,current):
    lhs=leg-emf-resistance*current
    inv=1/inductance
    return np.dot(lhs,inv)/sum(inv)


def theoretical_period(half_band,vbus,feq):
    return 4*half_band*vbus/(vbus*vbus-feq*feq)


def band_for_period(period,vbus,feq):
    return .25*period*vbus*(1-(feq/vbus)**2)


def switch_decoupling(inductance):
    a,b,c=inductance
    lt=a*b+b*c+c*a
    mat=np.array([[b+c,-c,-b],[-c,a+c,-a],[b*c,a*c,a*b]])
    gain=np.array([[a,0,1],[0,b,1],[-c,-c,1]])
    return mat,gain,lt


class Drive:
    def __init__(self,p,omega,inductance=None,emf_convention="KT"):
        self.p=p
        self.w=omega
        self.r=p["phase_resistance_ohm"]
        self.v=p["bus_half_voltage_v"]
        self.l=np.asarray(inductance if inductance is not None else [p["phase_inductance_h"]]*3)
        self.l_hat=p["phase_inductance_h"]
        self.q_peak=p["rated_torque_nm"]/p["torque_constant_nm_per_a"]
        f=p["torque_constant_nm_per_a"]/(1.5*p["pole_pairs"])
        ke=p["back_emf_constant_v_per_krpm"]/(1000*2*pi/60*p["pole_pairs"])
        self.flux=f if emf_convention=="KT" else ke
        self.offset=2*pi*np.arange(3)/3

    def reference(self,time,sign):
        theta=self.w*time-self.offset
        cos=np.cos(theta)
        return sign*self.q_peak*cos,-sign*self.q_peak*self.w*np.sin(theta),self.w*self.flux*cos

    def derivative(self,time,current,command):
        emf=self.w*self.flux*np.cos(self.w*time-self.offset)
        leg=self.v*command
        vn=neutral_voltage(self.l,leg,emf,self.r,current)
        return (leg-emf-self.r*current-vn)/self.l

    def integrate(self,t,dt,current,command):
        start=self.derivative(t,current,command)
        return current+dt*self.derivative(t+.5*dt,current+.5*dt*start,command)
