from dataclasses import replace

import numpy as np

from model_library.induction_machine import SingleCageMachine

from model_library.lcl import discrete_hold

def machine_study(q):
    p=q["frozen_inputs"]
    w=2*np.pi*p["freq_Hz"]
    zb=p["rated_voltage_ll_rms_V"]**2/p["Sbase_VA"]
    mod=SingleCageMachine(p["stator_R_pu"]*zb,p["rotor_R_pu"]*zb,
                          p["stator_X_pu"]*zb/w,p["rotor_X_pu"]*zb/w,p["mag_X_pu"]*zb/w,w)
    V=np.array(p["BUS2LV_voltage_magnitudes_V"])*np.exp(1j*np.deg2rad(p["BUS2LV_voltage_angles_deg"]))
    slip=mod.slip_for_input(V,p["input_target_W"])
    S,I=mod.power_at_slip(V,slip)
    fc=mod.flux_harmonics(V,slip)
    A,C=mod.flux_matrix(slip)
    dt=p["dt_s"]
    t=np.arange(round(p["duration_s"]/dt)+1)*dt
    F,G=discrete_hold(A,np.array([[1.],[0.]]),dt)
    ph=np.exp(1j*w*t)
    rot=np.exp(-1j*2*np.pi/3*np.arange(3))
    pos,neg=np.linalg.solve(np.array([[1,1,1],[1,rot[1],rot[1].conjugate()],
                                [1,rot[2],rot[2].conjugate()]]),V)[1:]
    volt=np.sqrt(2)*(pos*ph+neg.conjugate()*ph.conjugate())
    x=fc.sum(axis=0)
    steady=np.empty((len(t),7))
    for k,tt in enumerate(t):
        si=(C@x)[0]
        v=volt[k]
        currents=(si*rot).real
        accumulated=1.5*(v*si.conjugate())
        steady[k]=tt,*currents,accumulated.real,accumulated.imag,abs(x[1])
        if k<len(t)-1:
            x=F@x+G[:,0]*(volt[k]+volt[k+1])*.5
    w_cycles=t[-1]-1/p["freq_Hz"]
    mask=t>=w_cycles
    values={"slip":slip,"positive_negative_current_A":abs(I[1:]),
            "Q_kvar":S.imag/1000,"EMT_mean_P_kW":float(steady[mask,4].mean()/1000)}
    sens={}
    for mult in (.8,.9,1,1.1,1.2):
        xmod=replace(mod,Rr=mod.Rr*mult)
        s=xmod.slip_for_input(V,p["input_target_W"])
        ss,cur=xmod.power_at_slip(V,s)
        sens[f"Rr_scale_{mult:g}"]={"s":s,"Q_kvar":ss.imag/1000,"pos_neg_A":abs(cur[1:])}
    for idx in range(3):
        for u in (-1.,1.):
            v=V.copy()
            v[idx]=(abs(v[idx])+u)*np.exp(1j*np.angle(v[idx]))
            s=mod.slip_for_input(v,p["input_target_W"])
            ss,cur=mod.power_at_slip(v,s)
            sens[f"phase_{idx+1}_voltage_shift_{u:+g}_V"]={"s":s,"Q_kvar":ss.imag/1000,"neg_A":abs(cur[2])}
    debug={"positive_and_negative_stationary_flux_re_im_Wb":np.stack((fc.real,fc.imag),axis=-1),
           "phase_current_kcl_max_A":float(max(abs(steady[:,1:4].sum(axis=1)))),
           "instantaneous_P_peak_to_peak_kW":float(np.ptp(steady[:,4])/1e3)}
    return values,debug,sens,{},{"time":steady}
