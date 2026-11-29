"""Power-angle relation and transient saddle/MAPA boundary."""
from dataclasses import dataclass
import math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq


@dataclass
class Circuit:
    cfg: dict
    current: float
    pm: float
    capacity: float
    damping_scale: float=1
    grid_f: float=.1

    def __post_init__(self):
        p=self.cfg
        x2=p["xg2_line"]+p["xd_1pu"]/self.capacity
        x1=p["xg1"]
        self.wbase=2*np.pi*p["frequency_hz"]
        self.eg=p["eg_pu"]
        self.x1=x1
        self.x2=x2
        self.k1=x1/(x1+x2)
        self.k2=x2/(x1+x2)
        self.x5=p["xg3"]+x1*x2/(x1+x2)
        self.tj=p["tj_1pu"]*self.capacity
        self.d=p["d_1pu"]*self.capacity*self.damping_scale

    def pu(self,d,fault):
        voltage=self.grid_f if fault else self.cfg["grid_normal_pu"]
        phi=-np.pi/2 if fault else 0
        a=self.k1*self.eg*np.exp(1j*d)+self.k2*voltage
        arg=self.x5*self.current*np.cos(phi)/abs(a)
        theta=np.angle(a)+np.arcsin(np.clip(arg,-1,1))
        p0=self.eg*voltage/(self.x1+self.x2)*np.sin(d)
        return p0-self.k1*self.eg*self.current*np.cos(d-theta-phi)

    def nodal(self,d,fault):
        voltage=self.grid_f if fault else self.cfg["grid_normal_pu"]
        phi=-np.pi/2 if fault else 0
        a=self.k1*self.eg*np.exp(1j*d)+self.k2*voltage
        theta=np.angle(a)+np.arcsin(np.clip(self.x5*self.current*np.cos(phi)/abs(a),-1,1))
        i=self.current*np.exp(1j*(theta+phi))
        e=self.eg*np.exp(1j*d)
        bus=(e/(1j*self.x2)+voltage/(1j*self.x1)+i)/(1/(1j*self.x2)+1/(1j*self.x1))
        return float((e*np.conj((e-bus)/(1j*self.x2))).real)

    def mapa(self):
        a=self.k1*self.eg
        b=self.k2*self.cfg["grid_normal_pu"]
        cos=(self.x5**2*self.current**2-a*a-b*b)/(2*a*b)
        return float(np.arccos(np.clip(cos,-1,1)))

    def geometry(self):
        mapa=self.mapa()
        r=np.linspace(0,mapa-1e-9,1901)
        p=self.pu(r,False)-self.pm
        roots=[brentq(lambda x:self.pu(x,False)-self.pm,r[i],r[i+1])
               for i in np.flatnonzero(p[1:]*p[:-1]<0)]
        return roots[0],(roots[1] if len(roots)>1 else mapa),mapa,len(roots)>1

    def ode(self,fault):
        return lambda t,x: [self.wbase*x[1],(self.pm-self.pu(x[0],fault)-self.d*x[1])/self.tj]

    def clearing(self):
        d0,limit,mapa,uep=self.geometry()
        def passed(_,x):
            return x[0]-limit
        passed.terminal=True
        passed.direction=1
        def stopped(_,x):
            return x[1]
        stopped.terminal=True
        stopped.direction=-1
        fault=solve_ivp(self.ode(True),(0,1.2),[d0,0],events=passed,dense_output=True,rtol=1e-9,atol=1e-11,max_step=.012)
        lo=0
        hi=fault.t[-1]
        for _ in range(23):
            mid=(lo+hi)/2
            after=solve_ivp(self.ode(False),(mid,mid+8),fault.sol(mid),events=(passed,stopped),
                             rtol=1e-8,atol=1e-10,max_step=.025)
            if len(after.t_events[1]):
                lo=mid
            else:
                hi=mid
        return float((lo+hi)/2),d0,limit,mapa,uep

    def undamped_equal_area(self):
        d0,dmax,_,_=self.geometry()
        diff=lambda c:quad(lambda d:self.pm-self.pu(d,True),d0,c)[0]-quad(lambda d:self.pu(d,False)-self.pm,c,dmax)[0]
        dc=brentq(diff,d0,dmax)
        def transformed(x):
            dd=d0+x*x
            a=quad(lambda d:self.pm-self.pu(d,True),d0,dd)[0]
            return 2*x*math.sqrt(self.tj/(2*self.wbase*a))
        return quad(transformed,0,np.sqrt(dc-d0),epsabs=1e-8)[0]
