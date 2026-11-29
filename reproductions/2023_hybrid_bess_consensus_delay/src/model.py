"""Original graph, physical/literal SOC, and uniform-delay control mode."""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import lambertw


def laplacian(p,dropped=()):
    n=p["agents"]
    mat=np.zeros((n,n))
    for i,j in p["edges"]:
        if [i,j] not in dropped:
            mat[i,j]=mat[j,i]=1
    return np.diag(mat.sum(axis=1))-mat


def critical(tau,M):
    values=np.linalg.eigvals(M).real
    return -min(values) if tau==0 else max(np.real(lambertw(-values*tau,0))/tau)


def mode_replay(rate,delay,duration,dt):
    n=round(duration/dt)+1
    z=np.zeros(n)
    z[0]=1.
    k=int(round(delay/dt))
    for j in range(1,n):
        idx=j-1-k
        v=1 if idx<0 else (z[idx]+z[idx+1])/2
        z[j]=z[j-1]-dt*rate*v
    return z


def simulate(p,q,failures):
    n=p["agents"]
    H=np.zeros((n,n))
    H[p["leader"],p["leader"]]=1
    z0=np.r_[np.linspace(.52,.81,n),np.linspace(.1,-.1,n)+q["allocation_baseline_pu"]/n,
             np.ones(3),[.45,.35,.20],np.ones(n),np.zeros(4)]
    E0=np.sum(z0[:n])
    out=[]
    steps=[0,*p["switch_sec"],p["P_step_s"],p["Q_step_s"],q["duration_s"]]
    steps=sorted(set(steps))
    G=q["base_gain"]
    balance=0.
    for start,end in zip(steps,steps[1:]):
        removed=[]
        if failures and p["switch_sec"][1]<=start<p["switch_sec"][2]:
            removed=p["reduced_graph_break"]
        elif failures and start>=p["switch_sec"][2]:
            removed=p["late_graph_break"]
        L=laplacian(p,removed)
        aca=L[:3,:3]
        LL=aca-np.diag(aca.sum(axis=1))
        if start==p["P_step_s"]:
            z0[n:n+3]+=p["P_Q_step"]/3
        if start==p["Q_step_s"]:
            z0[15]+=p["P_Q_step"]
        active=float(start>=p["switch_sec"][0])
        def f(t,x):
            E,P,O,Q,V=x[:6],x[6:12],x[12:15],x[15:18],x[18:24]
            yQ=np.r_[Q,P[3:]]
            Pa=p["P_Q_step"]*(start>=p["P_step_s"])+q["allocation_baseline_pu"]
            Qa=p["P_Q_step"]*(start>=p["Q_step_s"])+q["allocation_Q_pu"]
            w_out=O-P[:3]
            v_out=V-yQ
            target=np.array([Pa/2-sum(P[:3]), w_out[p["BILPC_observer"]],
                             Qa-sum(Q),v_out[p["BILPC_observer"]]])
            yl=x[24:]-np.array([0,x[24],0,x[26]])
            return np.r_[-P/p["energy_scale"]-active*G*(L@E),-active*G*(L@P),
                 -active*G*(LL@O+H[:3,:3]@(w_out-1)), -active*G*(LL@Q),
                 -active*G*(L@V+H@(v_out-1)), -active*G*(yl-target)]
        dt=q["dt"]*10
        tt=np.linspace(start,end,round((end-start)/dt)+1)
        Y=solve_ivp(f,(start,end),z0,t_eval=tt,method="DOP853",rtol=1e-9,atol=1e-11).y.T
        start_mean=np.sum(z0[n:2*n])
        for t,x in zip(tt[:-1],Y[:-1]):
            total_loss=balance+(t-start)*start_mean/p["energy_scale"]
            physical=np.sum(x[:n])-E0
            out.append([t,np.ptp(x[n:2*n]),physical,total_loss,np.ptp(x[:n]),physical+total_loss,
                        x[24],x[26],np.ptp(x[15:18])])
        balance+=(end-start)*start_mean/p["energy_scale"]
        z0=Y[-1].copy()
    return np.array(out)
