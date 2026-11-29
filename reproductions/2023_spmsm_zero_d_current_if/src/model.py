"""Source SPMSM dynamical model and the two I-f compensation loops."""

import numpy as np


def torque_constant(p):
    return 1.5*p["p"]*p["psi"]


def reduced(p, bm, speed_e, load, kp_ccl):
    n,J=p["p"],p["J"]
    kp=p["fcl_gain_numerator"]/speed_e
    a=kp*J*speed_e/n**2
    b=1+kp*(2*bm*speed_e/n**2+load/n)
    gain=torque_constant(p)*n
    integral=kp_ccl*p["CCL_I"]/p["CCL_P"]
    c=[J,bm+gain*kp_ccl*a,gain*(kp_ccl*b+integral*a),gain*integral*b]
    dw=np.array([gain*kp_ccl,-bm,gain*integral])/J
    dd=-a*dw-np.array([0,b,0])
    A=np.array([dd,dw,[1,0,0]])
    return np.roots(c),np.linalg.eigvals(A)


def replay(p,q,rpm,bm,vdc,bias,enable_ccl):
    pp=p["p"]
    dt=1/p["fs"]
    wref=rpm*2*np.pi*pp/60
    kt=torque_constant(p)
    wb=wref
    Iq0=(bm*wref/pp)/kt if enable_ccl else p["I0"]
    delta=np.pi/2 if enable_ccl else np.arcsin(bm*wref/(pp*kt*Iq0))
    ii=1j*Iq0
    emf=p["psi"]*wref*(-np.cos(delta)+1j*np.sin(delta))
    xi=(p["R"]+1j*wref*p["L"])*ii+emf
    y=np.array([0,Iq0,wb,delta,1.5*(xi*ii.conjugate()).real])
    cc=Iq0-p["I0"]
    kp_fcl=p["fcl_gain_numerator"]/wref
    Vlimit=vdc/np.sqrt(3)
    t=np.arange(round(q["time_s"]/dt)+1)*dt
    trace=np.empty((len(t),6))
    sat=0
    R,L,psi,J=(p[f] for f in ("R","L","psi","J"))
    def dyn(z,ve,we,load):
        id,iq,wr,d,f=z
        c,s=np.cos(d),np.sin(d)
        pwr=1.5*(ve.real*id+ve.imag*iq)
        return np.array([(-R*id+L*we*iq+psi*wr*c+ve.real)/L,
            (-L*we*id-R*iq-psi*wr*s+ve.imag)/L,
            (pp*(kt*(iq*s-id*c)-load)-bm*wr)/J,we-wr,(pwr-f)/p["tau_fcl"]])
    for k,time in enumerate(t):
        load=p["rated_torque"] if q["on_s"]<=time<q["off_s"] else 0
        i=complex(y[0],y[1])
        err_cc=y[3]-np.pi/2-bias
        cmd=p["I0"]+p["CCL_P"]*err_cc+cc if enable_ccl else p["I0"]
        if enable_ccl and 0<cmd<2*p["I0"]:
            cc+=dt*p["CCL_I"]*err_cc
        err=1j*np.clip(cmd,0,2*p["I0"])-i
        v=xi+p["kp_current"]*err
        xi+=dt*p["ki_current"]*err
        if abs(v)>Vlimit:
            v*=Vlimit/abs(v)
            sat+=1
        pwr=1.5*(v*np.conj(i)).real
        omega=wref-kp_fcl*(pwr-y[4])
        dqr=i*np.exp(1j*(y[3]-np.pi/2))
        trace[k]=[time,y[2]/pp*60/(2*np.pi),dqr.real,dqr.imag,load,abs(v)]
        a=dyn(y,v,omega,load)
        b=dyn(y+dt*a/2,v,omega,load)
        c=dyn(y+dt*b/2,v,omega,load)
        d=dyn(y+dt*c,v,omega,load)
        y+=dt/6*(a+2*b+2*c+d)
    window=(t>q["off_s"]-.18)&(t<q["off_s"]-.02)
    return trace,{"peak_rpm_error":max(abs(trace[:,1]-rpm)),"loaded_d_median_a":np.median(trace[window,2]),
                  "loaded_q_median_a":np.median(trace[window,3]),"loaded_rpm_median":np.median(trace[window,1]),
                  "saturated_samples":sat}
