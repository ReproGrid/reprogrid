"""Network and negative-sequence controller in the original five-port setup."""

import numpy as np
from scipy.linalg import expm


def denominators(p,r,l):
    rl,ll,cl=p["load_r"],p["design_load_l"],p["design_load_c"]
    return [l*ll,l*rl+ll*r,r*rl],[cl*ll*l,cl*(ll*r+rl*l),cl*rl*r+l+ll,rl+r]


def polynomial(p, kv, r, l, n=1, exact=True):
    w=2*np.pi*p["f_hz"]
    xi=p["sogi_xi"]
    num,den=denominators(p,r,l) if exact else ([l,r],[1])
    h_num=[xi*w,-1j*xi*w*w]
    h_den=[1,2*xi*w,w*w]
    return np.polyadd(np.polymul(np.polymul(den,h_den),[1,1j*w]),
                      n*kv*np.polymul(num,h_num))


def build(p,n,kv,kc,r,l,kind,voltage,bias):
    """KCL with actual RL branch, shunt load and complex SOGI states."""
    w=2*np.pi*p["f_hz"]
    rl,ll,cl,xi=(p[k] for k in ("load_r","design_load_l","design_load_c","sogi_xi"))
    nplant=3 if kind=="design" else 1
    def assemble(x,u):
        itotal=np.sum(x[nplant+2:])
        igrid=x[0]
        if kind=="design":
            iload,v=x[1:3]
            grid=np.array([(v-r*igrid-u)/l,(v-rl*iload)/ll,(itotal-igrid-iload)/cl])
        else:
            v=rl*(itotal-igrid)
            grid=np.array([(v-r*igrid-u)/l])
        grid=grid+1j*w*x[:nplant]
        s1,s2=x[nplant:nplant+2]
        sogi=xi*(s2-1j*s1)
        dx_sogi=np.array([w*s2+1j*w*s1,w*(v-s1-2*xi*s2)+1j*w*s2])
        di=-kv*sogi+kc*(itotal/n-x[nplant+2:])
        return np.r_[grid,dx_sogi,di],v
    dim=nplant+2+n
    A=np.column_stack([assemble(e,0)[0] for e in np.eye(dim)])
    forcing=assemble(np.zeros(dim),voltage)[0]-kv*np.r_[np.zeros(nplant+2),bias]
    return A,forcing,nplant,lambda x: assemble(x,voltage)[1]


def initial_state(p,vgrid,kind):
    w=2*np.pi*p["f_hz"]
    zgrid=p["grid_r"]-1j*w*p["grid_l"]
    yl=1/p["load_r"]
    if kind=="design":
        zload=p["load_r"]-1j*w*p["design_load_l"]
        yl=1/zload-1j*w*p["design_load_c"]
    v=vgrid/(1+zgrid*yl)
    igrid=(v-vgrid)/zgrid
    return np.array([igrid,v/zload,v,v/(-2j*p["sogi_xi"]),v/(2*p["sogi_xi"])]) if kind=="design" else np.array(
        [igrid,v/(-2j*p["sogi_xi"]),v/(2*p["sogi_xi"])])


def replay(p,q,starts,kv,kc,bias):
    vgrid=p["experiment_negative_grid_peak_v"]
    t=np.arange(round(q["end_s"]/q["dt"])+1)*q["dt"]
    state=np.r_[initial_state(p,vgrid,"experiment"),1]
    active,trace=0,np.zeros((len(t),8))
    for k, time in enumerate(t):
        n=int(np.sum(time+1e-9>=starts))
        if k==0 or n!=active:
            if n>active:
                state=np.r_[state[:-1],np.zeros(n-active),1]
            active=n
            if n:
                A,B,_, voltage=build(p,n,kv,kc,p["grid_r"],p["grid_l"],"experiment",vgrid,bias[:n])
                linear=np.zeros((len(state),len(state)),complex)
                linear[:-1,:-1]=A
                linear[:-1,-1]=B
                transition=expm(linear*q["dt"])
        currents=np.zeros(5,complex)
        currents[:active]=state[3:3+active]
        v=voltage(state[:-1]) if active else p["load_r"]*(-state[0])
        err=max(abs(currents[:active]-np.mean(currents[:active]))) if active else 0.
        trace[k]=[time,abs(v),*abs(currents),err]
        if active:
            state=transition@state
    return trace
