import numpy as np
from scipy.linalg import expm


def matrices(p,kind,gain=1.,wc=1.):
    kp,ki=p['PLL_PI']
    wf=p['LPF_rad_s']
    A=np.array([[0,0,1],[0,-wf,0],[0,ki-kp*wf,0.]])
    input_gain=np.array([0,wf,kp*wf])
    B=gain*input_gain
    if kind=='baseline':
        return A,B
    Ac,Bc,Cc,Dc=[np.asarray(p[x]) for x in ['Ac','Bc','Cc','Dc']]
    Y=np.array([[0,1,0],[0,0,1.]])
    feedback=wc*input_gain
    top_left=A+np.outer(feedback,Dc@Y)
    closed=np.block([[top_left,np.outer(feedback,Cc)],[Bc@Y,Ac]])
    return closed,np.r_[B,np.zeros(3)]


def local_break_loop(p,kind,s,gain=1.,wc=1.):
    kp,ki=p['PLL_PI']
    base=kp+ki/s
    F=p['LPF_rad_s']/(s+p['LPF_rad_s'])
    if kind=='baseline':
        return gain*base*F/s
    Ac,Bc,Cc,Dc=[np.array(p[x]) for x in ['Ac','Bc','Cc','Dc']]
    matrices=np.asarray([Cc@np.linalg.solve(ss*np.eye(3)-Ac,Bc)+Dc for ss in s])
    correction=matrices[:,0]+matrices[:,1]*base
    return (gain*F*base/s)/(1-F*wc*correction)


def signal(t,p,s):
    step=float(t>=s['step_time_s'])*s['phase_step_rad']
    harmonic=s['normalized_harmonic_pu']*np.sin(4*np.pi*p['base_Hz']*t)*(t>=s['harmonic_on_s'])
    return step,harmonic


def simulate(p,s,kind,gain,wc,delay_s):
    dt=1/p['samples_Hz']
    times=dt*np.arange(round(s['duration_s']/dt)+1)
    A,B=matrices(p,kind,gain,wc)
    n=len(A)
    if not delay_s:
        A-=np.outer(B,np.eye(n)[0])
    m=np.zeros((n+2,n+2))
    m[:n,:n]=A
    m[:n,n]=B
    m[n,n+1]=1.
    exact=expm(m*dt)
    F=exact[:n,:n]
    g1=exact[:n,n+1]/dt
    g0=exact[:n,n]-g1
    x=np.zeros(n)
    history=np.zeros((len(times),n))
    m_delay=delay_s/dt
    def delayed_angle(index):
        if index<=0:
            return 0.
        j=int(index)
        return history[j,0]+(index-j)*(history[j+1,0]-history[j,0])
    def forcing(t,angle):
        theta,w=signal(t,p,s)
        error=theta-angle
        return np.sin(error)+(angle if not delay_s else 0.)+w/gain
    for k,t in enumerate(times[:-1]):
        history[k]=x
        nxt=F@x
        if delay_s:
            u0=forcing(t,delayed_angle(k-m_delay))
            u1=forcing(t+dt,delayed_angle(k+1-m_delay))
        else:
            u0=forcing(t,x[0])
            estimate=nxt+(g0+g1)*u0
            u1=forcing(t+dt,estimate[0])
        x=nxt+g0*u0+g1*u1
    history[-1]=x
    return times,history
