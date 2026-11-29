from math import pi

import numpy as np

from model_library.mmc import ModuleChain, arm_values, block_modes, harmonic_initializer, harmonic_wave, pseudo_cba, series_rl_step

def init_harmonics(p, values, limit=1e-9):
    return harmonic_initializer(values["v0"],values["v1"],values["i0"],values["i1"],
                                values["cap_arm_F"],p["frequency_hz"],p["s0"],limit)

def adaptive_run(p,counts,generic):
    if min(counts)<=0:
        raise ValueError("This test represents a hybrid HB/FB MMC arm.")
    a=arm_values({**p,"hb_count":counts[0],"fb_count":counts[1]},p["p_pcc_w"],p["q_pcc_var"])
    hz=p["frequency_hz"]; h=p["dt_s"]
    times=np.arange(round(.04/h)+1)*h
    cap,command,_=init_harmonics(p,a)
    phase=2*pi*hz*times
    wv=lambda z:np.real(z*np.exp(1j*phase))
    e=a["v0"]+wv(a["v1"])+a["R_arm_ohm"]*(a["i0"]+wv(a["i1"]))
    e+=a["L_arm_H"]*wv(2j*pi*hz*a["i1"])
    if generic:
        insertion=.5-.65*np.cos(phase)
    else:
        insertion=harmonic_wave(command,phase)
    N=sum(counts)
    raw_req=np.rint(N*insertion).astype(int)
    req=np.clip(raw_req,-counts[1],N)
    saturations=int(np.count_nonzero(raw_req!=req))
    initial_i=a["i0"]+a["i1"].real
    smooth=cap[0]+cap[1].real+cap[2].real
    initial=np.full(2,smooth/N)
    start_counts=pseudo_cba(req[0],initial_i,*initial,counts)
    initial_prev=initial_i*start_counts/np.asarray(counts)
    traces={}
    transfers=[]
    for flavor in ("aggregate","detailed","adaptive"):
        chain=ModuleChain(counts,N*a["cap_arm_F"],initial.copy(),initial_prev.copy(),False)
        if flavor=="detailed":
            chain.change_level(True)
        i=initial_i
        vl=e[0]-a["R_arm_ohm"]*i-req[0]*initial[0]
        data=np.empty((len(times),7))
        for k,t in enumerate(times):
            if flavor=="adaptive" and k in (round(.012/h),round(.028/h)):
                before,old=chain.energy_J(),chain.group_means()
                chain.change_level(not chain.detailed)
                transfers.append({"t_s":float(t),"detailed":chain.detailed,
                    "energy_delta_J":chain.energy_J()-before,
                    "group_mean_max_difference_V":float(max(abs(chain.group_means()-old))),
                    "current_before_A":float(i)})
            alpha=chain.weights(req[k],i)
            i,vl,va=series_rl_step(e[k],*chain.stamp(alpha,h),h,a["R_arm_ohm"],a["L_arm_H"],i,vl)
            chain.commit(i,alpha,h)
            data[k]=[t,i,va,*chain.group_means(),chain.energy_J(),chain.detailed]
        traces[flavor]=data
    return a,transfers,traces,saturations

def adaptive_study(q):
    p=q["frozen_inputs"]
    counts=(p["hb_count"],p["fb_count"])
    a,changes,raw,sat=adaptive_run(p,counts,False)
    _,stress_changes,stress_raw,stress_sat=adaptive_run(p,(200,200),True)
    neg=pseudo_cba(-128,150,1600,1600,counts)
    v0=p["dc_voltage_v"]/sum(counts)
    candidates=[block_modes(e,counts,[v0,v0],p["device_off_ohm"],p["device_on_ohm"])
                for e in (-600000,0,700000)]
    expected={"AEM_negative_nhb":int(neg[0]),"AEM_negative_nfb":int(neg[1]),
              "AEM_to_DEM_mean_v_difference_V":changes[0]["group_mean_max_difference_V"],
              "cap_avm_over_Ceq":(4*a["cap_arm_F"])/a["cap_arm_F"],
              "block_hybrid_current_states":len(set(x[2] for x in candidates))}
    debug={"table_I_transitions":changes,"Fig10_type_200_200_transitions":stress_changes,
           "clipped_requests_table_I_and_Fig10_type":[sat,stress_sat],
           "block_polarity_diagnostics":[{"current":x[0],"n":x[1],"state":x[2]} for x in candidates],
           "eq22_AVM_initial_cap_V":p["dc_voltage_v"]/2-a["R_arm_ohm"]*a["i_dc_a"]/3}
    sensitivity={}
    for label,rows in (("table_I",raw),("insertion_200_200",stress_raw)):
        ref=rows["detailed"]
        sensitivity[label]={k:{"max_arm_voltage_difference_V":float(max(abs(z[:,2]-ref[:,2]))),
                         "max_current_difference_A":float(max(abs(z[:,1]-ref[:,1])))}
                        for k,z in rows.items() if k!="detailed"}
    traces={name+"_"+k:z for name,rows in (("table_I",raw),("insertion_200_200",stress_raw))
            for k,z in rows.items()}
    return expected,debug,sensitivity,{},traces
