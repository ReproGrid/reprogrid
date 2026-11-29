"""Minimal Fig. 7 AC power balance and Fig. 5 DC heater energy."""
import numpy as np
from scipy.integrate import solve_ivp


def ports(t,case,drop,pmax):
    """Return AC-side steady powers in the connected and islanded states."""
    wind=t["wind_mppt_pu"]
    fixed=t["initial_load_pu"]
    k=t["frequency_hz"]*t["droop_fraction_f"]
    if case=="a":
        return [wind,fixed,wind-fixed],[wind,fixed,wind-fixed],False
    if case=="b":
        load=float(np.clip(fixed-drop/k,0,pmax))
        return [wind,load,wind-load],[wind,load,wind-load],False
    if case=="c":
        grid_support=min(wind,fixed+drop/k)
        return [grid_support,fixed,grid_support-fixed],[fixed,fixed,0],True
    load=float(np.clip(fixed-drop/k,0,pmax))
    return [wind,load,wind-load],[wind,min(wind,pmax),max(wind-pmax,0)],pmax>=wind


def dynamics(t,a,tdc,pmax,drop,form="energy"):
    f0=t["initial_load_pu"]
    k=t["frequency_hz"]*t["droop_fraction_f"]
    p1=np.clip(f0-drop/k,a["minimum_load_pu"],pmax)
    p2=t["wind_mppt_pu"]
    ts=a["dc_power_servo_time_s"]
    d=2/tdc
    kp=2/(ts*d)
    ki=1/(ts*ts*d)
    def rhs(pac):
        def derivative(_,state):
            x,z=state
            v2=1+x if form=="energy" else x*x
            heater=np.clip(f0+kp*(v2-1)+ki*z,a["minimum_load_pu"],pmax)
            rate=d*(pac-heater)
            return [rate if form=="energy" else rate/(2*x),v2-1]
        return derivative
    def undervoltage(_,state):
        return state[0]-((.15**2-1) if form=="energy" else .15)
    undervoltage.terminal=True
    undervoltage.direction=-1
    end=5.2
    times=[]
    results=[]
    m=np.array([0 if form=="energy" else 1,0])
    for start,stop,p in [(0,t["frequency_event_s"],f0),(t["frequency_event_s"],t["grid_open_s"],p1),(t["grid_open_s"],end,p2)]:
        clock=np.linspace(start,stop,round(400*(stop-start))+1)
        answer=solve_ivp(rhs(p),(start,stop),m,t_eval=clock,rtol=1e-10,atol=1e-11,max_step=.01,events=undervoltage)
        m=answer.y[:,-1]
        v=np.sqrt(1+answer.y[0]) if form=="energy" else answer.y[0]
        ph=np.clip(f0+kp*(v*v-1)+ki*answer.y[1],a["minimum_load_pu"],pmax)
        times.extend(answer.t[:-1])
        results.extend(np.c_[v[:-1],ph[:-1],np.full(len(v)-1,p)])
        if answer.status==1:
            break
    return np.asarray(times),np.asarray(results)
