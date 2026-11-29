import numpy as np
from numpy.polynomial import Polynomial as Poly
from scipy.linalg import eig
from scipy.optimize import brentq


def constants(c):
    w=2*np.pi*c['f_hz']; tau=1/(2*np.pi*c['measurement_cutoff_hz'])
    zbase=c['vbase_peak']**2/c['sbase_phase']
    return w,tau,zbase


def branches(c,rho,load_multipliers=None):
    _,_,zbase=constants(c)
    b=np.array([[1.,0,0],[-1,1,0],[0,-1,1],[0,0,-1]])
    impedances=c['x_ohm_per_km']*np.array(c['distances_km'])*(np.asarray(rho)+1j)
    if load_multipliers is not None:
        load=np.asarray(c['loads_r_x_ohm']); z=(load[:,0]+1j*load[:,1])*load_multipliers
        return np.c_[b,np.eye(4)],np.r_[impedances,z]/zbase
    return b,impedances/zbase


def author_descriptor(c,m,ratio,k,loads=None):
    b,z=branches(c,ratio,loads); w,tau,_=constants(c); n=b.shape[1]; v=4
    a=np.zeros((12+2*n,12+2*n)); g=np.eye(len(a))
    θ,ω,V=(slice(j*v,(j+1)*v) for j in range(3)); id_=slice(12,12+n); iq=slice(12+n,12+2*n)
    eye=np.eye(v); line=np.diag(z.imag); res=np.diag(z.real)
    lp=eye/(w*m); lq=(k/m)*eye
    a[θ,ω]=eye
    a[ω,ω]=-lp/tau; a[ω,id_]=-b/tau
    a[V,V]=-lq/tau;  a[V,iq]=b/tau
    a[id_,V]=w*b.T; a[id_,id_]=-w*res; a[id_,iq]=w*line
    a[iq,θ]=w*b.T; a[iq,id_]=-w*line; a[iq,iq]=-w*res
    g[ω,ω]=lp; g[V,V]=lq; g[id_,id_]=line; g[iq,iq]=line
    return a,g


def full(c,m,rho,k,loads=None):
    a,g=author_descriptor(c,m,rho,k,loads)
    return eig(a,g,right=False)


def modal_roots(c,k,rho,mu):
    w,tau,_=constants(c); s=Poly([0.,1]); g=1+tau*s
    f=g*g*((rho+s/w)**2+1)
    q=k*s/w*f+g*(k+s/w)*mu+mu**2
    return q.roots()


def threshold(c,k,rho):
    def score(mu):
        return max(modal_roots(c,k,rho,mu).real)
    return brentq(score,1e-3,40,xtol=1e-11)
