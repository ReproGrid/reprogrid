"""Mechanical PMSM speed servo reconstructed from the four observer block diagrams."""

from dataclasses import dataclass

import numpy as np


CONTROLLERS = ("conventional","modified","eso","pllo")


@dataclass(frozen=True)
class Regulator:
    method: str
    kps: float
    wo: float
    wf1: float | None
    wf2: float
    actuator_bw: float | None = None

    @property
    def gains(self):
        if self.method in ("conventional","modified"):
            return 0.,2*self.wo,self.wo**2
        return (3*self.wo-self.wf1)/self.wf2,3*self.wo**2/self.wf2,self.wo**3/self.wf2

    @property
    def state_count(self):
        return 3+int(self.wf1 is not None)+int(self.actuator_bw is not None)

    def rates(self,state,inputs,limit=None):
        """Use acceleration units for the commanded torque, actual torque and disturbance."""
        ref,ref_rate,d,n = inputs
        o,x1,x2 = state[:3]
        k0,k1,k2 = self.gains
        has_filter = self.wf1 is not None
        if self.method=="conventional":
            estimate,estimated_d = x1,x2
            e = (state[3] if has_filter else o+n)-estimate
            filter_rate = self.wf1*(o+n-state[3]) if has_filter else 0.
        elif self.method=="pllo":
            e = state[3]
            # Coordinates subtract the explicit derivative-error terms of Eq. (29).
            estimate,estimated_d = x1+k0*e,x2+k1*e
            filter_rate = -self.wf1*e+self.wf2*(o+n-estimate)
        else:
            estimate,estimated_d = x1,x2
            e = state[3] if has_filter else o+n-estimate
            filter_rate = -self.wf1*e+self.wf2*(o+n-estimate-k0*e) if has_filter else 0.
        request = ref_rate+self.kps*(ref-estimate)-estimated_d
        command = np.clip(request,-limit,limit) if limit is not None else request
        actuator = command if self.actuator_bw is None else state[-1]
        observer_proportional = 0. if self.method=="pllo" else k1*e
        rates = [actuator+d,command+estimated_d+observer_proportional,k2*e]
        if has_filter:
            rates.append(filter_rate)
        if self.actuator_bw is not None:
            rates.append(self.actuator_bw*(command-actuator))
        return np.asarray(rates),(estimate,estimated_d,command,actuator,request)

    def state_matrices(self):
        ns = self.state_count
        a = np.column_stack([self.rates(v,np.zeros(4))[0] for v in np.eye(ns)])
        b = np.column_stack([self.rates(np.zeros(ns),v)[0] for v in np.eye(4)])
        return a,b

    def state_transfer(self,s):
        a,b = self.state_matrices()
        x = np.linalg.solve(s*np.eye(len(a))-a,b)[0]
        return np.array([x[0],x[0]+s*x[1],x[2],x[3]])

    def calculated_transfer(self,s):
        """Independent elimination of the observer and speed-law blocks."""
        k0,k1,k2 = self.gains
        if self.method=="conventional":
            filt = self.wf1/(s+self.wf1) if self.wf1 is not None else 1.
            den = s*s+k1*s+k2
            gain_from_o = (s*s+(k1*s+k2)*filt)/den
            gain_from_d = -s/den
            gain_from_n = (k1*s+k2)*filt/den
            d_from_o,d_from_d,d_from_n = k2*s*(filt-1)/den,k2/den,k2*s*filt/den
        else:
            if self.wf1 is None:
                den = s*s+k1*s+k2
                gain_from_d = -s/den
                d_from_d = k2/den
            else:
                w1,w2 = self.wf1,self.wf2
                den = s**3+(w1+k0*w2)*s*s+w2*(k1*s+k2)
                if self.method=="pllo":
                    gain_from_d = -s*(s+w1)/den
                    d_from_d = (k1*s+k2)*w2/den
                else:
                    gain_from_d = -s*(s+w1+k0*w2)/den
                    d_from_d = k2*w2/den
            gain_from_o,d_from_o = 1.,0.
            gain_from_n,d_from_n = 1+s*gain_from_d,s*d_from_d
        closure = s+self.kps*gain_from_o+d_from_o
        return np.array([self.kps/closure,(self.kps+s)/closure,
                         (1-self.kps*gain_from_d-d_from_d)/closure,
                         -(self.kps*gain_from_n+d_from_n)/closure])

    def poles(self):
        return sorted(np.linalg.eigvals(self.state_matrices()[0]),key=lambda v:(-v.real,v.imag))


def config_controller(method,source,filter_bandwidth,observer_bandwidth=None,finite_current=False):
    wo = observer_bandwidth
    if wo is None:
        wo = {"conventional":source["wo2_rad_s"],"modified":source["wo2_rad_s"],
              "eso":source["bench_eso_text_wo3_rad_s"],"pllo":source["bench_pllo_wo3_rad_s"]}[method]
    if filter_bandwidth==0 and method in ("conventional","modified"):
        w1,w2 = None,0.
    elif filter_bandwidth==0:
        w1,w2 = 0.,1.
    else:
        w1 = w2 = filter_bandwidth
    return Regulator(method,source["speed_error_gain_rad_s"],wo,w1,w2,
                     source["bench_current_bw_rad_s"] if finite_current else None)
