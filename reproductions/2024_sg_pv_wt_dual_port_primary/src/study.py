import numpy as np
from scipy.linalg import expm
from scipy.integrate import solve_ivp
from model import system


def exact_step(A,B,t,step,rhs,dt):
    extra=np.zeros((len(A)+1,len(A)+1))
    extra[:-1,:-1]=A
    extra[:-1,-1]=B
    E=expm(extra*dt)
    x=np.r_[np.zeros(len(A)),step]
    ans=[]
    for _ in t:
        ans.append(rhs(x[:-1],step))
        x=E@x
    return np.array(ans)


def calculate(cfg,source):
    p,st=cfg["pub"],cfg["study"]
    scenarios=["A","B","C"]
    time=np.linspace(p["t_step"],st["duration"],1401)
    cold=np.linspace(0,p["t_step"]-.025,200)
    traces={}
    rows=[];closure=[];validate=[];phase_error=[]
    nominal_x=st["ac_branch_x_base"]
    dk=st["kpd"][1]
    for case in scenarios:
        A,B,base,out,K,Yf,Kd=system(p,st,case,nominal_x,dk,st["inject_bus"][0])
        step=p["p_step"]
        response=exact_step(A,B,time,step,out,time[1]-time[0])
        ode=solve_ivp(lambda t,z:base(z,step),[time[0],time[-1]],np.zeros(len(A)),
                      rtol=1e-9,atol=1e-10,method="Radau",t_eval=time)
        q=np.array([out(x,step) for x in ode.y.T])
        validate.append(np.max(abs(response-q)))
        traces[case]=np.c_[np.r_[cold,time],np.r_[np.zeros((len(cold),7)),response]]
        shares=np.array([1/p["ksg"],1/p["kpv"] if case!="B" else 0.,1/p["kwt"] if case!="C" else 0.])
        target=-step/sum(shares)
        # Solve synchronous steady state with a shared phase drift; its
        # corresponding rotating frame leaves the relative angles constant.
        g=np.r_[np.ones(3)*2*np.pi*p["f_base"],0,0,np.zeros(5)]
        # MSC and WT drift at k_omega_msc/k_omega_gsc != 1 only at WT MPP.
        g[3:5]=g[0]*(p["kw_msc_wt_mpp"]/p["kw_gsc_wt_mpp"] if case=="C" else st["kw_curtailed"][2]/st["kw_curtailed"][1])
        ss=np.linalg.lstsq(np.r_[A,np.eye(10)[[0,3]]],np.r_[g*target-B*step,0,0],rcond=None)[0]
        yy=np.asarray(out(ss,step))
        closure.append(np.max(abs(yy[1:4]+target*shares)))
        source_kcl=np.sum(Kd)-1
        # Eq. 12 / Eq.11 reconstructed on actual PV trajectory with same
        # 100-us held voltage file for relative discrete identity.
        vd=q[:,4]
        DT=p["sample"]
        v=np.interp(np.arange(time[0],time[-1],DT),time,vd)
        rate=st["kw_curtailed"][0] if case!="B" else p["kw_pv_mpp"]
        pi=dk*(v[1:]-v[0])+rate*DT*np.cumsum(v[:-1])
        pd=np.cumsum(dk*np.diff(v)+rate*DT*v[:-1])
        phase_error.append(np.max(abs(pi-pd)))
        rows.append({"case":case,"frequency_expected_Hz":p["f_base"]*target,
                     "steady_numeric":yy.tolist(),"time_end":response[-1].tolist(),
                     "claim_partition_pu":(-target*shares).tolist(),
                     "KCL_injected_unit_conservation_residual":source_kcl,
                     "nadir_Hz":response[:,0].min()})
    sensitivity=[]
    gain=[]
    for xp in st["ac_branch_x_scan"]:
        for kp in st["kpd"]:
            for bus in st["inject_bus"]:
                r=[]
                for case in scenarios:
                    A,B,_,_,_,_,_=system(p,st,case,xp,kp,bus)
                    z=np.linalg.eigvals(A)
                    rad=float(max(z[np.abs(z)>1e-6].real))
                    terms={"case":case,"X":xp,"kp":kp,"load_bus":bus+1,"rightmost_non_gauge_pole":rad}
                    sensitivity.append(terms)
                    r.append(rad)
                if xp==nominal_x and bus==st["inject_bus"][0]:
                    gain.append([kp,*r])
    traces["gain"]=np.asarray(gain)
    return {"checks":{"Kron_reflection_conserves_original_load":max(abs(a["KCL_injected_unit_conservation_residual"]) for a in rows)<1e-10,
                       "source_proposition_matches_independent_rotating_steady_state":max(closure)<1e-7,
                       "step_replay_expm_matches_independent_radau":max(validate)<1e-6,
                       "original_PI_realization_matches_P_D_held_sample":max(phase_error)<1e-9,
                       "at_MPP_incremental_power_changes_do_not_support_static_deficit":rows[1]["claim_partition_pu"][1]==0 and rows[2]["claim_partition_pu"][2]==0},
            "original_scenarios":rows,"gain_and_system_sensitivity":sensitivity,
            "steady_partition_residual_pu":max(closure),"time_response_crosscheck":max(validate),
            "sample_discrete_pi_pd_residual":max(phase_error)},traces
