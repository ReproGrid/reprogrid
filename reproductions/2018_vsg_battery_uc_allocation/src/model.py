"""Published HESS power split, plus the unlinearized capacitor energy law."""

import numpy as np
from scipy import signal
from scipy.integrate import solve_ivp


def governor_transfer(p):
    a=np.polymul(np.polymul([p["Tg_s"],1],[p["Tch_s"],1]),[p["Trh_s"],1])
    b=np.array([p["Fhp"]*p["Trh_s"],1])
    return b,a


def linear_closed_transfer(p):
    b,a=governor_transfer(p)
    den=np.polyadd(np.polymul([2*p["H_s"],p["D"]],a),b/p["Rd"])
    return signal.TransferFunction(-a,den)


def simulate(p, step, time, exact_energy):
    voltage_ref=p["Udc_v"]
    kfv=p["Kfv"]
    hc=.5*p["Cdc_f"]*voltage_ref**2/p["Pref_w"]
    power=p["Pref_w"]

    def outputs(x):
        f,_,ch,rh=x
        b=p["Fhp"]*ch+(1-p["Fhp"])*rh
        inertia=hc*kfv*(1+kfv*f) if exact_energy else p["H_s"]
        df=(b-p["D"]*f-step)/(2*inertia)
        return df,b,voltage_ref*(1+kfv*f)

    def rhs(_,x):
        f,g,ch,rh=x
        df,_,_=outputs(x)
        return [df,(-f/p["Rd"]-g)/p["Tg_s"],(g-ch)/p["Tch_s"],(ch-rh)/p["Trh_s"]]

    result=solve_ivp(rhs,[time[0],time[-1]],np.zeros(4),t_eval=time,atol=1e-11,rtol=1e-10)
    if not result.success:
        raise RuntimeError(result.message)
    freq=result.y[0]
    df,pbat,vdc=outputs(result.y)
    puc=(step+p["D"]*freq-pbat)*power
    return np.column_stack((freq*p["f0_hz"]+p["f0_hz"],vdc,pbat*power,puc,df))
