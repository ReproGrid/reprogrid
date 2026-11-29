"""Phasor network and guard transitions for the priority-limited inverter."""

from dataclasses import dataclass
from math import acos, pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


TAU = 2*pi


@dataclass(frozen=True)
class Network:
    z: complex
    bc: float
    vref: float
    limit: float
    kp_voltage: float
    pref: float
    kp_angle: float
    phi: float

    def injection(self):
        return self.limit*np.exp(1j*self.phi)

    def circuit(self,angle,vg,mode):
        grid = vg*np.exp(-1j*angle)
        v = self.vref if mode=="normal" else (grid+self.z*self.injection())/(1+1j*self.bc*self.z)
        i = (v-grid)/self.z
        return v,i,i+1j*self.bc*v

    def power(self,angle,vg,mode):
        v,i,_ = self.circuit(angle,vg,mode)
        return (v*i.conjugate()).real

    def printed_power(self,angle,vg,mode):
        r,x = self.z.real,self.z.imag
        if mode=="normal":
            return (r*self.vref**2-r*self.vref*vg*np.cos(angle)+x*self.vref*vg*np.sin(angle))/abs(self.z)**2
        xc = -1/self.bc
        a = angle+self.phi
        return (r*self.limit**2 + r/xc*vg*self.limit*np.sin(a)
                +(1+x/xc)*vg*self.limit*np.cos(a))/((1+x/xc)**2+(r/xc)**2)

    def guards(self,angle,vg=1.):
        _,_,i_before = self.circuit(angle,vg,"normal")
        vc,_,i_after = self.circuit(angle,vg,"limited")
        return abs(i_before)-self.limit,abs(i_after+self.kp_voltage*(self.vref-vc))-self.limit

    def guard_coefficients(self,vg=1.):
        z,den = self.z,1+1j*self.bc*self.z
        clipped = self.injection()
        return ((self.vref/z+1j*self.bc*self.vref,-vg/z),
                (clipped+self.kp_voltage*(self.vref-z*clipped/den),-self.kp_voltage*vg/den))

    def prefault_angle(self):
        peak_angle = pi-np.angle(self.z)
        return brentq(lambda a:self.power(a,1.,"normal")-self.pref,0.,peak_angle,xtol=2e-13)

    def rate(self,angle,mode):
        return self.kp_angle*(self.pref-self.power(angle,1.,mode))

    def solve_fault(self,duration):
        angle0 = self.prefault_angle()
        if self.guards(angle0)[0]>=0 or self.guards(angle0,vg=0)[0]<0:
            raise ValueError("The stipulated prefault voltage mode and fault limitation must both be feasible.")
        pf = self.power(angle0,0.,"limited")
        return angle0,angle0+self.kp_angle*(self.pref-pf)*duration,pf


def guard_roots(a,b,limit):
    z = a.conjugate()*b
    if abs(z)<1e-14:
        return []
    target = (limit**2-abs(a)**2-abs(b)**2)/(2*abs(z))
    if not -1<target<1:
        return []
    rotation = np.angle(z)
    width = acos(target)
    return [float((rotation-width)%TAU),float((rotation+width)%TAU)]


def zones(network):
    pairs = network.guard_coefficients()
    roots = [guard_roots(*pair,network.limit) for pair in pairs]
    cuts = sorted({0.,TAU,*roots[0],*roots[1]})
    result = {name:[] for name in ("hold","normal","oscillation")}
    for a,b in zip(cuts[:-1],cuts[1:]):
        entry,exit_limit = network.guards((a+b)/2)
        name = "hold" if exit_limit>0 else ("oscillation" if entry>0 else "normal")
        result[name].append([a,b])
    return result


def interval_length(intervals):
    return sum(b-a for a,b in intervals)


def integrate_post(network,angle,timing):
    cap = timing["post_horizon_s"]
    elapsed,mode = 0.,"limited"
    trace,events = [],[]
    origin = angle
    outcome = None
    for _ in range(8):
        g0,g1 = network.guards(angle)
        index = 1 if mode=="limited" else 0
        active = g1<=2e-10 if mode=="limited" else g0>2e-10
        if not active:
            def event(_,state):
                return network.guards(state[0])[index]
            event.direction = -1 if mode=="limited" else 1
            event.terminal = True
            run = solve_ivp(lambda _,x:(network.rate(x[0],mode),),(elapsed,cap),(angle,),events=event,dense_output=True,
                            method="DOP853",rtol=timing["rtol"],atol=timing["atol"],max_step=timing["ode_max_step_s"])
            if not run.success:
                raise RuntimeError(run.message)
            t = np.linspace(elapsed,run.t[-1],int(np.ceil((run.t[-1]-elapsed)/timing["result_dt_s"]))+1)
            d = run.sol(t)[0]
            trace.append(np.column_stack((t,d,network.power(d,1.,mode),np.full(t.shape,mode=="limited"))))
            elapsed,angle = float(run.t[-1]),float(d[-1])
            if not run.t_events[0].size:
                break
        g0,g1 = network.guards(angle)
        opposite = g0>0 if mode=="limited" else g1<=0
        if opposite:
            events.append({"time_post_s":elapsed,"angle_rad":angle,"event":"simultaneous_guards"})
            outcome = "oscillation_zone"
            break
        mode = "normal" if mode=="limited" else "limited"
        events.append({"time_post_s":elapsed,"angle_rad":angle,"event":f"enter_{mode}"})
    if outcome is None:
        if abs(network.rate(angle,mode))>1e-5:
            outcome = "unresolved_at_horizon"
        else:
            outcome = "normal" if mode=="normal" else "latched"
    if not trace:
        trace.append(np.array([[0.,origin,network.power(origin,1.,"limited"),1.]]))
    return {"outcome":outcome,"final_angle_rad":angle,"events":events,
            "final_rate_rad_s":None if outcome=="oscillation_zone" else float(network.rate(angle,mode)),
            "relative_phase_turns":(angle-origin)/TAU},np.concatenate(trace)


def sampled_post(network,angle,timing,rate):
    """Independent fixed-step phase update outside the ill-posed switching zone."""
    dt = 1/rate
    mode = "limited"
    for sample in range(round(timing["post_horizon_s"]*rate)+1):
        t = sample*dt
        g0,g1 = network.guards(angle)
        if (mode=="limited" and g1<=0) or (mode=="normal" and g0>0):
            if g0>0 and g1<=0:
                return {"outcome":"oscillation_zone","end_s":t,"end_angle_rad":angle}
            mode = "normal" if mode=="limited" else "limited"
        if sample<round(timing["post_horizon_s"]*rate):
            midpoint = angle+dt/2*network.rate(angle,mode)
            angle = angle+dt*network.rate(midpoint,mode)
    outcome = "normal" if mode=="normal" else "latched"
    return {"outcome":outcome,"end_s":t,"end_angle_rad":angle}


def source_values(cfg):
    table = cfg["table_i"]
    power = table["active_reference_w"]/table["active_reference_pu"]
    zbase = 3*table["grid_phase_rms_v"]**2/power
    bc = table["omega_rad_s"]*table["cf_f"]*zbase
    common = (bc,table["voltage_reference_pu"],table["imax_pu"],table["voltage_pi_pu"][0],
              table["active_reference_pu"],table["droop_kp_pu"]*table["omega_rad_s"])
    differences = {key:Network((a["rg_ohm"]+1j*table["omega_rad_s"]*a["lg_h"])/zbase,*common,a["limit_phi_rad"])
                   for key,a in table["sets"].items()}
    return differences,zbase,power
