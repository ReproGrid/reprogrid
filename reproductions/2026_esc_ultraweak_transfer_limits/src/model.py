"""Power-transfer geometry and the article's three-state nonlinear reduction."""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize, root


def impedance(scr,rx):
    return complex(rx,1)/(scr*np.hypot(rx,1))


def current_circle(v,scr,rx,a):
    z=impedance(scr,rx)
    center=v/z
    d=abs(center)
    r=scr
    if abs(d-r)>a+1e-10:
        return np.array([np.nan,np.nan])
    test=[q for q in (center+r,center-r) if abs(q)<=a+1e-12]
    distance=(a*a-r*r+d*d)/(2*d)
    height_sq=a*a-distance*distance
    if height_sq>=-1e-12:
        c=center/d
        height=np.sqrt(max(0,height_sq))
        test.extend((c*(distance+1j*height),c*(distance-1j*height)))
    return v*np.array([max(q.real for q in test),min(q.real for q in test)])


def direct_circle_check(v,scr,rx,a,p_limits):
    z=impedance(scr,rx)

    def equal(i):
        return abs(v-z*complex(*i))**2-1

    constraints=[{'type':'eq','fun':equal},{'type':'ineq','fun':lambda i:a*a-i@i}]
    compare=[]
    for sign,p_guess in zip([1.,-1.],p_limits):
        i0=p_guess/v
        y0=np.sqrt(max(0,a*a-i0*i0))
        start=(i0,min([y0,-y0],key=lambda q:abs(equal((i0,q)))))
        opt=minimize(lambda i:-sign*v*i[0],start,method='SLSQP',constraints=constraints,
                     options={'ftol':1e-12,'maxiter':120})
        if abs(equal(opt.x))>1e-7 or opt.x@opt.x>a*a+1e-7:
            raise ArithmeticError('Independent static constrained solution undefined')
        compare.append(v*opt.x[0])
    return np.array(compare)


class ESC:
    def __init__(self,c,scr,rx,xv=.0,kq_pu=None,kv_pu=None):
        self.p=c
        self.kq=c['kq_v_per_var_s']*c['nominal_va']/c['nominal_peak_v'] if kq_pu is None else kq_pu
        self.kv=c['kv_var_per_v']*c['nominal_peak_v']/c['nominal_va'] if kv_pu is None else kv_pu
        self.easy_a=c['nominal_va']/c['j']
        self.damping=c['dp']/c['j']
        self.zg=impedance(scr,rx)
        self.zv=complex(c['virtual_r_to_x'],1)*xv/np.hypot(c['virtual_r_to_x'],1)

    def terminal(self,angle,e):
        v_g=np.exp(-1j*angle)
        i=(e-v_g)/(self.zv+self.zg)
        v=e-self.zv*i
        s=v*i.conjugate()
        return abs(v),abs(i),s.real,s.imag

    def printed_terminal(self,angle,e):
        zg,zv=self.zg,self.zv
        z=zg+zv
        rr=abs(z)**2
        a=e**2-e*np.cos(angle)
        b=e*np.sin(angle)
        p_i=(z.real*a+z.imag*b)/rr
        q_i=(z.imag*a-z.real*b)/rr
        norm2=p_i**2+q_i**2
        p=p_i-norm2*zv.real/e**2
        q=q_i-norm2*zv.imag/e**2
        v_sq=(e**2*abs(zg)**2+abs(zv)**2+2*e*((zg.real*zv.imag-zv.real*zg.imag)*np.sin(angle)
                 +(zv.imag*zg.imag+zv.real*zg.real)*np.cos(angle)))/rr
        return np.array([np.sqrt(v_sq),np.sqrt(norm2)/e,p,q])

    def rhs(self,t,x,pref,kg):
        delta,omega,e=x
        v,current,p,q=self.terminal(delta,e)
        return np.array([omega,self.easy_a*(pref-p)-self.damping*omega,
                         self.kq*(self.kv*(1-v)-(1+self.kv*kg)*q)])

    def direct_equilibrium(self,pref,kg,guess):
        def equations(u):
            derivatives=self.rhs(0,[u[0],0.,u[1]],pref,kg)
            return derivatives[1:]
        eq=root(equations,[guess[0],guess[2]],tol=1e-10)
        if np.max(abs(equations(eq.x)))>1e-7:
            return None,None
        x=np.array([eq.x[0],0.,eq.x[1]])
        d=1e-5*np.eye(3)
        a=np.column_stack([(self.rhs(0,x+e,pref,kg)-self.rhs(0,x-e,pref,kg))/(2e-5) for e in d])
        return x,max(np.linalg.eigvals(a).real)

    def admissible_range(self,kg):
        """Independent equilibrium search directly in PCC phasor variables."""
        def output(v_angle):
            v,angle=v_angle
            i=(v-np.exp(-1j*angle))/self.zg
            return v*i.conjugate(),abs(i)
        lim=self.p['current_limit_pu']
        def eq(x):
            s,_=output(x)
            return self.kv*(1-x[0])-(1+self.kv*kg)*s.imag
        def bound(x):
            return lim-output(x)[1]
        ranges=[]
        for sign in [1.,-1.]:
            result=minimize(lambda x:-sign*output(x)[0].real,[1.,sign*.9],method='SLSQP',
                           bounds=[(.4,1.7),(-np.pi,np.pi)],
                           constraints=[{'type':'eq','fun':eq},{'type':'ineq','fun':bound}],
                           options={'ftol':2e-12,'maxiter':250})
            if abs(eq(result.x))>1e-7 or bound(result.x)<-1e-7:
                raise ArithmeticError('No constrained equilibrium extremum')
            ranges.append(output(result.x)[0].real)
        return np.array(ranges)

    def dense_equilibrium_limit(self,kg):
        angle=np.linspace(-np.pi,np.pi,400001)
        z=self.zg
        gain=1+self.kv*kg
        a=gain*z.imag/abs(z)**2
        b=self.kv-gain*(z.imag*np.cos(angle)+z.real*np.sin(angle))/abs(z)**2
        discr=b*b+4*a*self.kv
        considered=[]
        for sign in (-1,1):
            positive_discriminant=discr>=0
            if abs(a)<1e-12:
                v=np.ones_like(b)
            else:
                v=(-b+sign*np.sqrt(np.maximum(0,discr)))/(2*a)
            i=(v-np.exp(-1j*angle))/z
            valid=positive_discriminant & (v>.4) & (v<1.7) & (abs(i)<=self.p['current_limit_pu'])
            considered.extend((v[valid]*i[valid].conj()).real.tolist())
        return np.array([max(considered),min(considered)])

    def transient(self,pref,kg=0.,threshold=None,until=12,step=.015):
        x=np.array([0.,0.,1.])
        initial=x.copy()
        trajectories=[[0.,*x,1.,0.,0.,0.],[1.-1e-7,*x,1.,0.,0.,0.]]
        def domain(t,y):
            return min(self.p['current_limit_pu']-self.terminal(y[0],y[2])[1],
                       np.pi-abs(y[0]),y[2]-.25,2-y[2])
        domain.terminal=True
        domain.direction=-1
        def detect(t,y):
            return self.terminal(y[0],y[2])[0]-threshold
        detect.terminal=True
        detect.direction=-1

        active_kg=kg if threshold is None else 0.
        sw_time=None
        modes=[(1.,[domain,detect] if threshold is not None else [domain])]
        j=0
        stop=None
        while j<len(modes):
            start,events=modes[j]
            sim=solve_ivp(self.rhs,(start,until),initial,args=(pref,active_kg),
                          events=[_wrap_event(e) for e in events],method='DOP853',
                          max_step=step,rtol=1e-10,atol=1e-11)
            if not sim.success:
                raise ArithmeticError(sim.message)
            for t,y in zip(sim.t,sim.y.T):
                trajectories.append([t,*y,*self.terminal(y[0],y[2])])
            if len(sim.t_events[0]):
                stop=sim.t[-1]
            elif len(events)==2 and len(sim.t_events[1]):
                sw_time=sim.t[-1]
                active_kg=kg
                initial=sim.y[:,-1]
                modes.append((sw_time,[domain]))
            j+=1
        return np.array(trajectories),stop,sw_time,active_kg


def _wrap_event(event):
    def wrapped(t,y,*_):
        return event(t,y)
    wrapped.terminal=event.terminal
    wrapped.direction=event.direction
    return wrapped
