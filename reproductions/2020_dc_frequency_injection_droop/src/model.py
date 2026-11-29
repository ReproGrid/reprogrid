"""Two-feeder frequency injection and DC outer dynamics."""
import numpy as np
from scipy.optimize import root_scalar


def port(g,case,p,kind,dc_r=None):
    v=g["voltage_v"]
    r=np.array(g["r_ohm"][case] if dc_r is None else dc_r)
    y=1/r
    rload=v*v/p
    rac=g["case_ii_virtual_r_ohm"] if case==1 else 0
    yac=1/(r+rac+1j*np.array(g["x_ohm"][case]))
    ac=np.diag(yac)-np.outer(yac,yac)/(sum(yac)+1/rload)
    dc=np.diag(y)-np.outer(y,y)/(sum(y)+1/rload)
    return ac,dc,y,rload


def powers(ac,delta,amp):
    vv=amp*np.exp(1j*delta*np.array([.5,-.5]))
    d=1j*np.array([.5,-.5])*vv
    i=ac@vv
    return .5*vv*i.conj(),.5*(d*i.conj()+vv*(ac@d).conj())


def solve(g,case,p,wc,sign,kind,dc_r=None):
    ac,dc,y,rload=port(g,case,p,kind,dc_r)
    v0=g["voltage_v"]
    df=np.array(g["droop_hz_per_a"])
    qu=g["dq"][case]
    amp=g["ac_peak_v"]
    vdiff=np.array([-df[0],df[1]])
    def pwr(d):
        q,dq=powers(ac,d,amp)
        if case==2:
            return sign*q.real,sign*dq.real
        return q.imag,dq.imag
    def flow(z):
        v=v0-qu*z
        if kind=="resistor":
            u=float(y@v/(sum(y)+1/rload))
            return dc@v,u,dc
        b=float(y@v)
        root=np.sqrt(max(b*b-4*sum(y)*p,0))
        u=(b+root)/(2*sum(y))
        jac=np.diag(y)-np.outer(y,y)/(sum(y)-p/(u*u))
        return y*(v-u),u,jac
    def scalar(d):
        return float(vdiff@flow(pwr(d)[0])[0])
    s=root_scalar(scalar,x0=0,x1=.02,method="secant",xtol=1e-12)
    d=s.root
    q,dq=pwr(d)
    i,v,didv=flow(q)
    eta=-2*np.pi*qu*vdiff@didv
    mat=np.block([[np.zeros((1,1)),eta[None,:]],[(wc*dq)[:,None],-wc*np.eye(2)]])
    eigen=np.linalg.eigvals(mat)
    polynomial=np.roots([1,wc,-wc*eta@dq])
    def rhs(x):
        return np.r_[2*np.pi*vdiff@flow(x[1:])[0],wc*(pwr(x[0])[0]-x[1:])]
    return {"delta":d,"voltage":v,"i":i,"q":q,"lambda":eigen,"poly":polynomial,
            "frequency":g["frequency_hz"]-df*i,"rhs":rhs}
