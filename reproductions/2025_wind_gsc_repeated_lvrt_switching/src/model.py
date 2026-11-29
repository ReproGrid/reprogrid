"""Two-state WT-GSC switching dynamics of Eqs. (8)–(14)."""
import numpy as np
from scipy.integrate import solve_ivp


def model(p,kp,vg,qsign,L_factor=1):
    w=2*np.pi*p["f"]
    M=np.array([[kp,-w*p["Lg"]],[w*p["Lg"],kp]])
    K=np.eye(2)*p["ki"]
    E=np.linalg.solve(M,kp*np.eye(2))
    B=np.linalg.solve(M,K)
    drop=1.5*np.array([p["R"],-w*p["L"]*L_factor])
    C=np.array([[0,0],-qsign*p["K1"]*drop])
    u=np.array([p["id"],qsign*p["K1"]*(.9-vg)])
    A=np.linalg.solve(np.eye(2)-E@C,B@(C-np.eye(2)))
    b=np.linalg.solve(np.eye(2)-E@C,B@u)
    baseline=(-B,B@np.array([p["id"],0]))
    return [baseline,(A,b)],drop,M,K,E,C,u


def simulate(p,inputs,initial,kp,vg,qsign,band,L_factor=1,start=None,fixed=None):
    models,drop,M,K,E,C,u=model(p,kp,vg,qsign,L_factor)
    vm=p["v_threshold"]
    T=inputs["duration"]
    x=np.array(initial,dtype=float)
    mode=int(vg+drop@x<vm) if start is None else start
    if fixed is not None:
        mode=fixed
    now=0.
    arcs=[]
    switches=[]
    stop="complete"
    iter_limit=2000
    for i in range(iter_limit):
        A,b=models[mode]
        boundary=vm+(band if mode else 0)
        def crossing(t,y):
            return vg+drop@y-boundary
        crossing.direction=1 if mode else -1
        crossing.terminal=True
        def lower_validity_limit(t,y):
            return vg+drop@y-.2
        lower_validity_limit.direction=-1
        lower_validity_limit.terminal=True
        events=[lower_validity_limit] if fixed is not None else [lower_validity_limit,crossing]
        arc=solve_ivp(lambda t,y:A@y+b,[now,T],x,rtol=1e-9,atol=1e-10,
                      dense_output=True,max_step=.015,events=events)
        arcs.append((now,arc.t[-1],arc.sol,mode))
        if len(arc.t_events[0]):
            stop="below_equation_10_validity"
            break
        if arc.t[-1]>=T-1e-10:
            break
        t_event=arc.t[-1]
        if t_event-now<1e-8:
            stop="ideal_relay_zero_dwell"
            break
        x=arc.y[:,-1]
        switches.append(t_event)
        now=t_event
        mode=1-mode
    else:
        stop="switch_count_limit"
    finish=arcs[-1][1]
    t=np.linspace(0,finish,1001)
    traces=np.empty((len(t),8))
    for i,(lo,hi,sol,mode) in enumerate(arcs):
        indices=np.flatnonzero((t>=lo)&(t<=hi))
        if not len(indices):
            continue
        y=sol(t[indices]).T
        v=vg+y@drop
        traces[indices]=np.column_stack([t[indices],y,v,1.5*v*y[:,0],-1.5*v*y[:,1],
                                        np.full(len(indices),mode),np.linalg.norm(y,axis=1)])
    return traces,switches,stop


def affine_eq(system):
    A,b=system
    return np.linalg.solve(-A,b),np.linalg.eigvals(A)
