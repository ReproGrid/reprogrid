import numpy as np

from model_library.mmc_modulation import arm_gate_weights, fb_pwm_level, insertions, split_insertions

from model_library.switching_ports import triangle

def mmc_pwm_trace(p,style,k):
    N,C,La,Lg,Rg,Vmax=(p[key] for key in ("simulation_N","simulation_C_F","simulation_arm_L_H",
                          "simulation_load_L_H","simulation_load_R_ohm","Vmax_V"))
    ra=p["arm_R_ohm_assumed"]
    fs=p["f_carrier_Hz"]
    h=p["dt_s"]
    t=np.arange(round(p["initial_time_s"]/h)+1)*h
    vdc=2*k*Vmax
    caps=np.full((2,N),(vdc+2*Vmax)/(2*N))
    i=np.zeros(2)
    stamp=np.array([[La+Lg,-Lg],[-Lg,La+Lg]])*2/h
    resistance=np.array([[ra+Rg,-Rg],[-Rg,ra+Rg]])
    i_old=0.*i
    i_cap=np.zeros_like(caps)
    v_L_old=np.zeros(2)
    prev_cycle=-1
    g=np.zeros((2,N),dtype=int)
    trace=np.empty((len(t),10))
    for step,x in enumerate(t):
        cycle=int(np.floor(x*fs+1e-10))
        if cycle!=prev_cycle:
            desired=np.clip(insertions(N,p["modulation_M"],np.cos(2*np.pi*p["f_Hz"]*x),k),-N,N)
            ni,d=split_insertions(desired,N,style)
            prev_cycle=cycle
            orders=np.empty((2,len(caps[0])),dtype=int)
            # Selection stays fixed during one carrier period.
            for j in range(2):
                for r,carrier in enumerate((0.,.5)):
                    if carrier==0:
                        g[j]=arm_gate_weights(caps[j],i[j],int(ni[j]),d[j],carrier)
                    else:
                        orders[j]=arm_gate_weights(caps[j],i[j],int(ni[j]),d[j],carrier)
        c0=.5*(1+triangle(x*fs))
        use_center=abs(c0-.5)<abs(d)/2
        weights=np.where(use_center[:,None],orders,g)
        history=caps+h/(2*C)*i_cap
        r_cap=h/(2*C)*np.sum(weights**2,axis=1)
        vh=np.sum(weights*history,axis=1)
        br=vdc/2-vh+stamp@i_old+v_L_old
        i=np.linalg.solve(stamp+resistance+np.diag(r_cap),br)
        i_cap=weights*i[:,None]
        caps=history+h/(2*C)*i_cap
        v_arm=np.sum(caps*weights,axis=1)
        v_L_old=vdc/2-v_arm-resistance@i
        i_old=i
        trace[step]=x,(v_arm[1]-v_arm[0])/2,i[0]-i[1],(i[0]+i[1])/2,*v_arm,*caps.mean(axis=1),*weights.sum(axis=1)
    return trace

def mmc_pwm_study(q):
    p=q["frozen_inputs"]
    d=p["frozen_arm_fraction"]
    t=np.arange(p["harmonic_probe_T_samples"])/p["harmonic_probe_T_samples"]
    carr=.5*(1+triangle(t))
    base=fb_pwm_level(d,carr)
    diff=base-fb_pwm_level(1-d,carr)
    summed=base+fb_pwm_level(-d,carr)
    harmonic=lambda v:2*abs(np.fft.rfft(v))/len(v)
    values={"k_N4_values":[(4-x)/(4+x) for x in (1,2,3)],
            "OPV_vdiff_2nd_per_unit":float(harmonic(diff)[2]),
            "OCC_vsum_harmonic_peak":float(max(harmonic(summed)[1:9])),
            "cell_nominal_voltage_V":p["Vmax_V"]*(1+p["simulation_k"])/p["simulation_N"]}
    tests={}
    traces={}
    for k in (1.,p["simulation_k"],.74,8/12):
        for mode in ("OPV","OCC"):
            data=mmc_pwm_trace(p,mode,k)
            if k==p["simulation_k"]:
                traces[mode]=data
            tests[f"{mode}_{k:.6f}"]={"phase_V_rms":float(np.sqrt(np.mean(data[:,1]**2))),
                     "circulating_current_pp_A":float(np.ptp(data[:,3])),
                     "arm_cell_voltage_pp_V":np.ptp(data[:,6:8],axis=0)}
    return (values,{"probe_OPV_harmonics_pu":harmonic(diff)[1:9],"probe_OCC_harmonics_pu":harmonic(summed)[1:9]},
           tests,{},traces)
