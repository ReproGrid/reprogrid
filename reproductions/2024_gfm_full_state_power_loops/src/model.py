"""Original grid port, error states and independent controllability Gramian."""
import numpy as np
from scipy.integrate import quad_vec
from scipy.linalg import expm
from scipy.optimize import root


def power(v,angle,rg,xg,vg):
    e=v*np.exp(1j*angle)
    return e*np.conj((e-vg)/complex(rg,xg))


def linearization(t,rg,xg):
    vg=t["grid_v_pu"]
    def eq(z):
        d,v=z
        s=power(v,d,rg,xg,vg)
        return [s.real-t["p0"],v-1+t["dq"]*(s.imag-t["qref"])]
    guess=root(eq,[.05,.99],tol=1e-11)
    d,v=guess.x
    rho=rg*rg+xg*xg
    c,s=np.cos(d),np.sin(d)
    pq=np.array([[v*vg*(rg*s+xg*c),2*v*rg+vg*(xg*s-rg*c)],
                 [v*vg*(xg*s-rg*c),2*v*xg-vg*(rg*s+xg*c)]])/rho
    w=2*np.pi*t["frequency_hz"]
    col=np.array([t["dp"],t["dq"]])*pq[:,0]
    a=np.array([[0,0,col[0]],[0,0,col[1]],[0,0,0]])
    b=np.array([[1,t["dp"]*pq[0,1]],[0,1+t["dq"]*pq[1,1]],[w,0]])
    return a,b,pq,guess.x


def gramian(a,b,t):
    bb=b@b.T
    ab=a@b
    p=bb*t+(ab@b.T+b@ab.T)*t**2/2+(ab@ab.T)*t**3/3
    independent=quad_vec(lambda z:expm(a*z)@bb@expm(a.T*z),0,t,epsabs=1e-12)[0]
    return p,independent
