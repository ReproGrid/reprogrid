"""Sequence impedance formulas and the declared three-phase circuit."""

from dataclasses import dataclass
from math import asin, factorial, pi, sqrt

import numpy as np
from numpy.polynomial import Polynomial as Poly


SCALE = 2*pi*50
X = Poly([0.,1.])
S = SCALE*X


@dataclass(frozen=True)
class DelayPolynomial:
    base: Poly
    timed: Poly
    delay: float

    def evaluate(self,s):
        x = s/SCALE
        return self.base(x)+self.timed(x)*np.exp(-self.delay*s)

    def rational_roots(self,order):
        tau = self.delay*SCALE
        coefficients = [factorial(2*order-k)*factorial(order)*tau**k/
                        (factorial(2*order)*factorial(k)*factorial(order-k)) for k in range(order+1)]
        denominator = Poly(coefficients)
        numerator = denominator(-X)
        return (self.base*denominator+self.timed*numerator).roots()*SCALE

    def outside_bound(self,radius):
        # Triangle inequality relative to the leading undelayed term on the RHP.
        # Both remaining polynomial orders are at most the degree of the base.
        degree = self.base.degree()
        if self.timed.degree()>degree:
            return np.inf
        base = sum(abs(c)*radius**(k-degree) for k,c in enumerate(self.base.coef[:-1]))
        delayed = sum(abs(c)*radius**(k-degree) for k,c in enumerate(self.timed.coef))
        return float((base+delayed)/abs(self.base.coef[-1]))


@dataclass(frozen=True)
class SequenceImpedance:
    numerator: DelayPolynomial
    denominator: DelayPolynomial

    def value(self,s):
        return self.numerator.evaluate(s)/self.denominator.evaluate(s)

    def output_characteristic(self,grid):
        znum,zden = grid
        n,d = self.numerator,self.denominator
        return DelayPolynomial(n.base*zden+d.base*znum,n.timed*zden+d.timed*znum,n.delay)


class Converter:
    def __init__(self,table_i,table_ii):
        self.p,self.c = table_i,table_ii
        self.omega = 2*pi*table_i["fundamental_hz"]
        self.v = sqrt(2)*table_i["v_phase_rms_v"]
        self.i = sqrt(2)*table_i["p_set_w"]/(3*table_i["v_phase_rms_v"])
        self.cutoff = 2*pi*table_i["measurement_filter_hz"]
        self.ts = 1/table_i["switching_hz"]
        self.gain = table_i["vdc_v"]/2

    def power_angle(self,kvl):
        if kvl:
            return float(np.angle(self.v+1j*self.omega*self.p["Lf_h"]*self.i))
        return asin(self.p["p_set_w"]*self.omega*self.p["Lf_h"]/(self.p["internal_e_rms_v"]*self.v))

    def vsg(self,seq,kvl=False):
        p = self.p
        phase = self.power_angle(kvl)+pi/2
        u = S-1j*seq*self.omega
        base = (p["J_kg_m2"]*u**2+p["Ddam"]*u)*(1+S/self.cutoff)**2
        c = .75*sqrt(2)*p["internal_e_rms_v"]*np.exp(1j*seq*phase)/self.omega
        return SequenceImpedance(DelayPolynomial(S*p["Lf_h"]*base,Poly([c*self.v]),1.5*self.ts),
                                 DelayPolynomial(base,Poly([c*self.i]),1.5*self.ts))

    def vsg_direct(self,s,seq,kvl=False):
        p = self.p
        u = s-1j*seq*self.omega
        m = 1/(p["J_kg_m2"]*u*u+p["Ddam"]*u)
        k = sqrt(2)*p["internal_e_rms_v"]*np.exp(-1.5*self.ts*s)/(1+s/self.cutoff)**2
        angle = np.exp(1j*seq*(self.power_angle(kvl)+pi/2))
        factor = .75*m*k*angle/self.omega
        return (self.v*factor+s*p["Lf_h"])/(1+self.i*factor)

    def pll_gains(self,label_hz):
        scale = label_hz/20
        return self.c["kp_pll"]*scale,self.c["ki_pll"]*scale**2

    def pll_actual_bandwidth(self,label_hz):
        kp,ki = self.pll_gains(label_hz)
        w_n = sqrt(self.v*ki)
        zeta = self.v*kp/(2*w_n)
        x = 1+2*zeta**2
        return w_n*sqrt(x+sqrt(x*x+1))/(2*pi)

    def tgci(self,seq,label_hz=20,delay_periods=1.5):
        p,c = self.p,self.c
        kp,ki = self.pll_gains(label_hz)
        u = S-1j*seq*self.omega
        pll_num = kp*u+ki
        pll_den = u**2+self.v*pll_num
        flt = 1+S/self.cutoff
        baseline = u*pll_den*flt
        current_pi = c["kp_i"]*u+c["ki_i"]
        current_ctrl = current_pi-1j*seq*c["Kd"]*u
        c1 = (1j*seq*self.omega*p["Lf_h"]*self.i+self.v*(1-self.gain*c["Kf"]))/self.gain
        sensed_pi = (c1*u+self.i*current_ctrl)*pll_num/2
        delay = delay_periods*self.ts
        return SequenceImpedance(DelayPolynomial(S*p["Lf_h"]*baseline,self.gain*current_ctrl*pll_den,delay),
                                 DelayPolynomial(baseline,-self.gain*(c["Kf"]*u*pll_den+sensed_pi),delay))

    def tgci_direct(self,s,seq,label_hz=20,delay_periods=1.5):
        p,c = self.p,self.c
        kp,ki = self.pll_gains(label_hz)
        u = s-1j*seq*self.omega
        p_pll = kp+ki/u
        theta = p_pll/(u+self.v*p_pll)
        f = np.exp(-delay_periods*self.ts*s)/(1+s/self.cutoff)
        h = c["kp_i"]+c["ki_i"]/u
        current_g = h-1j*seq*c["Kd"]
        c1 = (1j*seq*self.omega*p["Lf_h"]*self.i+self.v*(1-self.gain*c["Kf"]))/self.gain
        oriented_modulation = (c1+self.i*current_g)*theta/2
        return ((p["Lf_h"]*s+self.gain*f*current_g)/
                (1-self.gain*f*(c["Kf"]+oriented_modulation)))

    def grid_lg(self,scr):
        p = self.p
        zbase = 3*p["v_phase_rms_v"]**2/p["rated_va"]
        return sqrt((zbase/scr)**2-p["Rg_ohm"]**2)/self.omega

    def grid(self,lg,count):
        """Common mode referred to each converter terminal with each Rf-Cf branch."""
        p = self.p
        line = p["Rline_ohm"]+count*p["Rg_ohm"]+S*(p["Lline_h"]+count*lg)
        cap_num = 1+p["Rf_ohm"]*p["Cf_f"]*S
        return line*cap_num,cap_num+line*p["Cf_f"]*S

    def grid_nodal(self,s,lg,count):
        p = self.p
        zline = p["Rline_ohm"]+s*p["Lline_h"]
        zgrid = p["Rg_ohm"]+s*lg
        yc = (s*p["Cf_f"])/(1+s*p["Cf_f"]*p["Rf_ohm"])
        y = np.array([[yc+1/zline,-1/zline],[-count/zline,count/zline+1/zgrid]])
        return np.linalg.solve(y,[1,0])[0]


def count_rhp(poly,limit_hz,upper):
    """Argument principle on one signed-frequency quadrant of the RHP."""
    limit = 2*pi*limit_hz
    lower,top = (0.,limit) if upper else (-limit,0.)
    high = np.linspace(lower,top,16001)
    fine = np.linspace(0,2*pi*600,10001)*(1 if upper else -1)
    signed = np.unique(np.r_[high,fine])
    epsilon = 1e-6
    path = np.concatenate([
        np.linspace(epsilon+lower*1j,limit+lower*1j,5000,endpoint=False),
        np.linspace(limit+lower*1j,limit+top*1j,5000,endpoint=False),
        np.linspace(limit+top*1j,epsilon+top*1j,5000,endpoint=False),
        epsilon+1j*signed[::-1],
    ])
    z = poly.evaluate(path)
    step = np.angle(z[1:]/z[:-1])
    if np.max(abs(step))>2.9:
        raise RuntimeError("Root count is under-resolved.")
    return int(round(step.sum()/(2*pi)))
