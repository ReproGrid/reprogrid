"""One-converter Fig. 5 sequential circuit and PLL equilibrium conditions."""
import numpy as np
from scipy.optimize import root


def network(c,fault,gscale=1,fscale=1,direct=True):
    t=c["table_iii"]
    parallel=lambda a,b:a*b/(a+b)
    grid=gscale*complex(*t["grid_z_pu"])
    zero=parallel(3*grid,3*complex(*t["l2_z_pu"])+complex(*t["t2"]))
    z=np.array([zero,grid,grid])
    tseries=sum(complex(*t[k]) for k in ("l1_z_pu","l2_z_pu","t1","t2"))
    zf=fscale*t["zf_ohm"]*t["base_mva"]*1e6/(t["base_voltage_kv"]*1000)**2
    n=np.exp(2j*np.pi/3)
    basis=np.array([[1,1,1],[1,n*n,n],[1,n,n*n]])
    inv=basis.conj().T/3
    if direct:
        f0,f1,f2=np.eye(3)
        if fault=="SLG":
            branch=f0[:,None]
            b=np.array([[zf]])
        elif fault=="DLG":
            branch=np.column_stack([f1,f2])
            b=np.full((2,2),zf)
        else:
            branch=(f1-f2)[:,None]
            b=np.array([[zf]])
        delta=np.diag(z)@inv@branch
        measure=branch.T@basis
        trans=np.eye(3)-delta@np.linalg.solve(b+measure@delta,measure)
        trans=trans[1:,1:]
    else:
        g=np.array([grid,grid])
        if fault=="SLG":
            trans=np.eye(2)-np.outer(g,np.ones(2))/(sum(z)+3*zf)
        elif fault=="DLG":
            trans=np.full((2,2),1/(2+grid/(zero+3*zf)),dtype=complex)
        else:
            k=np.array([1,-1])
            trans=np.eye(2)-np.outer(g*k,k)/(2*grid+zf)
    eg=trans@np.array([t["voltage_kv"]/t["base_voltage_kv"],0])
    zg=grid*trans+tseries*np.eye(2)
    return eg,zg


def equilibrium(angles,eg,zg,inj):
    rotation=np.exp(1j*angles)
    i=inj*rotation
    u=(eg+zg@i)/rotation
    derivative=zg*1j*i[None,:]/rotation[:,None]-1j*np.diag(u)
    return u,derivative.imag


def find(eg,zg,inj,start):
    seeds=[start,np.angle(eg)]
    seeds += [np.angle(eg)+np.array([a,b]) for a,b in ((-1,1),(1,-1),(1,1),(-1,-1),(-2,0),(0,2),(0,-2))]
    fun=lambda z:equilibrium(z,eg,zg,inj)[0].imag
    jac=lambda z:equilibrium(z,eg,zg,inj)[1]
    for guess in seeds:
        solved=root(fun,guess,jac=jac,tol=1e-10)
        u,d=equilibrium(solved.x,eg,zg,inj)
        if max(abs(u.imag))<1e-8 and min(u.real)>1e-8 and max(np.diag(d))<-1e-8:
            return (solved.x+np.pi)%(2*np.pi)-np.pi
    return None


def limit(eg,zg,held,angle,moving,max_amp,step):
    inj=held.copy()
    def test(amp,seed):
        inj[moving]=amp*np.exp(1j*np.deg2rad(angle))
        return find(eg,zg,inj,seed)
    initial=test(0,np.angle(eg))
    if initial is None:
        return 0,None
    low=0.0
    hi=max_amp
    for x in np.arange(step,max_amp+1e-5,step):
        point=test(x,initial)
        if point is None:
            hi=x
            break
        low=x
        initial=point
    for _ in range(18):
        x=(low+hi)/2
        point=test(x,initial)
        if point is None:
            hi=x
        else:
            low=x
            initial=point
    return float(low),initial
