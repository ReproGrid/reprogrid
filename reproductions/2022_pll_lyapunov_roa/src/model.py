"""Physical PI PLL and the independently normalized Lyapunov model."""

from dataclasses import dataclass
from math import asin,cos,pi,sin,sqrt

import numpy as np
from scipy.optimize import brentq


@dataclass(frozen=True)
class PLL:
    kp: float
    ki: float
    injection_reactance: float
    nominal_frequency: float
    source: float

    @property
    def current_frequency_coefficient(self):
        return self.injection_reactance/self.nominal_frequency

    def physical(self,_,state):
        angle,integral=state
        excitation=self.injection_reactance-self.source*sin(angle)
        speed=(self.kp*excitation+integral)/(1-self.kp*self.current_frequency_coefficient)
        return [speed,self.ki*(excitation+self.current_frequency_coefficient*speed)]

    def dimensionless(self):
        scale=sqrt(self.ki*self.source)
        gamma=self.kp* self.source/scale
        h=self.ki*self.current_frequency_coefficient/scale
        return Model(self.injection_reactance/self.source,gamma,h),scale


@dataclass(frozen=True)
class Model:
    m: float
    gamma: float
    h: float

    def dynamics(self,_,state):
        angle,x=state
        force=self.m-sin(angle)
        return [self.gamma*force+x,force+self.h*x]

    @property
    def sep(self):
        return asin(self.m)

    @property
    def saddle(self):
        return pi-self.sep

    @property
    def c(self):
        return 1-self.gamma*self.h

    def potential(self,angle):
        return self.m*(self.sep-angle)+np.cos(self.sep)-np.cos(angle)

    def lyapunov(self,angle,x):
        return .5*(x-self.h*(angle-self.sep))**2+self.c*self.potential(angle)

    def swing_energy(self,angle,x):
        speed=self.gamma*(self.m-np.sin(angle))+x
        return .5*speed**2+self.c*self.potential(angle)

    def derivative(self,angle):
        f1=self.gamma*(self.m-sin(angle))
        f2=f1+self.h*(angle-self.sep)
        return -self.c/self.gamma*f1*f2

    def region(self):
        def root_fun(angle):
            return self.gamma*(self.m-sin(angle))+self.h*(angle-self.sep)
        if self.h > 0:
            lower=brentq(root_fun,self.saddle-2*pi,self.sep-1e-6)
            upper=brentq(root_fun,self.sep+1e-6,self.saddle)
        else:
            lower,upper=self.saddle-2*pi,self.saddle
        return (lower,upper,min(self.c*self.potential(lower),self.c*self.potential(upper)))
