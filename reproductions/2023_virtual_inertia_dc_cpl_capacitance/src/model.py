"""Original ideal converter–line–capacitor–CPL equations and Routh criterion."""
import numpy as np
from scipy.integrate import solve_ivp


def equilibrium(vn,k,p):
    keq=1/np.sum(1/k)
    ve=(vn+np.sqrt(vn**2-4*keq*p))/2
    return ve,(vn-ve)/k


def capacitance_bound(L,K,Re,w):
    tau=np.divide(1,w,out=np.zeros_like(np.asarray(w,dtype=float)),where=np.asarray(w)>0)
    return (L+np.sqrt(L**2-4*K*(L*tau-Re*tau**2)))/(2*K*Re)


def make_rhs(vn,k,l,C,p,w,r):
    n=len(k)
    if np.all(w==0):
        def flow(x):
            i,v=x[:n],x[-1]
            return np.r_[(vn-v-(k+r)*i)/l,(np.sum(i)-p/max(v,10))/C]
    else:
        def flow(x):
            e,i,v=x[:n],x[n:2*n],x[-1]
            return np.r_[w*(vn-e-k*i),(e-v-r*i)/l,(np.sum(i)-p/max(v,10))/C]
    return flow


def initial_state(vn,k,p,w,r):
    v,i=equilibrium(vn,k+r,p)
    return np.r_[i,v] if np.all(w==0) else np.r_[vn-k*i,i,v]


def jacobian(vn,k,l,C,p,w,r):
    n=len(k)
    v,_=equilibrium(vn,k+r,p)
    pos=p/(C*v*v)
    if np.all(w==0):
        return np.block([[-np.diag((k+r)/l),(-1/l)[:,None]],[np.ones((1,n))/C,np.array([[pos]])]])
    return np.block([[-np.diag(w),-np.diag(w*k),np.zeros((n,1))],
                     [np.diag(1/l),-np.diag(r/l),(-1/l)[:,None]],
                     [np.zeros((1,n)),np.ones((1,n))/C,np.array([[pos]])]])


def simulate(vn,k,l,C,step,w,duration,r=0.):
    x0=initial_state(vn,k,step[0],w,r)
    f=make_rhs(vn,k,l,C,step[1],w,r)
    def guard(t,x):
        return x[-1]-15
    guard.terminal=True
    guard.direction=-1
    t=np.linspace(0,duration,801)
    out=solve_ivp(lambda t,x:f(x),(0,duration),x0,t_eval=t,events=guard,dense_output=True,
                  rtol=3e-9,atol=1e-9,max_step=.0008)
    finite=out.sol(np.minimum(t,out.t_events[0][0])) if len(out.t_events[0]) else out.y
    q=jacobian(vn,k,l,C,step[1],w,r)
    pre=x0.copy()
    vfinal,ifinal=equilibrium(vn,k+r,step[1])
    return {'t':t,'states':finite.T,'stop_s':float(out.t_events[0][0]) if len(out.t_events[0]) else duration,
            'pole_max_real':np.linalg.eigvals(q).real.max(),'Pstep_W':list(step),
            'minimum_bus_V':float(np.min(finite[-1])),'end_bus_error_V':float(abs(finite[-1,-1]-vfinal))}


def attraction_grid(vn,K,L,C,P,w,horizon,dt):
    """Finite-horizon convergence map on the published x1=0 slice."""
    x,y=np.meshgrid(np.linspace(-200,300,41),np.linspace(-60,60,37))
    V,I=equilibrium(vn,np.array([K]),P)
    n=x.size
    state=np.stack([np.zeros(n)+V,x.ravel()+I[0],y.ravel()+V])
    started=state.copy()
    active=np.ones(n,dtype=bool)

    def f(z):
        ref,cur,vol=z
        dcur=(ref-vol)/L
        dvol=(cur-P/np.maximum(vol,15))/C
        dref=w*(vn-ref-K*cur) if w else np.zeros_like(vol)
        if not w:
            dcur=(vn-K*cur-vol)/L
        return np.array([dref,dcur,dvol])

    for _ in range(round(horizon/dt)):
        k1=f(state)
        k2=f(state+dt/2*k1)
        k3=f(state+dt/2*k2)
        k4=f(state+dt*k3)
        raw=state+dt/6*(k1+2*k2+2*k3+k4)
        active &= (raw[2]>15)&(np.abs(raw[2])<1000)&(np.abs(raw[1])<2500)
        state=np.where(active[None,:],raw,started)
    good=active & (np.abs(state[1]-I[0])<1) & (np.abs(state[2]-V)<1)
    return np.c_[x.ravel(),y.ravel(),good]
