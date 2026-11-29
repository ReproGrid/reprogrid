"""One-degree-of-freedom PMSM, sampled observer and exact scalar CBF projection."""
import numpy as np


def pulse(t,case):
    if case=='I':
        return .1+.05*np.sin(2*np.pi*t)
    if case=='II':
        return .1+.15*np.sin(2*np.pi*t)
    w=1.5*np.pi
    return .05+.15*np.sin(w*t-np.pi/2) if t<10 else -.05-.05*np.cos(w*t)


def ref(p,t):
    w=p['desired_omega_rad_s']; A=p['desired_amp_rad']
    return A*np.cos(w*t),-A*w*np.sin(w*t),-A*w*w*np.cos(w*t)


def envelope(p,case,t):
    a=p['bound_rate']
    v=np.asarray(case['envelope_amplitude_rad'])*np.exp(-a*t)
    return v+p['bound_floor'],-a*v,a*a*v


def project(v,lo,hi,limit):
    bottom,top=max(-limit,lo),min(limit,hi)
    if bottom<=top:
        return np.clip(v,bottom,top),True
    return np.clip((lo+hi)/2,-limit,limit),False


def ppc_target(p,e,z,pb,pdot,pdd):
    P,Q=pb
    L=P+e; R=Q-e
    mu,nu=pdot
    if min(L,R)<=0:
        return None
    eta=np.log(L/P)-np.log(R/Q)
    rx=1/L+1/R
    rt=mu/L-mu/P-nu/R+nu/Q
    exx=-1/L**2+1/R**2
    ext=-mu/L**2-nu/R**2
    ett=pdd[0]*(1/L-1/P)-mu*mu*(1/L**2-1/P**2)-pdd[1]*(1/R-1/Q)+nu*nu*(1/R**2-1/Q**2)
    k1,k2=p['PPC']
    return (-(k1+k2)*(rx*z+rt)-k1*k2*eta-exx*z*z-2*ext*z-ett)/rx


def simulate(p,s,case,kind,*,jf=.9,multiplier=1.,fs=1000):
    J0=p['J_kg_m2']; J=J0*jf
    B=p['B_Nms']; kt=1.5*p['pole_pairs']*p['psi_f_Wb']
    limit=p['Iq_limit_A']; c=case['name']
    if c=='I':
        d0,d1=.15/J,.05*2*np.pi/J
    elif c=='II':
        d0,d1=.25/J,.15*2*np.pi/J
    else:
        d0,d1=.20/J,.15*1.5*np.pi/J
    d0*=multiplier; d1*=multiplier
    L=p['observer_L']
    l1,l2=p['PP_CBF']
    k1,k2=p['baseline']
    t=np.arange(round(case['duration_s']*fs)+1)/fs
    data=[]
    theta=omega=qobs=0.
    h=1/fs
    rounds=s['internal_integrator_substeps']
    tau=h/rounds
    decay=np.exp(-L*h)
    b=kt/J0

    # Exact ZOH quadrature for the first-order shaft speed, plus Simpson angle integral.
    aa=B/J
    gain=np.exp(-aa*tau)
    half=np.exp(-aa*tau/2)
    for now in t:
        td,dim,dd=ref(p,now)
        e=theta-td
        werr=omega-dim
        widths,pdot,pdd=envelope(p,case,now)
        h1dot,h2dot=werr+pdot[0],pdot[1]-werr
        dhat=qobs+L*werr
        epsilon=(d0-d1/L)*np.exp(-now*L)+d1/L
        f=-B/J0*omega-dd
        dactual=(-B*omega-pulse(now,c))/J+B/J0*omega
        v=(-k1*e-k2*werr-f-dhat)/b
        lo=(-f-(l1+l2)*h1dot-l1*l2*(widths[0]+e)-pdd[0]-dhat+epsilon)/b
        hi=(-f+(l1+l2)*h2dot+l1*l2*(widths[1]-e)+pdd[1]-dhat-epsilon)/b
        feasible=True
        if kind=='CBF':
            act,feasible=project(v,lo,hi,limit)
        elif kind=='PPC':
            q=ppc_target(p,e,werr,widths,pdot,pdd)
            if q is None:
                data.append([now,theta,omega,e,0,-widths[0],widths[1],True,epsilon,dhat,dactual,lo,hi])
                return np.asarray(data),float(now)
            act=np.clip((q-f-dhat)/b,-limit,limit)
        else:
            act=np.clip(v,-limit,limit)
        dactual+=(kt/J-b)*act
        data.append([now,theta,omega,e,act,-widths[0],widths[1],feasible,epsilon,dhat,dactual,lo,hi])
        qobs=decay*qobs-(1-decay)*(f+b*act+L*werr)
        for j in range(rounds):
            start=now+j*tau
            # Substep load is integrated with the exact exponential ZOH, sampled at the midpoint.
            equilibrium=(kt*act-pulse(start+tau/2,c))/B
            midpoint=half*omega+(1-half)*equilibrium
            end=gain*omega+(1-gain)*equilibrium
            theta+=tau*(omega+4*midpoint+end)/6
            omega=end
    return np.asarray(data),None
