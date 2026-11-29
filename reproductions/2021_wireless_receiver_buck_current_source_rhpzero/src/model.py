"""Current-fed buck plant and exact PWM/rectifier propagation."""
import numpy as np
from scipy.linalg import expm


def plant(p,d,conductance=0.):
    Ci,L,Co,R=[p[k] for k in ('CDC_F','L_H','Co_F','load_R_ohm')]
    A=np.array([[-conductance/Ci,-d/Ci,0],[d/L,0,-1/L],[0,1/Co,-1/(R*Co)]])
    return A


def point(p,d,G=0):
    R=p['load_R_ohm']
    Ieq=2*p['input_I_peak_A']/np.pi
    v=Ieq/(d*d/R+G)
    return np.array([v,d*v/R,d*v])


def linear(p,d,G=0):
    A=plant(p,d,G)
    v,i,_=point(p,d,G)
    return A,np.array([-i/p['CDC_F'],v/p['L_H'],0])


def source_formula(p,s,d):
    I,Cd,L,Co,R=[p[k] for k in ('input_I_peak_A','CDC_F','L_H','Co_F','load_R_ohm')]
    den=Co*Cd*L*R*s**3+Cd*L*s**2+(Co*R*d*d+Cd*R)*s+d*d
    return np.array([-2*I*(Co*L*R*s*s+(Co*R*R+L)*s+2*R)/(np.pi*d*den),
        2*I*(Cd*R*s-d*d)*(Co*R*s+1)/(np.pi*d*d*den),
        2*R*I*(Cd*R*s-d*d)/(np.pi*d*d*den)])


def source_voltage(p):
    L,Co,R=[p[k] for k in ('L_H','Co_F','load_R_ohm')]
    A=np.array([[0,-1/L],[1/Co,-1/(R*Co)]])
    B=np.array([point(p,p['D0'])[0]/L,0.])
    return A,B


def new_pi(A,B,kp,ki,sign):
    n=len(A)
    C=np.eye(n)[-1]
    return np.block([[A-sign*kp*np.outer(B,C),(sign*ki*B)[:,None]],[-C[None,:],np.zeros((1,1))]])


def nested_pi(A,B,kp,ki,kdc):
    Cv,Cdc=np.eye(3)[-1],np.eye(3)[0]
    return np.block([[A+kdc*np.outer(B,Cdc+kp*Cv),(-kdc*ki*B)[:,None]],[-Cv[None,:],np.zeros((1,1))]])


def switched_cycle(p,d,phase):
    T=1/p['f_sw_Hz']
    edges=sorted(set([0.,T/2,T,phase*T,(phase+d)%1*T]))
    A=np.eye(5)
    w=2*np.pi/T
    for lo,hi in zip(edges[:-1],edges[1:]):
        middle=(hi+lo)/2
        duty=int((middle/T-phase)%1 < d)
        system=np.zeros((5,5))
        system[:3,:3]=plant(p,duty)
        rectifier_sign=1 if middle<T/2 else -1
        system[0,3]=p['input_I_peak_A']*rectifier_sign/p['CDC_F']
        system[3,4]=w
        system[4,3]=-w
        A=expm((hi-lo)*system)@A
    return A


def averaged_drive(p,d):
    A=np.zeros((4,4))
    A[:3,:3]=plant(p,d)
    A[0,3]=2*p['input_I_peak_A']/(np.pi*p['CDC_F'])
    return expm(A/p['f_sw_Hz'])


def duty_step(p,t,t0,mode,phase=0):
    if mode=='switched':
        a,b=(switched_cycle(p,d,phase) for d in (p['D0'],p['D1']))
        s=np.ones(5)
        s[3]=0.
        s[:3]=np.linalg.solve(np.eye(3)-a[:3,:3],a[:3,4])
    else:
        a,b=(averaged_drive(p,d) for d in (p['D0'],p['D1']))
        s=np.r_[point(p,p['D0']),1.]
    result=[]
    for time in t:
        result.append(s[:3].copy())
        s=(a if time<t0 else b)@s
    return np.asarray(result)
