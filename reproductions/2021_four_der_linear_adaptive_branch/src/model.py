"""Original four-DER LV circuit and source normalized LAC update."""

import numpy as np
from scipy.optimize import root


class Circuit:
    def __init__(self,p,hz,perturbed,active_load):
        self.nom=p["v"]
        self.w=2*np.pi*hz
        rc=np.array(p["inner_Rc"])
        lc=np.array(p["inner_Lc"])
        lc[0]*=p["lc_factor"] if perturbed else 1
        self.Yc=1/(rc+1j*self.w*lc)
        Y=np.diag(self.Yc)
        loads=np.array(p["load"])@np.array([1,1j])
        Y[0,0]+=np.conj(loads[0])*1000/(1.5*self.nom**2)
        Y[2,2]+=np.conj(loads[1])*1000/(1.5*self.nom**2)
        for i,(r,l) in enumerate(p["outer_line"]):
            y=1/(r+1j*self.w*l)
            Y[i,i]+=y
            Y[i+1,i+1]+=y
            Y[i,i+1]-=y
            Y[i+1,i]-=y
        self.Y=Y
        self.inverse=np.linalg.inv(Y)
        self.cpl=np.conj(loads[2])*1000/1.5 if active_load else 0

    def evaluate(self,E):
        inj=self.Yc*E
        v=self.inverse@inj
        if self.cpl:
            for _ in range(5):
                v=self.inverse@(inj-np.r_[0,0,0,self.cpl/np.conj(v[3])])
        return 1.5*E*np.conj((E-v)*self.Yc),v


def init(p,q,c):
    droop=np.array(p["dq"])
    n=np.array(q["base_current_hz_droop"])*2*np.pi
    def err(x):
        v=x[3:]
        E=v*np.exp(1j*np.r_[0,x[:3]])
        s,_=c.evaluate(E)
        freq=n*s.real
        return np.r_[freq[1:]-freq[0],v-p["v"]+droop*s.imag]
    eq=root(err,np.r_[[0,0,0],[p["v"]]*4],tol=1e-11).x
    return np.r_[0,eq[:3]],eq[3:],max(abs(err(eq)))


def lac_update(theta,phi,target,rho,floor):
    error=target-theta.T@phi
    if np.linalg.norm(error)>2*rho:
        theta=theta+np.outer(phi,error)/(1+phi@phi)
    u,d,v=np.linalg.svd(theta[4:].T,full_matrices=False)
    out=theta.copy()
    out[4:]=((u*np.maximum(d,floor))@v).T
    return out,error


def replay(p,q,tau,filter_a,rho,d,hz,enabled=True):
    T=p["secondary_s"]
    t=np.arange(round(p["end"]/T)+1)*T
    nets=[Circuit(p,hz,False,False),Circuit(p,hz,False,True),Circuit(p,hz,True,True)]
    angle,V,res=init(p,q,nets[0])
    n=2*np.pi*np.array(q["base_current_hz_droop"])
    droop=np.array(p["dq"])
    old=V/p["v"]
    control=np.ones((len(t),4))
    history=np.zeros((len(t),8))
    decay=np.exp(-T/q["theta_prior_time_s"])
    prior=np.r_[(decay-filter_a)*np.eye(4),(1-decay)*np.eye(4)]
    parameters=np.broadcast_to(prior,(d,*prior.shape)).copy()
    low,high=q["command_limit_pu"]
    trace=np.zeros((len(t),7))
    clipping=0
    for k,time in enumerate(t):
        v=V/p["v"]
        z=v-filter_a*old
        estimate=parameters[k%d]
        if k>=d and enabled:
            estimate,error=lac_update(estimate,history[k-d],z,rho,q["minimum_singular_B"])
            parameters[k%d]=estimate
        else:
            error=np.zeros(4)
        if time>=p["on"] and enabled:
            u=np.linalg.solve(estimate[4:].T,(1-filter_a)-estimate[:4].T@v)
            clipping+=int(np.any((u<low)|(u>high)))
            control[k]=np.clip(u,low,high)
        history[k]=np.r_[v,control[k]]
        command=p["v"]*control[max(k-d+1,0)]
        plant=nets[int(time>=p["load_at"])+int(time>=p["lc_at"])]
        def rhs(theta,vv):
            pp,_=plant.evaluate(vv*np.exp(1j*theta))
            f=-n*pp.real
            return f-f[0],(command-droop*pp.imag-vv)/tau
        trace[k]=[time,*V,np.linalg.norm(error),min(np.linalg.svd(estimate[4:].T,compute_uv=False))]
        # Midpoint substeps preserve the declared hold and avoid numerical phase drift.
        step=T/8
        for _ in range(8):
            da,dv=rhs(angle,V)
            ma,mv=rhs(angle+step*da/2,V+step*dv/2)
            angle+=step*ma
            V+=step*mv
        old=v
    mask=t>=p["on"]
    final=t>=p["end"]-.5
    return trace,{"mean_tracking_rms_v":np.sqrt(np.mean((trace[mask,1:5]-p["v"])**2)),
                  "final_mean_v":np.mean(trace[final,1:5],axis=0).tolist(),
                  "min_output_v":trace[mask,1:5].min(),"max_output_v":trace[mask,1:5].max(),
                  "clipped_samples":clipping,"initial_residual":res}
