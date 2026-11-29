"""Verify original prototype frequency separation, swap state, and dead time."""
import numpy as np
from model import deadtime_transient, rl_load, routed


def harmonic(values,t,f):
    return 2*np.mean(values*np.exp(-2j*np.pi*t*f))


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    dt=1/q["split_sample_Hz"]
    t=np.arange(round(q["duration_s"]/dt))*dt
    data={}
    trace={}
    R=p["load_ohm"]
    for name,ff,inductors in [
        ("same",p["same_Hz"],[p["inductance_H"],0.]),
        ("mixed",p["different_Hz"],[p["inductance_H"]]*2)]:
        target,strings,full,swap=routed(t,p,ff)
        v=p["cell_V"]*np.sum(full,axis=2)
        current=[]
        work=[]
        error=[]
        for k in [0,1]:
            x,j,e=rl_load(v[:,k],R,inductors[k],dt)
            current.append(x)
            work.append(j)
            error.append(e)
        i=np.array(current).T
        use=t>=q["analysis_at_s"]
        amplitude=[abs(harmonic(v[use,k],t[use],ff[k])) for k in [0,1]]
        trace[name]=np.c_[t,target,v,i,np.where(swap,i[:,1],i[:,0]),np.where(swap,i[:,0],i[:,1])]
        swap_idx=np.flatnonzero(swap[1:]!=swap[:-1])+1
        data[name]=dict(frequency_Hz=ff,voltage_fundamental_amplitudes_V=amplitude,
                        current_fundamental_amplitudes_A=[abs(harmonic(i[use,k],t[use],ff[k])) for k in [0,1]],
                        steady_RMS_A=np.sqrt(np.mean(i[use]**2,axis=0)).tolist(),terminal_work_J=work,
                        energy_balance_J=error,
                        cross_fundamental_voltage_V=[abs(harmonic(v[use,k],t[use],ff[1-k])) for k in [0,1]],
                        measured_swap_count=len(swap_idx),differential_tick_s=dt,
                        exact_bridge_levels=sorted(set(v[:,0]/p["cell_V"])),
                        maximum_closed_path_current_jump_A=max(abs(i[swap_idx,0]-i[swap_idx-1,0])))
    sn=[]
    for Rsn in q["snubber_R_ohm"]:
        for Csn in q["snubber_C_F"]:
            for dead in q["dead_us"]:
                r=deadtime_transient(p,*q["snubber_initial"],Rsn,Csn,p["inductance_H"],dead)
                sn.append(dict(R_ohm=Rsn,C_F=Csn,dead_us=dead,
                               max_switch_voltage_V=np.max(abs(r[:,3:])),
                               final_current_A=r[-1,1]))
                if Rsn==.1 and Csn==4e-6:
                    trace["dead_"+str(dead)]=r
    checks={
        "independently_integrated_terminal_power_balances_energy":max(abs(x) for row in data.values() for x in row["energy_balance_J"])<1e-10,
        "seven_source_voltage_levels":data["same"]["exact_bridge_levels"]==list(range(-3,4)),
        "both_mixed_reference_frequencies_synthesized":max(abs(np.array(data["mixed"]["voltage_fundamental_amplitudes_V"])-p["amplitude_V"]))<.3,
        "mixed_frequency_leakage_is_bounded":max(data["mixed"]["cross_fundamental_voltage_V"])<.25,
        "string_swap_rate_matches_source":data["mixed"]["measured_swap_count"]==int(q["duration_s"]*p["swaps_Hz"])-1,
        "RL_load_keeps_current_continuous_at_swap":data["same"]["maximum_closed_path_current_jump_A"]<.04,
        "declared_snubber_range_produces_finite_voltage":all(np.isfinite(x["max_switch_voltage_V"]) for x in sn),
    }
    return {"doi":cfg["doi"],"checks":checks,"prototype_cases":data,"snubber_sensitivity":sn},trace
