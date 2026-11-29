import numpy as np
from scipy.linalg import expm
from model import run,plant


def independent_zoh(r,l,w,dt):
    A=np.array([[-r/l,-1/l,1/l],[0,1j*w,0],[0,0,0]])
    E=expm(A*dt)[0]
    return np.exp(-1j*w*dt)*E


def calculate(cfg,source):
    p,s=cfg["pub"],cfg["study"]
    steps=[]
    traces={}
    error=[]
    direct_unobservability=[]
    regimes=[]
    for k,m in enumerate(p["motors"]):
        motor={**m,"index":k}
        w=2*np.pi*m["f_Hz"]
        dt=p["Ts"]
        G,H,F=plant(m["R"],m["L"],w,dt)
        independent=independent_zoh(m["R"],m["L"],w,dt)
        error.append(np.max(abs(independent-np.array([G,F,H]))))
        # Eq.29 derived from exact stationary-frame hold. The rotor-frame
        # equivalent machine sees rotating terminal voltage during the sample.
        d_current=m["id_pulse"]
        dv=(1-G)/H*d_current
        G3,H3,_=plant(m["R"],m["L"]*1.5,w,dt)
        G4,H4,_=plant(m["R"]*1.5,m["L"],w,dt)
        _,_,F2=plant(m["R"],m["L"]*1.5,w,dt)
        _,_,F3=plant(m["R"]*1.5,m["L"],w,dt)
        ml=((1-G3)*d_current-H3*dv)/F2
        mr=((1-G4)*d_current-H4*dv)/F3
        direct_unobservability.append({"motor":k,"q_injection_for_L_error":[ml.real,ml.imag],
                                       "q_injection_for_R_error":[mr.real,mr.imag],
                                       "exact_probe_voltage":[dv.real,dv.imag]})
        regimes.append([np.cos(w*dt),m["R"]/(w*m["L"]),abs(G)])
        for flux,off in [(f,0) for f in s["PM_flux_Wb"][k]]+[(s["PM_flux_Wb"][k][1],i) for i in s["noise_or_bridge_voltage_offset_V"][1:]]:
            t,x=run(p,s,motor,flux,off,True)
            _,y=run(p,s,motor,flux,off,False)
            wnd=(t>.15)&(t<.23)
            late=(t>.97)&(t<1.025)
            rec={"case":k,"flux":flux,"offset_V":off,"ratios_L_R":x[-1,:2].tolist(),
                 "late_q_rmse_adapt_and_fixed":[np.sqrt(np.mean((x[late,3]-x[late,5])**2)),np.sqrt(np.mean((y[late,3]-y[late,5])**2))],
                 "saturation_ratio":np.mean(x[:,8]>1),"init_transient_ripple":np.ptp(x[wnd,3])}
            steps.append(rec)
            if flux==s["PM_flux_Wb"][k][1] and off==0:
                traces[f"motor{k}"]=np.c_[t,x[:,:2],x[:,3],y[:,3],x[:,2],x[:,5],x[:,4]][::4]
    return {"checks":{"published_exact_discretization_matches_augmented_expm":max(error)<1e-12,
                      "table_II_motor_violates_stated_high_frequency_inequality":regimes[0][0]>=.98 and regimes[1][0]<.98 and regimes[1][1]>.2,
                      "current_probe_distinguishes_dominant_axis_of_parameter_error":all(abs(x["q_injection_for_L_error"][1])>abs(x["q_injection_for_L_error"][0]) and abs(x["q_injection_for_R_error"][0])>abs(x["q_injection_for_R_error"][1]) for x in direct_unobservability),
                      "all_discrete_nominal_motor_eigenvalues_are_inside_unit_disk":all(x[-1]<1 for x in regimes)},
            "independent_zoh_error":max(error),"direct_characteristic_vector_probe":direct_unobservability,
            "frequency_properties":regimes,"motor_cases":steps},traces
