import math
import cmath
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator


def port(p,angle,vg,e,limited):
    z=complex(p['rg'],p['xg']); vi=cmath.rect(p['z_vi_mag'],math.radians(p['z_vi_phase_deg']))
    v=cmath.rect(vg,-angle); ev=e-v; d_ev=1j*v
    k=0.; d_k=0.
    if limited and abs(ev)>p['i_max']*abs(z):
        # Unique physical root of |z+k vi|^2 = |E-vg|^2 / Imax^2.
        aa=abs(vi)**2; bb=(vi*z.conjugate()).real
        dd=abs(ev)**2/p['i_max']**2-abs(z)**2
        k=dd/(bb+math.sqrt(bb**2+aa*dd))
        d_k=(d_ev*ev.conjugate()).real/(p['i_max']**2*(vi*(z+k*vi).conjugate()).real)
    tot=z+k*vi; ii=ev/tot
    di=(d_ev-ii*vi*d_k)/tot
    vc=v+z*ii; dv=-1j*v+z*di
    return (vc*ii.conjugate()).real,(dv*ii.conjugate()+vc*di.conjugate()).real,abs(ii),k


def gains(p,method):
    kd=p['kd'] if method in ('LPF','LL') else 0
    kp=p['kp'] if method in ('PI','LL') else 0
    return kd,kp


def reference_points(p,vg,e,limited,pref):
    axes=np.linspace(0,np.pi*1.4,451)
    err=np.array([port(p,x,vg,e,limited)[0]-pref for x in axes])
    valid=np.flatnonzero(err[1:]*err[:-1]<0)
    if len(valid)<2:
        return None
    f=lambda d:port(p,d,vg,e,limited)[0]-pref
    return [brentq(f,axes[i],axes[i+1]) for i in valid[:2]]


def frequency(p,method,angle,x,v,e,lim,ref,style):
    kd,kp=gains(p,method)
    return x if style=='omega_continue' else (kp*(ref-port(p,angle,v,e,lim)[0])+x)/(1+kp*kd)


def rhs(p,v,e,lim,ref,method,style):
    kd,kp=gains(p,method); he=2*p['inertia']; wn=p['w_nom']
    def diff(_,x):
        ang,q=x
        val,slope,*_=port(p,ang,v,e,lim)
        err=ref-val
        if style=='omega_continue':
            return [wn*q,(err-(kd+he*kp*wn*slope)*q)/(he*(1+kd*kp))]
        omega=(kp*err+q)/(1+kd*kp)
        return [wn*omega,(err-kd*omega)/he]
    return diff


def trajectory(p,fault,opts,method,limit,case,style,pref,e,stop_dur=None):
    vg0,vg1,vg2=(fault[k] for k in ('grid_pre','grid_during','grid_post'))
    pre=reference_points(p,vg0,e,limit,pref)
    post=reference_points(p,vg2,e,limit,pref)
    if pre is None or post is None:
        return None
    init=np.array([pre[0]+(0 if case==0 else math.radians(fault['phase_jump_deg'][int(limit)])),0.])
    dur=opts['duration_max_s'] if stop_dur is None else stop_dur
    on=rhs(p,vg1,e,limit,pref,method,style)
    fault_curve=solve_ivp(on,[0,dur],init,rtol=2e-7,atol=1e-9,dense_output=True,max_step=.012)
    return fault_curve,post


def solve_cct(p,fault,opts,method,limit,case,style,pref,e,undo=False):
    item=trajectory(p,fault,opts,method,limit,case,style,pref,e)
    if item is None:
        return None,None
    curve,post=item; vg0=fault['grid_post']; s,u=post
    ode=rhs(p,vg0,e,limit,pref,method,style)
    def loss(_,y):
        return (2*np.pi)-abs(y[0]-s)
    loss.terminal=True
    loss.direction=-1
    sharp=0 if not undo or case==0 else math.radians(fault['phase_jump_deg'][int(limit)])
    def recover(dur):
        x=curve.sol(dur); x[0]-=sharp
        if abs(x[0]-s)>2*np.pi:
            return False
        check=solve_ivp(ode,[0,opts['settling_horizon_s']],x,rtol=2e-6,atol=2e-8,max_step=.08,events=loss)
        a,q=check.y[:,-1]
        om=frequency(p,method,a,q,vg0,e,limit,pref,style)
        return check.status==0 and abs(a-s)<.05 and abs(om)<.002
    def estimate(pred):
        sweep=np.linspace(0,opts['duration_max_s'],13)
        valid=[pred(t) for t in sweep]
        if not valid[0]:
            return 0.
        if all(valid):
            return opts['duration_max_s']
        j=valid.index(False); lo=sweep[j-1]; hi=sweep[j]
        for _ in range(opts['bisection_steps']):
            mid=(lo+hi)/2
            if pred(mid):
                lo=mid
            else:
                hi=mid
        return (lo+hi)/2
    angle=np.linspace(s-2*np.pi,s+2*np.pi,2049)
    integral=PchipInterpolator(angle,[port(p,x,vg0,e,limit)[0]-pref for x in angle]).antiderivative()
    _,kp=gains(p,method); kd,_=gains(p,method)
    mass=2*p['inertia']*(1+kd*kp)
    def energystable(dur):
        a,q=curve.sol(dur); a-=sharp
        if a>u or a<angle[0]:
            return False
        om=frequency(p,method,a,q,vg0,e,limit,pref,style)
        return 0.5*mass*p['w_nom']*om**2+integral(a) < integral(u)
    return estimate(recover),estimate(energystable)
