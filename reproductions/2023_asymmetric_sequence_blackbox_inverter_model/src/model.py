"""Real-time-capable causal sequence transforms and original two measured channels."""

import numpy as np
from scipy.signal import lsim, tf2ss
from scipy.linalg import expm

PHASE=np.exp(-2j*np.pi*np.arange(3)/3)


def phases(pos,neg,a,zero=0):
    return (pos[:,None]*np.exp(1j*a[:,None])*PHASE+neg[:,None]*np.exp(-1j*a[:,None])*PHASE).real+np.asarray(zero).reshape(-1,1)


def alpha_beta(abc):
    return (2/3)*(abc@PHASE.conjugate())


def sogi(t,phase_samples,w,k):
    z=alpha_beta(phase_samples)
    A=np.array([[-k*w,-w],[w,0.]])
    b=np.array([[k*w],[0.]])
    I=np.eye(2)
    d_alpha=lsim((A,b,I,np.zeros((2,1))),z.real,t)[1]
    d_beta=lsim((A,b,I,np.zeros((2,1))),z.imag,t)[1]
    pos=.5*((d_alpha[:,0]-d_beta[:,1])+1j*(d_beta[:,0]+d_alpha[:,1]))
    neg=.5*((d_alpha[:,0]+d_beta[:,1])+1j*(d_beta[:,0]-d_alpha[:,1]))
    ref=np.angle(pos)
    return pos*np.exp(-1j*ref),neg*np.exp(1j*ref),ref


def step_outputs(t,base,on,off,amplitude,tf):
    A,B,C,D=tf2ss(*tf)
    eq=np.linalg.solve(A,-B)
    zero_time=np.maximum(t-on,0)
    def one_step(elapsed,event):
        ret=np.array([float((C@(eq-expm(A*x)@eq))[0,0]+D[0,0]) for x in elapsed])
        return ret*(t>=event)
    return base+amplitude*(one_step(zero_time,on)-one_step(np.maximum(t-off,0),off))


def zoh_channels(t,u,tfs):
    dt=t[1]-t[0]
    y=[]
    for numden in tfs:
        a,b,c,d=tf2ss(*numden)
        k=len(a)
        frame=expm(np.block([[a,b],[np.zeros((1,k+1))]])*dt)
        state=np.zeros(k)
        ys=[]
        for q in u:
            ys.append((c@state)[0]+d[0,0]*q)
            state=frame[:k,:k]@state+frame[:k,k]*q
        y.append(ys)
    return np.asarray(y).T


def split_power(vp,vn,ip,in_,theta):
    pa=1.5*(vp*ip.conjugate()+vn*in_.conjugate()).real
    pc=1.5*(vp*in_.conjugate()+vn*ip.conjugate()).real
    ps=-1.5*(vp*in_.conjugate()-vn*ip.conjugate()).imag
    power=pa+pc*np.cos(2*theta)+ps*np.sin(2*theta)
    return power,pa,pc,ps
