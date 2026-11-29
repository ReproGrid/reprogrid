from math import acos, exp, pi, sqrt

import numpy as np

def exit_solution(p, case):
    R, X = p["Rf_pu"] + case["rg"], p["Xf_pu"] + case["xg"]
    E = p["voltage_pu"]
    angle = acos(1-case["imax"]**2*(R*R+X*X)/(2*E*E))
    current = E*(np.exp(1j*angle)-1)/complex(R,X)
    return angle, float((E*current.conjugate()).real)

def limiter_curves(q):
    p=q["frozen_inputs"]
    t=np.linspace(*p["scan_delta_rad"],601)
    settings=p["studies"]
    solved=np.array([exit_solution(p,c) for c in settings])
    one=settings[1]
    R,X=p["Rf_pu"],p["Xf_pu"]
    z=np.exp(1j*t)-1
    imax=one["imax"]
    current= z/complex(R,X)
    saturated=abs(current)>imax
    circular_r=np.sqrt(np.maximum(0.,abs(z/imax)**2-X*X))
    circular=np.where(saturated,z/(np.maximum(R,circular_r)+1j*X),current)
    priority=np.where(saturated,imax*np.exp(1j*t),current)
    results=[]
    for sigma in p["VI_R_over_X"]:
        M=sigma*R+X
        xv=(-M+np.sqrt(np.maximum(0.,M*M-(1+sigma*sigma)*(R*R+X*X-abs(z/imax)**2))))/(1+sigma*sigma)
        xv=np.maximum(0.,xv)
        results.append((z/(R+sigma*xv+1j*(X+xv))).real)
    sensitivity={str(sigma): {
        "power_at_delta_0p4_pu":float(np.interp(.4,t,a)),
        "power_at_delta_0p6_pu":float(np.interp(.6,t,a))}
        for sigma,a in zip(p["VI_R_over_X"],results,strict=True)}
    source_angles=np.array([c["source_angle_rad"] for c in settings])
    inverse={"source_printed_angle_reverse_Xf_pu":[
        sqrt(max(0.,2*(1-np.cos(a))/c["imax"]**2-(R+c["rg"])**2))-c["xg"]
        for a,c in zip(source_angles,settings,strict=True)]}
    return {"exit_angle":solved[:,0], "exit_power":solved[:,1]}, {
        "unlimited_current_at_source_rounded_angle_pu":[
            abs((np.exp(1j*a)-1)/complex(R+c["rg"],X+c["xg"]))
            for a,c in zip(source_angles,settings,strict=True)]
    }, sensitivity, inverse, {"P_delta":np.column_stack((t,current.real,priority.real,circular.real,*results))}
