"""Source nonlinear three-branch PCC model and hybrid transition logic."""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root


def circuit(p,re):
    v=p["grid_v_LL"]*np.sqrt(2/3)
    w=2*np.pi*p["grid_hz"]
    S=p["load_P_W"]+1j*p["load_Q_var"]
    zl=1.5*v*v/np.conj(S)
    L=p["Lg_H"]+p["Lline_H"]
    R=p["Rline_ohm"]+re
    return v,w,zl,np.array([R,R,p["Rgrid_ohm"]]),np.array([L,L,p["Lgrid_H"]])


def state_data(p,x,net,grid,Egrid):
    v,w,zl,R,L=net
    N=3 if grid else 2
    current=(x[8:11]+1j*x[11:14])[:N]
    E=np.r_[x[4:6]*np.exp(1j*x[:2]),Egrid][:N]
    ratio=zl.imag/w/L[:N]
    vbus=(zl.real*sum(current)+ratio@(E-R[:N]*current))/(1+sum(ratio))
    di=(E-vbus-R[:N]*current)/L[:N]-1j*w*current
    power=1.5*E*np.conj(current)/1000
    return vbus,power,current,di


def rhs(p,x,net,grid,Egrid,control_grid):
    v,w,zl,R,L=net
    vbus,power,i,di=state_data(p,x,net,grid,Egrid)
    tau=p["tau_s"]
    n,m,mi=(p[k] for k in ("n_rad_s_per_kw","m_V_per_kvar","mint_V_s_per_kvar"))
    if control_grid:
        delta=v-x[4:6]-mi*x[6:8]
        dV=((1-tau*mi/m)*delta-m*power[:2].imag)/tau
        dpsi=delta/m
        p_ref=0
    else:
        dV=(v-x[4:6]-m*(power[:2].imag-p["load_Q_var"]/2000))/tau
        dpsi=np.zeros(2)
        p_ref=p["load_P_W"]/2000
    dW=(-x[2:4]-n*(power[:2].real-p_ref))/tau
    di=np.pad(di,(0,3-len(di)))
    return np.r_[x[2:4],dW,dV,dpsi,di.real,di.imag]


def initial(p,net):
    v,w,zl,R,L=net
    ig=v/(zl+R[2]+1j*w*L[2])
    vp=ig*zl
    mi=p["mint_V_s_per_kvar"]
    return np.r_[np.full(2,np.angle(vp)),np.zeros(2),np.full(2,abs(vp)),
          np.full(2,(v-abs(vp))/mi),0,0,ig.real,0,0,ig.imag]


def island_steady(p,net):
    v,w,zl,R,L=net
    def eq(x):
        ws,ev=x
        load=zl.real+1j*(w+ws)*zl.imag/w
        i=ev/(2*load+R[0]+1j*(w+ws)*L[0])
        P=1.5*ev*np.conj(i)/1000
        return [ws+p["n_rad_s_per_kw"]*(P.real-p["load_P_W"]/2000),
             ev-v+p["m_V_per_kvar"]*(P.imag-p["load_Q_var"]/2000)]
    ans=root(eq,[0,v])
    ws,ev=ans.x
    il=2*ev/(2*(zl.real+1j*(w+ws)*zl.imag/w)+R[0]+1j*(w+ws)*L[0])
    return ws,ev,il,max(abs(np.array(eq(ans.x))))


def replay(p,q,re,delay,phase):
    net=circuit(p,re)
    v,w,zl,R,L=net
    x=initial(p,net)
    before=state_data(p,x,net,True,v)[2].sum()
    x[10]=x[13]=0
    after=state_data(p,x,net,False,v)[2].sum()
    radius=zl.imag/w
    energy_drop=.75*radius*(abs(before)**2-abs(after)**2)
    end=q["end_s"]
    close=q["close_s"]
    phase_r=np.deg2rad(phase)
    grid=v
    data=[[-q["dt"],0,0,1.5*(v*np.conj(before)).real/1000,
          1.5*zl.real*abs(before)**2/1000,abs(zl*before)*np.sqrt(1.5),abs(before)/np.sqrt(2),0]]
    times=[0]+([delay] if delay>0 else [])+[close]+([close+delay] if delay>0 else [])+[end]
    for a,b in zip(times,times[1:]):
        connected=a>=close
        if a==close:
            fresh=state_data(p,x,net,False,v)[0]
            grid=v*np.exp(1j*(np.angle(fresh)+phase_r))
        logic=(a<delay or a>=close+delay)
        t=np.linspace(a,b,1+round((b-a)/q["dt"]))
        fun=lambda t,z:rhs(p,z,net,connected,grid,logic)
        sol=solve_ivp(fun,[a,b],x,t_eval=t,method="DOP853",rtol=2e-9,atol=1e-9,max_step=.002)
        for tx,xx in zip(t[:-1],sol.y.T[:-1]):
            vp,s,i,di=state_data(p,xx,net,connected,grid)
            local_load=1.5*(vp*np.conj(sum(i))).real/1000
            data.append([tx,*s[:2].real,s[-1].real if connected else 0,
                         local_load,abs(vp)*np.sqrt(1.5),abs(sum(i))/np.sqrt(2),s[0].imag])
        x=sol.y[:,-1]
    data=np.asarray(data)
    near=(data[:,0]>=0)&(data[:,0]<close)
    late=(data[:,0]>.30)&(data[:,0]<close)
    reconnect=(data[:,0]>=close)&(data[:,0]<close+.08)
    return data,{"island_median_source_kw":np.median(data[late,1]),
                  "island_min_pcc_ll_v":min(data[near,5]),"reclose_max_source_abs_kw":max(abs(data[reconnect,1])),
                  "current_before_after_peak_a":[abs(before),abs(after)],"projected_load_inductor_energy_change_j":energy_drop}
