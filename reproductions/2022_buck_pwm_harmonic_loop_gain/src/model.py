import numpy as np
from scipy.linalg import expm


def state(p):
    R,C,L,Re=p['Rload_ohm'],p['C_F'],p['L_H'],p['ESR_ohm']
    vo=np.array([R*Re/(R+Re),R/(R+Re),0.])
    w=p['ADC_cutoff_rad_s']
    a=np.array([[-(p['RL_ohm']+vo[0])/L,-vo[1]/L,0],
                [R/(C*(R+Re)),-1/(C*(R+Re)),0],
                [w*vo[0],w*vo[1],-w]])
    b=np.array([p['Vin_V']/L,0.,0.])
    return a,b,vo


def physical_transfer(p,s,adc=True):
    R,C,L,Re,RL=p['Rload_ohm'],p['C_F'],p['L_H'],p['ESR_ohm'],p['RL_ohm']
    g=p['Vin_V']*R*(1+s*C*Re)/(L*C*(R+Re)*s*s+(L+C*RL*(R+Re)+C*R*Re)*s+RL+R)
    if adc:
        return g*p['ADC_cutoff_rad_s']/(s+p['ADC_cutoff_rad_s'])
    return g


def lift(p,d,sample_phase=0.):
    A,B,V=state(p)
    Ts=1/p['fs_Hz']
    F=expm(A*Ts)
    G=expm(A*((1-d+sample_phase)*Ts))@B*Ts/p['carrier_V']
    Gav=np.linalg.solve(A,(F-np.eye(len(A)))@B)/p['carrier_V']
    adc=np.array([0,0,1.])
    return A,B,V,F,G,Gav,adc


def command_pi(z,kp,ki,Ts):
    return (kp+ki*Ts/(1-1/z))/z


def returns(p,f,d,kp,ki,phase=0.):
    _,_,_,F,G,_,c=lift(p,d,phase)
    Ts=1/p['fs_Hz']
    w=2j*np.pi*np.asarray(f)
    z=np.exp(w*Ts)
    target=np.array([c@np.linalg.solve(q*np.eye(len(F))-F,G) for q in z])
    pi=command_pi(z,kp,ki,Ts)
    y0=physical_transfer(p,w)*np.exp(-w*(d-phase)*Ts)/p['carrier_V']
    exact=pi*target
    sample_site=pi*y0/(1+pi*(target-y0))
    average=pi*(-np.expm1(-w*Ts)/(w*Ts))*physical_transfer(p,w)/p['carrier_V']
    return exact,sample_site,average


def sum_sidebands(p,f,d,kp,ki,max_harm,phase=0.):
    Ts=1/p['fs_Hz']
    w=2j*np.pi*np.asarray(f)
    harm=np.arange(-max_harm,max_harm+1)
    omega=w[:,None]+2j*np.pi*p['fs_Hz']*harm
    weights=np.exp(-omega*(d-phase)*Ts)
    po=np.sum(physical_transfer(p,omega)*weights,axis=1)/p['carrier_V']
    return command_pi(np.exp(w*Ts),kp,ki,Ts)*po


def closed_cycle_linear(F,G,C,Ts,kp,ki):
    M=np.zeros((5,5))
    M[:3,:3]=F
    M[:3,-1]=G
    M[3,:3]=-ki*Ts*C
    M[3,3]=1
    M[4,:3]=-(kp+ki*Ts)*C
    M[4,3]=1
    return M


class SwitchingMap:
    def __init__(self,p):
        self.T=1/p['fs_Hz']
        self.U=p['carrier_V']
        A,B,self.c=state(p)
        self.invA_B = np.linalg.solve(A,B)
        self.F=expm(A*self.T)
        self.eig,self.eigvec=np.linalg.eig(A)
        self.inverse=np.linalg.inv(self.eigvec)

    def cycle(self,x,d):
        tau=(1-d)*self.T
        e=(self.eigvec*np.exp(self.eig*tau))@self.inverse
        return (self.F@x+(self.F-e)@self.invA_B).real

    def steady(self,d):
        return np.linalg.solve(np.eye(3)-self.F,self.cycle(np.zeros(3),d))
