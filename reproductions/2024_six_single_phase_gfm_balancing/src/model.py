"""Independent exact wye–delta circuit and published 2-state phase reduction."""

import numpy as np
from scipy.integrate import solve_ivp


def exp_wrap(angle):
    return np.angle(np.exp(1j*angle))


class Circuit:
    def __init__(self,p,secondary,r=None,l=None):
        self.p=p
        self.n=p['ratio'][0]/p['ratio'][1]
        self.zp,self.zs,self.z0=(complex(*p[k]) for k in ['zp','zs','zmag'])
        self.r=secondary
        self.load=p['primary_r']
        resistance=np.full((3,2),p['r_out_ohm']) if r is None else np.asarray(r).reshape(3,2)
        inductance=np.full((3,2),p['l_out_h']) if l is None else np.asarray(l).reshape(3,2)
        self.line=resistance+2j*np.pi*p['f_hz']*inductance
        self.zagg=1/np.sum(1/self.line,axis=1)
        m=np.zeros((9,9),complex)
        for i in range(3):
            z=self.n**2*self.zagg[i]
            x,j,k=3*i,3*i+1,3*i+2
            m[x,x]=self.n**2*self.load+z
            m[x,j]=-z
            m[j,x]=-z
            m[j,j]=z+self.zp+self.z0
            m[j,k]=-self.z0
            m[k,j]=-self.z0
            m[k,k]=self.z0+self.zs+2*secondary
            for a in range(3):
                if a!=i:
                    m[k,3*a+2]=-secondary
        self.m=m
        wiring=np.zeros((9,3))
        for i in range(3):
            wiring[3*i,i]=-self.n
            wiring[3*i+1,i]=self.n
        self.no_source=wiring
        self.solver=np.linalg.solve(m,wiring)

    def mesh(self,primary):
        i=self.solver@primary
        return i[1::3]-i[0::3],i

    def printed_formula(self,primary):
        za=self.zagg[0]
        zp,zs,z0=self.zp,self.zs,self.z0
        vl,vs=self.load,self.r
        turn2=self.n**2
        alpha1=turn2*za*vl*(z0+zs)+(za+vl)*(zp*zs+z0*(zp+zs))
        alpha2=(turn2*za*vl+(za+vl)*zp)*(3*vs+zs)+z0*(vl*(3*vs+zp+zs)+za*(3*vs+turn2*vl+zp+zs))
        alpha3=(turn2*vl+zp)*(3*vs+zs)+z0*(3*vs+turn2*vl+zp+zs)
        z1=alpha1*alpha2/(z0*z0*vl*vl*vs)
        z2=turn2*alpha2/alpha3
        return self.n/z1*primary.sum()+self.n/z2*primary,z1,z2

    def sources(self,e):
        aggregate=self.zagg*np.sum(e.reshape(3,2)/self.line,axis=1)
        net,mesh=self.mesh(aggregate)
        bus=aggregate-self.zagg*self.n*net
        individual=(e.reshape(3,2)-bus[:,None])/self.line
        verify=np.max(abs(self.n*net-individual.sum(axis=1)))
        return (e*individual.ravel().conj()),bus,verify


class DroopSystem:
    def __init__(self,p,c,variations=False,dispatch=False):
        self.p,self.c=p,c
        self.v=p['nominal_v_rms']
        self.wc=2*np.pi*p['filter_hz']
        r=np.linspace(.1,.3,6) if variations else None
        l=np.array([.001,.0023,.003,.0018,.0022,.0027]) if variations else None
        self.light=Circuit(p,p['secondary_light_r'],r,l)
        self.heavy=Circuit(p,p['secondary_heavy_r'],r,l)
        self.mp=2*np.pi*np.asarray(c['heterogeneous_f_hz'] if variations else [p['df_hz']]*6)/p['va_unit']
        self.mq=self.v*np.asarray(c['heterogeneous_v_fraction'] if variations else [p['dv_fraction']]*6)/p['va_unit']
        balanced=np.repeat(np.angle(np.exp(2j*np.pi*np.arange(3)/3)),2)
        self.base=self.light.sources(self.v*np.exp(1j*balanced))[0] if dispatch else np.zeros(6)

    def data(self,x,circuit):
        th=x[:6]
        power=x[6:12]+1j*x[12:18]
        vm=self.v-self.mq*(power.imag-self.base.imag)
        e=vm*np.exp(1j*th)
        s,v,r=circuit.sources(e)
        return vm,s,v,r

    def dynamics(self,t,x,circuit):
        _,s,_,_=self.data(x,circuit)
        measured=x[6:12]+1j*x[12:18]
        dtheta=-self.mp*(measured.real-self.base.real)
        dp=self.wc*(s-measured)
        return np.r_[dtheta-dtheta.mean(),dp.real,dp.imag]

    def run(self,reverse=False,refine=False):
        th=np.asarray(self.c['initial_phase'])*( -1. if reverse else 1.)
        th=np.repeat(th,2)+np.array([0,.01,0,-.02,0,.005])
        x=np.r_[th,np.zeros(12)]
        at=self.c['load_step_s']
        record=[]
        residual=0.
        capacity=0.
        for circuit,start,stop in [(self.light,0,at),(self.heavy,at,3.)]:
            ts=np.linspace(start,stop,round((stop-start)/.005)+1)
            s=solve_ivp(lambda t,z:self.dynamics(t,z,circuit),(start,stop),x,
                        t_eval=ts,max_step=.006 if refine else .015,rtol=1e-9,atol=1e-10,
                        method='DOP853')
            if not s.success:
                raise ArithmeticError(s.message)
            x=s.y[:,-1]
            for ti,y in zip(ts,s.y.T):
                vm,p,v,err=self.data(y,circuit)
                capacity=max(capacity,np.max(abs(p)))
                residual=max(residual,err)
                aa=np.exp(2j*np.pi/3)
                pp=v@np.array([1,aa*aa,aa])
                nn=v@np.array([1,aa,aa*aa])
                sequence=min(abs(nn),abs(pp))/max(abs(nn),abs(pp))
                phases=np.rad2deg(exp_wrap(np.angle(v[1:])-np.angle(v[0])))
                record.append([ti,*phases,*p.real,sequence])
        return np.array(record),capacity,residual


def dy(x):
    b,c=x.T
    z=np.sin(b-c)
    return np.column_stack((2*np.sin(b)+np.sin(c)+z,2*np.sin(c)+np.sin(b)-z))


def potential(x):
    b,c=x.T
    return .5*abs(1+np.exp(1j*b)+np.exp(1j*c))**2


def jac_equation_37(x):
    c,d=np.cos(x)
    q=np.cos(x[0]-x[1])
    return np.array([[2*c+q,d-q],[c-q,2*d+q]])


def phase_basin(count):
    starts=np.linspace(-np.pi,np.pi,count,endpoint=False)+.013
    start=np.array(np.meshgrid(starts,starts)).reshape(2,-1).T
    x=start.copy()
    h=.025
    increase=0.
    for _ in range(900):
        y=potential(x)
        a=dy(x)
        b=dy(x+h*.5*a)
        c=dy(x+h*.5*b)
        d=dy(x+h*c)
        x+=h/6*(a+2*b+2*c+d)
        increase=max(increase,max(potential(x)-y))
    targets=np.array([[2, -2],[-2,2]])*np.pi/3
    distances=np.linalg.norm(exp_wrap(x[:,None]-targets),axis=2)
    classification=np.argmin(distances,axis=1)
    converged=np.min(distances,axis=1)<1e-6
    return start,classification,converged,increase
