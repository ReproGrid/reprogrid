"""Distributed local control and individual switched submodules of the source MMC."""
from collections import deque
import numpy as np


def coefficients(kr,w,cutoff,dt):
    return (w*w*dt*dt+2*cutoff*dt-2,1-2*cutoff*dt,2*kr*cutoff*dt)


def pr_frequency(kp,kr,w,cutoff,dt,z):
    a1,a2,b=coefficients(kr,w,cutoff,dt)
    return kp+b*(z-1)/(z*z+a1*z+a2)


def zoh_rl(R,L,dt,z):
    a=np.exp(-R*dt/L)
    return (1-a)/(R*(z-a))


class Regulator:
    def __init__(self,kp,kr,w,cutoff,dt,shape):
        self.kp=kp
        self.a1,self.a2,self.b=coefficients(kr,w,cutoff,dt)
        self.e1=self.e2=self.y1=self.y2=np.zeros(shape)

    def calculate(self,error):
        y=self.b*(self.e1-self.e2)-self.a1*self.y1-self.a2*self.y2
        self.e2,self.e1=self.e1,error
        self.y2,self.y1=self.y1,y
        return self.kp*error+y


def simulate(p,study,cutoff,balance=True,substeps=8):
    fs=2*p["N"]*p["fc"]
    dt=1/fs/substeps
    w=2*np.pi*p["f"]
    count=round(study["duration_s"]*fs)
    rt=round(study["step_time_s"]*fs)
    mean_n=round(fs/p["f"])
    output_reg=Regulator(*p["PR_out"],w,cutoff,1/fs,1)
    diff_reg=Regulator(*p["PR_diff"],2*w,cutoff,1/fs,6)
    io=idiff=0.
    vcc=p["Udc"]/3+np.array(study["initial_offsets_V"],dtype=float)
    vavg=vcc.copy()
    queue=deque([vcc.copy() for _ in range(mean_n)])
    duty=np.full(6,.5)
    pending=duty.copy()
    cap=np.array(study["capacitor_scale"])*p["Csm"]
    arm_sign=np.array([1,1,1,-1,-1,-1])
    phase=np.r_[np.arange(3),np.arange(3)]/3
    time=np.arange(count)/fs
    history=np.empty((count,12))
    power_err=0.
    peak_voltage=0.
    seen_levels=set()
    step_name=study["step_kind"]
    R=p["Rload"]+.5*p["Rarm"]
    L=p["Lout"]+.5*p["Larm"]
    source_active=0.0
    for k,t in enumerate(time):
        amp=3. if (step_name=="current" and k<rt) else 9.
        uref=80. if step_name=="current" else (70. if k<rt else 90.)
        signaled=np.sin(w*t)
        io_ref=amp*signaled
        id_ref=amp*amp*p["Rload"]/(2*p["Udc"])
        output=float(output_reg.calculate(np.array([io_ref-io]))[0])
        delta=(uref-vavg)
        diff=diff_reg.calculate(id_ref+p["Kavg"]*delta-idiff)
        ff=(1-p["Udc"]/(3*uref))*.5
        correction=-p["Kbal"]*delta*signaled if balance else np.zeros(6)
        m=.5-arm_sign*(output+correction)/p["Udc"]-ff-diff/p["Udc"]
        bank=np.array([k%3,k%3+3])
        duty[bank]=pending[bank]
        pending=np.clip(m,0.,1.)
        history[k]=[t,io,io_ref,idiff,*vcc,source_active,uref]
        for j in range(substeps):
            local_time=t+j*dt
            carrier=1-np.abs(2*((p["fc"]*local_time+phase)%1)-1)
            on=(duty>=carrier).astype(float)
            vu,vl=on[:3]@vcc[:3],on[3:]@vcc[3:]
            source_active=(vl-vu)/2
            dil=(p["Udc"]/2-(vu+vl)/2-p["Rarm"]*idiff)/p["Larm"]
            dio=(source_active-R*io)/L
            ic=on*(idiff+.5*arm_sign*io)
            derivative=2*p["Larm"]*idiff*dil+L*io*dio+vcc@ic
            boundary=p["Udc"]*idiff-2*p["Rarm"]*idiff**2-R*io**2
            power_err=max(power_err,abs(derivative-boundary))
            if t>.26:
                seen_levels.add(int(np.sum(on[3:])-np.sum(on[:3])))
            idiff+=dt*dil
            io+=dt*dio
            vcc+=dt*ic/cap
        vavg+=(vcc-queue.popleft())/mean_n
        queue.append(vcc.copy())
        peak_voltage=max(peak_voltage,abs(source_active))
        if np.max(abs(vcc))>180.:
            return history[:k+1],power_err,sorted(seen_levels),peak_voltage
    return history,power_err,sorted(seen_levels),peak_voltage
