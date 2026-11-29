"""Original feeder circuit and exact event stepping of the source consensus model."""

import numpy as np
from scipy.optimize import root


def laplacian(edges):
    a=np.zeros((3,3))
    for i,j in edges:
        a[i,j]=a[j,i]=1
    return np.diag(a.sum(axis=1))-a


def fundamental(p,delta_l=None,load_scale=1):
    w=2*np.pi*p['fundamental_Hz']
    V=p['V_rms_phase']
    z0=p['feed_R_ohm']+1j*w*np.array(p['feed_L_H'])
    zl=z0+p['Rv_ohm']+1j*w*(p['Lv_H']+(0 if delta_l is None else delta_l))
    yload=load_scale*np.conj(complex(*p['P_Q']))/(3*V**2)

    def points(x):
        v=V*x[:3]*np.exp(1j*np.r_[0,x[3:]])
        bus=np.sum(v/zl)/(np.sum(1/zl)+yload)
        i=(v-bus)/zl
        terminal=bus+z0*i
        s=3*terminal*np.conj(i)
        return bus,v,i,s

    def model(x):
        bus,v,i,s=points(x)
        target=V-p['n_V_per_var']*s.imag
        return np.r_[(np.abs(v)-target)/V,np.diff(s.real)/p['P_Q'][0]]

    out=root(model,np.r_[np.full(3,.98),0.,0.],tol=1e-11)
    bus,v,i,s=points(out.x)
    res=max(np.max(abs(model(out.x))),abs(i.sum()-bus*yload))
    return bus,v,i,s,res


def remaining_sequences(p,L_virtual,orders,current):
    w=2*np.pi*p['fundamental_Hz']
    z=(p['feed_R_ohm']+1j*w*np.asarray(p['feed_L_H'])[:,None]*orders
       +1j*w*np.asarray(L_virtual)[:,None])
    bus=-np.asarray(current)/np.sum(1/z,axis=0)
    i=-bus/z
    return bus,i


def equalize_sequences(p,orders,current):
    zero=np.zeros(3)
    _,before=remaining_sequences(p,zero,orders,current)

    def assemble(d):
        return np.r_[d,-sum(d)]*.001

    def model(d):
        _, i=remaining_sequences(p,assemble(d),orders,current)
        return np.diff(np.linalg.norm(i,axis=1))

    sol=root(model,[.5,0.],tol=1e-11)
    d=assemble(sol.x)
    bus,after=remaining_sequences(p,d,orders,current)
    return before,after,d,np.max(abs(model(sol.x))),np.max(abs(after.sum(axis=0)-current))


def phase_load_sensitivity(p,zload_case):
    """Same three feeders with the reported extra 50 ohm in two plausible wirings."""
    omega=2*np.pi*p['fundamental_Hz']
    V=p['V_rms_phase']; load=complex(*p['P_Q'])
    zl=p['feed_R_ohm']+p['Rv_ohm']+1j*omega*(p['Lv_H']+np.array(p['feed_L_H']))
    ys=np.sum(1/zl)
    a=np.exp(2j*np.pi/3)
    E=V*np.array([1,a.conjugate(),a])
    g=np.array(zload_case)
    Y=np.eye(3)*np.conj(load)/(3*V**2)+np.outer(g,g)/p['source_extra_load_ohm']
    bus=np.linalg.solve(np.eye(3)*ys+Y,ys*E)
    I=(E-bus)/zl[:,None]
    neg=np.abs(I@np.array([1,a.conjugate(),a])/3)
    return neg, np.max(abs(I.sum(axis=0)-Y@bus))


def next_trigger(q,held,z,threshold,k,tol):
    rate=k*z
    e=held-q
    moving=np.abs(rate)>tol
    tau=np.full(len(q),np.inf)
    # e slopes opposite to rate. Take the endpoint first reached in that direction.
    tau[moving]=(np.sign(rate[moving])*e[moving]+threshold[moving])/np.abs(rate[moving])
    tau=np.maximum(tau,0)
    return tau,rate


def evaluate_exact(L,q0,k,alpha,sigma,end,tol):
    thresholds=np.sqrt(sigma*(1-alpha*np.diag(L))*alpha/np.diag(L))
    t=0.; q=q0.copy(); held=q0.copy()
    times=[t]; points=[q.copy()]; events=[]; jumps=[]; v_slopes=[]
    for counter in range(40000):
        if np.ptp(q)<tol or t>=end:
            break
        z=-L@held
        need=thresholds*np.abs(z)
        tau,rate=next_trigger(q,held,z,need,k,tol*.001)
        external=np.abs(held-q)>need+tol*.01
        if np.any(external):
            tau[external]=0.
        t_next=min(t+np.min(tau),end)
        prev=q.copy()
        q=q+(t_next-t)*rate
        v_slopes.extend([float(prev@L@rate),float(q@L@rate)])
        t=t_next
        times.append(t); points.append(q.copy())
        if t>=end:
            break
        fire=np.isclose(tau,tau.min(),rtol=1e-9,atol=1e-12)
        held[fire]=q[fire]
        z_after=-L@held
        jumps.append(float(np.linalg.norm(z_after-z)))
        events.extend((t,int(i)) for i in np.flatnonzero(fire))
    else:
        raise RuntimeError('Exact trigger solver exceeded its event safeguard.')
    if times[-1]<end:
        times.append(end); points.append(q.copy())
    return np.asarray(times),np.array(points),np.asarray(events).reshape(-1,2),jumps,v_slopes


def periodic(L,q0,k,tend,fc):
    tm=np.arange(round(tend*fc)+1)/fc
    q=[q0.copy()]
    for _ in tm[1:]:
        q.append(q[-1]-k*(L@q[-1])/fc)
    return tm,np.asarray(q)


def paper_guard_bound(L,k,alpha,sigma):
    norm=np.linalg.norm(L,2)
    return np.log1p(2*norm/len(L)*np.sqrt(sigma*(1-alpha*np.diag(L))*alpha/np.diag(L)))/(2*k*norm)
