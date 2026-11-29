import numpy as np

from scipy.linalg import expm

from model_library.isolated_ports import ThreePhaseYYTransformer, YY_WINDINGS, YY_PAIR

def dab3_cycle(p,delay,leak_extra_H=0.):
    turns=tuple(p[k] for k in ("turns_primary","turns_secondary","turns_core"))
    res=tuple(p[k] for k in ("R_primary_ohm","R_secondary_ohm","R_core_ohm"))
    leakage=np.array(p["leakage_uH"])*1e-6
    leakage[:3,:2]+=leak_extra_H*YY_PAIR
    leakage[3:,2:]+=leak_extra_H*YY_PAIR
    tr=ThreePhaseYYTransformer(turns,res,leakage)
    projection_jac=p["single_mmF_slope_H"]*YY_PAIR
    M=tr.inductance(projection_jac)
    R=tr.electrical_resistance()
    V=p["vdc_V"]
    fs=p["f_pwm_Hz"]
    A=-np.linalg.solve(M,R)
    origin=np.arange(3)/3
    secondary=origin+(delay*fs)
    transitions=np.r_[0.,1.,(np.r_[origin,secondary,origin+.5,secondary+.5])%1]
    t=np.unique(np.round(transitions,14))/fs
    t_mid=(t[1:]+t[:-1])*.5*fs
    phase_primary=V*((t_mid[:,None]-origin)%1<.5)
    phase_secondary=V*((t_mid[:,None]-secondary)%1<.5)
    B=np.array([tr.terminal_forcing(u1,u2) for u1,u2 in zip(phase_primary,phase_secondary)])
    F_total=np.eye(6)
    q_tot=np.zeros(6)
    propagators=[]
    for h,rhs in zip(np.diff(t),B):
        transition=expm(A*h)
        xinf=np.linalg.solve(R,rhs)
        g=(np.eye(6)-transition)@xinf
        q_tot=transition@q_tot+g
        F_total=transition@F_total
        propagators.append((transition,g))
    x0=np.linalg.solve(np.eye(6)-F_total,q_tot)
    x=x0.copy()
    P_mean=np.zeros(2)
    records=[]
    for k,(T,g) in enumerate(propagators):
        h=t[k+1]-t[k]
        end=T@x+g
        integral=np.linalg.solve(R,B[k]*h-M@(end-x))
        actual=YY_WINDINGS@integral
        P_mean+=fs*np.array([phase_primary[k]@actual[:3],-phase_secondary[k]@actual[3:6]])
        vp=phase_primary[k]-phase_primary[k].mean()
        vs=phase_secondary[k]-phase_secondary[k].mean()
        records.extend([np.r_[tm,*vp,*vs,YY_WINDINGS@xx] for tm,xx in ((t[k],x),(t[k+1],end))])
        x=end
    debug={"power_into_primary_W":float(P_mean[0]),"power_at_secondary_W":float(P_mean[1]),
           "phase_A_peak_A":float(np.max(abs(np.asarray(records)[:,7]))),
           "periodic_closure":float(np.linalg.norm(x0-x)),
           "max_reciprocity_residual_H":float(np.max(abs(M-M.T))),
           "min_symmetric_inductance_eigenvalue_H":float(np.linalg.eigvalsh((M+M.T)/2).min())}
    return np.asarray(records),M,R,debug
