import numpy as np


def bases(p):
    voltage=p['line_RMS_V']
    power=p['power_each_W']
    return voltage**2/power, np.sqrt(2)*power/(np.sqrt(3)*voltage)


def load_impedance(p,case,f):
    zbase,_=bases(p)
    if case=='resistive':
        return complex(p['existing_R_ohm']/zbase,0)
    w=2*np.pi*f
    branch=(complex(p['new_R_ohm'],w*p['new_L_H']) if case=='inductive'
            else complex(p['new_R_ohm'],-1/(w*p['new_C_F'])))
    return 1/(1/p['existing_R_ohm'] + 1/branch)/zbase


def power_phasor(Z,I,angles):
    currents=I*np.exp(1j*np.asarray(angles))
    pcc=Z*np.sum(currents)
    return pcc,(pcc*np.conj(currents)).real


def power_cosine(Z,I,d):
    phi=np.angle(Z)
    return abs(Z)*I*I*np.array([np.cos(phi)+np.cos(phi+d),np.cos(phi)+np.cos(phi-d)])


def jacobian(p,Z,I,angle,slope=0.,base_time=True):
    H,D=p['H_s'],p['D_pu']
    freq=2*np.pi*p['f_Hz'] if base_time else 1.
    return np.asarray([[0,freq],[-I*I*Z.imag*np.cos(angle)*(1+slope)/H,-D/(2*H)]])


def per_source(p,Z,I,t,states,slope):
    delta=states[1]-states[0]
    angles=states[:2]+.5*slope*delta*np.array([-1,1])
    _,powers=power_phasor(Z,I,angles)
    d=(p['Pref_pu']-powers-p['D_pu']*states[2:])/(2*p['H_s'])
    return np.r_[2*np.pi*p['f_Hz']*states[2:],d]


def pendulum(p,Z,I,t,states,slope):
    a,w=states
    return np.array([2*np.pi*p['f_Hz']*w,
                     (-p['D_pu']*w-2*I*I*Z.imag*np.sin((1+slope)*a))/(2*p['H_s'])])


def apply_limits(command,I,axis_priority):
    d,q=command
    if axis_priority:
        d=np.clip(d,-I,I)
        space=np.sqrt(max(0.,I**2-d**2))
        return np.array([d,np.clip(q,-space,space)])
    return np.asarray(command)*min(1,I/max(np.linalg.norm(command),1e-12))
