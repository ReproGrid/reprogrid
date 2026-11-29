"""Complex dq impedance and independent two-axis nodal equations."""

from dataclasses import dataclass
from math import factorial, pi, sin

import numpy as np
from numpy.polynomial import Polynomial
from scipy.optimize import root


@dataclass(frozen=True)
class Circuit:
    fb: float
    zbase: float
    lf: float
    rf: float
    cf: float
    lc: float
    rc: float
    lline: float
    rline: float
    kp_i: float
    ki_i: float
    kp_v: float
    ki_v: float
    fv: float
    fi: float
    xov: float
    vo: float
    vo_angle: float
    io: float
    io_angle: float
    wr: float
    mp: float
    tf_pu: float
    delay_pu: float = 0.
    riv: float = 0.
    gpv: float = 0.
    rov: float = 0.

    def zline(self,x):
        return self.rline + self.lline*(x+1j*self.wr)

    def current_terms(self,x):
        delay = np.exp(-self.delay_pu*x)
        controller = self.kp_i+self.ki_i/x
        zinner = self.rf+self.lf*(x+1j*self.wr)+delay*(controller+self.riv-1j*self.lf)
        return zinner,delay*controller/zinner,(1-self.fv*delay)/zinner

    def inner_parallel(self,x):
        zinner,gi,yn = self.current_terms(x)
        cv = self.kp_v+self.ki_v/x
        yc = self.cf*(x+1j*self.wr)
        eq_admittance = yc+yn+gi*(cv+self.gpv-1j*self.cf)
        zth = 1/eq_admittance
        gv = gi*cv*zth
        return zth*(1-self.fi*gi),gv,zinner,gi

    def base_output(self,x,include_line=False):
        zth,gv,_,_ = self.inner_parallel(x)
        zc = self.rc+self.lc*(x+1j*self.wr)
        z = zc+zth+(self.rov+1j*self.xov)*gv
        return z+self.zline(x) if include_line else z

    def direct_dq(self,x,include_line=False):
        """Solve Fig. 4 and KCL for inductor current and capacitor voltage."""
        eye = np.eye(2)
        cross = np.array([[0.,-1.],[1.,0.]])
        delay = np.exp(-self.delay_pu*x)
        ci = self.kp_i+self.ki_i/x
        cv = self.kp_v+self.ki_v/x
        outer = self.rov*eye+self.xov*cross
        zf = self.rf*eye + self.lf*(x*eye+self.wr*cross)
        yc = self.cf*(x*eye+self.wr*cross)
        zc = self.rc*eye + self.lc*(x*eye+self.wr*cross)
        if include_line:
            zc = zc+self.rline*eye+self.lline*(x*eye+self.wr*cross)
        matrix = np.block([[zf+delay*((ci+self.riv)*eye-self.lf*cross),
                            (1-delay*self.fv)*eye+delay*ci*((cv+self.gpv)*eye-self.cf*cross)],
                           [eye,-yc]])
        forcing = np.vstack((delay*ci*(self.fi*eye-cv*outer),eye))
        capacitor = np.linalg.solve(matrix,forcing)[2:]
        return zc-capacitor

    def sync_denom(self,x):
        return (self.tf_pu*x*x+x)/self.mp+self.vo*self.io*sin(self.io_angle-self.vo_angle)

    def droop_matrix(self,x):
        rot = np.exp(2j*self.vo_angle)
        return (1j*self.vo**2/(2*self.sync_denom(x)))*np.array([[1,rot],[-rot.conjugate(),-1]])

    def output_matrix(self,x,with_pf=True,include_line=True):
        a = self.base_output(x,include_line)
        b = self.base_output(np.conjugate(x),include_line).conjugate()
        z = np.diag([a,b])
        return z+self.droop_matrix(x) if with_pf else z

    def impedance_parts(self,x,nd,dd,include_line):
        """Return complex forward numerator and denominator with 1/x terms cleared."""
        ci = self.kp_i*x+self.ki_i
        cv = self.kp_v*x+self.ki_v
        dyn = x+1j*self.wr
        zf = self.rf+self.lf*dyn
        zi = zf*x*dd+nd*(ci+(self.riv-1j*self.lf)*x)
        yc = self.cf*dyn
        den = x*(zi*yc+x*(dd-self.fv*nd))+nd*ci*(cv+(self.gpv-1j*self.cf)*x)
        zc = self.rc+self.lc*dyn
        if include_line:
            zc = zc+self.rline+self.lline*dyn
        num = zc*den+x*(zi-self.fi*nd*ci)+(self.rov+1j*self.xov)*nd*ci*cv
        return num,den

    def characteristic_polynomial(self,kind,order):
        nd,dd = pade(self.delay_pu,order)
        x = Polynomial([0.,1.])
        n,d = self.impedance_parts(x,nd,dd,include_line=kind=="connected")
        if kind=="converter_impedance":
            return d
        if kind=="converter_zero":
            return n
        n_minus,d_minus = [Polynomial(xi.coef.conj()) for xi in (n,d)]
        sync = self.sync_denom(x)*n*n_minus
        coupling = 0.5j*self.vo**2*(n_minus*d-n*d_minus)
        return Polynomial((sync+coupling).coef.real)

    def terms_exact(self,x,kind):
        n,d = self.impedance_parts(x,np.exp(-self.delay_pu*x),1.,include_line=kind=="connected")
        if kind=="converter_impedance":
            return [d]
        if kind=="converter_zero":
            return [n]
        nm,dm = self.impedance_parts(x.conjugate(),np.exp(-self.delay_pu*x.conjugate()),1.,include_line=True)
        nm,dm = nm.conjugate(),dm.conjugate()
        return [self.sync_denom(x)*n*nm,0.5j*self.vo**2*(nm*d-n*dm)]

    def refine_modes(self,kind,order,f_limit):
        seeds = self.characteristic_polynomial(kind,order).roots()
        valid,failures = [],[]
        band = f_limit/self.fb
        for seed in seeds:
            if abs(seed.imag)>1.1*band or abs(seed.real)>2*band:
                continue
            def residual(v):
                x = complex(*v)
                terms = self.terms_exact(x,kind)
                value = sum(terms)
                return [value.real,value.imag]
            tuned = root(residual,[seed.real,seed.imag],tol=1e-10)
            p = complex(*tuned.x)
            terms = self.terms_exact(p,kind)
            mismatch = abs(sum(terms))/(1+sum(abs(z) for z in terms))
            if mismatch>2e-8 or abs(p-seed)>max(2.,.3*abs(seed)):
                failures.append(seed)
            elif abs(p.imag)<=band and all(abs(p-z)>1e-5 for z in valid):
                valid.append(p)
        return sorted(valid,key=lambda z:(-z.real,z.imag)),failures


def pade(delay,order):
    if not delay:
        return Polynomial([1.]),Polynomial([1.])
    a = [float(factorial(2*order-k)*factorial(order)/
               (factorial(2*order)*factorial(k)*factorial(order-k)))*delay**k for k in range(order+1)]
    return Polynomial([(-1)**k*v for k,v in enumerate(a)]),Polynomial(a)


def from_config(p):
    wi = p["current_bandwidth_pu"]
    lf = p["lf_pu"]
    return Circuit(p["f_base_hz"],p["v_base_v"]**2/p["s_base_va"],lf,p["rf_pu"],p["cf_pu"],
                   p["lc_pu"],p["rc_pu"],p["lline_pu"],p["rline_pu"],wi*lf,wi**2*lf/4,
                   1/(16*wi*lf),1/(4*lf),p["fv"],p["fi"],p["xov_pu"],p["vo_pu"],
                   p["vo_angle_deg"]*pi/180,p["io_pu"],p["io_angle_deg"]*pi/180,p["omega_operating_pu"],
                   p["pf_droop_pu"],p["f_base_hz"]/p["pf_filter_cutoff_hz"])
