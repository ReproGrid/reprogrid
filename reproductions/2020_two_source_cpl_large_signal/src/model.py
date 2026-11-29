import numpy as np


def circuit(case):
    return [np.asarray(case[x],float) for x in ('Vs_V','Rp_ohm','Rq_ohm','Rt_ohm','Lq_H','Lt_H','Cb_F')]


def dynamics(y,case,P,Vmin):
    Vs,Rp,Rq,Rt,Lq,Lt,C=circuit(case)
    q,l,v=y[:2],y[2:4],y[4:6]
    bus=y[6]
    ir=(Vs-v)/Rp
    iload=P/max(bus,Vmin)
    return np.r_[(Vs-v-Rq*q)/Lq,(v-bus-Rt*l)/Lt,(q+ir-l)/C,
                 (sum(l)-bus/case['RL_ohm']-iload)/case['CL_F']]


def reduction(case):
    Vs,Rp,Rq,Rt,*_=circuit(case)
    z=Rt+Rp*Rq/(Rp+Rq)
    feed=sum(Vs/z)
    conductive=sum(1/z)+1/case['RL_ohm']
    return feed,conductive


def roots(case,P,Vmin):
    f,G=reduction(case)
    diff=f*f-4*G*P
    sol=[]
    if diff>=0:
        q=np.unique([(f+np.sqrt(diff))/(2*G),(f-np.sqrt(diff))/(2*G)])
        sol.extend(float(v) for v in q if v>=Vmin)
    q=(f-P/Vmin)/G
    if q<=Vmin and q>=0:
        sol.append(q)
    return sorted(set(sol))


def equilibrium(case,bus):
    Vs,Rp,Rq,Rt,Lq,Lt,C=circuit(case)
    Rsource=Rp*Rq/(Rp+Rq)
    line=(Vs-bus)/(Rsource+Rt)
    vc=bus+Rt*line
    iq=(Vs-vc)/Rq
    return np.r_[iq,line,vc,bus]


def criterion(case,P,bus,Vmin):
    Vs,Rp,Rq,Rt,Lq,Lt,Cb=circuit(case)
    A=np.diag(np.r_[Rp,Rq,Rt])
    L=np.diag(np.r_[0.,0.,Lq,Lt])
    C=np.diag(np.r_[Cb,case['CL_F']])
    I=np.eye(2)
    gamma=np.vstack([np.column_stack([-I,np.zeros(2)]),
                     np.column_stack([-I,np.zeros(2)]),
                     np.column_stack([I,-np.ones(2)])])
    ai=np.linalg.inv(A)
    W=gamma.T@ai@gamma
    q=np.linalg.svd(np.sqrt(L)@ai@gamma@np.linalg.inv(np.sqrt(C)),compute_uv=False)[0]
    reduced=1/case['RL_ohm']-(P/(bus*bus) if bus>Vmin else 0.)
    second=np.diag([0,0,reduced])
    full=np.block([[A,-gamma],[-gamma.T,second+2*W]])
    cond=second+W
    W_schur=cond[2,2]-cond[2,:2]@np.linalg.solve(cond[:2,:2],cond[:2,2])
    R0=np.diag([0,0,1/case['RL_ohm']])
    large=np.block([[A,-gamma],[-gamma.T,R0+2*W]])
    return float(q),float(W_schur),float(np.min(np.linalg.eigvalsh(full))),float(np.min(np.linalg.eigvalsh(large)))
