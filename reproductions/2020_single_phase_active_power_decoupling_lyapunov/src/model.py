"""Original H3 averaged converter, FBL and Lyapunov-based PPB controls."""
import numpy as np


def periodic_estimate(t,p,q,fraction,power_factor=1.):
    V=np.sqrt(2)*p['grid_rms_V']
    w=2*np.pi*p['f_Hz']
    I=2*q['power_W']*power_factor/V
    Lac,Cb=q['Lac_H'],q['Cb_F']
    base=(fraction*p['Vdc_ref_V'])**2
    energy=base-V*I*np.sin(2*w*t)/(2*w*Cb)+Lac*I*I*np.cos(2*w*t)/(2*Cb)
    v=np.sqrt(energy)
    pb=-V*I*np.cos(2*w*t)/2-w*Lac*I**2*np.sin(2*w*t)/2
    return I*np.sin(w*t),v,pb/v


def commands(t,x,p,q,style,I,eps,L_factor):
    i,v,b,w=x[:4]
    omega=2*np.pi*p['f_Hz']
    bw1,bw2,bw3=(2*np.pi*f for f in p['f_bw_Hz'])
    Vac=np.sqrt(2)*p['grid_rms_V']*np.sin(omega*t)
    D=p['Vdc_ref_V']
    Load=q['power_W']/D
    e1=I*np.sin(omega*t)-i
    e2=D-v
    u=(Vac-q['Lac_H']*(I*omega*np.cos(omega*t)+bw1*e1))/max(v,10)
    u=max(-1.,min(1.,u))
    resid=u*i-q['Cdc_F']*bw2*e2-Load
    if style=='FBL':
        d=resid*b/(b*b+eps*eps)
    else:
        current_ref=v*resid/max(w,10)
        d=(w+q['Lb_H']*L_factor*bw3*(current_ref-b))/max(v,10)
    return u,max(0.,min(1.,d)),d


def run(p,q,s,style,*,fraction,eps=.02,L_factor=1.,power_factor=1.,sampled=False):
    T=1/p['fs_Hz']
    n=int(np.round(s['duration_s']/T))
    L,C,Lb,Cb=(q[k] for k in ('Lac_H','Cdc_F','Lb_H','Cb_F'))
    D=p['Vdc_ref_V']
    Va=np.sqrt(2)*p['grid_rms_V']
    omega=2*np.pi*p['f_Hz']
    I=2*q['power_W']*power_factor/Va
    load=q['power_W']/D
    time=T*np.arange(n+1)
    est_i,est_v,est_b=periodic_estimate(time,p,q,fraction,power_factor)
    state=np.array([0.,D,est_b[0]+s['nominal_initial_ib_error_A'],est_v[0],0.])
    traces=np.zeros((n+1,10))
    sub=s['rk_substeps']
    h=T/sub

    def rhs(t,x,controls):
        a,v,ib,vb,_=x
        u,d,_=commands(t,x,p,q,style,I,eps,L_factor) if controls is None else controls
        vac=Va*np.sin(omega*t)
        return np.array([(vac-u*v)/L,(u*a-load-d*ib)/C,(d*v-vb)/Lb,ib/Cb,vac*a-load*v])

    for k,t in enumerate(time):
        u,d,raw=commands(t,state,p,q,style,I,eps,L_factor)
        i,v,b,w,integrated=state
        energy=.5*(L*i*i+C*v*v+Lb*b*b+Cb*w*w)
        traces[k]=[t*1000,i,v,b,w,u,d,energy-integrated,est_b[k],est_v[k]]
        if k==n:
            break
        controls=(u,d,raw) if sampled else None
        for j in range(sub):
            x=t+j*h
            a=rhs(x,state,controls)
            b=rhs(x+h/2,state+h*a/2,controls)
            c=rhs(x+h/2,state+h*b/2,controls)
            d=rhs(x+h,state+h*c,controls)
            state=state+h*(a+2*b+2*c+d)/6
        if not 10<state[1]<1000 or not 10<state[3]<1000:
            return traces[:k+1],float(t)
    return traces,None
