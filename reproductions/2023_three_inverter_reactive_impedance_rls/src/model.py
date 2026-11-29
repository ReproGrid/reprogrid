"""Steady feeder equations, sample-time-sensitive RLS, and SOGI."""
import numpy as np
from scipy.optimize import root


def equilibrium(p,level,Z,vsec,held=None):
    nominal=p["Vrms"]*np.sqrt(2)
    apparent=complex(*level)
    n=p["nQ"]
    adm=np.conj(apparent)/(1.5*nominal**2)
    def unpack(x):
        E=x[:3]*nominal*np.exp(1j*x[3:6])
        V=x[6]*nominal
        offset=x[7]*nominal if vsec else (held if held is not None else 0)
        I=(E-V)/Z
        Sout=1.5*E*np.conj(I)
        return E,V,I,Sout,offset
    def error(x):
        E,V,I,S,offset=unpack(x)
        ref=nominal+offset-n*S.imag
        balance=I.sum()-V*adm
        out=np.r_[(abs(E)-ref)/nominal,np.diff(S.real)/p["rated_W"],
                  balance.real/(p["rated_W"]/nominal),balance.imag/(p["rated_W"]/nominal)]
        return np.r_[out,x[6]-1] if vsec else out
    x0=np.r_[[1.0]*3,[.02]*3,1.0]
    if vsec: x0=np.r_[x0,0]
    s=root(error,x0,tol=1e-11)
    E,V,I,S,d=unpack(s.x)
    if np.max(abs(error(s.x)))>1e-8:
        raise ValueError(s.message)
    Sbus=1.5*V*I.conj()
    return E,V,I,Sbus,d,np.max(abs(error(s.x)))


def rls(phase_i,phase_v,dt,omega,forget,delay,noise,rng):
    N=round(2/dt)
    t=dt*np.arange(N)
    i=np.real(phase_i*np.exp(1j*omega*t))+rng.normal(0,noise,len(t))
    idx=t-dt*delay
    v=np.real(phase_v*np.exp(1j*omega*idx))+rng.normal(0,noise,len(t))
    samples=np.vstack([i[:-1],v[:-1]]).T
    beta=np.array([0.99,0.05])
    C=1000*np.eye(2)
    for a,b in zip(samples,i[1:]):
        g=C@a/(forget+a@C@a)
        beta+=g*(b-a@beta)
        C=(C-np.outer(g,a)@C)/forget
    a,b=beta
    return (1-a)/b,dt/b


def separate_phasor_fit(i,V,omega,Ts):
    grid=Ts*np.arange(round(.2/Ts))
    a=np.exp(1j*omega*grid)
    current=np.real(i*a); derivative=np.real(1j*omega*i*a)
    return np.linalg.lstsq(np.column_stack((current,derivative)),np.real(V*a),rcond=None)[0]


def sogi(z,omega,K,R,L):
    return K*omega*(z*R-omega**2*L)/(z**2+K*omega*z+omega**2)
