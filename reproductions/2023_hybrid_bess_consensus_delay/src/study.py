"""Recompute communication reachability, modal delay and energy balance."""

import numpy as np

from model import critical,laplacian,mode_replay,simulate


def calculate(cfg,source):
    p,q=cfg["pub"],cfg["study"]
    L=laplacian(p)
    broken=laplacian(p,p["reduced_graph_break"])
    late=laplacian(p,p["late_graph_break"])
    M=L.copy()
    M[p["leader"],p["leader"]]+=1
    eig=np.linalg.eigvalsh(M)
    gains=q["gain"]
    varied=np.diag(q["heterogeneous_gains"])
    symmetric=np.linalg.eigvalsh((varied@M+M@varied)/2)
    stable=np.linalg.eigvals(varied@M).real
    tau=np.linspace(0,1.2,241)
    scans=np.column_stack([tau,*[[critical(v,g*M) for v in tau] for g in gains]])
    exact=[np.pi/(2*max(eig)*g) for g in gains]
    feedback_trace=np.column_stack([
        np.arange(round(q["delay_length_s"]/q["dt"])+1)*q["dt"],
        *[abs(mode_replay(max(eig)*g,p["delay_original_s"][0],q["delay_length_s"],q["dt"])) for g in gains[:2]]])
    dt=q["dt"]
    delay=p["delay_original_s"][0]
    rr=max(eig)*gains[0]
    z0=mode_replay(rr,delay,delay*3,dt)
    z1=mode_replay(rr,delay,delay*3,dt/2)[::2]
    m=round(delay/dt)
    manual=1-dt*rr*np.arange(m+1)
    healthy=simulate(p,q,False)
    fail=simulate(p,q,True)
    relative=lambda dt,row:row[np.argmin(abs(row[:,0]-dt))]
    err_fail=relative(58,fail)[1]
    err_good=relative(58,healthy)[1]
    # With this nonuniform positive diagonal gain the original graph remains
    # stable. The Euclidean symmetric part used in the proof can be indefinite.
    eigen_bound=[min(x) for x in (symmetric,stable)]
    degree_counts=[int(np.sum(abs(np.linalg.eigvalsh(G))<1e-9)) for G in (L,broken,late)]
    thresholds_error=max(abs(critical(tc,g*M)) for tc,g in zip(exact,gains))
    checks={"delay_method_of_steps_consistent":max(abs(z0[:m+1]-manual))<1e-12 and max(abs(z0-z1))<5e-4,
            "lambert_W_roots_cross_the_source_formula":thresholds_error<1e-10 and
            all(critical(tc*.95,g*M)<0<critical(tc*1.05,g*M) for tc,g in zip(exact,gains)),
            "original_failure_removes_global_sharing_mode":degree_counts==[1,2,1] and err_fail>err_good*5,
            "source_soc_derivative_sign_validates_total_energy":max(abs(fail[:,5]))<1e-9 and fail[-1,2]<0<fail[-1,3],
            "positive_gain_does_not_imply_symmetric_part_psd":eigen_bound[0]<0<eigen_bound[1],
            "source_normalization_load_step_changes_conservation":fail[-1,3]>q["allocation_baseline_pu"]*fail[-1,0]/p["energy_scale"]}
    return ({"checks":checks,"graph_connected_components":degree_counts,"thresholds_s":exact,
            "at_58s_power_spread_healthy_failed":[err_good,err_fail],"gain_assumptions":gains,
            "max_laplacian_with_pin":max(eig),"symmetry_vs_stability_min_eigenvalues":eigen_bound,
            "final_total_energy_physical_literal":[fail[-1,2],fail[-1,3]]},
        {"healthy":healthy,"failure":fail,"delay_scan":scans,"delay_replay":feedback_trace})
