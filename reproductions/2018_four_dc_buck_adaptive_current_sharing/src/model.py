"""Source buck average plant plus explicit PI and scheduling equations."""
import numpy as np
from scipy import signal


def published_matrix(p,mode,kv_p,kv_i):
    L,C,r,V=(p[k] for k in ('L_H','C_single_F','r_sources_ohm','V_in'))
    r=r[0]
    kp,ki=p['kp_i'],p['ki_i']
    if mode=='IV':
        A=np.array([[0,V/L,-1/L],[-(kp/(r*C)+ki),-kp*V/L,kp/L-ki/r],[1/C,0,0]])
        B=np.array([0,kp/(r*C),-1/C]); T=np.array([[1,0,0],[-kp,ki,-kp/r],[0,0,1]])
    else:
        irow=np.array([0,0,V/L,-1/L])
        iref=np.array([-(kv_p/C+r*kv_i),0,-r*kv_p*V/L,r*kv_p/L-kv_i])
        du=kp*(iref-irow)+ki*np.array([-1,1,0,0])
        A=np.array([irow,iref,du,[1/C,0,0,0]])
        B=np.array([0,kv_p/C,kp*kv_p/C,-1/C])
        T=np.array([[1,0,0,0],[-kv_p*r,kv_i,0,-kv_p],
                    [-kp*(1+kv_p*r),kp*kv_i,ki,-kp*kv_p],[0,0,0,1]])
    return A,B,T


def block_matrix(p,mode,kv_p,kv_i):
    L,C,r,V=(p[k] for k in ('L_H','C_single_F','r_sources_ohm','V_in'))
    r=r[0]
    kp,ki=p['kp_i'],p['ki_i']
    def response(x,load):
        v=x[-1]; i=x[0]
        if mode=='IV':
            err=-v/r-i
            return np.r_[(V*(kp*err+ki*x[1])-v)/L,err,(i-load)/C]
        ev=-v-r*i
        ei=kv_p*ev+kv_i*x[1]-i
        return np.r_[(V*(kp*ei+ki*x[2])-v)/L,ev,ei,(i-load)/C]
    n=3 if mode=='IV' else 4
    return np.column_stack([response(e,0) for e in np.eye(n)]),response(np.zeros(n),1.)


def single(p,mode,t):
    A,B,_=published_matrix(p,mode,p['kp_v'],p['ki_v'])
    C=np.eye(len(A))[:1]; D=np.zeros((1,1))
    _,out,_=signal.lsim((A,B[:,None],C,D),np.full_like(t,p['load_single_W']/p['V_base']),t)
    return out


def adaptive(p,study,kind,threshold,load):
    V,C,L,Vin=(p[k] for k in ('V_base','C_four_F','L_H','V_in'))
    r=np.asarray(p['r_sources_ohm']); lo,hi=threshold
    T=1/p['sample_Hz']; t=np.arange(round(study['duration_s']/T)+1)*T
    x=np.r_[np.zeros(4),np.full(4,V/Vin),V]
    kp,ki,diff=(p[k] for k in ('kp_i','ki_i','kp_step'))
    high=np.full(4,False)
    ride=[]; falls=[]; rises=0; seq=[]
    def error(z):
        return (V-z[-1])/r-z[:4]
    def load_current(v):
        P=p['load_four_W']
        if load=='resistor': return P*v/(V*V)
        if load=='CPL': return P/max(v,15)
        return P/V
    def calc(z,g,enabled):
        v=z[-1]; err=error(z)
        d=np.clip(z[4:8]+g*err,0,1)
        il=load_current(v) if enabled else 0
        return np.r_[(Vin*d-v)/L,ki*err,(z[:4].sum()-il)/C]
    for row,ts in enumerate(t):
        e=error(x)
        if kind!='fixed':
            falling=high&(np.abs(e)<lo); rising=(~high)&(np.abs(e)>hi)
            rises+=int(rising.sum())
            if any(falling):
                d0=x[4:8]+(kp+diff*high)*e
                if kind=='compensated':
                    x[4:8]+=diff*falling*e
                d1=x[4:8]+(kp+diff*(high&~falling))*e
                falls.extend(abs(d1-d0)[falling])
            high=(high|rising)&~falling
        g=kp+diff*high
        if not row%20:
            ride.append(np.r_[ts,x[-1],x[:4]])
        seq.append(x[-1])
        on=ts>=study['start_delay_s']
        k1=calc(x,g,on); k2=calc(x+T/2*k1,g,on)
        k3=calc(x+T/2*k2,g,on); k4=calc(x+T*k3,g,on)
        x+=T/6*(k1+2*k2+2*k3+k4)
    if load=='resistor':
        v_final=V/(1+p['load_four_W']/(V*V*sum(1/r)))
    elif load=='CPL':
        v_final=(V+np.sqrt(V*V-4*p['load_four_W']/sum(1/r)))/2
    else:
        v_final=V-p['load_four_W']/(V*sum(1/r))
    return np.array(ride),{'duty_steps_at_gain_fall':list(falls),'rises':rises,
                           'min_bus_V':min(seq),'bus_end_V':seq[-1],'bus_equilibrium_V':v_final,
                           'current_share_error_Aohm':np.ptp(x[:4]*r)}
