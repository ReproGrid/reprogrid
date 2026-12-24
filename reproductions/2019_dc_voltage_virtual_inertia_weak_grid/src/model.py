"""Conditional d-axis cascade and separate polynomial determinant."""

import numpy as np
from numpy.polynomial import Polynomial


s=Polynomial([0.,1.])


class InertiaLoop:
    def __init__(self,p,lg=None,delay=None,*,current_A):
        self.id0=float(current_A)
        self.p=p
        self.lg=p['lg_h'] if lg is None else lg
        self.lt=self.lg+p['lc_h']
        self.tau=(p['delay_samples'] if delay is None else delay)/p['fs_hz']
        self.w=2*np.pi*p['f_nom_hz']
        self.dcgain=3*p['vd_v']/(2*p['vdc_v']*p['cdc_f'])
        self.inner=Polynomial([p['ki_i'],p['kp_i']])
        self.outer=Polynomial([p['ki_v'],p['kp_v']])
        self.plln=Polynomial([p['ki_pll'],p['kp_pll']])
        self.plld=s*s+p['vd_v']*self.plln
        self.delay=1+s*self.tau
        self.dcl=self.lt*s*s*self.delay+self.inner
        self.qcl=(self.lt*self.delay*self.plld*s*s
                  -self.lg*self.plln*(self.id0*self.inner+p['vd_v']*s)*s
                  +self.inner*self.plld)

    def branch(self,data,km):
        p=self.p
        z=np.asarray(data)
        d=self.delay(z)
        gi=self.inner(z)/z
        gp=1/(self.lt*z)
        pll=self.plln(z)/self.plld(z)
        direct=gi/d*gp/(1+gi/d*gp)
        q=self.lt*gi/d*gp/(self.lt-self.lg/d*pll*(self.id0*gi+p['vd_v'])+self.lt*gi/d*gp)
        theta=self.w*self.lg*q*pll
        correction=((p['kp_pll']-km)*z+p['ki_pll'])/(p['kp_pll']*z+p['ki_pll'])
        transfer=-self.outer(z)/z*direct*(-self.dcgain/z-p['inertia_gain_v_per_rad_s']*z*theta*correction)
        return transfer

    def rational(self,km,enable=True):
        p=self.p
        n=self.outer*self.inner*self.dcgain
        c=s*s*self.dcl
        if not enable or self.lg==0:
            return n,c
        improvement=Polynomial([p['ki_pll'],p['kp_pll']-km])
        n=self.outer*self.inner*(self.dcgain*self.qcl+self.w*self.lg*p['inertia_gain_v_per_rad_s']*self.inner*improvement*s*s)
        return n,c*self.qcl

    def response(self,data,km,enable=True):
        n,d=self.rational(km,enable)
        return n(data)/d(data)

    def poles(self,km,enable=True):
        n,d=self.rational(km,enable)
        return (n+d).roots()
