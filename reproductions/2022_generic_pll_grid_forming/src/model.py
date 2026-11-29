"""Source Table I PSC and PLL-GFM controls with the original LC and grid."""

import numpy as np
from scipy.integrate import solve_ivp


def grid_hz(event,t):
    return np.maximum(event["initial_hz"]-event["ramp_hz_s"]*t,event["final_hz"])


def initial_state(p,k,control):
    z=np.zeros(15)
    z[1]=p["C_pu"]
    z[2]=k["Eref_pu"]
    z[6]=k["Eref_pu"]
    z[13]=p["C_pu"]
    if control=="psc":
        z[11]=p["C_pu"]*k["Ra"]/k["alpha_a"]
    else:
        z[12]=-p["C_pu"]*k["M"]*k["Ra"]**2/k["Eref_pu"]**2
    return z


def build(p,k,event,control,grid_x,grid_r,if_multiplier):
    wb=2*np.pi*p["base_hz"]
    wbase=p["base_hz"]
    L,C,R=(p[n] for n in ("L_pu","C_pu","R_pu"))
    Ra,alpha,phi=(k[n] for n in ("Ra","alpha_a","Eref_pu"))
    cutoff=Ra/L
    Gv=phi*phi/(Ra*Ra)

    def rhs(t,x,output=False):
        i=complex(*x[:2])
        E=complex(*x[2:4])
        ig=complex(*x[4:6])
        Elp=complex(*x[6:8])
        y,delta=x[8:10]
        zv=complex(*x[10:12])
        v2,iq_lp,v1=x[12:]
        Pt=(E*np.conj(i)).real
        gf=grid_hz(event,t)
        error_dq=phi-Elp
        if control=="psc":
            active_error=event["reference_pu"]-Pt
            voltage_current=(error_dq+alpha*zv)/Ra
            dzv=error_dq
            dv1=dv2=0.
        else:
            active_error=(phi*k["Ba"]-iq_lp)*E.imag
            voltage_current=error_dq/Ra-k["Ba"]*Elp.imag-1j*Gv*(k["Kp"]*v1+v2/k["M"])
            dzv=0j
            dv1,dv2=error_dq.real,v1
        omega=1+k["Kp"]*active_error+y
        ir=event["reference_pu"]/phi+voltage_current
        ir=ir*min(1.,p["I_limit_pu"]/max(abs(ir),1e-12))
        inv=Ra*(ir-i)+(R+1j*L)*i+Elp
        Eg=np.exp(-1j*delta)
        di=(inv-E-(R+1j*omega*L)*i)/L
        dE=(i-ig)/C-1j*omega*E
        dig=(E-Eg-(grid_r+1j*omega*grid_x)*ig)/grid_x
        dElp=cutoff*(E-Elp)

        if output:
            return [Pt,gf,wbase*omega,i.imag,abs(ir),abs(E),delta]
        return wb*np.array([di.real,di.imag,dE.real,dE.imag,dig.real,dig.imag,dElp.real,dElp.imag,
                            active_error/k["M"],omega-gf/wbase,dzv.real,dzv.imag,
                            dv2,if_multiplier*cutoff*(i.imag-iq_lp),dv1])

    return rhs


def run(p,k,event,control,X,R,filt=1):
    law=build(p,k,event,control,X,R,filt)
    start=initial_state(p,k,control)
    time=np.linspace(0,event["duration_s"],2401)
    sol=solve_ivp(law,[0,time[-1]],start,t_eval=time,method="LSODA",atol=2e-9,rtol=2e-8,max_step=.001)
    if not sol.success:
        raise RuntimeError(sol.message)
    return np.column_stack((time,np.array([law(t,x,True) for t,x in zip(time,sol.y.T)]))),float(np.max(abs(law(0,start))))


def stationary_equivalence(k,max_current):
    vd=k["Eref_pu"]
    iq=np.linspace(-max_current,max_current,41)
    eq=np.linspace(-.15,.15,51)
    ll=vd*k["Ba"]-iq
    P=-vd*k["Ba"]*eq[:,None]+eq[:,None]*iq
    emulated=k["Kp"]*ll[None,:]*eq[:,None]
    return float(np.max(abs(emulated+k["Kp"]*P))),float(ll.min())
