import numpy as np
from scipy.linalg import eigvalsh,expm


def mechanics(p,multiplier=1.,propylene_damping=0.):
    m=np.array(p['inertia_kg_m2'])
    k=np.array(p['stiffness_Nm_rad'],dtype=float)
    k[1]*=multiplier
    d=np.array(p['shaft_damping_Nms_rad'])
    incidence=np.eye(6)[:,:-1]-np.eye(6)[:,1:]
    mass_inv=np.diag(1/m)
    shaft_drag=(incidence*d)@incidence.T
    shaft_drag[-1,-1]+=propylene_damping
    matrix=np.block([[np.zeros((5,5)),incidence.T],
                     [-mass_inv@(incidence*k),-mass_inv@shaft_drag]])
    B=np.zeros((11,2))
    B[5,0]=1/m[0]
    B[-1,1]=-1/m[-1]
    C=np.eye(11)[1]
    return matrix,B,C,incidence,m,k,shaft_drag


def G(p,s,multiplier=1.,drag=0.):
    A,B,C,*_=mechanics(p,multiplier,drag)
    return C@np.linalg.solve(s*np.eye(len(A))-A,B[:,0])


def G_physical(p,s,multiplier=1.,drag=0.):
    _,_,_,incidence,m,k,D=mechanics(p,multiplier,drag)
    stiffness=(incidence*k)@incidence.T
    source=np.eye(6)[:,0]
    motor_angles=np.linalg.solve(s*s*np.diag(m)+s*D+stiffness,source)
    return incidence[:,1]@motor_angles


def gi(s,design):
    omega,c=design
    return omega*omega*s/(s*s+c*s+omega*omega)


def design_bounds(p):
    wx=2*np.pi*p['cross_Hz']
    wm=2*np.pi*p['design_modal_Hz']
    H=G(p,1j*wx)
    phaseD=np.angle(-np.exp(-1j*np.angle(H)))
    slope=wx*np.tan(phaseD)
    K=p['gain_K']
    cmin=wx*wx/(10**(-p['GM_dB']/20)/(abs(K*H)*np.cos(phaseD))-slope)
    t=np.tan(np.deg2rad(p['allowed_phase_deg']))
    cmax=t*(wx*wx-wm*wm)/(wm-t*slope)
    return [(np.sqrt(wx*wx+slope*c),c) for c in (cmin,cmax)]


def modes_undamped(p):
    _,_,_,U,m,k,_=mechanics(p)
    values=eigvalsh((U*k)@U.T,np.diag(m))
    return np.sqrt(values[1:])/(2*np.pi)


def close(p,mode,design,multiplier=1.,drag=0.):
    A,B,C,_,_,k,_=mechanics(p,multiplier,drag)
    K=p['gain_K']
    if mode=='open':
        return A,B,k
    if mode=='derivative':
        return A-K*np.outer(B[:,0],C@A),B,k
    w,wc=design
    D=np.zeros((13,13))
    D[:11,:11]=A
    D[:11,12]=-K*w*w*B[:,0]
    D[11,12]=1
    D[12,:11]=C
    D[12,11:]=[-w*w,-wc]
    return D,np.vstack([B,np.zeros((2,2))]),k


def step_discretize(A,B,dt):
    n=len(A)
    full=np.zeros((n+2,n+2))
    full[:n,:n]=A
    full[:n,n:]=B
    c=expm(full*dt)
    return c[:n,:n],c[:n,n:]
