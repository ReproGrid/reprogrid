"""Physical Fig. 3(a) branch and literal Eqs. (11)–(15) prediction."""
import numpy as np
from scipy.linalg import expm


def zoh(A,b,step):
    aug=np.zeros((len(b)+1,len(b)+1))
    aug[:-1,:-1]=A
    aug[:-1,-1]=b
    F=expm(aug*step)
    return F[:-1,:-1],F[:-1,-1]


def physical(x,p,r,topology,stiff=False):
    vB,vC,ix,iB,iC,vcB,vcC=x
    vcap=np.array([vB,vC])
    i=np.array([iB,iC])
    vcoupling=np.array([vcB,vcC])
    L,C,V,R=p["L"],p["C"],p["Vin"],p["R"]
    rl,rc,rt=r
    # Fig. 1 Qx conductive, Q1/Q2 open: x node is clamped to Vdc.
    if topology=="phase-resistance":
        Y=np.eye(2)/R
        u=np.zeros(2)
    else:
        Y=(np.eye(2)-np.ones((2,2))/3)/R
        u=np.full(2,V/(3*R))
    cap_i=np.linalg.solve(np.eye(2)+rc*Y,i-Y@vcap+u)
    terminals=vcap+rc*cap_i
    ds=np.r_[cap_i/C,(V-rl*ix)/p["Lx"],
              (V+vcoupling-(rl+rt)*i-terminals)/L,
              np.zeros(2) if stiff else -i/p["Ccoupling"]]
    return ds,terminals,cap_i


def physical_affine(p,r,topology,stiff=False):
    f=lambda z: physical(z,p,r,topology,stiff)[0]
    b=f(np.zeros(7))
    A=np.column_stack([f(c)-b for c in np.eye(7)])
    return A,b


def printed(p,r,mode):
    qx,q1,q2=mode
    V,R,L,C=p["Vin"],p["R"],p["L"],p["C"]
    rl,rc,rt=r
    gm=np.zeros((5,5))
    gm[0,0]=gm[1,1]=-1/(C*(rc+R))
    gm[0,3]=R*(1-2*q2)/(C*(rc+R))
    gm[1,4]=R*(1-2*q1)/(C*(rc+R))
    # Equal intermediate ESRs give the continuous rt/2 expression.
    gm[2,2]=-rl*qx/p["Lx"]+(1-qx)*(rt*(2*q1-1)/2+rl*(q1+q2-1))
    gm[3,0]=-R/(L*(rc+R))
    gm[3,3]=rc*R*(2*q2-1)/(L*C*(rc+R))+rl*(1+2*qx*q2-2*qx-2*q2)/(L*C)
    gm[4,4]=rc*R*(2*q1-1)/(L*C*(rc+R))+rl*(1+2*qx*q1-2*qx-2*q1)/(L*C)
    H=np.zeros((5,3))
    H[2,2]=qx/p["Lx"]
    H[3,[0,2]]=qx*(1-q2)/L
    H[4,[1,2]]=qx*(1-q1)/L
    return gm,H


def references(p,angle,amplitude):
    a=np.array(angle)
    v=p["Vin"]+amplitude*np.column_stack([np.zeros(len(a)),np.sin(a),np.sin(a-np.pi/3)])
    return v,v-v[:,[1,2,0]]


def cost(cfg,x,u,s,u_ref):
    """Evaluate Fig. 4/Eq. 18's first/second switch vectors as printed."""
    p=cfg["pub"]
    mats=s
    first=[]
    second=[]
    for F,b in mats:
        x1=F@x+b@u
        first.append(x1)
        second.append([F2@x1+b2@u for F2,b2 in mats])
    current_threshold=.5*np.array([p["ix_sat"],p["iout_sat"],p["iout_sat"]])
    first,second=np.array(first),np.array(second)
    voltage=np.sum((first[:,None,:2]-u_ref[0])**2+(second[:,:,:2]-u_ref[1])**2,axis=2)
    penalty=p["weight"]*np.sum(np.maximum(abs(second[:,:,2:])-current_threshold,0)**2,axis=2)
    scores=voltage+penalty
    selected=np.unravel_index(np.argmin(scores),scores.shape)
    best_single=int(np.argmin(np.sum((first[:,:2]-u_ref[0])**2,axis=1)+p["weight"]*
                            np.sum(np.maximum(abs(first[:,2:])-current_threshold,0)**2,axis=1)))
    same=int(np.argmin(np.diag(scores)))
    return selected,best_single,same,scores,first,second
