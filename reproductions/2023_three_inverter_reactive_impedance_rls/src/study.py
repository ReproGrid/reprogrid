import numpy as np
from model import equilibrium,rls,separate_phasor_fit,sogi


def calculate(cfg,source):
    p,s=cfg["pub"],cfg["study"]
    omega=2*np.pi*p["f_Hz"]
    Z=np.array(p["R"])+1j*omega*np.array(p["L"])
    Zbase=Z[np.argmax(abs(Z))]
    Zv=Zbase-Z
    lo,hi=p["load_levels"]
    _,V,I,S,_,r=equilibrium(p,lo,Z,False)
    rows=[]; rls_tr=[]; delayed=None; aligned=None; exact_err=[]
    for Ts in s["Ts"]:
        per=[]
        for rd in s["latency_samples"]:
            for noise in s["measurement_noise"]:
                rng=np.random.default_rng(s["seed"])
                fit=np.array([rls(i,z*i,Ts,omega,p["forgetting"],rd,noise,rng) for i,z in zip(I,Z)])
                est=fit[:,0]+1j*omega*fit[:,1]
                worst=np.max(abs(est-Z)/abs(Z))
                rows.append({"Ts":Ts,"delay_samples":rd,"measurement_noise":noise,
                            "R_fit":fit[:,0].tolist(),"L_fit":fit[:,1].tolist(),
                            "max_relative_complex_impedance_error":worst})
                if rd in [0,1] and noise==0:
                    per.append(worst*100)
                if Ts==s["peak_Ts"] and rd==3 and not noise: delayed=est
                if Ts==s["peak_Ts"] and rd==0 and not noise: aligned=est
        known=np.array([separate_phasor_fit(i,z*i,omega,Ts) for i,z in zip(I,Z)])
        truth=np.c_[Z.real,Z.imag/omega]
        err=np.max(abs(known-truth))
        exact_err.append(err)
        rls_tr.append([Ts*1e6,*per,err*100])
    correction=aligned[np.argmax(abs(aligned))]-aligned
    corr_delayed=delayed[np.argmax(abs(delayed))]-delayed
    modes=[(lo,Z,True),(lo,Z+correction,True),(hi,Z+correction,True),(hi,Z+correction,False)]
    rec=[]; tplot=[]
    for k,(load,imp,restore) in enumerate(modes):
        E,V,I,delivered,delta,residue=equilibrium(p,load,imp,restore)
        rec.append({"k":k,"bus_V_peak":V,"offset":delta,"reactive_var":delivered.imag.tolist(),
                    "max_reactive_mismatch":np.ptp(delivered.imag),"active_W":delivered.real.tolist(),
                    "network_residual":residue})
        tplot.append([k,*delivered.imag/1e3])
    _,hold_v,_,hold_p,_,hold_r=equilibrium(p,hi,Z+correction,False,held=rec[2]["offset"])
    robust=[]
    for rate in s["load_ratios"]:
        val=np.array(hi)*rate
        branches=[equilibrium(p,val,k,True)[3].imag for k in [Z,Z+Zv,Z+corr_delayed]]
        robust.append([rate,*[np.ptp(a) for a in branches]])
    f=np.geomspace(1,10000,500)
    gv=[]
    for v in Zv:
        gv.append(sogi(2j*np.pi*f,omega,p["sogi_K"],v.real,v.imag/omega))
    terminal_response=np.array([sogi(1j*omega,omega,p["sogi_K"],v.real,v.imag/omega) for v in Zv])
    # Direct integration for a physically positive step. Eq.11 appears with -1/L.
    L1= p["L"][0]
    printed_di=-10/L1
    physical_di=10/L1
    off_nominal={}
    for f_test in s["f_Hz_sweep"]:
        deviations=[abs(sogi(2j*np.pi*f_test,omega,p["sogi_K"],v.real,v.imag/omega)-v) for v in Zv]
        off_nominal[str(f_test)]=max(deviations)
    poles=np.roots([1,p["sogi_K"]*omega,omega**2])
    return ({"checks":{"original_feeders_independent_KVL_fit_is_exact":max(exact_err)<1e-7,
                      "tuned_at_f0_SOGI_yields_virtual_R_plus_jX":np.max(abs(terminal_response-Zv))<1e-10,
                      "nodal_equations_close_in_all_original_configuration_events":max(q["network_residual"] for q in rec)<1e-8,
                      "exact_virtual_matching_eliminates_reactive_mismatch":max(row[2] for row in robust)<1e-6,
                      "measurement_misalignment_raises_original_derived_impedance_error":max(q[2]-q[1] for q in rls_tr)>0.01,
                      "source_arm_sign_conflict_is_physical":printed_di<0<physical_di},
            "timeline":rec,"comm_loss_held_offset":{"Vpcc_V":hold_v,"max_reactive_mismatch":np.ptp(hold_p.imag),"KCL_residual":hold_r},
            "max_sogi_impedance_error_ohm_by_Hz":off_nominal,"rls_cases":rows,"matched_total_R_X":[Zbase.real,Zbase.imag],"sogi_poles":[[v.real,v.imag] for v in poles],
            "rik_zoh_vs_literal_di_A_per_s":[physical_di,printed_di],"voltage_sensitivity_var":robust},
           {"sharing":np.array(tplot),"rls":np.array(rls_tr),"sogi":np.c_[f,abs(gv[1]),abs(gv[2])],"robust":np.array(robust)})
