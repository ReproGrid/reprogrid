"""Source disturbance blocks and independent two-state L-C implementation."""
import numpy as np
from scipy.integrate import solve_ivp


def ideal_feeds(cfg,s,m,L=None,R=None):
    L=cfg['LDC_H'] if L is None else L
    R=cfg['load_R_ohm'] if R is None else R
    return -1.5*m*m/(L*s+R),m


def plants(p,s,m,Rs=None):
    L,C=p['LDC_H'],p['CDC_F']
    R=p['load_R_ohm'] if Rs is None else Rs
    G=0. if Rs is None else 1/p['load_R_ohm']
    D=L*C*s*s+(R*C+L*G)*s+1+R*G
    return np.array([1.5*m,(L*s+R)/m,-(L*s+R)])/D


def response(p,s,m,kp,bandwidth,dt,*,ff,Rs=None):
    G=plants(p,s,m,Rs)
    F=ideal_feeds(p,s,m)
    H=1. if bandwidth is None else bandwidth/(s+bandwidth)
    K=kp+p['Kui']/s
    multiplier=H*np.exp(-s*dt) if ff else 0.
    return np.array([G[0]+G[1]*F[0]*multiplier,G[2]+G[1]*F[1]*multiplier])/(1+G[1]*K*H)


def transport(p,s,m,kp,td,scenario,style,*,actual_L_gain=1.,m_error=0.,parallel_R=None):
    L,C=p['LDC_H']*actual_L_gain,p['CDC_F']
    R=p['load_R_ohm'] if parallel_R is None else parallel_R
    G=0. if parallel_R is None else 1/p['load_R_ohm']
    Lhat,Rhat=p['LDC_H'],p['load_R_ohm']
    mhat=m*(1+m_error)
    time0=p['event_s']; Fn=2*np.pi*p['inner_closed_bw_Hz']
    voltage0,stepE,stepI=scenario
    t=np.linspace(0,s['end_s'],2001)
    times=sorted(set([0.,time0,time0+td,s['end_s']]))
    x0=np.zeros(5)
    traces=[]
    for a,b in zip(times[:-1],times[1:]):
        middle=(a+b)/2
        e=stepE if middle>=time0 else 0.
        load=stepI if middle>=time0 else 0.
        sensed_e=stepE if middle>=time0+td else 0.
        sensed_load=stepI if middle>=time0+td else 0.
        def rhs(_,state):
            v,iL,xi,fwd,curr=state
            dz=(-Rhat*fwd-1.5*mhat*mhat*sensed_e)/Lhat
            command=-kp*v+p['Kui']*xi
            if style!='feedback':
                command+=fwd+mhat*sensed_load
            i=command if style=='ideal' else curr
            return [(iL+i/m-load-G*v)/C,(1.5*m*e-v-R*iL)/L,-v,dz,Fn*(command-curr)]
        out=solve_ivp(rhs,[a,b],x0,dense_output=True,method='Radau',atol=1e-9,rtol=1e-8,max_step=.002)
        if not out.success:
            raise RuntimeError(out.message)
        mask=(t>=a-1e-12)&(t<b-1e-12) if b<s['end_s'] else t>=a-1e-12
        tq=t[mask]
        Y=out.sol(tq).T
        traces.append(np.column_stack([tq*1000,Y[:,0]+voltage0,Y[:,1:]]))
        x0=out.y[:,-1]
    return np.vstack(traces)
