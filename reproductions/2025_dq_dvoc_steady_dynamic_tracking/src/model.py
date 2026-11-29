import numpy as np
from scipy.optimize import root


def impedance(p,rpu=0.,only_grid=False):
    Zbase=p['E_peak_V']/p['I_peak_A']
    L=p['Lg_H']+(0 if only_grid else p['Lf_H'])
    return rpu+1j*2*np.pi*p['grid_Hz']*L/Zbase


def exact_classic_error(mag,eta,theta_delay,mu):
    return mag*mag*(1-np.exp(1j*theta_delay)-1j*mu*(1-mag*mag))/eta


def powers(mag,angle,z):
    v=mag*np.exp(1j*angle)
    i=(v-1)/z
    return v*i.conjugate(),i


def operating_point(p,pr,qr,eta,mu,delay,classic=False,R=0.,grid_only=False):
    w=2*np.pi*p['grid_Hz']
    Z=impedance(p,R,grid_only)
    desired=complex(pr,qr)
    def mismatch(a):
        V,theta=a
        S,I=powers(V,theta,Z)
        error=(exact_classic_error(V,eta,w*delay,mu) if classic
               else complex(0,-V*V*mu*(1-V*V)/eta))
        d=S+error-desired
        return [d.real,d.imag]
    guess=[1+qr*Z.imag,np.arcsin(np.clip(pr*Z.imag,-.9,.9))]
    solution=root(mismatch,guess,tol=1e-11)
    if np.linalg.norm(mismatch(solution.x))>1e-8:
        raise ValueError("Cannot locate the declared high-voltage solution.")
    V,phase=solution.x
    S,I=powers(V,phase,Z)
    return V,phase,S,I


def physical_plant(p,s,mag,phase,grid_only=True):
    Z=impedance(p,only_grid=grid_only)
    w=2*np.pi*p['grid_Hz']
    x=Z.imag
    S,I=powers(mag,phase,Z)
    local=I*np.exp(-1j*phase)
    return np.linalg.solve([[s,-w],[w,s]],[[0,w/x],[w*mag/x,0]])+np.array([[local.imag,0],[-local.real,0]])


def appendix(p,s,mag,phase):
    w=2*np.pi*p['grid_Hz']
    x=impedance(p,only_grid=True).imag
    theta=phase
    d=s*s+w*w
    return np.array([[(np.cos(theta)-mag)*s*s/(x*d)+np.cos(theta)*w*w/(x*d),w*s/(x*d)],
                     [-(s*s+w*w)*np.sin(theta)/(x*d)+w*mag*s/(x*d),-w*w/(x*d)]])


def initial(p,pr,qr,eta,mu,R,feed_forward):
    mag,angle,_,cur=operating_point(p,pr,qr,eta,mu,0,R=R)
    vff=np.arcsin(pr*impedance(p,R).imag/mag) if feed_forward else 0.
    iq=cur*np.exp(-1j*angle)
    return np.array([mag,angle-vff,cur.real,cur.imag,iq.real,iq.imag,vff])


def dynamics(t,z,p,pr,qr,eta,mu,R,virtual_r,hpf,feed_forward,Tff,grid_rate):
    w=2*np.pi*p['grid_Hz']
    mag,delta,dr,qr0,lp_d,lp_q,ff=z
    angle=delta+ff
    phase=np.exp(1j*angle)
    ig=complex(dr,qr0)
    local=ig/phase
    LP=complex(lp_d,lp_q)
    Vcmd=(mag-virtual_r*(local-LP))*phase
    Z=impedance(p,R)
    dI=w/Z.imag*(Vcmd-1-R*ig)-1j*w*grid_rate*ig
    dV=w*(mu*mag*(1-mag*mag)+eta*(qr/mag+local.imag))
    dtheta=w*(1-grid_rate+eta*(pr/mag-local.real)/mag)
    dLP=2*np.pi*hpf*(local-LP)
    arc=np.arcsin(np.clip(pr*Z.imag/mag,-1,1))
    dff=(arc-ff)/Tff if feed_forward else 0.
    return [dV,dtheta,dI.real,dI.imag,dLP.real,dLP.imag,dff]
