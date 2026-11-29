"""Original two-boost synchronverter in its DC and ripple model."""
import numpy as np
from scipy.integrate import solve_ivp


def load_voltage(Vref,R,P,ratio):
    Req=(R[0]*ratio+R[1])/(2*(ratio+1))
    V=.5*(Vref+np.sqrt(Vref**2-4*Req*P))
    total=P/V
    return V,np.array([ratio,1])*total/(ratio+1)


def dc(E,R,demand,resistive):
    if resistive:
        V=np.sum(E/R)/(np.sum(1/R)+1/demand)
    else:
        a=np.sum(1/R)
        b=np.sum(E/R)
        V=(b+np.sqrt(b*b-4*a*demand))/(2*a)
    return V,(E-V)/R


def less_x(delta,p,R):
    k=p["A"]**2/(2*sum(R))
    return np.array([-1,1])*k*np.sin(delta)


def ripple_reactive(delta,p,R,X,load_R):
    source=p["A"]*np.exp(1j*np.array([delta/2,-delta/2]))
    z=R+1j*X
    bus=np.sum(source/z)/(np.sum(1/z)+1/load_R)
    current=(source-bus)/z
    return .5*np.imag(source*np.conj(current))


def eq_poles(p,xi,df,P):
    r=np.asarray(p["pole_r"])
    V,i=load_voltage(p["V"],r,P,xi)
    q=-(r[0]*i[0]-r[1]*i[1])/(2*p["kQ"])
    gain=p["A"]**2/(2*r.sum())
    delta=-np.arcsin(q/gain)
    rs=V/i.sum()
    alpha=r.prod()-sum(r)*rs
    beta=2*np.pi*p["omega_c"]*gain*np.cos(delta)*df*p["kQ"]*(xi*r[0]+r[1]-2*rs*(xi+1))
    def rhs(x):
        vd=p["V"]-p["kQ"]*np.array([x[1],-x[1]])
        _,u=dc(vd,r,P,False)
        qc=less_x(x[0],p,r)[0]
        return np.array([2*np.pi*df*(xi*u[1]-u[0]),p["omega_c"]*(qc-x[1])])
    after=np.column_stack([(rhs(np.array([delta,q])+e*1e-6)-rhs(np.array([delta,q])-e*1e-6))/(2e-6) for e in np.eye(2)])
    return np.roots([1,p["omega_c"],beta/alpha]),after,delta,q,i,V


def simulate(p,s,amp,xscale):
    r=np.asarray(p["simulation_R"])
    x=np.asarray(p["simulation_X"])*xscale
    times=[0,*p["load_steps_s"],s["dc_step"]]
    loads=np.cumsum([s["initial_load_W_graph"],*p["load_increments"]])
    rows=[]
    state=np.zeros(3)
    for start,end,P in zip(times[:-1],times[1:],loads):
        Rload=p["V"]**2/P
        def driving(z):
            return dc(p["V"]-p["kQ"]*z[1:],r,Rload,True)
        def derivative(t,z):
            _,i=driving(z)
            q=ripple_reactive(z[0],{**p,"A":amp},r,x,Rload)
            df=2*np.pi*p["df"]*(i[1]-i[0])
            return np.r_[df,p["omega_c"]*(q-z[1:])]
        ts=np.linspace(start,end,1+round((end-start)*500))
        sol=solve_ivp(derivative,[start,end],state,rtol=1e-10,atol=1e-11,t_eval=ts)
        for t,z in zip(sol.t,sol.y.T):
            v,i=driving(z)
            f=p["f"]-p["df"]*i
            rows.append([t,*i,*f,v,z[0],abs(sum(i)-v/Rload)])
        state=sol.y[:,-1]
    return np.asarray(rows)
